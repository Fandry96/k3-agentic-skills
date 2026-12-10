"""
MRL Hybrid Semantic Search — Dual-Backend EmbeddingGemma + Okapi BM25 RRF.

Searches mrl_index.pkl using Matryoshka cosine similarity fused with Okapi BM25
via Reciprocal Rank Fusion (RRF, k=60), or pure dense cosine with --dense-only.

Usage:
    python mrl-indexer/mrl_search.py "your query here"
    python mrl-indexer/mrl_search.py "your query" --top 10 --dim 256
    python mrl-indexer/mrl_search.py "your query" --dense-only --backend local
"""

from __future__ import annotations

import argparse
import math
import os
import pickle
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from embed_backend import (  # noqa: E402
    DEFAULT_EMBED_URL,
    embed_texts,
    l2_normalize,
    resolve_backend,
)

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Extract lowercase alphanumeric tokens for Okapi BM25 scoring."""
    return _TOKEN_RE.findall(text.lower())


def load_index(path: str | Path) -> dict:
    with open(path, "rb") as handle:
        return pickle.load(handle)


def resolve_index_path(explicit: str | None = None) -> Path | None:
    """Resolve index path via --index -> K3_MRL_INDEX -> local module dir -> cwd."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env_path = os.environ.get("K3_MRL_INDEX")
    if env_path:
        candidates.append(Path(env_path))
    candidates.extend([_HERE / "mrl_index.pkl", Path.cwd() / "mrl_index.pkl"])

    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def _matches_type(path: str, filter_type: str | None) -> bool:
    if not filter_type:
        return True
    if filter_type == "skill":
        return path.startswith("skill:")
    if filter_type == "skill-reference":
        return path.startswith("skill:") and "/references/" in path
    if filter_type == "skill-knowledge":
        return path.startswith("skill:") and "/knowledge/" in path
    if filter_type == "skill-prompt":
        return path.startswith("skill:") and "/prompts/" in path
    if filter_type == "ki":
        return path.startswith("KI:")
    if filter_type == "brain":
        return path.startswith("brain:")
    if filter_type == "deep-research":
        return path.startswith("deep-research:")
    if filter_type == "night3":
        return path.startswith("night3:")
    if filter_type == "night2":
        return not any(
            path.startswith(p)
            for p in ("skill:", "KI:", "brain:", "deep-research:", "night3:")
        )
    return True


def okapi_bm25_scores(
    query: str, docs: list[str], k1: float = 1.5, b: float = 0.75
) -> list[float]:
    """Compute Okapi BM25 lexical scores for `query` across `docs`."""
    q_tokens = tokenize(query)
    if not q_tokens or not docs:
        return [0.0] * len(docs)

    tokenized = [tokenize(d) for d in docs]
    doc_lens = [len(t) for t in tokenized]
    avgdl = sum(doc_lens) / len(docs) if docs else 1.0
    if avgdl == 0:
        return [0.0] * len(docs)

    df: Counter[str] = Counter()
    tfs: list[Counter[str]] = []
    for toks in tokenized:
        counts = Counter(toks)
        tfs.append(counts)
        for term in counts:
            df[term] += 1

    n_docs = len(docs)
    unique_q = list(dict.fromkeys(q_tokens))
    scores = []
    for idx, dl in enumerate(doc_lens):
        tf_map = tfs[idx]
        total = 0.0
        for term in unique_q:
            n_q = df.get(term, 0)
            if n_q == 0:
                continue
            tf = tf_map.get(term, 0)
            if tf == 0:
                continue
            idf = math.log((n_docs - n_q + 0.5) / (n_q + 0.5) + 1.0)
            denom = tf + k1 * (1.0 - b + b * (dl / avgdl))
            total += idf * ((tf * (k1 + 1.0)) / denom)
        scores.append(total)
    return scores


