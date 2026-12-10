#!/usr/bin/env python3
"""Companion API bridge for the K3 nano-banana-3 skill (google-genai >= 3.8.0).

Supports:
  - AI Studio / Gemini API v1beta Interactions API (default, uses GEMINI_API_KEY)
  - Google Cloud / Vertex Gemini Platform global endpoint (--vertex --project PROJECT_ID, ADC/OAuth)
  - Multi-reference inputs (repeatable --input-image, up to 14)
  - Native RGBA transparent PNGs (--bg transparent)
  - 3-to-6 raster layer decomposition (--bg auto --thinking high)
  - Editable layered SVG (--task svg_layering)
  - Direct upsampling (--task upscale)
  - Binary PNG hard-mask editing (--mask path/to/mask.png, up to 2K)
"""
from __future__ import annotations

import argparse
import base64
import sys
from pathlib import Path


def _validate_args(args: argparse.Namespace) -> None:
    """Pre-flight validation against documented Nano Banana 3 HTTP 400 rules."""
    if len(args.input_image) > 14:
        raise SystemExit("ERROR: Nano Banana 3 supports at most 14 reference images per request.")
    if args.bg == "transparent" and args.mime_type == "image/jpeg":
        raise SystemExit("ERROR: background='transparent' cannot be combined with mime_type='image/jpeg' (HTTP 400).")
    if args.ratio and args.custom_size:
        raise SystemExit("ERROR: --custom-size (WIDTHxHEIGHT) is mutually exclusive with --ratio (HTTP 400).")
    if args.task == "upscale":
        if args.prompt or args.ratio or args.mask:
            raise SystemExit("ERROR: task='upscale' rejects text prompts, aspect_ratio, and MASK (HTTP 400).")
        if not args.input_image:
            raise SystemExit("ERROR: task='upscale' requires at least one --input-image.")
    if args.task == "svg_layering":
        if args.prev_id:
            raise SystemExit("ERROR: task='svg_layering' is single-turn only (no --prev-id).")
        if args.size in ("4K", "8K"):
            print(
                "WARNING: Embedded rasters in SVG_LAYERING cap at 2K; only the flattened PNG preview upsamples.",
                file=sys.stderr,
            )
    if args.mask:
        mask_path = Path(args.mask)
        if not args.input_image:
            raise SystemExit("ERROR: --mask requires a --input-image BASE_IMAGE (HTTP 400).")
        if mask_path.suffix.lower() != ".png":
            raise SystemExit("ERROR: --mask must be a lossless PNG file, not JPEG (HTTP 400).")
        if args.size in ("4K", "8K"):
            raise SystemExit("ERROR: Binary mask editing supports up to 2K max; upscale in a second step (HTTP 400).")
    if args.size == "8K" and not args.allow_8k:
        print(
            "WARNING: Launch-week developer tests reported optical softness in 8K vs 4K at 3x cost. "
            "Pass --allow-8k to confirm 8K output (and use two-step source->2K->8K for sub-2K inputs).",
            file=sys.stderr,
        )
        raise SystemExit(2)


