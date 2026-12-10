---
name: antigravity-cli
description: "Configures agy CLI (v1.5.26), hooks.json, Plugins 1.1.0, /swarm, run_workflow, ACP, and CLI/IDE isolation. Use for agy or hooks troubleshooting."
category: reference
risk: safe
source: k3-internal
date_added: "2026-05-27"
metadata:
  triggers:
    - antigravity
    - agy
    - agy acp
    - remote-agent
    - gemini cli
    - agents-cli
    - cli migration
    - lifecycle hooks
    - hooks.json
    - SessionStart
    - hook taxonomy
    - config pollution
    - GEMINI.md
    - agy inspect
    - agy plugin
    - agy plugin validate
    - agy conversations
    - plugin.json
---

# Antigravity CLI (`agy`) — Architecture & Integration Reference

Reference skill documenting `agy v1.5.26`, App `v2.39.0`, Python SDK `v0.1.24`, and IDE `v2.10.0` architecture, 5-primitive Plugin Marketplace bundles (incl. Agent Plugins 1.1.0), MCP Apps, and lifecycle hook contracts.

## When to Use

- Migrating from legacy `gemini` CLI to `agy`, mapping SDK hooks to ADK 2.0 callbacks, or debugging IDE vs CLI config pollution (`~/.gemini/GEMINI.md`)
- Authoring/validating 5-primitive plugins (`plugin.json`, `.zip`/GitHub URLs `v1.5.11`, Agent Plugins `1.1.0` `v1.5.23`), running `/swarm`, `run_workflow`, `agy conversations`, `agy acp`, or `agy --remote-agent`
- Selecting Google Cloud sign-in billing (Gemini subscription vs Pay As You Go, `v1.4.11+`)

## Architecture Overview & CLI Surface (`agy 1.5.26`)

| Attribute | Legacy Gemini CLI | Antigravity CLI (`agy v1.5.26`) |
|---|---|---|
| **Runtime & Model** | Node.js (Apache-2.0) | Compiled Go (Proprietary); Gemini 4 Neon default (`v2.34.0`/`v1.5.12`–`v1.5.26`), Hydrogen in `SDK v0.1.24` |
| **State Storage** | `~/.gemini/` | CLI `~/.gemini/antigravity-cli/conversations` (unlimited by default, `v1.5.15`; `brain/` `CortexRunState`); IDE `~/.gemini/antigravity/brain/` (SQLite `.db`) |
| **Flags (`v1.5.26`)** | `-p`, `--model` | `--effort (low\|medium\|high\|xhigh\|max)`, `--mode (accept-edits, auto, plan)`, `--input-format (text, stream-json)`, `--output-format (text, json, stream-json)`, `--project`, `--new-project`, `-r`/`--resume` (aliases for `--conversation`, `v1.5.16`), `--remote-agent`, `--remote-control`, `--sandbox`, `--settings`, `--json-schema`, `--print-timeout`, `--dangerously-skip-permissions` |
| **Subcommands (`v1.5.26`)** | `run` | `acp`, `agent`/`agents`, `changelog`, `help`, `install`, `mcp`, `mic-serve`, `models`, `plugin`/`plugins`, `remote-control`, `update`, `usage` (`v1.5.22`), `conversations` (`list`, `clean`, `compact`, `v1.5.19`–`v1.5.20`) |
| **Auth & Billing** | Manual `.env` key | SSH OAuth + OTP; `agy acp --login` (`v1.5.0`); GCP Billing (Subscription vs PAYG, `v1.4.11`); `AGY_ADC_AUTH`; `"modelProvider": "gemini"` + `GEMINI_API_KEY` |

## Operating Modes

