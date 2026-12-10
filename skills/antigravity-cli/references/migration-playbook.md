# Migration Playbook — Legacy Gemini CLI → Antigravity CLI (`agy`)

> **Critical Deadline**: June 18, 2026 — Legacy endpoints lose API access
> **Last Updated**: 2026-05-27

## Pre-Migration Checklist

- [ ] Inventory all `gemini` CLI references in scripts, CI/CD, git hooks
- [ ] Verify `agy` binary is installed and on PATH
- [ ] Test OAuth flow (especially for headless/SSH environments)
- [ ] Back up `~/.gemini/` config directory

## Step 1: Install Antigravity CLI

### Windows (Recommended)
```powershell
# Install via official installer
winget install Google.AntigravityCLI

# If PATH not refreshed in current terminal:
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")

# Verify
agy --version
```

### macOS / Linux
```bash
curl -fsSL https://antigravity.dev/install.sh | bash
```

### Headless / SSH Environments
The binary prints a verification URL + OTP code. Complete the OAuth handshake on a local browser out-of-band:
```
agy auth login
# → "Visit https://accounts.google.com/... and enter code: XXXX-YYYY"
```

## Step 2: Import Legacy Configuration

```bash
agy plugin import gemini
```

This scans `~/.gemini/` and:
1. **Extension Conversion** — parses, namespaces, converts to Plugin format → `~/.gemini/antigravity-cli/plugins/`
2. **Schema Translation** — maps `settings.json` to schema-validated config
3. **Auth Handover** — transitions raw API keys → secure OAuth credentials

### Verify Import
```bash
agy inspect
```
Reports: active workspace, loaded context files, discovered skills, active hooks, connected MCP servers.

## Step 3: Fix Config Pollution (IDE ↔ CLI Collision)

### The Problem
Both Antigravity IDE and CLI read `~/.gemini/GEMINI.md`. If both are active, instructions bleed across surfaces → erratic model behavior.

### The Fix — Namespace Isolation

```
~/.gemini/
├── GEMINI.md                     # IDE-only (global rules)
├── antigravity/                  # IDE state
│   └── brain/<GUID>/
└── antigravity-cli/              # CLI-only
    ├── settings.json
    ├── RULES.md                  # CLI-specific rules (NEW)
    ├── skills/                   # CLI skills
    └── brain/<GUID>/             # CLI session state
```

> **K3 Strategy**: Our `AGENTS.md` per-project files are safe — they're project-scoped, not global. The collision only affects the global `~/.gemini/GEMINI.md`.

## Step 4: Update CI/CD Scripts

### Before (Legacy)
```bash
gemini --model gemini-pro-latest "Review this PR"
```

### After (Antigravity)
```bash
agy run --skill code-reviewer "Review this PR"
```

### Common Replacements

| Legacy Command | Antigravity Equivalent |
|---|---|
| `gemini "prompt"` | `agy run "prompt"` |
| `gemini --model X` | `agy run --model X` |
| `gemini-code-assist` | `agy` (IDE extension auto-migrates) |
| Custom extensions | `agy plugin import gemini` |

## Step 5: Verify Skills Discovery

```bash
# List all discovered skills
agy inspect | findstr /i "skills"

# Verify global skills
ls ~/.gemini/antigravity-cli/skills/

# Verify project-local skills
ls .agents/skills/
```

### Known Discrepancy
Docs claim `~/.gemini/antigravity/skills/` but CLI actually loads from:
- `~/.gemini/skills/` (legacy path, still works)
- `~/.gemini/antigravity-cli/skills/` (canonical)
- `.agents/skills/` (project-local)

## Step 6: Windows PATH Troubleshooting

If `agy` is not found after installation:

```powershell
# 1. Check if the installer updated the registry
[System.Environment]::GetEnvironmentVariable("Path","User") -split ";" | Select-String "agy"

# 2. Manually refresh current session
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")

# 3. Verify
Get-Command agy
```

The installer updates the Windows Registry (`HKCU\Environment\Path`) but does NOT broadcast `WM_SETTINGCHANGE` to refresh running terminals. A terminal restart is the simplest fix.

## Post-Migration Verification

```bash
# 1. CLI responds
agy --version

# 2. Config imported
agy inspect

# 3. Skills discovered
agy inspect | grep -i skill

# 4. Auth working (should not prompt for API key)
agy run "echo test"

# 5. No config pollution (check for erratic behavior)
# Run same prompt in IDE and CLI — outputs should be contextually independent
```

## Rollback Plan

If migration fails before June 18:
1. Legacy `gemini` CLI still works until cutoff
2. Restore `~/.gemini/` from backup
3. Remove `~/.gemini/antigravity-cli/` directory

After June 18: No rollback possible. Legacy endpoints are hard-blocked.

## Timeline

| Date | Event |
|---|---|
| **May 21, 2026** | GA — Antigravity 2.0 suite (CLI, Desktop, SDK) |
| **June 18, 2026** | **Hard cutoff** — legacy Gemini CLI endpoints blocked |
| **Post-June 18** | Access gated behind Antigravity tiers ($100/mo AI Ultra) |
