# Gemini 3.8 Flash — Structured Agent Contract

> **Added**: September 2, 2026 (3.8 Flash GA)
> **Scope**: All K3 agents using `gemini-3.8-flash` via SDK or REST

---

## 1. The `update()` Tool Declaration

Gemini 3.8 Flash **prohibits** free-text reasoning between tool calls. All intermediate progress must go through this structured tool:

### Python SDK

```python
from google.genai import types

update_tool = types.FunctionDeclaration(
    name="update",
    description="Log working notes and roadmap before executing tool actions.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "previous_step": types.Schema(
                type=types.Type.STRING,
                description="Summary of what was just accomplished or observed."
            ),
            "plan": types.Schema(
                type=types.Type.STRING,
                description="High-level remaining roadmap or tasks."
            ),
            "next_step": types.Schema(
                type=types.Type.STRING,
                description="The specific immediate action intended."
            ),
        },
        required=["previous_step", "plan", "next_step"]
    )
)
```

### System Prompt Addition

> "Before executing any actionable tool, you MUST call update(previous_step, plan, next_step). Never output XML reasoning tags."

### Orchestrator Response

```python
# When the model calls update(), acknowledge with matching ID
response_part = types.Part.from_function_response(
    id=fc.id,
    name="update",
    response={"result": {"status": "acknowledged"}}
)
```

---

## 2. FunctionCall.id ↔ FunctionResponse.id Contract

Every `FunctionCall` carries a unique `id`. The `FunctionResponse` **MUST echo it back**.

```python
tool_call = response.function_calls[0]
result = execute_tool(tool_call.name, tool_call.args)

response_part = types.Part.from_function_response(
    id=tool_call.id,       # CRITICAL — must match
    name=tool_call.name,
    response={"result": result}
)
```

Omitting `id` during parallel tool calls causes desynchronization.

---

## 3. Config Rules

### Allowed

```python
config = types.GenerateContentConfig(
    thinking_config=types.ThinkingConfig(
        thinking_level="medium"  # "low" | "medium" | "high"
    )
)
```

### Banned (HTTP 400 INVALID_ARGUMENT)

| Parameter | Status |
|---|---|
| `thinking_level: "minimal"` | Unsupported on 3.8 Flash |
| `temperature` | Removed |
| `top_p` | Removed |
| `top_k` | Removed |
| `presence_penalty` | Banned |
| `frequency_penalty` | Banned |
| `candidate_count` (n>1) | Banned |
| `thinking_level` + `thinking_budget` | Mutually exclusive |
| `thinking_level` + `reasoning_effort` | Conflicting |

> The SDK does NOT strip these client-side. It serializes and sends them. The server rejects.
