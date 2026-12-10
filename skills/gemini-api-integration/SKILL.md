---
name: gemini-api-integration
description: "Integrates Gemini 4 and 3.8 Flash (google-genai >= 2.34.0) with thinking_level, Long Decode, and strict FunctionCall.id."
risk: safe
source: "community + googleapis/python-genai + googleapis/js-genai + google-gemini/cookbook (verified Nov 2026) + Gemini API Reference (verified Dec 2026)"
date_added: "2026-03-04"
date_updated: "2026-12-09"
---

# Gemini API Integration (Gemini 4 Family & Gemini 3.8 Flash)

## Overview

This skill guides AI agents through integrating the Google Gemini API into Python, TypeScript/Node.js, and Go applications — covering the **November 2026 Gemini 4 model family** (`gemini-4-neon`, `gemini-4-hydrogen`, `gemini-4-carbon`, `gemini-4-argon`) and **Gemini 3.8 Flash**, unified 1M-token **Long Decode** (`GenerateContent` vs. `Interactions API`), `thinking_level` (including `"xhigh"` / `ThinkingLevel.EXTRA_HIGH`), strict `FunctionCall.id` matching, 95% implicit prefix caching, and structured `update()` agentic loops.

## When to Use This Skill

- Setting up the Gemini API in Python (`google-genai >= 2.34.0`), Node.js `>= 22.0.0` (`@google/genai >= 2.32.0`), or Go (`google.golang.org/genai >= v1.77.0`)
- Configuring **Long Decode (`> 64K` up to `1,048,576` tokens)** and separating `GenerateContent` (`finish_reason="CONTINUATION"`) from `Interactions API` (`status="requires_continuation"`, `background=True` + `store=True`)
- Enforcing `apiVersion: "v1beta"` on `@google/genai >= 2.32.0` (which defaults to `v1` on the Gemini Developer API) for `> 64K` Long Decode
- Implementing function calling / tool use with strict `FunctionCall.id` matching and `thought_signature` preservation
- Configuring `thinking_level` (`"low"`, `"medium"`, `"high"`, and `"xhigh"` on Neon/Hydrogen) and avoiding fatal HTTP 400 banned parameters
- Building multi-turn agentic loops with the structured `update()` tool

## Step-by-Step Guide

### 1. Installation & SDK Version Requirements (November 2026)

**Python (`google-genai >= 2.34.0`, Python `>= 3.11` to `3.15`):**
```bash
pip install "google-genai>=2.34.0"
```
*Note:* `google-genai >= 2.34.0` adds `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-4-carbon`, and `gemini-4-argon` model enums and enables `automatic_continuation=True` by default for Long Decode (`> 64K` output tokens).

**JavaScript / TypeScript (`@google/genai >= 2.32.0`, requires Node.js `>= 22.0.0`):**
```bash
npm install "@google/genai@^2.32.0"
```

> [!IMPORTANT]
> **Official SDK `v1` Default & `v1beta` Requirements (Node `>= 22.0.0` & Long Decode):**
> 1. **Latest Official SDKs Default to `v1`**: The latest Gemini API SDKs — Python (`pip install google-genai`), TypeScript/JS (`npm install @google/genai`), Go (`go get google.golang.org/genai`), Java (`com.google.genai:google-genai`), and C#/.NET (`dotnet add package Google.GenAI`) — default to API version `v1`. Features such as the Interactions API, Agents and automation, Live API, speech generation, and `> 64K` Developer API Long Decode require `v1beta`.
> 2. **Node.js `>= 22.0.0` Required**: `@google/genai >= 2.32.0` drops Node 20 support.
> 3. **Explicit `apiVersion: "v1beta"` Required for `> 64K` Developer API Long Decode**: On November 6, 2026, `@google/genai >= 2.32.0` changed the Gemini Developer API default from `v1beta` to `v1`. Because Long Decode (`continuation_token` for `> 64K` output tokens) is supported **only** on `v1beta` (Developer API) and `v1beta1` (Vertex AI / Enterprise Agent Platform), Developer API clients using Long Decode must explicitly configure `httpOptions: { apiVersion: "v1beta" }` or set `GOOGLE_GENAI_API_VERSION=beta`.

**Go (`>= v1.77.0`):**
```bash
go get google.golang.org/genai@v1.77.0
```

**Java & C# (.NET) SDKs:**
- Java: `com.google.genai:google-genai`
- C# (.NET): `dotnet add package Google.GenAI`