def _mime_for(path: Path) -> str:
    ext = path.suffix.lower()
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".heic": "image/heic",
        ".heif": "image/heif",
    }.get(ext, "image/png")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(
        description="Run Gemini Nano Banana 3 (gemini-nano-banana-3) via v1beta Interactions API or Vertex global"
    )
    p.add_argument("--prompt", default="", help="Natural-language prompt (omit for --task upscale)")
    p.add_argument("--out", required=True, help="Output file path (prefix for multi-part/layer outputs)")
    p.add_argument("--size", default="2K", choices=["1K", "2K", "4K", "8K"], help="Output tier (uppercase K)")
    p.add_argument("--custom-size", default=None, help="Custom WIDTHxHEIGHT (~512x512..~2048x2048; mutually exclusive with --ratio)")
    p.add_argument("--ratio", default=None, help="Aspect ratio e.g. 1:1, 16:9, 3:2, 4:5 (omit for upscale)")
    p.add_argument("--bg", default="auto", choices=["auto", "transparent", "opaque"])
    p.add_argument("--mime-type", default="image/png", choices=["image/png", "image/jpeg"])
    p.add_argument("--thinking", default="medium", choices=["minimal", "medium", "high"])
    p.add_argument("--task", default=None, choices=[None, "upscale", "svg_layering"])
    p.add_argument("--prev-id", default=None, help="previous_interaction_id for multi-turn edits")
    p.add_argument("--input-image", action="append", default=[], help="Local source/reference image (repeatable, max 14)")
    p.add_argument("--mask", default=None, help="Lossless binary PNG mask (white>127 edit, black keep; max 2K)")
    p.add_argument("--timeout-ms", type=int, default=300_000, help="Client timeout in ms (default: 300000)")
    p.add_argument("--allow-8k", action="store_true", help="Acknowledge 8K cost/softness warning and proceed")
    p.add_argument("--vertex", action="store_true", help="Use Vertex/Gemini Platform locations/global via ADC/OAuth")
    p.add_argument("--project", default=None, help="GCP project ID (required with --vertex unless set in env)")
    p.add_argument("--dry-run", action="store_true", help="Validate arguments and print request payload summary without API call")
    args = p.parse_args(argv)

    _validate_args(args)

    response_format: dict[str, object] = {
        "type": "image",
        "image_size": args.custom_size or args.size,
    }
    if args.task != "svg_layering":
        response_format["mime_type"] = args.mime_type
    if args.bg != "auto" and not args.task:
        response_format["background"] = args.bg
    if args.ratio and args.task != "upscale":
        response_format["aspect_ratio"] = args.ratio

    gen_config: dict[str, object] = {}
    if args.task:
        gen_config["image_config"] = {"task": args.task}
    if args.task != "upscale":
        gen_config["thinking_level"] = args.thinking

    if args.dry_run:
        print(
            f"DRY_RUN model=gemini-nano-banana-3 vertex={args.vertex} inputs={len(args.input_image)} "
            f"mask={bool(args.mask)} response_format={response_format} generation_config={gen_config}"
        )
        return

    from google import genai  # deferred so --help / --dry-run work without SDK import overhead

    if args.vertex:
        client = genai.Client(
            vertexai=True,
            project=args.project,
            location="global",
            http_options={"timeout": args.timeout_ms},
        )
    else:
        client = genai.Client(http_options={"api_version": "v1beta", "timeout": args.timeout_ms})

    if args.input_image or args.mask:
        payload: list[dict[str, object]] = []
        for idx, img_arg in enumerate(args.input_image):
            img_path = Path(img_arg)
            entry: dict[str, object] = {
                "type": "image",
                "data": base64.b64encode(img_path.read_bytes()).decode("utf-8"),
                "mime_type": _mime_for(img_path),
            }
            if args.mask and idx == 0:
                entry["image_metadata"] = {"reference_type": "BASE_IMAGE"}
            payload.append(entry)
        if args.mask:
            mask_path = Path(args.mask)
            payload.append(
                {
                    "type": "image",
                    "data": base64.b64encode(mask_path.read_bytes()).decode("utf-8"),
                    "mime_type": "image/png",
                    "image_metadata": {"reference_type": "MASK"},
                }
            )
        if args.prompt:
            payload.append({"type": "text", "text": args.prompt})
    else:
        payload = args.prompt  # type: ignore[assignment]

    kwargs: dict[str, object] = {
        "model": "gemini-nano-banana-3",
        "input": payload,
        "response_format": response_format,
    }
    if gen_config:
        kwargs["generation_config"] = gen_config
    if args.prev_id:
        kwargs["previous_interaction_id"] = args.prev_id

    interaction = client.interactions.create(**kwargs)
    print(f"INTERACTION_ID={interaction.id}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    saved = 0
    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for block in getattr(step, "content", None) or []:
            data = getattr(block, "data", None)
            b_mime = getattr(block, "mime_type", "")
            if data and b_mime in ("image/png", "image/jpeg", "image/svg+xml"):
                ext = ".svg" if b_mime == "image/svg+xml" else (".png" if "png" in b_mime else ".jpg")
                target = (
                    out_path
                    if saved == 0 and not args.task
                    else out_path.with_name(f"{out_path.stem}_part{saved}{ext}")
                )
                raw = (
                    data.encode("utf-8")
                    if b_mime == "image/svg+xml" and isinstance(data, str) and data.lstrip().startswith("<")
                    else base64.b64decode(data)
                )
                target.write_bytes(raw)
                print(f"SAVED={target}")
                saved += 1

    if saved == 0 and getattr(interaction, "output_image", None) and interaction.output_image.data:
        out_path.write_bytes(base64.b64decode(interaction.output_image.data))
        print(f"SAVED={out_path}")


if __name__ == "__main__":
    main()
