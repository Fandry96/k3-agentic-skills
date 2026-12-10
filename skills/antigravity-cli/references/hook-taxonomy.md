# Lifecycle Hook Taxonomy — SDK/CLI → ADK 2.0 Callback Mapping

> **Source**: Antigravity SDK Technical Research Report + CLI Deep Dive Analysis
> **Last Updated**: 2026-05-27

## Complete Mapping Table

| # | SDK/CLI Hook | Category | Blocking | ADK 2.0 Callback | Pipeline Implementation | Status |
|---|---|---|---|---|---|---|
| 1 | `on_session_start` | Inspect | No | No direct equivalent | `load_context_node` (Workflow `@node`) | ✅ Covered |
| 2 | `on_session_end` | Inspect | No | No direct equivalent | `journal.append("session_exit")` in `beat_loop_node` | ✅ Covered |
| 3 | `pre_turn` | **Decide** | **Yes** | `before_model_callback` | Not implemented | 🟡 Gap |
| 4 | `post_turn` | Inspect | No | `after_model_callback` | Not implemented | 🟡 Gap |
| 5 | `pre_tool_call_decide` | **Decide** | **Yes** | `before_tool_callback` | `policy_guard` (kill-list enforcement) | ✅ Active |
| 6 | `post_tool_call` | Inspect | No | `after_tool_callback` | Not implemented (audit logging) | 🟡 Gap |
| 7 | `on_tool_error` | **Transform** | **Yes** | No direct equivalent | `try/except` in `beat_loop_node` + `_emergency_state_dump` | ✅ Covered |
| 8 | `on_interaction` | **Transform** | **Yes** | `process_input_node` (graph edge) | `process_input_node` in CYOA workflow | ✅ Active |
| 9 | `on_compaction` | **Transform** | **Yes** | `EventsCompactionConfig` | Not wired | 🔴 Missing |

## Category Definitions

### Inspect (Read-Only, Non-Blocking)
- **Purpose**: Logging, metrics, audit trails
- **Constraint**: Cannot modify payload or halt execution
- **ADK Pattern**: Implemented as lightweight functions that log to BeatJournal or ForgeDB
- **SDK Hooks**: `on_session_start`, `on_session_end`, `post_turn`, `post_tool_call`

### Decide (Read-Only, Blocking)
- **Purpose**: Policy enforcement, guardrails
- **Constraint**: Can approve/deny but cannot modify the payload
- **ADK Pattern**: `before_tool_callback` returns `None` (allow) or raises (deny)
- **SDK Hooks**: `pre_turn`, `pre_tool_call_decide`

### Transform (Modifying, Blocking)
- **Purpose**: Sanitization, recovery, compaction, input processing
- **Constraint**: Can modify the payload before it continues
- **ADK Pattern**: `after_model_callback` can modify output; `process_input_node` transforms user input into routing decisions
- **SDK Hooks**: `on_tool_error`, `on_interaction`, `on_compaction`

## Gap Analysis

### Missing: `pre_turn` → `before_model_callback` on Drafter

The CLI's `pre_turn` hook fires before the model ingests the prompt. Our drafter has no equivalent — prompts flow directly from `ctx.state["app:next_prompt"]` into the LLM.

**Impact**: Low. Our kill-list constraints are injected via system prompt (`_KILL_LIST_CONSTRAINTS`), which achieves the same effect as pre-turn prompt guardrails.

### Missing: `post_turn` → `after_model_callback` on Drafter

The CLI's `post_turn` fires after model output but before it's written to state. This is the **Transform** gap identified in our takeaways.

**Impact**: Medium. Adding `after_model_callback` to `cyoa_drafter` would catch kill-list violations *before* the critic burns a turn:

```python
async def drafter_output_sanitizer(callback_context):
    """Transform hook: check drafter output for kill-list violations."""
    draft = callback_context.state.get("temp:latest_draft", "")
    result = check_prose(draft)
    if result.get("violations"):
        callback_context.state["temp:latest_draft"] = ""
        return {"skip": True, "reason": "kill-list violation pre-critic"}
    return None

cyoa_drafter = LlmAgent(
    model="gemini-3.8-flash",
    name="cyoa_drafter",
    instruction=_CYOA_DRAFTER_INSTRUCTION,
    tools=[...],
    output_key="temp:latest_draft",
    after_model_callback=drafter_output_sanitizer,  # Transform hook
)
```

### Missing: Context Compaction (`on_compaction`)

The SDK's `on_compaction` hook fires during auto-compression of long sessions. Our CYOA loop runs up to 50 blocks (50+ LLM turns with sub-loops) but has no compaction configured.

**Impact**: High at scale. Block 30+ risks context ceiling.

**Fix**: Wire `EventsCompactionConfig` into the `App` wrapper:

```python
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer

app = App(
    name='forge-cyoa',
    root_agent=cyoa_root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=5,
        overlap_size=1,
        summarizer=LlmEventSummarizer(llm=Gemini(model="gemini-flash-latest")),
    ),
)
```

## Tool Restriction Strategy

The SDK distinguishes two approaches for limiting tool access:

| Strategy | Mechanism | Model Visibility | Token Cost |
|---|---|---|---|
| **Disable** | `CapabilitiesConfig.disabled_tools` | Hidden from model | **Zero** |
| **Deny** | `policy.deny()` | Visible to model | **Wasted** on refused calls |

**Recommendation**: For read-only sessions (planning, review mode), **disable** write tools via `CapabilitiesConfig` rather than denying them at runtime. This saves tokens.