> [!WARNING]
> Legacy SDKs `google-generativeai` (Python) and `@google/generative-ai` (JS) are **deprecated and incompatible with Gemini 3.8 Flash and Gemini 4**.

Set your API key (or pass it in the `x-goog-api-key` header for direct REST calls):
```bash
export GEMINI_API_KEY="your-api-key-here"
```

#### Base URL, Auth & Core Endpoints (Dec 2026)

| Surface / Setting | Endpoint / Value | Purpose |
| :--- | :--- | :--- |
| **Base URL** | `https://generativelanguage.googleapis.com/{version}/{endpoint}` | Send HTTPS requests using `v1beta` (new features and agents) or `v1` (stable) |
| **WebSocket** | `wss://generativelanguage.googleapis.com/ws/...` | Real-time WebSocket endpoint base |
| **Authentication** | `x-goog-api-key: $GEMINI_API_KEY` | REST auth header (or set `GEMINI_API_KEY` when using an SDK) |
| **Interactions API (Default)** | `POST /v1beta/interactions` | Default endpoint for new projects: text, multimodal prompts, thinking, tools, stateful turns, background jobs, SSE streaming, and agents |
| **Agents and automation** | `POST /v1beta/agents` | Configure reusable agents, provision sandboxes, schedule cron runs, and register webhooks |
| **Live API** | `WSS BidiGenerateContent` | Low-latency WebSocket session for bidirectional voice, video, and tool calling (`v1beta`) |
| **Live Music API (Deprecated)** | `WSS BidiGenerateMusic` | Deprecated WebSocket session for real-time instrumental music with Lyria RealTime; **shuts down on December 15, 2026, with no automatic rerouting** |
| **Models API** | `GET /v1beta/models` | List models, inspect token limits, or run media predictions (`predict`, `predictLongRunning`) |
| **Legacy (`generateContent`)** | `models.generate_content` | Legacy surface; retained in K3 when stateless zero-retention Long Decode (`store=False` equivalent) is required |

### 2. Basic Text Generation (Interactions API Default & Legacy `generateContent`)

Start new projects with the **Interactions API (`POST /v1beta/interactions`)** on `v1beta`.

**REST (`POST /v1beta/interactions`):**
```bash
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-3.8-flash",
    "input": "Explain how TCP congestion control works in two sentences."
  }'
```

**Python (`google-genai >= 2.34.0` — Interactions API):**
```python
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})
interaction = client.interactions.create(
    model="gemini-4-neon",  # or "gemini-4-hydrogen", "gemini-4-argon", "gemini-3.8-flash"
    input="Design a lock-free ring buffer in Rust with formal safety invariants.",
    config={"thinking_config": {"thinking_level": "high"}},
)
print(interaction.output_text)
```

#### Legacy `generateContent` (`models.generate_content`)

Use `generateContent` only for existing integrations or stateless zero-retention calls (`store=False` equivalent):

**Python (`google-genai >= 2.34.0`):**
```python
from google import genai
from google.genai import types

client = genai.Client()
response = client.models.generate_content(
    model="gemini-4-neon",  # or "gemini-4-hydrogen", "gemini-4-argon", "gemini-3.8-flash"
    contents="Design a lock-free ring buffer in Rust with formal safety invariants.",
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level="high"  # "low" | "medium" | "high" | "xhigh" (xhigh on Neon/Hydrogen only)
        ),
        max_output_tokens=65536,
    ),
)
print(response.text)
```

**JavaScript / TypeScript (`@google/genai >= 2.32.0` on Node `>= 22.0.0`):**
```typescript
import { GoogleGenAI } from "@google/genai";

// Pass httpOptions: { apiVersion: "v1beta" } when using >64K Long Decode on the Developer API
const ai = new GoogleGenAI({
  apiKey: process.env.GEMINI_API_KEY,
  httpOptions: { apiVersion: "v1beta" },
});

const response = await ai.models.generateContent({
  model: "gemini-4-hydrogen",
  contents: "Explain async/await in JavaScript",
  config: {
    thinkingConfig: { thinkingLevel: "MEDIUM" },
  },
});
console.log(response.text);
```

### 3. Gemini 4 Long Decode (`> 64K` to `1M` Tokens): `GenerateContent` vs. `Interactions API`

Gemini 4 models share a **Unified `1,048,576`-Token Pool** (`Input + Thinking + Output <= 1,048,576`), while synchronous single-segment foreground responses remain capped at **65,536 tokens** (streaming) and **32,768 tokens** (non-streaming unary REST). Do **not** conflate the `GenerateContent` and `Interactions API` continuation schemas:

| Dimension | `GenerateContent` (`models.generate_content[_stream]`) | `Interactions API` (`client.interactions.create`) |
| :--- | :--- | :--- |
| **Required API Version** | `v1beta` (Developer API) / `v1beta1` (Vertex AI) for `> 64K` Long Decode | `v1beta` (Developer API) / `v1beta1` (Vertex AI) |
| **Segment Boundary Signal** | `candidate.finish_reason == "CONTINUATION"` (`FinishReason.CONTINUATION`) | `interaction.status == "requires_continuation"` (`"incomplete"` if `max_output_tokens` reached) |
| **Continuation Mechanism** | Client-side loop (automatic in `google-genai >= 2.34.0` via `automatic_continuation=True`, or manual re-submission of identical prompt + `continuation_token`) | Server-side stateful chaining via `previous_interaction_id` or asynchronous background execution (`background=True`) |
| **Storage & `store` Invariant** | Stateless (zero server-side interaction retention; ideal for sensitive code/legal data) | `background=True` and `previous_interaction_id` **require `store=True`** (`store=False` disables both) |

#### A. Stateless `GenerateContent` Long Decode (`finish_reason="CONTINUATION"`)
```python
from google import genai
from google.genai import types

# Explicitly target v1beta on Developer API when generating >64K output tokens
client = genai.Client(http_options=types.HttpOptions(api_version="v1beta"))

# In google-genai >= 2.34.0, automatic_continuation=True chains 64K segments automatically
response = client.models.generate_content_stream(
    model="gemini-4-argon",
    contents="Perform a full module-by-module C++ to Rust migration plan...",
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="high"),
        max_output_tokens=262144,  # >65,536 triggers Long Decode on v1beta
    ),
)
for chunk in response:
    print(chunk.text, end="")
```

#### B. Asynchronous `Interactions API` Long Decode (`status="requires_continuation"`, `background=True` + `store=True`)
For non-sensitive jobs exceeding 65,536 tokens or running `> 15 minutes` (avoiding mid-flight HTTP socket timeouts and post-November 13, 2026 `> 32K` timeout billing), use the `Interactions API` with `background=True` and `store=True`:
```python
import time
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})

# CRITICAL: background=True and previous_interaction_id require store=True
interaction = client.interactions.create(
    model="gemini-4-carbon",
    input="Audit the supplied multi-crate specification for state-machine deadlocks.",
    background=True,
    store=True,
    config={
        "thinking_config": {"thinking_level": "high"},
        "max_output_tokens": 262144,
    },
)

while interaction.status in ("in_progress", "requires_continuation"):
    time.sleep(10)
    interaction = client.interactions.get(interaction.id)

print(interaction.output_text)
```

### 4. Multimodal Input (Text + Image / PDF / Video)

```python
from pathlib import Path
from google.genai import types

image_bytes = Path("screenshot.png").read_bytes()

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=[
        "Describe this UI screenshot and list any layout bugs:",
        types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
    ],
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="medium")
    ),
)
print(response.text)
```

### 5. Function Calling (Strict `FunctionCall.id` Matching & `thought_signature` Preservation)

Gemini 3.8 Flash and Gemini 4 assign a unique `id` to every `FunctionCall` and emit an encrypted `thought_signature` on the model's candidate content block. You **MUST**:
1. Echo the exact `fc.id` in `Part.from_function_response(id=fc.id, ...)`.
2. Append the full model `response.candidates[0].content` (preserving its `thought_signature`) to the conversation history before sending the tool response—stripping `thought_signature` triggers `HTTP 400 Function call is missing a thought_signature`.

```python
tools = [types.Tool(function_declarations=[
    types.FunctionDeclaration(
        name="get_weather",
        description="Get current weather for a city",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "city": types.Schema(type=types.Type.STRING, description="City name")
            },
            required=["city"],
        ),
    )
])]

history = [types.Content(role="user", parts=[types.Part.from_text(text="What's the weather in Mumbai?")])]

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=history,
    config=types.GenerateContentConfig(
        tools=tools,
        thinking_config=types.ThinkingConfig(thinking_level="medium"),
    ),
)

# 1. Preserve full model turn (including encrypted thought_signature)
history.append(response.candidates[0].content)

# 2. Execute tool and return with MATCHING FunctionCall.id
fc = response.function_calls[0]
weather_data = get_weather(fc.args["city"])

history.append(
    types.Content(
        role="user",
        parts=[
            types.Part.from_function_response(
                id=fc.id,  # CRITICAL: must match FunctionCall.id
                name=fc.name,
                response={"result": weather_data},
            )
        ],
    )
)
```

