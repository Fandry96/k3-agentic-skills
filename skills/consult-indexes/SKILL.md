---
name: consult-indexes
description: "Enforces pre-flight lookup across Graphify AST, god_nodes, MRL memory, and Secret Manager before raw grep or browsing."
category: discipline
risk: safe
source: k3-internal
date_added: "2026-09-23"
---

# Consult Indexes (Proactive Tool Consultation)

## Core Invariant

```
NO UNINDEXED EXPLORATION WITHOUT PRE-FLIGHT INDEX CHECK
```

Before invoking broad filesystem exploration tools (`grep_search` across workspace root, multi-directory `find_by_name`, or reading arbitrary files), every agent must evaluate the **Index Consultation Gates**.

---

## When to Use

Use this skill whenever:
- Navigating an unfamiliar module, tracing call hierarchies, or analyzing code architecture.
- Looking for existing skills, prior architecture blueprints, or historical design decisions.
- Encountering missing API keys, tokens, or environment credentials.
- Before executing broad workspace search commands (`grep_search` across entire workspace, recursive directory browsing).

---

## The Pre-Flight Consultation Protocol

```
                        [Information Need]
                                 │
         ┌───────────────────────┼────────────────────────┐
         ▼                       ▼                        ▼
  [Code Structure?]      [Semantic Concept?]     [Missing Credential?]
         │                       │                        │
         ▼                       ▼                        ▼
    [Gate 1: AST]          [Gate 2: MRL]            [Gate 3: Auth]
    Graphify MCP /         k3-mrl-memory /          3-Tier Fallback /
    graphify-out/          mrl_search               GCP Secret Manager
```

### Gate 1: Code Structure & AST Exploration (Graphify)
- **Trigger**: Any question regarding function/class definitions, callers, callees, symbol relationships, module boundaries, or import graphs.
- **Action**:
  1. Call `call_mcp_tool` with `ServerName="graphify"` directly in **1 turn** (no schema file read needed):
     - `ToolName="query_graph"`, `Arguments={"question": "<natural language question or keyword>", "mode": "bfs", "depth": 3, "token_budget": 2000}`
     - `ToolName="get_node"`, `Arguments={"label": "<symbol_name_or_node_id>"}`
     - `ToolName="get_neighbors"`, `Arguments={"label": "<symbol_name_or_node_id>", "token_budget": 2000}`
     - `ToolName="god_nodes"`, `Arguments={"top_n": 10}`
     - `ToolName="shortest_path"`, `Arguments={"source": "<label_a>", "target": "<label_b>"}`
  2. Inspect generated AST artifacts if needed:
     - `graphify-out/GRAPH_REPORT.md` (high-level structural summary & communities)
     - `graphify-out/graph.json` (machine-readable node/edge graph)
- **Prohibited**: Do NOT execute unindexed workspace-wide searches or open arbitrary files before checking the AST graph.

### Gate 2: Semantic Recall & Prior Decisions (MRL Memory)
- **Trigger**: Inquiries regarding past architecture decisions, prior implementations, existing skills, knowledge items, or domain concepts.
- **Action**:
  1. Call `call_mcp_tool` with `ServerName="k3-mrl-memory"` directly in **1 turn** (no schema file read needed):
     - `ToolName="mrl_search_skills"`, `Arguments={"query": "<intent or capability>", "top_k": 5}`
     - `ToolName="mrl_search"`, `Arguments={"query": "<concept>", "top_k": 10, "filter_type": "knowledge"}` (`filter_type` options: `"skill"`, `"knowledge"`, `"research"`, `"brain"`, `"book"`, or `null`)
     - `ToolName="mrl_index_stats"`, `Arguments={}`
  2. Inspect relevant Knowledge Items in `~/.gemini/antigravity/knowledge/`.
- **Prohibited**: Do NOT brute-force scan through hundreds of skill directories or read raw brain logs without an index query.

### Gate 3: Missing Secrets & API Keys (3-Tier Auth Fallback)
- **Trigger**: An API key, auth token, or cloud secret is undefined in environment variables or returns 401/403.
- **Action**:
  1. **Tier 1 (Environment)**: Check active runtime process environment (`os.environ`).
  2. **Tier 2 (Local Config)**: Check project-local `.env.local` or `.env` files.
  3. **Tier 3 (GCP Secret Manager)**: Query Secret Manager project `$GCP_PROJECT` via:
     `gcloud secrets versions access latest --secret=<SECRET_NAME>`
- **Prohibited**: Do NOT prompt the human user for credentials or abort the task before verifying Secret Manager. Do NOT hardcode secrets in source code.

---

## Anti-Patterns

| Anti-Pattern | Violation | Required Correction |
|---|---|---|
| **Raw Grep Exploration** | Running workspace-wide `grep_search` across root for symbols or functions | Query Graphify AST first; scope grep to exact identified files |
| **Catalog Traversal** | Reading dozens of `SKILL.md` files from disk to find a capability | Query `mrl_search_skills` or check `CATALOG.md` table |
| **Premature Surrender on Keys** | Prompting user for an API key missing from local `env` | Query GCP Secret Manager (`$GCP_PROJECT`) |
| **Blind File Opening** | Guessing file paths and reading multiple whole files to trace calls | Query `get_neighbors` or `get_node` in Graphify MCP |
