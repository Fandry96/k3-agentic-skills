---
name: nano-banana-3
description: "Generates, edits, segments, and decomposes visual assets using Gemini Nano Banana 3 (`gemini-nano-banana-3`) via Antigravity's zero-cost built-in `image-generator` subagent or `scripts/nb3_generate.py` (`google-genai>=3.8.0`). Use when the user asks to 'generate or edit an image with Nano Banana 3', 'create a transparent RGBA PNG icon or cutout', 'split an image into 3-to-6 raster layers or an editable layered SVG', 'edit with a binary PNG mask', 'upscale an image', 'fix waxy AI photorealism', or 'migrate from Nano Banana 2.1', mentions `gemini-nano-banana-3`, `SVG_LAYERING`, `UPSCALE`, or `nb3_generate.py`, or works with exact `#HEX` brand assets and multi-reference compositing. Do NOT use for: generative video (use gemini-omni-flash-api), multimodal embeddings (use gemini-embedding-2), or general text/tool Gemini SDK code (use gemini-api-integration)."
category: media
source: "Google Cloud / Gemini Platform official docs (2026-12-08) + Antigravity Nano Banana 3 Guide (2026-12-09) + local probe"
date_added: "2026-12-08"
---

# Gemini Nano Banana 3 (`gemini-nano-banana-3`)

> **Launch stage:** GA (`2026-12-08`) · **SDK floor:** `google-genai>=3.8.0` · **Companion script:** [scripts/nb3_generate.py](scripts/nb3_generate.py)
> **Verbatim sources:** [official spec](references/source-gemini-nano-banana-3-2026-12-08.md) · [local probe](references/source-antigravity-probe-2026-12-08.md) · [Antigravity NB3 Guide](references/source-antigravity-nb3-guide-2026-12-09.md)

---

## 1. Pre-Flight Routing Decision (3 Paths)

Default to **Path A** unless the user opts into paid API execution or needs a Path-B-only capability.