### 6. Structured `update()` Tool (Agentic Loops)

Gemini 3.8 Flash prohibits free-text reasoning between tool calls. Use the `update()` tool for structured progress reporting:

```python
from antigravity.flash38_primitives import (
    ToolDispatcher,
    run_agent_loop,
    get_update_tool_declaration,
)

dispatcher = ToolDispatcher()
dispatcher.register("read_file", lambda args: {"content": open(args["path"]).read()})
dispatcher.register("bash", lambda args: {"output": run_cmd(args["command"])})

result = run_agent_loop(
    client=client,
    model="gemini-3.8-flash",
    prompt="Find all TODO comments in the codebase.",
    tools=[types.Tool(function_declarations=[
        get_update_tool_declaration(),
        read_file_decl,
        bash_decl,
    ])],
    dispatcher=dispatcher,
    thinking_level="medium",
    max_turns=15,
)
```

### 7. Model Selection Guide (November 2026)

| Model | Thinking Levels | Benchmarks / Speed | API Cost (per 1M, Intro -> Dec 1) | Best For |
|---|---|---|---|---|
| `gemini-4-neon` | `low` / `medium` / `high` (default) / `xhigh` | #3 AAII (`61` at `xhigh`), #1 AA Coding Agent (`58.6`), #1 AutomationBench (`56.3%`) | 32% lower cost/task than Carbon at `high` | **Default Antigravity model (Nov 18, 2026).** Demanding daily coding, repo refactors, debugging, lowest fabrication rate |
| `gemini-4-hydrogen` | `low` / `medium` (default) / `high` / `xhigh` | `51` AAII (`54` at `xhigh`), `57%` Terminal-Bench 4.1 | Fast execution tier | **Antigravity SDK `v0.1.24` `DEFAULT_MODEL`.** Everyday coding, agentic tool execution, Orchestrator executor |
| `gemini-4-argon` | `high` (mandatory in K3) | `84.2%` GraphWalks 256K–1M, `77.9%` DeepSWE v1.1 | \$2.00 / \$10.00 -> \$4.00 / \$20.00 (\$0.10 -> \$0.20 cached) | Deep multi-repo architecture (`Model="pro"`), concurrency, 3D/spatial |
| `gemini-4-carbon` | `high` (K3 opt-in escalation) | #1 CursorBench 4.0 (`60.4%`), #1 Perplexity WANDR, `60` AAII | \$2.00 / \$10.00 -> \$4.00 / \$20.00 (\$0.10 -> \$0.20 cached) | Single-agent long-horizon escalation & supplied-context security root-causing |
| `gemini-3.8-flash` | `low` / `medium` / `high` | 304.6 tok/s (~13s TTFT) | \$0.75 / \$3.75 (intro thru Dec 31) | High-throughput tool loops, `< 32K` edits, cost-lean batch workers |
| `gemini-3.5-flash-lite` | `low` | `TTFT < 3s` | Lowest | Ultra-low-latency transforms, quick lookups |

> [!IMPORTANT]
> Models `gemini-2.5-*`, `gemini-2.0-*`, `gemini-1.5-*`, `gemini-3.1-*`, `gemini-3.6-flash`, and `gemini-3.7-flash` are **deprecated and removed**.

## Configuration Rules

### `thinking_level` (Mandatory — Replaces `temperature`/`top_p`/`top_k`)

