# k3-agentic-skills (v2)

**99 curated AI agent skills + a hybrid EmbeddingGemma + Okapi BM25 local skill search engine.**

No API keys required for local search. Every skill passes strict `validate_skill.py --strict` frontmatter and 24,000-byte budget validation in CI.

---

## What's New (December 2026 — v2)

| Update | Why it matters |
|---|---|
| **99 Validated Skills** | Expanded with 17 new skills + 21 refreshed skills (Google ADK 2.0, `gemini-api-integration`, `nextjs-best-practices`, `postgresql`, `powershell-windows`, `fastapi-pro`, `react-best-practices`, `typescript-pro`, `codebase-design`, `writing-for-agents`, `writing-skills`, and more). |
| **Zero-Warning `--strict` Validation** | Every `SKILL.md` passes [`validate_skill.py`](skills/writing-skills/scripts/validate_skill.py) `--strict` under the 24,000-byte per-file Antigravity cap (`99/99`: 0 errors, 0 warnings). |
| **Full `CATALOG.md` + CI** | Auto-generated index in [`CATALOG.md`](CATALOG.md) and automated GitHub Actions verification in [`.github/workflows/validate-skills.yml`](.github/workflows/validate-skills.yml). |
| **Dual-Backend Hybrid `mrl-indexer`** | [`mrl_index.py`](mrl-indexer/mrl_index.py) + [`mrl_search.py`](mrl-indexer/mrl_search.py) now support local OpenAI-compatible EmbeddingGemma HTTP (`K3_EMBED_URL`, e.g. `http://127.0.0.1:8082/v1/embeddings`) with automatic CPU `sentence-transformers` fallback and hybrid Dense Cosine + Okapi BM25 RRF (`k=60`) ranking. |

---

## Antigravity Prompt-Budget Eviction Guidance

In Antigravity workspaces, loading **90+ skills simultaneously** into `.agent/skills/` overflows the customization prompt budget and causes the platform to **evict lower-precedence `~/.gemini` global customizations — including global MCP tools**.

**Recommended workflow:**

1. Keep **~35–40 core active skills** in your project's `.agent/skills/` folder.
2. Keep the full 99-skill library in an archived directory (or cloned checkout of this repo).
3. Browse [`CATALOG.md`](CATALOG.md) or search the entire catalog locally in milliseconds with `mrl-indexer`:

```bash
python mrl-indexer/mrl_search.py "postgresql row level security policy"
```

---

## Companion Repositories (K3 Ecosystem)

- **[`antigravity-governance`](https://github.com/Fandry96/antigravity-governance)** — Standalone Antigravity Agent Plugin `1.1.0` with 9 fail-closed lifecycle hooks, `pitfall-log`, claims verification (`verify_claims.py`), and 39 offline + 30 canary tests.
- **[`k3-mcp-toolbox-public`](https://github.com/Fandry96/k3-mcp-toolbox-public)** — Binary-free local RAG / MRL memory & document intelligence MCP stack powered by local `llama-server` + EmbeddingGemma on GPU (`setup_llama_server.py`).

---

## Quick Start

### 1. Browse or Install Selected Skills

```bash
git clone https://github.com/Fandry96/k3-agentic-skills.git

# Recommended: copy only the ~35-40 skills you actively need into your workspace
mkdir -p your-project/.agent/skills
cp -r k3-agentic-skills/skills/{adk-python,brainstorming,plan-writing,postgresql,verification-before-completion} your-project/.agent/skills/
```

See [`CATALOG.md`](CATALOG.md) for the complete 99-skill index with byte sizes and trigger descriptions.

### 2. Local Hybrid Skill Search (`mrl-indexer`)

Build a local vector + BM25 index across all 99 `SKILL.md` files (plus `references/`, `knowledge/`, and `prompts/` markdown files):

```bash
pip install numpy sentence-transformers

# Auto mode: uses http://127.0.0.1:8082/v1/embeddings if healthy,
# otherwise falls back to CPU google/embeddinggemma-300M
python mrl-indexer/mrl_index.py

# Hybrid Dense Cosine + Okapi BM25 RRF search (default)
python mrl-indexer/mrl_search.py "build an async FastAPI service with PostgreSQL"

# Restrict MRL truncation dim or disable BM25 fusion
python mrl-indexer/mrl_search.py "debug failing tests" --dim 256 --dense-only

# Run offline unit tests (no model download required)
python mrl-indexer/test_mrl_indexer.py
```

**Environment variables:**
- `K3_EMBED_URL` — Local OpenAI-compatible `/v1/embeddings` endpoint (default: `http://127.0.0.1:8082/v1/embeddings`).
- `K3_MRL_INDEX` — Override path to `mrl_index.pkl`.

### 3. Local Inference with Gemma 4 (Optional)

See [`gemma4/SETUP.md`](gemma4/SETUP.md) for running Gemma 4 26B-A4B locally via `llama.cpp`.

---

## Validate Changes Locally

```bash
pip install pyyaml numpy
python skills/writing-skills/scripts/validate_skill.py --strict skills
python mrl-indexer/test_mrl_indexer.py
```

---

## Contributing

1. Fork this repo.
2. Add or update your skill under `skills/your-skill-name/SKILL.md`.
3. Include YAML frontmatter with `name` (matching the directory name) and a keyword-dense `description`, staying under `24,000` bytes.
4. Run `python skills/writing-skills/scripts/validate_skill.py --strict skills`.
5. Submit a PR.

---

## License

Apache 2.0 — Use freely, modify freely, attribute fairly. See [`LICENSE`](LICENSE).