| Mode | Trigger | Use Cases |
|---|---|---|
| **Interactive TUI** | `agy` | 70% lower-bandwidth scrollback streaming (`v1.4.10+`), click-to-expand (`v1.5.8+`), `update_steps` live step checklist (`v1.5.16`), `Esc Esc` transcript mode + `r` chat-only rewind (`v1.5.19`), `/theme` + adaptive color scheme (`v1.5.23–v1.5.25`), `AGY_CLI_GRAPHICS` (`v1.5.25`; replaces removed `CLI_GRAPHICS`) |
| **ACP Server** | `agy acp [--login]` | Stdio ACP server offering all account models, `default`/`accept-edits`/`plan`/`auto` modes (`v1.5.0–v1.5.13`), hides other apps' sessions (`-32002`, `v1.5.20`), **`session/fork`** (`v1.5.23`), **`autoReview`** metadata (`v1.5.25`), and **single-process HTTP MCP (`mcpCapabilities.http`) + lazy MCP tool loading by default** via `call_mcp_tool` (`v1.5.26`) |
| **Remote Agent** | `agy --remote-agent [--project <id\|name>]` | Remote sessions (code `2` exit on `GEMINI_API_KEY` (`v1.5.12`), consolidated in `v1.5.26` to `proceed-in-sandbox` & `always-proceed` retiring `request review`; `/credentials` `/creds` & remote search `v1.5.26`; `!` bash mode `v1.5.23`; `/voice` dictation `v1.5.24`; `setup.sh` project scripts `v1.5.25`) |
| **Auto Mode (Default)** | `agy` / `--mode auto` | Default Agent Mode since `v1.5.7` (`strict` Tool Permission still asks on file edits); App `v2.39.0` consolidates `Default` + `Request Review` into `Request Review`; allows outside-workspace reads (`v1.5.14`) and safe edits in other VCS repos or non-replacing additions (`v1.5.16`/`v2.36.0`); `v1.5.24` enforces sensitive path protections (`.env`, `.git`, `~/.gemini`) across non-strict modes |
| **Headless Mode** | `agy -p <prompt> [--print-timeout <dur>]` | Starts in `Auto` (`v1.5.7`); waits for background tasks (timeout code `3` + `AGY_ERROR`, `v1.5.0+`; 30s cap `v1.5.5`; unknown `--conversation` exits non-zero `v1.5.20`); standalone `agy usage [--json\|--output-format]` (`v1.5.22`) |
| **Swarm & Workflow** | `/swarm` / `run_workflow` | Message-board swarm (`v1.5.5–v1.5.25`, `read_board` 10 KB cap fix `v1.5.21`, placeholder mention guard `v1.5.25`) or bundled-Python `run_workflow` (trailing `return` `v1.5.14`, read-only `agent().conversation_id` `v1.5.26`) |
| **Async Subagent** | `/agent` or `/goal` | Large refactors (forked conversations cancel inherited `/goal` in `v1.4.8+`; built-in `browser` agent is subagent only, `v1.5.1`) |

### Key Slash Commands, CLI Utilities & Shortcuts

| Command / Key | Behavior |
|---|---|
| `agy usage` & `agy conversations` | `agy usage` (`v1.5.22`) checks quota without starting a session (`--json`, `--output-format`); `agy conversations` `list`/`clean`/`compact` (`v1.5.19`–`v1.5.20`) |
| `/credentials` (`/creds`) & `/theme` | `/credentials` manages `--remote-agent` cloud secrets without transcript leakage (`v1.5.26`); `/theme` live-previews color schemes + `adaptive` mode (`v1.5.23–v1.5.25`) |
| `/swarm` & `/swarm board` (`Alt+S`) | `/swarm board` shows a live `Overview` section on terminals at least 28 rows tall (`Overview · N of M tasks done`, blocked count, and up to six workstream threads, `v1.5.14`), `v1.5.6` bee visuals, placeholder mention validation (`v1.5.25`) |
| `/thinking [on\|off]` | Saved as `"showThinking"` in `settings.json` (off by default); streams the model's full thinking live in the transcript and keeps finished thoughts expanded without pressing `Ctrl+O` (`v1.5.14`) |
| `/btw <question>` | Side question retaining persona; calls auto-allowed read/search tools with `Called N tools` summary (`agy v1.5.0+`), no 5m0s timeout (`v1.5.8`), multi-turn `Side Question` tabs (`v2.32.2`) |
| `/projects` & `/compact` | Local multi-folder registry (`agy v1.5.0+`); `/compact` retains parent's 10 most recent messages in subagent summaries (`v1.4.10+`); `AGY_CLI_AUTO_COMPACT_OVERRIDE` sets CLI auto-compaction threshold (`v1.5.15`, CLI-only; compacts history, does not hard-block a single oversized read) |
| `/diff` (`[` / `]`) | Commit Tree (`v1.3.6–v1.5.0`); mouse support in `/diff` & `f` edit prompts (`v1.5.21`); Jump to previous/next turn in `/diff` Per Turn or previous/next shelf in `/plugin` Discover (`v1.4.8–v1.4.11`) |
| `/model <id>` | Neon (`v1.5.12`–`v1.5.13`), Hydrogen (`v1.5.8`), Carbon (`v1.5.5`/`v1.5.8`), Orchestrator (`Planner`/`Executor`/`Effort` under `"orchestrator"` `v1.5.14`, default `high` `v1.5.15`, single-agent collapse when equal `v1.5.17`), Argon (`Orchestrator` / API), 3.8 Flash (API), Claude Opus/Sonnet 5.5 (OAuth & `AGY_ADC_AUTH`) |
| `/plugin <cmd>` (`Ctrl+E`) | Marketplace Discover shelves (`Ctrl+E`, `[` / `]`), partner MCP sign-in, `AGY_ADC_AUTH` support (`agy v1.4.9–v1.5.1`); Expand or collapse the Marketplace shelf under cursor (`v1.4.11+`) |
| `/learn`, `/goal`, `/grill-me` | `/learn` checks documented rule size limits before appending (`v1.5.8`, `v2.33.0`); `/goal` autonomous mode; `/grill-me` reverse interview |
| `Esc Esc` / `r` / `Ctrl+K` / `a` / `Ctrl+J` / `k` | `Esc Esc` enters transcript mode (`/` search, `[`/`]` jump, `r` chat-only rewind, `v1.5.19`); `Ctrl+K`/`a` `has a question` picker (`v1.3.6`); `Blocked · <Tool>` (`v1.5.1`); teleport (`Ctrl+J`), kill (`k`), `--remote-agent` toggle (`Shift+Tab`, `v1.5.10–v1.5.14`) |

