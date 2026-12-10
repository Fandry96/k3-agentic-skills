# ADK Architecture Map — CLI/SDK → Story Pipeline

> **Last Updated**: 2026-05-27

## Pattern Mapping Table

| # | CLI/SDK Pattern | ADK 2.0 Equivalent | Pipeline Implementation | File | Status |
|---|---|---|---|---|---|
| 1 | Go binary tool execution | `FunctionTool` wrappers | `memory_tools.py` (12 tools) | `adk/memory_tools.py` | ✅ Done |
| 2 | `on_interaction` (Transform, blocking) | `process_input_node` (Workflow edge) | `process_input_node` in CYOA | `adk/cyoa_workflow_v2.py:609` | ✅ Active |
| 3 | `pre_tool_call_decide` (Decide, blocking) | `before_tool_callback` | `policy_guard` for kill-list | `adk/cyoa_workflow_v2.py` | ✅ Active |
| 4 | `post_turn` (Inspect) | `after_model_callback` | **Missing** — Transform hook gap | — | 🔴 Gap |
| 5 | Context compaction (`on_compaction`) | `EventsCompactionConfig` | **Not wired** — risk at block 30+ | — | 🔴 Gap |
| 6 | `/goal` autonomous mode | `app:autopilot` state flag | **Not implemented** — proposed | — | 🔴 Gap |
| 7 | `Ctrl+K` fast-path approval | Keyboard shortcuts in dashboard | **Phase 4.1** — Write page UX | `dashboard/` | 🟡 Future |
| 8 | Brain directory (`brain/<GUID>/`) | Antigravity artifact directory | Already aligned (native format) | `~/.gemini/antigravity/brain/` | ✅ Done |
| 9 | 4-tier state (Session/User/App/Temp) | `ctx.state` prefix convention | `app:*`, `temp:*` namespaces | `adk/cyoa_workflow_v2.py` | ✅ Done |
| 10 | `CapabilitiesConfig.disabled_tools` | ADK `disabled_tools` config | **Not implemented** — for read-only modes | — | 🟡 Future |
| 11 | Agent OS dashboard wrapper | Next.js dashboard + SSE/WS | Read-only (16 routes), no bidirectional | `dashboard/` | 🟡 Phase 4.1 |
| 12 | Config pollution (`GEMINI.md`) | Namespace isolation | No active collision (IDE-only) | `~/.gemini/GEMINI.md` | ✅ Safe |

## Actionable Items (Ordered by Priority)

### P0: Context Compaction (#5)
**Risk**: CYOA sessions of 30+ blocks will hit context ceiling. The drafter will lose early beat context, breaking narrative continuity.

**Fix**: Wire `EventsCompactionConfig` into the `App` wrapper when running `adk api_server`:
```python
from google.adk.apps.app import App, EventsCompactionConfig
app = App(
    name='forge-cyoa',
    root_agent=cyoa_root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=5,
        overlap_size=1,
    ),
)
```

### P1: Transform Hook (#4)
**Risk**: Kill-list violations detected by the linter waste a full critic LLM turn.

**Fix**: Add `after_model_callback` to `cyoa_drafter` that runs `check_prose()` pre-critic. See [hook-taxonomy.md](hook-taxonomy.md) for the code snippet.

### P1: Autopilot Mode (#6)
**Value**: Enables batch-drafting where the engine auto-advances beats after critic approval (score ≥ 7).

**Fix**: Add `app:autopilot` flag. In `beat_loop_node`, skip `yield RequestInput` when active and scores pass. Halt only at phase boundaries or force-accepts.

### P2: Dashboard Bidirectional Control (#7, #11)
**Value**: Replace terminal `RequestInput` with web UI. Real-time draft streaming.

**Deferred to**: Phase 4.1 dashboard rebuild.

### P3: Tool Disabling for Read-Only Modes (#10)
**Value**: Save tokens by hiding write tools in bible planning mode.

**Deferred to**: Phase 5 optimization.

## Validated Decisions

These architectural decisions were **confirmed correct** by the CLI/SDK research:

| Decision | Validation |
|---|---|
| Eliminate MCP subprocess (Phase 1.75) | Google did the same: Go binary replaced Node.js specifically for cold-start and zombie process issues |
| Use `FunctionTool` for all memory operations | CLI uses in-process tool execution; IPC is avoided at all costs |
| `ctx.state["app:*"]` prefix convention | SDK uses identical 4-tier state model (Session/User/App/Temp) |
| `rerun_on_resume=True` on all HITL nodes | SDK's `on_interaction` achieves the same effect (block → resume from top) |
| `while block < 50` safety cap | SDK documents "Agent Terminated" crashes under heavy context; our guard prevents this |
| `try/finally` for journal persistence | SDK documents orphan subprocess risk; our emergency state dump mirrors this pattern |

## Research Artifacts (Source Documents)

| Artifact | Path | Content |
|---|---|---|
| CLI Deep Dive | `brain/<GUID>/antigravity_cli_deep_dive.md` | Architecture comparison, benchmarks, modes |
| SDK Report Digest | `brain/<GUID>/antigravity_sdk_report_digest.md` | 9-hook taxonomy, state fragmentation, policy engine |
| CLI Node-PTY Takeaways | `brain/<GUID>/antigravity_cli_nodepty_takeaways.md` | 7 actionable findings mapped to CYOA pipeline |
| 2.0 Intelligence Briefing | `brain/<GUID>/antigravity_2_0_intelligence.md` | I/O 2026 coverage, pricing, A2A protocol, Jules |
