"""
k3-agentic-skills — MRL Skill Indexer
Dual-Backend EmbeddingGemma Edition (local HTTP server + CPU sentence-transformers fallback)

Builds mrl_index.pkl from all SKILL.md, references/*.md, knowledge/*.md, and prompts/*.md
files in this repo's skills/ directory.

Usage:
    python mrl-indexer/mrl_index.py
    python mrl-indexer/mrl_index.py --backend http --dim 768
    python mrl-indexer/mrl_index.py --rebuild

Environment:
    K3_EMBED_URL   OpenAI-compatible /v1/embeddings endpoint
                   (default: http://127.0.0.1:8082/v1/embeddings)
"""

from __future__ import annotations

import argparse
import hashlib
import os
import pickle
import re
import sys
import time
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from embed_backend import (  # noqa: E402
    DEFAULT_EMBED_URL,
    DEFAULT_MODEL_NAME,
    embed_texts,
    resolve_backend,
)

REPO_ROOT = _HERE.parent
SKILLS_DIR = REPO_ROOT / "skills"
OUT_FILE = _HERE / "mrl_index.pkl"

TARGET_DIMENSION = 768
BATCH_SIZE = 32
SAVE_INTERVAL = 200


def sanitize(text: str) -> str:
    text = re.sub(r"!\[.*?\]\(.*?\)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def smart_chunk(text: str, limit: int = 2000):
    """Split text into chunks under `limit` chars (~500 tokens)."""
    if len(text) <= limit:
        return [(text, "::main")]
    chunks, current, current_len, idx = [], [], 0, 0
    for line in text.split("\n"):
        ll = len(line) + 1
        if current_len + ll > limit and current:
            chunks.append(("\n".join(current), f"::chunk[{idx}]"))
            idx += 1
            current, current_len = [], 0
        current.append(line)
        current_len += ll
    if current:
        chunks.append(("\n".join(current), f"::chunk[{idx}]"))
    return chunks


def _collect_subdir_docs(
    skill_dir: Path, subdir_name: str, doc_type: str, docs: list[dict]
) -> int:
    sub = skill_dir / subdir_name
    if not sub.exists():
        return 0
    count = 0
    for md_file in sorted(sub.glob("*.md")):
        try:
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            docs.append(
                {
                    "id": f"skill:{skill_dir.name}/{subdir_name}/{md_file.name}",
                    "title": f"{skill_dir.name} {md_file.stem}",
                    "text": f"Skill {subdir_name[:-1].title()} [{skill_dir.name}]: {md_file.name}\n\n{text}",
                    "type": doc_type,
                }
            )
            count += 1
        except Exception as exc:
            print(f"  [WARN] {subdir_name} read error {md_file}: {exc}")
    return count


def collect_skill_docs(skills_dir: Path = SKILLS_DIR) -> list[dict]:
    """Collect SKILL.md and supporting markdown files inside each skill dir."""
    docs: list[dict] = []
    counts = {"skill": 0, "knowledge": 0, "prompts": 0, "references": 0}

    for skill_dir in sorted(skills_dir.iterdir()):
        if not skill_dir.is_dir():
            continue

        skill_md = skill_dir / "SKILL.md"
        if skill_md.exists():
            try:
                text = skill_md.read_text(encoding="utf-8", errors="ignore")
                docs.append(
                    {
                        "id": f"skill:{skill_dir.name}",
                        "title": skill_dir.name,
                        "text": f"Skill: {skill_dir.name}\n\n{text}",
                        "type": "skill",
                    }
                )
                counts["skill"] += 1
            except Exception as exc:
                print(f"  [WARN] SKILL.md read error for {skill_dir.name}: {exc}")

        counts["knowledge"] += _collect_subdir_docs(
            skill_dir, "knowledge", "skill-knowledge", docs
        )
        counts["prompts"] += _collect_subdir_docs(
            skill_dir, "prompts", "skill-prompt", docs
        )
        counts["references"] += _collect_subdir_docs(
            skill_dir, "references", "skill-reference", docs
        )

    print(f"[SOURCES] {counts['skill']} SKILL.md files")
    for key in ("references", "knowledge", "prompts"):
        if counts[key]:
            print(f"[SOURCES] {counts[key]} {key} markdown files")
    return docs


def _save(index: dict, out_file: Path = OUT_FILE) -> None:
    tmp = str(out_file) + ".tmp"
    with open(tmp, "wb") as handle:
        pickle.dump(index, handle, protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(tmp, out_file)
    print(f"  [SAVED]  {len(index)} entries -> {out_file.name}")


def _print_summary(index: dict, out_file: Path = OUT_FILE) -> None:
    types: dict[str, int] = {}
    for key in index:
        if key.startswith("skill:") and "/references/" in key:
            kind = "skill-reference"
        elif key.startswith("skill:") and "/knowledge/" in key:
            kind = "skill-knowledge"
        elif key.startswith("skill:") and "/prompts/" in key:
            kind = "skill-prompt"
        elif key.startswith("skill:"):
            kind = "skill"
        else:
            kind = "other"
        types[kind] = types.get(kind, 0) + 1
    print(f"\n  Total entries: {len(index)}")
    for kind, count in sorted(types.items()):
        print(f"    {kind}: {count} chunks")
    print(f"\n  Index path: {out_file}")
    print('  Search:     python mrl-indexer/mrl_search.py "your query"')


def main() -> None:
    parser = argparse.ArgumentParser(description="k3-agentic-skills MRL Skill Indexer")
    parser.add_argument(
        "--backend",
        choices=["auto", "http", "local"],
        default="auto",
        help="Embedding backend: auto (HTTP if healthy, else sentence-transformers), http, local",
    )
    parser.add_argument(
        "--dim",
        type=int,
        default=TARGET_DIMENSION,
        choices=[768, 512, 256, 128],
        help="MRL vector dimension (default: 768)",
    )
    parser.add_argument(
        "--embed-url",
        default=DEFAULT_EMBED_URL,
        help="OpenAI-compatible embeddings endpoint URL",
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Ignore cached index and rebuild from scratch",
    )
    args = parser.parse_args()

    active_backend = resolve_backend(backend=args.backend, embed_url=args.embed_url)
    print("=" * 60)
    print("k3-agentic-skills — MRL Skill Indexer")
    print("=" * 60)
    print(f"[CONFIG] Skills:    {SKILLS_DIR}")
    print(f"[CONFIG] Output:    {OUT_FILE}")
    print(
        f"[CONFIG] Backend:   {active_backend}"
        + (f" ({args.embed_url})" if active_backend == "http" else f" ({DEFAULT_MODEL_NAME})")
    )
    print(f"[CONFIG] Dimension: {args.dim} (MRL-native)\n")

    t0 = time.time()
    test_vec = embed_texts(
        ["connectivity test"],
        mode="document",
        backend=active_backend,
        dim=args.dim,
        embed_url=args.embed_url,
        titles=["connectivity"],
    )[0]
    print(
        f"[TEST OK] Shape: {test_vec.shape}, norm: {np.linalg.norm(test_vec):.4f} "
        f"({time.time() - t0:.2f}s)"
    )

    if OUT_FILE.exists() and not args.rebuild:
        with open(OUT_FILE, "rb") as handle:
            index = pickle.load(handle)
        print(f"[LOADED]  Existing index: {len(index)} entries")
    else:
        index = {}
        print("[FRESH]   Building index from scratch")

    documents = collect_skill_docs()
    print(f"[TOTAL]   {len(documents)} source files to process\n")

    pending_paths, pending_texts, pending_titles, pending_hashes = [], [], [], []
    active_keys = set()
    for doc in documents:
        for chunk_text, suffix in smart_chunk(doc["text"]):
            clean = sanitize(chunk_text)
            if not clean or len(clean) < 20:
                continue
            full_path = f"{doc['id']}{suffix}"
            active_keys.add(full_path)
            new_hash = md5(clean)
            if full_path in index and index[full_path].get("hash") == new_hash:
                continue
            pending_paths.append(full_path)
            pending_texts.append(clean)
            pending_titles.append(doc["title"])
            pending_hashes.append(new_hash)

    stale_keys = [k for k in index if k not in active_keys]
    for k in stale_keys:
        del index[k]
    if stale_keys:
        print(f"[PRUNED]  Removed {len(stale_keys)} deleted/stale chunks")

    print(f"[CHUNKS]  {len(pending_texts)} need embedding ({len(index)} cached)")
    if not pending_texts:
        if stale_keys or args.rebuild:
            _save(index)
        print("[DONE]    Index is up to date!")
        _print_summary(index)
        return

    print(f"[EMBED]   Processing in batches of {BATCH_SIZE}...")
    start_time = time.time()
    total, unsaved = 0, 0
    n_batches = (len(pending_texts) + BATCH_SIZE - 1) // BATCH_SIZE

    for bi in range(0, len(pending_texts), BATCH_SIZE):
        batch_texts = pending_texts[bi : bi + BATCH_SIZE]
        batch_titles = pending_titles[bi : bi + BATCH_SIZE]
        batch_paths = pending_paths[bi : bi + BATCH_SIZE]
        batch_hashes = pending_hashes[bi : bi + BATCH_SIZE]
        batch_num = bi // BATCH_SIZE + 1

        vectors = embed_texts(
            batch_texts,
            mode="document",
            backend=active_backend,
            dim=args.dim,
            embed_url=args.embed_url,
            titles=batch_titles,
        )

        for path, h, vec, text in zip(batch_paths, batch_hashes, vectors, batch_texts):
            index[path] = {
                "vector": vec.astype(np.float32),
                "hash": h,
                "snippet": text[:400],
                "text": text[:2000],
            }
            total += 1
            unsaved += 1

        elapsed = time.time() - start_time
        rate = total / elapsed if elapsed > 0 else 0.0
        remaining = (len(pending_texts) - bi - len(batch_texts)) / rate if rate > 0 else 0.0
        print(
            f"  [{batch_num}/{n_batches}] +{len(batch_texts)} "
            f"({total} done, {rate:.1f}/s, ~{remaining:.0f}s left)"
        )

        if unsaved >= SAVE_INTERVAL:
            _save(index)
            unsaved = 0

    _save(index)
    elapsed = time.time() - start_time
    print(f"\n[COMPLETE] {total} new entries in {elapsed:.1f}s ({total / elapsed:.1f}/s)")
    _print_summary(index)


if __name__ == "__main__":
    main()