### Headless stream-json & JSON Output Protocol

```bash
agy --input-format stream-json --output-format stream-json
```
- **STDIN & Event Sequence**: `-p` ignored when `--input-format stream-json` is set; emits `init` $\rightarrow$ `step_update` $\rightarrow$ `result` in lock-step (never inject slash commands).
- **`finished_reason` Reporting (`v1.4.11+`)**: Both `--output-format json` and `--output-format stream-json` report `finished_reason` (`"print_timeout"`, `"interrupted"`, or `"error"`) on early exit, and report `status` `SUCCESS` after retried model requests (`v1.5.13`).

## Lifecycle Hook Taxonomy (`hooks.json` & SDK Callbacks)

### 1. Declarative `hooks.json` 6-Event Contract (IDE & CLI Runtime)
Configured in `.agents/hooks.json` or `<plugin_dir>/hooks.json`. Handlers run synchronously (`sh -c` terminating process group on timeout/cancel in `v1.5.14`; `cmd /c` passing double-quoted commands as written in `v1.5.8`/`v2.33.0`) and exchange **camelCase** `protojson` (`conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath`, `modelName`, `lastUserInput`, plus `hookEventName`, `cwd`, and `toolCall.id` added in `v1.5.4`; `rootConversationId` added in `v1.5.22`) over `stdin`/`stdout` (plugin hook commands receive `PLUGIN_ROOT` and `PLUGIN_DATA` env vars (`v1.5.3`)). **Fail-Open Rule (`agy v1.5.25` / App `v2.39.0`)**: Execution errors in user/workspace `hooks.json` (non-zero exit, missing binary, timeout, invalid JSON, unrecognized `decision`) log and **fail open**; safety gates MUST exit `0` with `{"decision": "deny"}`:

| Event | Structure | Key `stdout` Return Contract |
|---|---|---|
| `SessionStart` | Flat `[handler]` | `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}` |
| `PreInvocation` | Flat `[handler]` | `{"injectSteps": [{"errorMessage": {"userMessage": "..."}}], "terminationBehavior": "terminate"}` (`v1.4.11+`) |
| `PreToolUse` | Grouped `{matcher, hooks}` | `{"decision": "allow" \| "auto_approve" \| "deny" \| "ask" \| "force_ask" \| "deny_unless_prior_grant", "reason": "...", "permissionOverrides": [...], "overwrite": {...}}` (supports `> 2^53` ints & `null` in `v1.5.25`) |
| `PostToolUse` | Grouped `{matcher, hooks}` | `{}` or (App `hooks.md` + CLI `v1.5.21`) `{"overwriteResult": "..."}` (`str`) to replace or redact tool output before the model sees it, plus Agent Plugins `additional_context`; stdin includes `"error"`, `toolCall.id`, & `result` (`v1.5.22`) |
| `PostInvocation` | Flat `[handler]` | `{"injectSteps": [...], "terminationBehavior": "force_continue" \| "terminate"}` |
| `Stop` | Flat `[handler]` | `{"decision": "continue", "reason": "..."}` (stdin provides `terminationReason`, `fullyIdle`, and `continuationActive` which is `true` while working on an earlier `Stop` hook continuation to avoid looping, `v1.5.6` / `hooks.md`) |