def search(
    query: str,
    index: dict,
    top_k: int = 10,
    filter_type: str | None = None,
    dim: int = 768,
    backend: str = "auto",
    embed_url: str = DEFAULT_EMBED_URL,
    dense_only: bool = False,
    rrf_k: int = 60,
    query_vector: np.ndarray | None = None,
) -> list[tuple[str, float, str]]:
    """Hybrid (Dense Cosine + BM25 RRF) or dense-only search over MRL index."""
    candidates: list[tuple[str, dict, str]] = []
    for path, entry in index.items():
        if not _matches_type(path, filter_type):
            continue
        body = entry.get("text") or entry.get("snippet", "")
        candidates.append((path, entry, f"{path} {body}"))

    if not candidates:
        return []

    if query_vector is not None:
        q_vec = l2_normalize(query_vector, dim=dim)
    else:
        q_vec = embed_texts(
            [query],
            mode="query",
            backend=backend,
            dim=dim,
            embed_url=embed_url,
        )[0]

    dense_scores: list[float] = []
    for _, entry, _ in candidates:
        vec = l2_normalize(entry["vector"], dim=dim)
        dense_scores.append(float(np.dot(q_vec, vec)))

    if dense_only:
        ranked = [
            (candidates[i][0], dense_scores[i], candidates[i][1].get("snippet", ""))
            for i in range(len(candidates))
        ]
        ranked.sort(key=lambda row: -row[1])
        return ranked[:top_k]

    bm25_scores = okapi_bm25_scores(query, [c[2] for c in candidates])

    dense_order = sorted(
        range(len(candidates)), key=lambda i: dense_scores[i], reverse=True
    )
    bm25_order = sorted(
        (i for i, s in enumerate(bm25_scores) if s > 0.0),
        key=lambda i: bm25_scores[i],
        reverse=True,
    )

    rrf: dict[int, float] = {}
    for rank, idx in enumerate(dense_order, start=1):
        rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (rrf_k + rank)
    for rank, idx in enumerate(bm25_order, start=1):
        rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (rrf_k + rank)

    fused = sorted(
        range(len(candidates)),
        key=lambda i: (rrf.get(i, 0.0), dense_scores[i]),
        reverse=True,
    )
    return [
        (candidates[i][0], rrf.get(i, 0.0), candidates[i][1].get("snippet", ""))
        for i in fused[:top_k]
    ]


def format_results(results: list[tuple[str, float, str]], query: str) -> None:
    """Pretty-print search results."""
    print(f"\n{'=' * 60}")
    print(f'  Query:   "{query}"')
    print(f"  Results: {len(results)}")
    print(f"{'=' * 60}\n")

    max_score = max((r[1] for r in results), default=1.0) or 1.0
    for i, (path, score, snippet) in enumerate(results, 1):
        if path.startswith("skill:"):
            tag = "[SKILL]"
            name = path.split("::")[0].replace("skill:", "")
        elif path.startswith("KI:"):
            tag = "[KI]"
            name = path.split("::")[0]
        elif path.startswith("deep-research:"):
            tag = "[RESEARCH]"
            name = path.split("::")[0].replace("deep-research:", "")
        elif path.startswith("brain:"):
            tag = "[BRAIN]"
            name = path.split("::")[0].replace("brain:", "")
        elif path.startswith("night3:"):
            tag = "[NIGHT-3]"
            name = path.split("::")[0].replace("night3:", "")
        else:
            tag = "[DOC]"
            name = path.split("::")[0]

        bar_len = max(1, int((score / max_score) * 20)) if score > 0 else 0
        bar = "#" * bar_len
        print(f"  {i:2d}. [{score:.4f}] {bar}")
        print(f"      {tag}: {name}")
        print(f"      {snippet[:140]}...")
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="MRL Hybrid Semantic Search")
    parser.add_argument("query", help="Natural language search query")
    parser.add_argument(
        "--top", type=int, default=10, help="Number of results (default: 10)"
    )
    parser.add_argument(
        "--type",
        choices=[
            "skill",
            "skill-reference",
            "skill-knowledge",
            "skill-prompt",
            "ki",
            "brain",
            "deep-research",
            "night2",
            "night3",
        ],
        help="Filter by source type",
    )
    parser.add_argument(
        "--dim",
        type=int,
        default=768,
        choices=[768, 512, 256, 128],
        help="MRL truncation dimension (default: 768)",
    )
    parser.add_argument(
        "--backend",
        choices=["auto", "http", "local"],
        default="auto",
        help="Embedding backend (default: auto)",
    )
    parser.add_argument(
        "--embed-url",
        default=DEFAULT_EMBED_URL,
        help="OpenAI-compatible embeddings endpoint URL",
    )
    parser.add_argument(
        "--dense-only",
        action="store_true",
        help="Use dense cosine similarity only (disable BM25 RRF fusion)",
    )
    parser.add_argument("--index", default=None, help="Path to mrl_index.pkl")
    args = parser.parse_args()

    idx_path = resolve_index_path(args.index)
    if not idx_path:
        print(
            "[ERROR] mrl_index.pkl not found. Run `python mrl-indexer/mrl_index.py` "
            "or pass --index / K3_MRL_INDEX."
        )
        sys.exit(1)

    print(f"[INDEX]   Loading {idx_path}...")
    t0 = time.time()
    index = load_index(idx_path)
    print(f"[INDEX]   {len(index)} entries loaded in {time.time() - t0:.2f}s")

    active_backend = resolve_backend(backend=args.backend, embed_url=args.embed_url)
    print(f"[BACKEND] {active_backend} ({'dense-only' if args.dense_only else 'hybrid BM25+dense RRF'})")

    t0 = time.time()
    results = search(
        args.query,
        index,
        top_k=args.top,
        filter_type=args.type,
        dim=args.dim,
        backend=active_backend,
        embed_url=args.embed_url,
        dense_only=args.dense_only,
    )
    elapsed = time.time() - t0

    format_results(results, args.query)
    print(f"  Search completed in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
