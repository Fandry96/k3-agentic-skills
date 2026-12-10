"""Shared local/HTTP embedding backend for k3-agentic-skills MRL indexing."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Iterable

import numpy as np

DEFAULT_EMBED_URL = os.environ.get(
    "K3_EMBED_URL", "http://127.0.0.1:8082/v1/embeddings"
)
DEFAULT_MODEL_NAME = "google/embeddinggemma-300M"

_st_model = None


def l2_normalize(vectors: np.ndarray, dim: int | None = None) -> np.ndarray:
    """Truncate vectors to `dim` (MRL) and L2-normalize to float32."""
    arr = np.asarray(vectors, dtype=np.float32)
    single = arr.ndim == 1
    if single:
        arr = arr[np.newaxis, :]
    if dim is not None and arr.shape[1] > dim:
        arr = arr[:, :dim]
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    safe_norms = np.where(norms > 0, norms, 1.0)
    arr = (arr / safe_norms).astype(np.float32)
    return arr[0] if single else arr


def _health_url(embed_url: str) -> str:
    parsed = urllib.parse.urlsplit(embed_url)
    return f"{parsed.scheme}://{parsed.netloc}/health"


def is_http_healthy(embed_url: str = DEFAULT_EMBED_URL, timeout: float = 1.5) -> bool:
    """Return True if the local OpenAI-compatible embedding server responds 200 OK."""
    try:
        req = urllib.request.Request(_health_url(embed_url), method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= getattr(resp, "status", 200) < 300
    except Exception:
        return False


def resolve_backend(
    backend: str = "auto", embed_url: str = DEFAULT_EMBED_URL
) -> str:
    """Resolve 'auto' into 'http' when a local embedding server is reachable, else 'local'."""
    if backend in ("http", "local"):
        return backend
    if backend != "auto":
        raise ValueError(f"Unsupported backend: {backend}")
    return "http" if is_http_healthy(embed_url) else "local"


def _format_http_inputs(
    texts: Iterable[str], mode: str, titles: Iterable[str] | None = None
) -> list[str]:
    if mode == "query":
        return [f"task: search result | query: {t}" for t in texts]
    if mode == "document":
        title_list = list(titles) if titles is not None else []
        out = []
        for idx, text in enumerate(texts):
            title = title_list[idx] if idx < len(title_list) and title_list[idx] else "Skill"
            out.append(f"title: {title} | text: {text}")
        return out
    raise ValueError(f"Unsupported mode: {mode}")


def embed_via_http(
    formatted_texts: list[str],
    embed_url: str = DEFAULT_EMBED_URL,
    dim: int | None = None,
    timeout: float = 30.0,
) -> np.ndarray:
    """Call a local OpenAI-compatible /v1/embeddings endpoint and normalize vectors."""
    payload = json.dumps({"input": formatted_texts, "model": "embeddinggemma"}).encode(
        "utf-8"
    )
    req = urllib.request.Request(
        embed_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = sorted(data["data"], key=lambda row: row.get("index", 0))
    vecs = np.asarray([row["embedding"] for row in items], dtype=np.float32)
    return l2_normalize(vecs, dim=dim)


def get_sentence_transformer(model_name: str = DEFAULT_MODEL_NAME):
    """Lazy-load SentenceTransformer on CPU/GPU without TensorFlow conflicts."""
    global _st_model
    if _st_model is None:
        os.environ.setdefault("USE_TF", "0")
        os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
        from sentence_transformers import SentenceTransformer

        _st_model = SentenceTransformer(model_name)
    return _st_model


def embed_texts(
    texts: list[str],
    mode: str = "document",
    backend: str = "auto",
    dim: int | None = 768,
    embed_url: str = DEFAULT_EMBED_URL,
    titles: list[str] | None = None,
    model_name: str = DEFAULT_MODEL_NAME,
) -> np.ndarray:
    """Embed texts using either local HTTP EmbeddingGemma 2 or sentence-transformers fallback."""
    chosen = resolve_backend(backend=backend, embed_url=embed_url)
    if chosen == "http":
        formatted = _format_http_inputs(texts, mode=mode, titles=titles)
        return embed_via_http(formatted, embed_url=embed_url, dim=dim)

    model = get_sentence_transformer(model_name=model_name)
    prompt_name = "Retrieval-document" if mode == "document" else "Retrieval-query"
    vecs = model.encode(
        texts,
        prompt_name=prompt_name,
        truncate_dim=dim,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return l2_normalize(np.asarray(vecs, dtype=np.float32), dim=dim)