| Path | When to Choose | Cost & Quota Rules |
| :--- | :--- | :--- |
| **Path A — Antigravity built-in `image-generator` subagent** | Quick 1–2 off workspace visuals, transparent RGBA PNG icons/cutouts, `#HEX` + font graphics, multi-reference compositing, or single/multi-turn edits across the 7 supported preset ratios (`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `9:16`, `16:9`) at 1K (`1024x1024` / `1248x832`). | **$0 API billing.** Watch Antigravity's tight native image quota (community reports 2–5 native images before a 5-hour cooldown). **Never run batch asset loops here**; get `/plan` sign-off on multi-asset lists and cap automated retries at **2 attempts**. |
| **Path B — `scripts/nb3_generate.py` (AI Studio `v1beta/interactions` or Vertex `locations/global`)** | Non-7-preset ratios (`1:4`, `4:1`, `4:5`, `5:4`, `21:9`, `1:8`, `8:1`) or custom `WIDTHxHEIGHT`; `2K`/`4K`/`8K` resolution tiers; explicit `background="transparent"`; 3–6 raster layer splits; `task="svg_layering"` (`image/svg+xml`); binary PNG `MASK` edits; `task="upscale"`; video/PDF inputs; GCS output; or multi-image batch jobs (50% off via Batch API). | Paid API (`$1.50/1M` input, `$7.50/1M` text/thinking output, `$30.00/1M` image output; no free API tier). AI Studio uses `GEMINI_API_KEY` + `api_version="v1beta"`; Google Cloud / Vertex uses `locations/global` + ADC/OAuth (`enterprise=True`; Express mode API keys are **not supported**). |
| **Path C — Model Fallback (Ask User First)** | Raw expressive photorealistic human portraits where NB3 produces waxy skin, identity drift, or silent SFW pose flattening → **`gemini-3-pro-image`** (Nano Banana Pro, GA through May 28, 2027). Flat stylized illustrations → **`gemini-nano-banana-2.1`**. `0.5K` (`512px`) micro-drafts → **`gemini-3.1-flash-image`**. | Flat raster only on fallback models (no native RGBA alpha, layer decomposition, or binary hard-mask API). |

> **Antigravity Python SDK (`google-antigravity`) gotcha:** `BuiltinTools.GENERATE_IMAGE` defaults to `gemini-3.1-flash-lite-image` unless you explicitly override `ModelType.IMAGE` in `LocalAgentConfig(models=[...])` to target `gemini-nano-banana-3`.

---

## 2. Prompt Construction Protocol

Write complete, natural-language sentences. Never use diffusion tag soup, bracket weights, or legacy negative-prompt flags.

### 2.1 New Image Formula (Exact 7-Step Order)
1. **Shot or Format:** e.g., `"Studio product photograph"`, `"Flat vector editorial poster"`, `"Isometric 2D game UI icon"`.
2. **Subject (Materials & Colors):** Pair brand `#HEX` codes with plain color names right next to the part (`"matte #C2410C burnt orange anodized aluminum body"`). Cap at **2–3 `#HEX` codes** per prompt and verify color-critical brand outputs with a pixel sample.
3. **Counts & Physical Constraints:** State exact counts (`"three water droplets"`, `"one ceramic mug"`). Count hands explicitly in human shots so extra limbs are never generated; verify left/right placement after generation.
4. **Setting:** One surface and one backdrop (**omit completely** for transparent cutouts).
5. **Directional Lighting:** Name every light source and direction (`"hard rim light from top right, soft fill from left; no ceiling lights"`).
6. **Composition & Copy Space:** Camera angle, framing, and reserved negative space for overlays.
7. **Quoted Text:** Put every literal string in double quotes with its role and a standard/Google Font name; close with `"No other text, no logos, no watermarks."`

### 2.2 Precision Edits (The Keep Clause)
Make **one change per turn** and branch variants in **1–2 hops** from one sharp master (long edit chains soften detail):
> `[Exact Change] + [Exact Target] + [Specific Color/Material/Font] + [Explicit Keep Clause listing untouched elements] + "Change nothing else."`

### 2.3 Multi-Reference Anchoring (Up to 14 Images)
Number every reference explicitly (`image 1`, `image 2`, …), assign **exactly one job per image** (`"the subject from image 1 wearing the jacket from image 2 on the stage from image 3"`), and add separate keep lines for each locked subject. Recommend `<= 14` reference images (hard limit of `14` for direct upsampling and console).

### 2.4 Anti-Slop Photorealism Rules
- **REMOVE** legacy portrait tags that make Nano Banana 3 look waxy or CGI: drop `"85mm lens f/1.8"`, `"Kodak Portra 400"`, `"unretouched"`, and `"detailed iris fibers"`.
- **ADD** physical micro-textures and candid camera cues: `"visible skin pores, uneven skin tone, slight redness, flyaway hairs, candid smartphone photo with natural ambient lighting and mild sensor noise"`.
- For recurring characters, attach a locked character reference sheet as **image 1** to prevent same-face drift.

---

## 3. Specialized Capability Playbooks

### 3.1 Native Transparent Cutouts (RGBA PNG)
- **Path A (`image-generator`):** Prompt `"rendered as an isolated [icon/sticker/cutout] on a true transparent background (alpha transparency, RGBA PNG, clean anti-aliased edges, no backdrop, no checkerboard pattern)"` — NB3 auto-switches from JPEG to native `image/png` (`RGBA`).
- **Path B (API):** Set `background="transparent"` and `mime_type="image/png"` (disables JPEG).
- **Prompt rules:** Describe ONLY the subject and lighting; never mention floors, tables, plinths, checkerboards, or white backgrounds. Explicitly choose `"no cast shadow"` OR `"soft, semi-transparent contact shadow"`, call out interior cutouts (`"keep space inside handle transparent"`), and for stickers add `"thick even white die-cut vinyl contour with generous margin on all sides"`.
- **Mandatory Antigravity PIL verification:** `image-generator`'s preview composites `alpha == 0` onto white and falsely claims transparency failed. Always verify locally:
  ```python
  from PIL import Image; import numpy as np
  im = Image.open(path); arr = np.array(im)
  assert im.mode == "RGBA" and (arr[:, :, 3] == 0).mean() > 0.05
  ```

### 3.2 3-to-6 Raster Layer Decomposition
- Leave `background="auto"` (or unset) — **NEVER** set `background="transparent"` or Layer 0 loses its opaque inpainted backdrop.
- Match source `aspect_ratio`, set `thinking_level="high"`, set client timeout `>= 300` seconds, list every layer bottom-to-top in z-order, ask to restore occluded pixels (`"reconstruct the wall behind the chair"`), and include `"Keep exact original positions and scale; do not crop or re-center foreground layers."`
- **Free Path A workaround:** Generate background, foreground object, and text in separate calls with `"on a transparent background (RGBA PNG, no backdrop)"` on foreground/text passes.

### 3.3 Editable Layered SVG (`SVG_LAYERING`)
- Set `task="svg_layering"` (Interactions) or `imageConfig.task="SVG_LAYERING"` (GenerateContent), `thinking_level="high"`, timeout `>= 300s`. Returns `[image/svg+xml, image/png]`.
- **Single-turn only** (incompatible with `previous_interaction_id` and Web/Image Search tools). Embedded raster layers cap at **2K** max (higher tiers upsample only the flattened PNG preview). Best for posters, slides, diagrams, and flat graphics — not photography.

### 3.4 Binary Hard Masks, Direct Upsampling, Pixel Art & Visual Perception
- **Binary Hard Masks:** Lossless binary PNG `MASK` (`white > 127` = edit, `black` = keep, `>= 1` white pixel) matching exact EXIF-oriented dimensions of an opaque `BASE_IMAGE` (`512x512` to `2K` max). Expand mask slightly to cover cast shadows/reflections; upscale in a second step if needed.
- **Direct Upsampling (`UPSCALE`):** Scales 1–14 images to `2K`, `4K`, or `8K` with `0` thinking tokens (ignores `thinkingLevel`). **Omit** text prompt, `aspect_ratio`, `systemInstruction`, and `MASK`. Sub-2K sources (`< ~2.1 MP` and longest side `< 4,096 px`) targeting `8K` require a two-step upscale (`source -> 2K -> 8K`).
- **Pixel Art / Game Sprites:** Never one-shot multi-frame tilesheets. Lock a style-guide spec first, generate sprites 1-by-1 with approval, and quantize pixel grids locally in Python to remove variable pixel sizes and SynthID micro-noise.
- **Promptable Visual Perception:** Request `mime_type="image/png"` with geometry cues for zero-shot pixel-aligned 2D segmentation masks, metric depth maps, and camera-space 3D surface normals.

---

## 4. Resolution Ladder, Token Billing & API Guardrails

**Preset aspect ratios (14):** `1:1`, `1:4`, `4:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`, `1:8`, `8:1` (unlisted ratios between `1:8` and `8:1` allowed in prompt text). Omitting `aspectRatio` infers from prompt (fallback `16:9`) on text-to-image, or preserves input ratio on small in-place edits.

| `imageSize` | Approx. Area | Output Image Tokens | Standard API Price | Operational Policy |
| :--- | :--- | :--- | :--- | :--- |
| `1K` (default) | ~1 MP | `1,120` | `$0.0336` | Rapid drafts, thumbnails (`thinking_level="minimal"`/`"medium"`). Avoid for small text (blurs at 1K). |
| `2K` | ~4 MP | `1,680` | `$0.0504` | **Production default** for dense typography, UI mockups, web/social, and fine texture. |
| `4K` | ~16 MP | `3,780` | `$0.1130` | **Sharpest hero/print cap.** Launch-week developer tests showed higher optical sharpness than `8K` at 1/3 cost. |
| `8K` | ~67 MP | `11,340` | `$0.3402` | **Opt-in only** (reported softness regression vs `4K`). Full 8K RGBA PNGs reach **80 to 155 MB**; write to GCS (`outputConfig.outputUriPrefix` / `gcs_uri`) or stream with `>= 300s` timeout. |
| `WIDTHxHEIGHT` | ~0.26–4.2 MP | `1,120` (`<=1024x1024`) / `1,680` (`<=2048x2048`) | Tier-matched | Positive integers `~512x512` to `~2048x2048`, ratio `1:8` to `8:1`. **Mutually exclusive with `aspectRatio`.** API/SDK only. |

- **Multi-layer billing:** Raster decomposition bills every layer separately (e.g., 4 layers at 2K = `4 x 1,680 = 6,720` output image tokens). In `SVG_LAYERING`, active-turn embedded rasters bill per layer; flattened PNG preview and pure-vector SVGs = `0` output image tokens; XML/text bills as text + thinking tokens.
- **Limits & `mediaResolution`:** `131,072` input / `65,536` output tokens (`candidateCount: 1`). Input image: `LOW=70`, `MEDIUM=280`, `HIGH=1,120` (default), `ULTRA_HIGH=2,240`; Video (1 FPS, max 10 files / 1 YouTube URL, ~25m w/o audio): `LOW=70` (default), `MEDIUM=70`, `HIGH=280`, `ULTRA_HIGH=280`; PDF/Doc (per page): `1,120` across all levels.
- **Cloud/Vertex Endpoint & IAM:** Send Vertex requests exclusively to `locations/global` (regional endpoints return `HTTP 404 NOT_FOUND`). Data residency and CMEK are **not supported** at launch. GCS reads (`GenerateContent`: service agent `roles/storage.objectViewer`; `Interactions`: **both** calling principal and service agent `roles/storage.objectViewer`); GCS output writes (`outputConfig.outputUriPrefix` / `response_format.gcs_uri`): **calling principal only** (`roles/storage.objectCreator`, preserves VPC-SC). Pass `person_generation="ALLOW_NONE"` as a string literal in Python `types.ImageConfig`.

### Strict Do Not (HTTP 400 & Safety Guardrails)
- Do NOT pass `temperature`, `topP`, `topK`, `seed`, `logprobs`, or `responseLogprobs` (`HTTP 400 INVALID_ARGUMENT`).
- Do NOT pass lowercase resolution strings (`"1k"`/`"2k"`) or request `0.5K`/`512px` on `gemini-nano-banana-3`.
- Do NOT combine `background="transparent"` with `mime_type="image/jpeg"` (`HTTP 400`).
- Do NOT pass `aspect_ratio`, text prompts, `systemInstruction`, or `MASK` with `task="upscale"` (`HTTP 400`).
- Do NOT request `4K`/`8K` with binary masks, pass a JPEG mask, or send `BASE_IMAGE` without `MASK` (`HTTP 400`).
- Do NOT pass `previous_interaction_id`, `urlContext`, `functionDeclarations`, `codeExecution`, or Web/Image Search tools with `task="svg_layering"`; never mix models in one multi-turn history.
- Do NOT deploy realistic AI-edited product/person visuals commercially without alerting the user to SynthID/C2PA provenance and disclosure rules (e.g., EU AI Act Article 50 / social platform AI labels).