| Level | Supported Models | Use Case |
|---|---|---|
| `"low"` | `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.5-flash-lite` | Fast routing, light queries, simple extraction (*banned on Argon/Carbon in K3 per Issue #260*) |
| `"medium"` | `gemini-4-neon`, `gemini-4-hydrogen` (default), `gemini-3.8-flash` (default) | Everyday code generation, standard tool calling, CLI Auto mode sandbox review (*banned on Argon/Carbon in K3 per Issue #260*) |
| `"high"` | All Gemini 4 models (`neon` default, mandatory on `argon`/`carbon` in K3) & `gemini-3.8-flash` | Complex architecture, multi-repo refactoring, formal verification, security root-causing |
| `"xhigh"` (`ThinkingLevel.EXTRA_HIGH`) | `gemini-4-neon`, `gemini-4-hydrogen` (mapped to `"xhigh"` in Antigravity SDK `v0.1.24`) | Maximum deliberation depth on Neon (`61` AAII) and Hydrogen (`54` AAII); *unsupported on Argon, Carbon, and 3.8 Flash* |

### Banned Parameters (Fatal HTTP 400)

The Gemini 4 and 3.8 Flash API servers reject these with `HTTP 400 INVALID_ARGUMENT`:

- ❌ `temperature`, `top_p`, `top_k` — Removed
- ❌ `presence_penalty`, `frequency_penalty`, `logprobs`, `response_logprobs` — Banned
- ❌ `candidate_count` (`n > 1`) — Banned
- ❌ `thinking_budget` (numeric) — Removed (use `thinking_level` string enum)
- ❌ `thinking_level: "minimal"` / `"MINIMAL"` — Unsupported across Gemini 3.8 Flash and Gemini 4
- ❌ `thinking_level: "xhigh"` on `gemini-4-argon`, `gemini-4-carbon`, or `gemini-3.8-flash` — Supported only on `gemini-4-neon` and `gemini-4-hydrogen`
- ❌ `cachedContents` / `client.caches.create()` on Gemini 4 — Explicit caching endpoints return HTTP 400 on Gemini 4; front-load static system instructions and tool schemas (`>= 4,096` tokens) for automatic **95% implicit prefix caching**

### K3 Config Sanitizer

```python
from antigravity.flash38_primitives import FlashConfig, ThinkingLevel

config = FlashConfig(thinking_level=ThinkingLevel.MEDIUM)
api_kwargs = config.to_api_dict()

# Strips banned params (temperature, top_p, thinking_budget, etc.) with warning
clean = FlashConfig.sanitize_kwargs(raw_config)
```

## Troubleshooting

| Problem | Solution |
|---|---|
| `HTTP 400 INVALID_ARGUMENT` on generate | Strip banned parameters (`temperature`, `top_p`, `thinking_budget`, `candidate_count`, or `cachedContents`). Use `FlashConfig.sanitize_kwargs()`. |
| `HTTP 400 Function call is missing a thought_signature` | Preserve the full `response.candidates[0].content` object in multi-turn tool histories so encrypted `thought_signature` tokens are echoed back. |
| Long Decode (`> 64K`) fails or truncates in `@google/genai >= 2.32.0` | `@google/genai >= 2.32.0` defaults to `v1` on the Developer API. Pass `httpOptions: { apiVersion: "v1beta" }` (and run on Node.js `>= 22.0.0`). |
| Premature stop at 32K/64K tokens with empty final answer | The model returned `finish_reason="CONTINUATION"` (`GenerateContent`) or `status="requires_continuation"` (`Interactions API`). Upgrade to `google-genai >= 2.34.0` (`automatic_continuation=True`) or loop on `continuation_token`. |
| `Interactions API` rejects `background=True` | `store=False` disables both `background=True` and `previous_interaction_id`. Set `store=True` for background runs, or use stateless `GenerateContent` for sensitive workloads. |
| Tool call responses desynchronized | Echo `fc.id` into `Part.from_function_response(id=fc.id, ...)`. |

## API Spec (Source of Truth)

- **Verbatim Gemini API Reference snapshot (Dec 9, 2026)**: [source-gemini-api-reference-2026-12-09.md](references/source-gemini-api-reference-2026-12-09.md)
- **v1beta** (required for Interactions API, Agents and automation, Live API, speech generation, and Developer API Long Decode `> 64K`): `https://generativelanguage.googleapis.com/$discovery/rest?version=v1beta`
- **v1** (default in latest official SDKs for stable `<= 64K` calls): `https://generativelanguage.googleapis.com/$discovery/rest?version=v1`
- **All REST methods index**: `/api-reference/all-methods` (single-page index of every REST operation across all Gemini API services)
- **Documentation index & Markdown views**: `https://ai.google.dev/gemini-api/docs/llms.txt` (`llms.txt` / "View page in Markdown" on API reference pages)

## Limitations

- Keep active primary Gemini 4 sessions `<= 600,000` input tokens (60/40 rule inside the unified `1,048,576`-token pool; `<= 128,000` tokens for optimal 99.7% GraphWalks F1).
- Starting November 13, 2026, Gemini 4 completions exceeding 32K tokens bill for retrievable tokens even if the request fails due to client or server timeouts; raise HTTP timeouts (`>= 15 minutes`) or use `Interactions API` (`background=True`, `store=True`) for long-horizon API jobs.
