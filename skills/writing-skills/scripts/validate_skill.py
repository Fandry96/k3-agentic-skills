#!/usr/bin/env python3
"""
K3 Governance & Skill Validator (Tier 4 Deterministic Check)
Stdlib-only linter for root AGENTS.md, modular rules (.agents/rules/*.md),
skills (SKILL.md), and custom agents (.agents/agents/*.md).

Usage:
  python validate_skill.py [PATH ...] [--strict] [--include-archived] [--quiet]
  Exit codes: 0 = clean | 1 = errors (or warnings with --strict) | 2 = usage error
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

ROOT_CAP_BYTES = 20_000
RULE_CAP_BYTES = 24_000
SKILL_CAP_BYTES = 24_000
DESC_CAP_CHARS = 1_024

VALID_TRIGGERS = {"always_on", "model_decision", "glob", "manual"}
CAMEL_TRIGGERS = {
    "alwaysOn": "always_on",
    "modelDecision": "model_decision",
}
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TOP_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")

LIVE_TOOLS = {
    "read_file", "edit_file", "write_file",
    "run_command", "manage_task",
    "invoke_subagent", "define_subagent", "manage_subagents", "send_message",
    "ask_question", "schedule", "search_web",
    "list_resources", "read_resource",
}
BANNED_TOOLS = {
    "call_mcp_tool", "view_file", "replace_file_content", "write_to_file",
    "multi_replace_file_content", "read_url_content",
    "grep_search", "list_dir", "find_by_name",
    "send_command_input", "Bash", "Read", "Edit", "Write", "Glob", "Grep",
}


@dataclass
class Finding:
    path: Path
    check: str
    severity: str
    message: str


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def _validate_yaml_scalar(key: str, raw_val: str) -> str | None:
    """Verify that a YAML scalar has no unescaped inner quotes or unquoted ': ' mapping colons."""
    if not raw_val or raw_val in (">", ">-", "|", "|-"):
        return None
    if raw_val.startswith("[") and raw_val.endswith("]"):
        return None
    if raw_val[0] == '"':
        escaped = False
        closed_at: int | None = None
        for idx in range(1, len(raw_val)):
            ch = raw_val[idx]
            if escaped:
                escaped = False
                continue
            if ch == "\\":
                escaped = True
                continue
            if ch == '"':
                closed_at = idx
                break
        if closed_at is None:
            return f"Unclosed double-quoted YAML scalar in '{key}'"
        trailing = raw_val[closed_at + 1 :].strip()
        if trailing and not trailing.startswith("#"):
            return (
                f"Unescaped inner double quote or trailing content after closing quote in '{key}': {trailing[:40]}"
            )
    elif raw_val[0] == "'":
        idx = 1
        closed_at = None
        while idx < len(raw_val):
            if raw_val[idx] == "'":
                if idx + 1 < len(raw_val) and raw_val[idx + 1] == "'":
                    idx += 2
                    continue
                closed_at = idx
                break
            idx += 1
        if closed_at is None:
            return f"Unclosed single-quoted YAML scalar in '{key}'"
        trailing = raw_val[closed_at + 1 :].strip()
        if trailing and not trailing.startswith("#"):
            return (
                f"Unescaped inner single quote or trailing content after closing quote in '{key}': {trailing[:40]}"
            )
    elif ": " in raw_val:
        return f"Unquoted YAML scalar in '{key}' contains ': ' mapping separator; wrap value in quotes"
    return None


def parse_frontmatter(raw: bytes) -> tuple[dict | None, str | None]:
    """Parse YAML frontmatter using stdlib only.
    Returns (data_dict, error_message). If no frontmatter is present, both are None
    unless a UTF-8 BOM precedes a frontmatter block."""
    if raw.startswith(b"\xef\xbb\xbf"):
        after_bom = raw[3:].lstrip(b"\r\n")
        if after_bom.startswith(b"---"):
            return None, "UTF-8 BOM precedes opening '---' YAML frontmatter delimiter"
        text = raw[3:].decode("utf-8", errors="replace")
    else:
        text = raw.decode("utf-8", errors="replace")

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, None

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "Unclosed YAML frontmatter (missing closing '---')"

    fm_lines = lines[1:end_idx]
    data: dict = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        m = TOP_KEY_RE.match(line)
        if not m:
            i += 1
            continue

        key, raw_val = m.group(1), m.group(2).strip()
        i += 1

        # Collect indented continuation lines
        block_lines: list[str] = []
        while i < len(fm_lines) and (fm_lines[i].startswith(" ") or fm_lines[i].startswith("\t") or not fm_lines[i].strip()):
            block_lines.append(fm_lines[i])
            i += 1

        if raw_val.startswith("[") and raw_val.endswith("]"):
            inner = raw_val[1:-1].strip()
            items = [_unquote(x) for x in inner.split(",") if x.strip()] if inner else []
            data[key] = items
        elif raw_val in ("", ">", ">-", "|", "|-"):
            non_empty = [b.strip() for b in block_lines if b.strip() and not b.strip().startswith("#")]
            if non_empty and all(b.startswith("- ") or b == "-" for b in non_empty):
                data[key] = [_unquote(b[1:].strip()) for b in non_empty if b[1:].strip()]
            else:
                data[key] = " ".join(non_empty)
        else:
            scalar_err = _validate_yaml_scalar(key, raw_val)
            if scalar_err is not None:
                return None, scalar_err
            data[key] = _unquote(raw_val)

    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            loaded = yaml.safe_load("\n".join(fm_lines))
            if loaded is not None and not isinstance(loaded, dict):
                return None, "YAML frontmatter must parse to a key-value mapping"
        except Exception as exc:
            first_line = str(exc).splitlines()[0] if str(exc) else "YAML parse error"
            return None, f"Invalid YAML frontmatter ({first_line})"

    return data, None


def check_root(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    raw = path.read_bytes()
    size = len(raw)
    if size > ROOT_CAP_BYTES:
        findings.append(
            Finding(path, "G1", "error", f"{size:,} bytes > {ROOT_CAP_BYTES:,} byte cap")
        )
    fm, err = parse_frontmatter(raw)
    if fm is not None or err is not None:
        findings.append(
            Finding(path, "G2", "error", "Root AGENTS.md must not contain YAML frontmatter")
        )
    return findings


def check_rule(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    raw = path.read_bytes()
    size = len(raw)
    if size > RULE_CAP_BYTES:
        findings.append(
            Finding(path, "R4", "error", f"{size:,} bytes > {RULE_CAP_BYTES:,} byte cap")
        )

    fm, err = parse_frontmatter(raw)
    if err is not None:
        findings.append(Finding(path, "R1", "error", err))
        return findings
    if fm is None:
        findings.append(
            Finding(path, "R1", "error", "Missing YAML frontmatter starting with '---'")
        )
        return findings

    trigger = fm.get("trigger")
    if not isinstance(trigger, str) or not trigger:
        findings.append(
            Finding(path, "R2", "error", "Missing required 'trigger' field in frontmatter")
        )
        return findings

    if trigger not in VALID_TRIGGERS:
        if trigger in CAMEL_TRIGGERS or any(ch.isupper() for ch in trigger):
            suggestion = CAMEL_TRIGGERS.get(trigger, trigger.lower())
            findings.append(
                Finding(
                    path,
                    "R2",
                    "error",
                    f"Invalid camelCase trigger '{trigger}'; use snake_case '{suggestion}'",
                )
            )
        else:
            findings.append(
                Finding(
                    path,
                    "R2",
                    "error",
                    f"Invalid trigger '{trigger}'; expected one of {sorted(VALID_TRIGGERS)}",
                )
            )
        return findings

    if trigger == "model_decision":
        desc = fm.get("description")
        if not isinstance(desc, str) or not desc.strip():
            findings.append(
                Finding(path, "R3", "error", "trigger 'model_decision' requires a non-empty 'description'")
            )
    elif trigger == "glob":
        globs = fm.get("globs")
        has_globs = (isinstance(globs, str) and bool(globs.strip())) or (
            isinstance(globs, list) and len(globs) > 0
        )
        if not has_globs:
            findings.append(
                Finding(path, "R3", "error", "trigger 'glob' requires a non-empty 'globs' field")
            )

    return findings


def check_rules_dir(rules_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    has_manifest = (rules_dir / "rules.json").exists() or (rules_dir.parent / "rules.json").exists()
    if not has_manifest and rules_dir.is_dir():
        for child in sorted(rules_dir.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and child.name != "__pycache__":
                findings.append(
                    Finding(
                        child,
                        "R5",
                        "error",
                        "Subdirectory under rules/ is ignored by flat scanner unless rules.json exists",
                    )
                )
    return findings


def check_skill(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    is_archived = "_archived" in path.parts
    raw = path.read_bytes()
    size = len(raw)
    if size > SKILL_CAP_BYTES:
        findings.append(
            Finding(path, "S4", "warning", f"{size:,} bytes > {SKILL_CAP_BYTES:,}")
        )

    fm, err = parse_frontmatter(raw)
    if err is not None or fm is None:
        findings.append(
            Finding(path, "S1", "error", err or "Missing YAML frontmatter with 'name' and 'description'")
        )
        return findings

    name = fm.get("name")
    desc = fm.get("description")
    if not isinstance(name, str) or not name.strip() or not isinstance(desc, str) or not desc.strip():
        findings.append(
            Finding(path, "S1", "error", "Frontmatter requires non-empty 'name' and 'description'")
        )
        return findings

    dir_name = path.parent.name
    s2_sev = "warning" if is_archived else "error"
    if not SKILL_NAME_RE.match(name):
        findings.append(
            Finding(path, "S2", s2_sev, f"Skill name '{name}' does not match ^[a-z0-9]+(-[a-z0-9]+)*$")
        )
    elif name != dir_name and dir_name != "skills":
        findings.append(
            Finding(path, "S2", s2_sev, f"Skill name '{name}' does not match directory '{dir_name}'")
        )

    if len(desc) > DESC_CAP_CHARS:
        findings.append(
            Finding(path, "S3", "warning", f"description length {len(desc)} > {DESC_CAP_CHARS} chars")
        )

    return findings


def check_agent(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    raw = path.read_bytes()
    fm, err = parse_frontmatter(raw)
    if err is not None:
        findings.append(Finding(path, "A0", "error", err))
        return findings
    if fm is None:
        return findings

    tools = fm.get("tools")
    if not tools:
        return findings
    if isinstance(tools, str):
        tools = [t.strip() for t in tools.split(",") if t.strip()]
    if not isinstance(tools, list):
        return findings

    for entry in tools:
        if not isinstance(entry, str) or not entry:
            continue
        if entry in BANNED_TOOLS:
            findings.append(
                Finding(path, "A1", "error", f"Banned legacy tool '{entry}' in tools:")
            )
        elif entry not in LIVE_TOOLS and "/" not in entry and "\\" not in entry:
            findings.append(
                Finding(path, "A2", "warning", f"Unknown non-path tool '{entry}' in tools:")
            )

    return findings


# hooks.json contract per builtin/skills/agy-customizations/docs/hooks.md (L15-L120)
HOOK_GROUPED_EVENTS = {"PreToolUse", "PostToolUse"}
HOOK_FLAT_EVENTS = {"SessionStart", "PreInvocation", "PostInvocation", "Stop"}
HOOK_ALL_EVENTS = HOOK_GROUPED_EVENTS | HOOK_FLAT_EVENTS
LEGACY_TO_CURRENT_TOOL = {
    "view_file": "read_file",
    "write_to_file": "write_file",
    "replace_file_content": "edit_file",
    "multi_replace_file_content": "edit_file",
}
_HOOK_SCRIPT_RE = re.compile(r"(?:^|\s)([^\s\"']+\.(?:py|ps1|sh|js|mjs|cmd|bat))(?:\s|$)", re.IGNORECASE)


def _check_hook_handler(path: Path, where: str, handler: object) -> list[Finding]:
    findings: list[Finding] = []
    if not isinstance(handler, dict):
        return [Finding(path, "H1", "error", f"{where}: handler must be an object")]
    if "hooks" in handler:
        findings.append(Finding(path, "H1", "error", f"{where}: flat event handler must not wrap a nested 'hooks' list"))
        return findings
    cmd = handler.get("command")
    if not isinstance(cmd, str) or not cmd.strip():
        findings.append(Finding(path, "H1", "error", f"{where}: handler missing non-empty 'command'"))
        return findings
    if "type" in handler and handler["type"] != "command":
        findings.append(Finding(path, "H1", "error", f"{where}: handler 'type' must be 'command'"))
    if "timeout" in handler and not isinstance(handler["timeout"], (int, float)):
        findings.append(Finding(path, "H1", "error", f"{where}: 'timeout' must be a number"))
    m = _HOOK_SCRIPT_RE.search(cmd)
    if m:
        script = Path(m.group(1))
        resolved = script if script.is_absolute() else (path.parent / script)
        if not resolved.exists():
            findings.append(Finding(path, "H2", "error", f"{where}: referenced script not found: {m.group(1)}"))
    return findings


def check_hooks_json(path: Path) -> list[Finding]:
    """Validate a hooks.json against the bundled hooks.md contract."""
    import json

    findings: list[Finding] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return [Finding(path, "H1", "error", f"Invalid JSON: {exc}")]
    if not isinstance(data, dict):
        return [Finding(path, "H1", "error", "Top level must be an object of named hooks")]

    for hook_name, spec in data.items():
        if hook_name in HOOK_ALL_EVENTS or hook_name == "hooks":
            findings.append(Finding(path, "H1", "error", f"Top-level key '{hook_name}' must be a hook name, not an event/wrapper"))
            continue
        if not isinstance(spec, dict):
            findings.append(Finding(path, "H1", "error", f"Hook '{hook_name}' must map to an object"))
            continue
        for key, value in spec.items():
            if key == "enabled":
                if not isinstance(value, bool):
                    findings.append(Finding(path, "H1", "error", f"Hook '{hook_name}': 'enabled' must be a boolean"))
                continue
            if key not in HOOK_ALL_EVENTS:
                findings.append(Finding(path, "H1", "error", f"Hook '{hook_name}': unknown event '{key}'"))
                continue
            if not isinstance(value, list):
                findings.append(Finding(path, "H1", "error", f"Hook '{hook_name}.{key}' must be a list"))
                continue
            for i, item in enumerate(value):
                where = f"{hook_name}.{key}[{i}]"
                if key in HOOK_FLAT_EVENTS:
                    findings.extend(_check_hook_handler(path, where, item))
                    continue
                if not isinstance(item, dict) or not isinstance(item.get("hooks"), list):
                    findings.append(Finding(path, "H1", "error", f"{where}: grouped event needs a 'matcher' + 'hooks' list"))
                    continue
                matcher = item.get("matcher", "")
                if not isinstance(matcher, str):
                    findings.append(Finding(path, "H1", "error", f"{where}: 'matcher' must be a string"))
                else:
                    if matcher not in ("", "*"):
                        try:
                            re.compile(matcher)
                        except re.error as exc:
                            findings.append(Finding(path, "H1", "error", f"{where}: invalid matcher regex: {exc}"))
                    tokens = set(matcher.split("|"))
                    for legacy, current in LEGACY_TO_CURRENT_TOOL.items():
                        if legacy in tokens and current not in tokens:
                            findings.append(Finding(path, "H3", "warning", f"{where}: matcher has legacy '{legacy}' without current '{current}'"))
                for j, handler in enumerate(item["hooks"]):
                    findings.extend(_check_hook_handler(path, f"{where}.hooks[{j}]", handler))
    return findings


def _default_scan_paths(root: Path = REPO_ROOT) -> list[Path]:
    candidates: list[Path] = [
        root / "AGENTS.md",
        root / ".agents" / "rules",
        root / ".agent" / "skills",
    ]
    plugins_dir = root / ".agents" / "plugins"
    if plugins_dir.is_dir():
        candidates.extend(sorted(plugins_dir.glob("*/skills")))
        candidates.extend(sorted(plugins_dir.glob("*/hooks.json")))
    candidates.append(root / ".agents" / "hooks.json")
    candidates.append(root / ".agents" / "agents")
    candidates.append(root / ".agent" / "agents")
    return [c for c in candidates if c.exists()]


def _validate_target(
    target: Path,
    include_archived: bool,
    findings: list[Finding],
    checked_files: set[Path],
    checked_rule_dirs: set[Path],
) -> None:
    if not target.exists():
        return

    if target.is_file():
        resolved = target.resolve()
        if resolved in checked_files:
            return
        if target.name == "hooks.json":
            checked_files.add(resolved)
            findings.extend(check_hooks_json(target))
            return
        if target.name == "SKILL.md":
            if "_archived" in target.parts and not include_archived:
                return
            checked_files.add(resolved)
            findings.extend(check_skill(target))
        elif target.name in ("AGENTS.md", "GEMINI.md") and "rules" not in target.parts:
            checked_files.add(resolved)
            findings.extend(check_root(target))
        elif "agents" in target.parts and target.suffix.lower() == ".md":
            checked_files.add(resolved)
            findings.extend(check_agent(target))
        elif "rules" in target.parts and target.suffix.lower() == ".md":
            # Also check parent rules dir for R5 if file is inside a nested subdir
            parts = list(target.parts)
            if "rules" in parts:
                r_idx = len(parts) - 1 - parts[::-1].index("rules")
                rules_dir = Path(*parts[: r_idx + 1])
                r_resolved = rules_dir.resolve()
                if r_resolved not in checked_rule_dirs:
                    checked_rule_dirs.add(r_resolved)
                    findings.extend(check_rules_dir(rules_dir))
            checked_files.add(resolved)
            findings.extend(check_rule(target))
        elif target.suffix.lower() == ".md":
            checked_files.add(resolved)
            findings.extend(check_rule(target))
        return

    # Directory handling
    if target.name == "rules":
        r_resolved = target.resolve()
        if r_resolved not in checked_rule_dirs:
            checked_rule_dirs.add(r_resolved)
            findings.extend(check_rules_dir(target))
        has_manifest = (target / "rules.json").exists() or (target.parent / "rules.json").exists()
        md_iter = sorted(target.rglob("*.md")) if has_manifest else sorted(target.glob("*.md"))
        for md in md_iter:
            resolved = md.resolve()
            if resolved not in checked_files:
                checked_files.add(resolved)
                findings.extend(check_rule(md))
        return

    if target.name == "agents":
        for md in sorted(target.glob("*.md")):
            resolved = md.resolve()
            if resolved not in checked_files:
                checked_files.add(resolved)
                findings.extend(check_agent(md))
        return

    if target.name == "skills" or (target / "SKILL.md").exists():
        for skill_md in sorted(target.rglob("SKILL.md")):
            if "_archived" in skill_md.parts and not include_archived:
                continue
            resolved = skill_md.resolve()
            if resolved not in checked_files:
                checked_files.add(resolved)
                findings.extend(check_skill(skill_md))
        return

    # Generic / workspace directory
    matched_sub = False
    if (target / "AGENTS.md").is_file():
        matched_sub = True
        _validate_target(target / "AGENTS.md", include_archived, findings, checked_files, checked_rule_dirs)

    for rel in (
        Path(".agents/rules"),
        Path(".agent/rules"),
        Path("rules"),
        Path(".agents/agents"),
        Path(".agent/agents"),
        Path("agents"),
        Path(".agent/skills"),
        Path(".agents/skills"),
        Path("skills"),
    ):
        sub = target / rel
        if sub.exists():
            matched_sub = True
            _validate_target(sub, include_archived, findings, checked_files, checked_rule_dirs)

    plugins_sub = target / ".agents" / "plugins"
    if plugins_sub.is_dir():
        for p in sorted(plugins_sub.glob("*/skills")):
            matched_sub = True
            _validate_target(p, include_archived, findings, checked_files, checked_rule_dirs)

    for skill_md in sorted(target.rglob("SKILL.md")):
        matched_sub = True
        _validate_target(skill_md, include_archived, findings, checked_files, checked_rule_dirs)

    if not matched_sub:
        for md in sorted(target.glob("*.md")):
            _validate_target(md, include_archived, findings, checked_files, checked_rule_dirs)


def validate(
    paths: list[Path] | None = None,
    include_archived: bool = False,
) -> list[Finding]:
    """Validate governance targets and return all findings."""
    findings, _ = _validate_with_stats(paths, include_archived)
    return findings


def _validate_with_stats(
    paths: list[Path] | None = None,
    include_archived: bool = False,
) -> tuple[list[Finding], int]:
    targets = [Path(p) for p in paths] if paths else _default_scan_paths(REPO_ROOT)
    findings: list[Finding] = []
    checked_files: set[Path] = set()
    checked_rule_dirs: set[Path] = set()

    for t in targets:
        _validate_target(t, include_archived, findings, checked_files, checked_rule_dirs)

    return findings, len(checked_files)


def _display_path(p: Path) -> str:
    try:
        return p.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validate_skill.py",
        description="Validate K3 governance rules, skills, agents, and root AGENTS.md.",
    )
    parser.add_argument("paths", nargs="*", help="Optional paths to validate")
    parser.add_argument("--strict", action="store_true", help="Promote warnings to errors (exit 1)")
    parser.add_argument("--include-archived", action="store_true", help="Include _archived/ skills")
    parser.add_argument("--quiet", action="store_true", help="Suppress warnings and summary on clean runs")

    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    target_paths: list[Path] | None = None
    if args.paths:
        target_paths = [Path(p) for p in args.paths]
        missing = [p for p in target_paths if not p.exists()]
        if missing:
            for m in missing:
                print(f"ERROR: path does not exist: {m}", file=sys.stderr)
            return 2

    findings, count = _validate_with_stats(target_paths, include_archived=args.include_archived)
    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]

    for f in findings:
        if args.quiet and f.severity == "warning" and not args.strict:
            continue
        sev = f.severity.upper()
        print(f"{sev:7s} {f.check:3s} {_display_path(f.path)}: {f.message}")

    if not args.quiet or errors or (args.strict and warnings):
        if findings and not (args.quiet and not errors and not args.strict):
            print("---")
        print(f"Scanned {count} files: {len(errors)} errors, {len(warnings)} warnings")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