### 2. Python SDK 9-Hook Callback Taxonomy
9 hooks (`Inspect`, `Decide`, `Transform`): `on_session_start`, `on_session_end`, `pre_turn`, `post_turn`, `pre_tool_call_decide`, `post_tool_call`, `on_tool_error`, `on_interaction`, `on_compaction`. Details: [hook-taxonomy.md](references/hook-taxonomy.md).

## Extensibility, Plugins, MCP Apps & Standalone Skills

### Standalone Skill Discovery & 5-Primitive Plugin Marketplace Bundles
Standalone skills load from `.agents/skills/<skill>/SKILL.md`, `~/.gemini/skills/<skill>/SKILL.md`, `~/.agents/skills` (cross-tool user-global discovery with `~/.gemini` taking precedence on name collisions, `v1.5.16`/`v2.36.0`), or `~/.gemini/antigravity-cli/skills/<skill>/SKILL.md`; versioned `<package>/<version>/SKILL.md` directories load only one version (`stable` or highest SemVer, `v1.5.21`), and repository-relative paths in singular `.agent/` customization manifests resolve from repository root (`v1.5.21`). An Antigravity plugin (`plugin.json` / `Plugin.json`, UTF-8 BOM in `v1.5.11`/`v2.34.0`) packages **5 extensibility primitives**:
1. **Skills** (`skills/<skill>/SKILL.md`): Progressive disclosure (skills without `name` take folder name, `v1.5.10`/`v2.34.0`).
2. **MCP Servers & MCP Apps** (`mcp_config.json`): Stdio or Streamable HTTP `/mcp`. Supports partner MCP OAuth Connect screens on install (`v1.5.0+`), `"optional": true` free-tier API keys in `auth.json` (`v1.4.12+`), and **MCP Apps** (`SEP-1865` / `com.google.antigravity/ui` across inline, `aux_pane`, `global`, and `file` viewer surfaces).
3. **Rules** (`rules/AGENTS.md` or `rules/*.md`): Plugin rules can remain active whenever the plugin is enabled or load dynamically when the agent determines they are relevant.
4. **Hooks** (`hooks.json`): Root `<plugin_dir>/hooks.json` for native plugins (`hooks/hooks.json` converted on `agy plugin import`, `v1.5.5`).
5. **Custom Agents** (`agents/<agent>.md` / `agents.json`): Selectable as primary agents or subagents (subagents whose custom agent name contains a colon run as of `v1.4.8`; `sidecar.json` templates support `${HOME}` in `workspaceUris` and `accessGrants` as of `v1.5.0`).

### Plugin Marketplace, Admin Controls & Validation
- **12 Launch Partners** ([launch post](references/source-plugin-marketplace-launch-2026-11-05.md)): Atlassian, Canva, CrowdStrike, Databricks, Datadog, Dropbox, Figma, monday.com, Ping Identity, SentinelOne, Stripe, Unity. Docs: `https://antigravity.google/docs/plugins` · Marketplace: `https://antigravity.google/docs/marketplace`.
- **11 Allowed `plugin.json` Fields**: `name`, `description`, `logo`, `suggestedPrompts`, `displayName`, `version`, `author`, `homepage`, `repository`, `disabled`, `category` accepted in `plugin.json` (`v1.5.3`).
- **Managed Admin `pluginControls` (`v1.5.8–v1.5.16`) & `admin_settings.json` (`v2.33.0`)**: `pluginsDisabled` stops all plugins from loading (and stops running plugin MCP servers immediately when turned off mid-session, `v1.5.10`) and blocks installing/enabling; `marketplaceDisabled` turns off the marketplace while keeping installed plugins working (`v1.5.9`). In `v1.5.16`/`v2.36.0`, `pluginControls.pluginsDisabled` keeps built-in plugins enabled while still blocking installed, workspace, and marketplace plugins.
- **CLI Lifecycle Commands & Validation Syntax**:
  ```bash
  agy plugin validate ./<plugin-name> [--strict] # Folder, .zip, https://, or GitHub URL (v1.5.11)
  agy plugin install ./<plugin-name>             # Local or <plugin>@<marketplace> (v1.5.14)
  agy plugin list                                # Verify plugins (alias: agy plugins)
  agy plugin import claude                       # Imports Claude Code plugins, remote HTTP MCPs & var expansion (v1.4.11+)
  ```
  *Caveats*: `agy plugin validate` warns on non-kebab-case `name` (`--strict` fail), warns when a plugin hook command uses `${PLUGIN_ROOT}` or `$PLUGIN_ROOT` and suggests a relative path instead (failing only with `--strict`, `v1.5.6`), accepts `.zip` files, `https://` links, and GitHub URLs (`https://github.com/<owner>/<repo>/tree/<branch>/<path>`, `v1.5.11`), supports **Agent Plugins 1.1.0** (`mcp.json`, portable `hooks.json` incl. `UserPromptSubmit`, `v1.5.23`), checks `mcp_<plugin>_<server>_` tool-name prefixes against the **64-character** limit (`v1.5.25`), warns on invalid `logo` paths that sit in a folder the marketplace bundle leaves out such as `.github/`, or are URLs, with the same checks for context provider `iconUri` values (`v1.4.9`), and checks `author`/`homepage`/`repository` (`v1.4.8`); `agy plugin install` names each installed component (omitting absent types) and prints the destination folder with `(replaced existing installation)` on overwrite (`v1.4.8`), and auto-upgrades of a plugin under a renamed folder update the existing folder in place (`v1.5.0`). `v1.5.14` fixed Agent Plugins `$schema` manifests, and `v1.5.18`/`v2.36.0` fixed Windows cross-drive plugin loading. Local `agy 1.0.2` fails `validate --strict <dir>` with `missing plugin.json: GetFileAttributesEx --strict\plugin.json`, and reports `hooks : skipped (not found)` for `k3-governance`; upgraded `agy 1.5.3` passes `agy plugin validate --strict` on `k3-governance` (`skills 1 · agents 0 · rules 1 · hooks 8`, `✔ Validation passed`).

