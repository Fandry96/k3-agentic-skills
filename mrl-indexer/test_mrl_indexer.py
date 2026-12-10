"""Offline unit tests for mrl-indexer (no network or model downloads required)."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from embed_backend import _format_http_inputs, l2_normalize  # noqa: E402
from mrl_index import collect_skill_docs, smart_chunk  # noqa: E402
from mrl_search import okapi_bm25_scores, resolve_index_path, search  # noqa: E402


class MrlIndexerTests(unittest.TestCase):
    def test_l2_normalize_and_mrl_truncate(self) -> None:
        raw = np.array([3.0, 4.0, 12.0, 0.0], dtype=np.float32)
        trunc = l2_normalize(raw, dim=2)
        self.assertEqual(trunc.shape, (2,))
        self.assertAlmostEqual(float(np.linalg.norm(trunc)), 1.0, places=5)
        self.assertAlmostEqual(float(trunc[0]), 0.6, places=5)
        self.assertAlmostEqual(float(trunc[1]), 0.8, places=5)

    def test_http_prefix_formatting(self) -> None:
        doc_fmt = _format_http_inputs(["chunk body"], mode="document", titles=["adk-python"])
        qry_fmt = _format_http_inputs(["how to use adk"], mode="query")
        self.assertEqual(doc_fmt, ["title: adk-python | text: chunk body"])
        self.assertEqual(qry_fmt, ["task: search result | query: how to use adk"])

    def test_okapi_bm25_and_hybrid_rrf(self) -> None:
        q_vec = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        # Candidate A has slightly lower dense similarity than B,
        # but exact lexical keyword match for PostgreSQL RLS.
        index = {
            "skill:postgresql::main": {
                "vector": l2_normalize(np.array([0.85, 0.52, 0.0, 0.0])),
                "snippet": "PostgreSQL RLS row level security policies and GIN indexes",
                "text": "PostgreSQL RLS row level security policies and GIN indexes",
            },
            "skill:frontend-design::main": {
                "vector": l2_normalize(np.array([0.92, 0.39, 0.0, 0.0])),
                "snippet": "Typography color tokens and responsive web animations",
                "text": "Typography color tokens and responsive web animations",
            },
        }
        dense = search(
            "postgresql rls",
            index,
            top_k=2,
            dim=4,
            dense_only=True,
            query_vector=q_vec,
        )
        self.assertEqual(dense[0][0], "skill:frontend-design::main")

        hybrid = search(
            "postgresql rls",
            index,
            top_k=2,
            dim=4,
            dense_only=False,
            query_vector=q_vec,
        )
        self.assertEqual(hybrid[0][0], "skill:postgresql::main")

        bm25 = okapi_bm25_scores(
            "postgresql rls",
            [index["skill:postgresql::main"]["text"], index["skill:frontend-design::main"]["text"]],
        )
        self.assertGreater(bm25[0], bm25[1])

    def test_resolve_index_path_env_override(self) -> None:
        self.assertIsNone(resolve_index_path(str(_HERE / "does-not-exist.pkl")))
        prev = os.environ.get("K3_MRL_INDEX")
        try:
            os.environ["K3_MRL_INDEX"] = str(Path(__file__).resolve())
            self.assertEqual(resolve_index_path(), Path(__file__).resolve())
        finally:
            if prev is None:
                os.environ.pop("K3_MRL_INDEX", None)
            else:
                os.environ["K3_MRL_INDEX"] = prev

    def test_collect_skill_docs_and_chunking(self) -> None:
        docs = collect_skill_docs()
        skill_docs = [d for d in docs if d["type"] == "skill"]
        self.assertGreaterEqual(len(skill_docs), 99)
        chunks = smart_chunk("alpha\n" * 600, limit=200)
        self.assertGreater(len(chunks), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