## Operational Hardening, Sandboxing & SDK (`v0.1.24`)

See [migration-playbook.md](references/migration-playbook.md) (`agy plugin import gemini`, consumer cutoff June 18, 2026) & [adk-architecture-map.md](references/adk-architecture-map.md). Built-in `Orchestrator` pairs `Neon`/`Carbon (High)` planning with `Hydrogen` execution; pass `Model="pro"` or set `model: "pro"` in `.agents/agents/<name>.md` to override `invoke_subagent`'s `"inherit"` default. Checked by `.agents/scripts/verify_claims.py`:
- **Tool Errors & Turn Recovery**: failed tool calls reach the agent as errors so it can recover (`v1.4.8`); unmatched tool calls and results are left out of the request (`v1.4.9`), outdated thinking blocks are dropped instead of rejected (`v1.4.9`), and model responses that error out, are canceled, or are cut off partway through no longer run partial tool calls or resend that broken attempt on retry (`v1.5.14`).
- **ACP Sessions**: each session keeps its own model and thinking level (`v1.5.0`); cancelling a prompt no longer stops the next one, `session/update` notifications no longer arrive after the `session/prompt` reply (`v1.5.1`), permission requests and question forms close when answered elsewhere or their prompt ends (`v1.5.1`); project-folder CWD & unsaved editor buffers (`v1.5.13`); hides other apps' sessions (`-32002`, `v1.5.20`).
- **Browser Subagent**: Chrome DevTools MCP 1.11+ (`v1.4.9`), isolated browser contexts (`v1.4.10`), runs only as a subagent (`v1.5.1`), `.mp4` recordings (`v1.5.9`).
- **Sandbox OAuth Stand-In Protection (`v1.5.1`)**: Real plugin OAuth tokens replace stand-in tokens **only** in a request's `Authorization` header; custom HTTP MCP headers are sent only to the configured server's own origin on redirect (`v1.5.9`, `v2.33.0`); `execute_url` separates approvals per sensitive Google origin (`mail`, `docs`, `drive`, `accounts`, `console.cloud.google.com`; `v1.4.9`).
- **Always-Allow, `file:///` URIs, Windows UNC & Images**: always-allow rules for multi-line commands take effect (`v1.4.9`), Windows `always-allow` rules require an exact match when the shell is `cmd`, `cmd.exe`, `powershell.exe`, or `pwsh.exe` (`v1.5.8`), on Windows network (UNC), device, and NT object paths in workspace permission rules, `@` file mentions, plugins, `sidecars.json`, and custom agents are rejected without being accessed (`v1.5.14`), and `file:///` URIs resolve to the real file before permissions are checked (`v1.5.18`); corrupt images report an error naming where the real image header starts instead of failing later requests with `INVALID_MEDIA` (`v1.4.9`).
- **Command Drain & Windows (`v1.5.1–v1.5.26`)**: background exit drain finishes in at most ~1s (was 5s) (`v1.5.1`); Windows commands run Python with `PYTHONUTF8=1` (unless already set) and UTF-8 PowerShell output, file edits match CRLF or LF, and stdio MCP servers no longer leave child processes running that could lock plugin folders during upgrades (`v1.5.1`), missing stdio MCP commands report e.g. `"uvx" is not installed or not on PATH, install it or set "command" to its full path` (`v1.5.0`), file appends preserve CRLF (`v1.5.10`), UTF-8 BOM + quoted hook commands work (`v1.5.8–v1.5.11`), and `v1.5.22` adds atomic multi-edit `edit_file` + PowerShell 5.1 support.
- **Sidecars, Worktrees, `/teamwork`, Rules & Memory**: sidecar runs no longer each leave a background task running (`v1.4.8`); a sidecar argument named `HOME` takes precedence over built-in `${HOME}` (`v1.5.0`); returns ~100 MB of startup memory to the OS 15 seconds after the UI opens (`v1.4.10`); worktrees carry uncommitted changes (`v1.5.5`); `/teamwork` stores run state under the CLI's app data directory instead of `.agents/teamwork/` (`v1.5.5`); `/fork` points to large original `scratch/` folders instead of copying (`v1.5.12`); standalone `AGENTS.md`/`GEMINI.md` read YAML `description`/`summary` frontmatter (`v1.5.23`) and global rules evict before workspace rules over budget (`v1.5.24`).
- **GEMINI_API_KEY Subagents & Retries (`v1.5.0`)**: `pro` and `flash` subagents on a `GEMINI_API_KEY` connection run Gemini 4 Argon and Gemini 3.8 Flash instead of models two generations older; 429/5xx retries honor `Retry-After` up to 4m (`v1.5.10`) while `v1.5.26` restored the default model stream idle timeout from 10m back to **5 minutes** behind 6-minute corporate proxies.
- **OS Sandboxing (`--sandbox`) & VCS Fail-Fast**: `GIT_EDITOR`/`HGEDITOR`/`JJ_EDITOR=false` fail fast on interactive editors (`v1.3.5`); `--dangerously-skip-permissions` blocks commands on the system command denylist (`v1.5.2`); `PreToolUse` `auto_approve` or wildcard `command(*)` rules cannot bypass admin-enforced review (`v1.5.7`). The terminal sandbox blocks reading `~/.config` (`XDG_CONFIG_HOME`), Windows `AppData\Roaming`, and `~/.git-credentials` by default while keeping Git, Go, npm, and Python settings readable (`v1.5.10`), and normalizes `%2F`, backslashes, and `..` in network proxy URL paths (`v1.5.8`). Graphics override uses `AGY_CLI_GRAPHICS` (`v1.5.25`; `CLI_GRAPHICS` no longer read).
- **SDK `v0.1.24` Mitigations**: Fixes `#279` (cancel subprocess teardown -> `AntigravityExecutionError`), `#267` (`LiteRTAgentConfig` thought streaming, `Gemma 4 26B` vision, KV prefix cache), and `ToolCall.canonical_path` (resolves `.` and `..` segments for `file://` URIs and paths; `DEFAULT_MODEL = "gemini-4-hydrogen"` (`EXTRA_HIGH -> "xhigh"`)). Ongoing mitigations: `#217`/`#151`/`#63` (enforce policies in `@hooks.pre_tool_call_decide` + `--sandbox`; `v0.1.24` scopes `compaction_indices` & `get_last_structured_output()` to `depth == 0`) and `#65`/`#62`/`#223` (buffer incomplete SSE chunks, unique `uuid.uuid4()` session IDs, 30s MCP call timeouts).

## Known Pitfalls & Related Skills

- **Pitfalls**: Isolate IDE (`~/.gemini/GEMINI.md`) vs CLI (`antigravity-cli/RULES.md`); refresh Windows `Path`; use `patch_agy_va39.py` on Termux ARM64 (`v1.5.13` fixes `agy update` `/apex/com.android.runtime/bin` error); rewrite `faccessat2` to `faccessat` on older kernels.
- **Related Skills**: `adk-python`, `gemini-api-integration`, `firebase`, `powershell-windows`. Reflects App `v2.39.0`, `agy v1.5.26`, SDK `v0.1.24`, and IDE `v2.10.0` (Dec 2026).
