---
name: plan-writing
description: "Decomposes features and refactors into atomic {task-name}.md plans with blast-radius callers, verification commands, and Expand-Contract."
risk: unknown
source: community
date_added: "2026-02-27"
---

# Plan Writing

> Source: obra/superpowers

## Overview
This skill provides a framework for breaking down work into clear, actionable tasks with verification criteria.

## Task Breakdown Principles

### 1. Small, Focused Tasks
- Each task should take 2-5 minutes
- One clear outcome per task
- Independently verifiable

### 2. Clear Verification
- How do you know it's done?
- What can you check/test?
- What's the expected output?

### 3. Logical Ordering
- Dependencies identified
- Parallel work where possible
- Critical path highlighted
- **Phase X: Verification is always LAST**

### 4. Dynamic Naming in Project Root
- Plan files are saved as `{task-slug}.md` in the PROJECT ROOT
- Name derived from task (e.g., "add auth" → `auth-feature.md`)
- **NEVER** inside `.claude/`, `docs/`, or temp folders

## Planning Principles (NOT Templates!)

> 🔴 **NO fixed templates. Each plan is UNIQUE to the task.**

### Principle 1: Keep It SHORT

| ❌ Wrong | ✅ Right |
|----------|----------|
| 50 tasks with sub-sub-tasks | 5-10 clear tasks max |
| Every micro-step listed | Only actionable items |
| Verbose descriptions | One-line per task |

> **Rule:** If plan is longer than 1 page, it's too long. Simplify.

---

### Principle 2: Be SPECIFIC, Not Generic

| ❌ Wrong | ✅ Right |
|----------|----------|
| "Set up project" | "Run `npx create-next-app`" |
| "Add authentication" | "Install next-auth, create `/api/auth/[...nextauth].ts`" |
| "Style the UI" | "Add Tailwind classes to `Header.tsx`" |

> **Rule:** Each task should have a clear, verifiable outcome.

---

### Principle 3: Dynamic Content Based on Project Type

**For NEW PROJECT:**
- What tech stack? (decide first)
- What's the MVP? (minimal features)
- What's the file structure?

**For FEATURE ADDITION:**
- Which files are affected?
- What dependencies needed?
- How to verify it works?

**For BUG FIX:**
- What's the root cause?
- What file/line to change?
- How to test the fix?

---

### Principle 4: Scripts Are Project-Specific

> 🔴 **DO NOT copy-paste script commands. Choose based on project type.**

| Project Type | Relevant Scripts |
|--------------|------------------|
| Frontend/React | `ux_audit.py`, `accessibility_checker.py` |
| Backend/API | `api_validator.py`, `security_scan.py` |
| Mobile | `mobile_audit.py` |
| Database | `schema_validator.py` |
| Full-stack | Mix of above based on what you touched |

**Wrong:** Adding all scripts to every plan
**Right:** Only scripts relevant to THIS task

---

### Principle 5: Verification is Simple

| ❌ Wrong | ✅ Right |
|----------|----------|
| "Verify the component works correctly" | "Run `npm run dev`, click button, see toast" |
| "Test the API" | "curl localhost:3000/api/users returns 200" |
| "Check styles" | "Open browser, verify dark mode toggle works" |

---

## Plan Structure (Flexible, Not Fixed!)

```markdown
# [Task Name]

## Goal
One sentence: What are we building/fixing?

### Blast Radius & Downstream Callers (Mandatory for >= 2 files or god nodes)
| Modified File / Symbol | In-Degree | Key Downstream Callers | Verification Command |
| :--- | :--- | :--- | :--- |
| `path/to/modified_file.py` | 4 | `caller1.py`, `caller2.py` | `pytest tests/test_caller1.py` |

## Tasks
- [ ] Task 1: [Specific action] → Verify: [How to check]
- [ ] Task 2: [Specific action] → Verify: [How to check]
- [ ] Task 3: [Specific action] → Verify: [How to check]

## Done When
- [ ] [Main success criteria]

## Notes
[Any important considerations]
```

### Mandatory Section: Blast Radius & Downstream Callers

For any **multi-file plan (>= 2 files)** or any plan modifying a **high-connectivity file** (present in `graphify-out/god_nodes.json` with `in_degree >= 3`), plans MUST include a `### Blast Radius & Downstream Callers` table:

### Blast Radius & Downstream Callers

| Modified File / Symbol | In-Degree | Key Downstream Callers | Verification Command |
| :--- | :--- | :--- | :--- |
| `path/to/modified_file.py` | 4 | `caller1.py`, `caller2.py` | `pytest tests/test_caller1.py` |

**Trigger Conditions**:
- Plan touches $\ge 2$ files (multi-file plan), OR
- Plan touches any high-connectivity module present in `graphify-out/god_nodes.json` (`in_degree >= 3`).
- **Data Source**: Populate `In-Degree` and `Key Downstream Callers` using `graphify` (`god_nodes`, `get_neighbors`, `query_graph`) or `graphify-out/god_nodes.json`.
- **Verification Seam**: Every downstream caller listed MUST specify an explicit `Verification Command` (e.g., test command, targeted unit test, or lint check) to ensure no regressions occur across dependent modules.

---

## Best Practices (Quick Reference)

1. **Start with goal** - What are we building/fixing?
2. **Max 10 tasks** - If more, break into multiple plans
3. **Each task verifiable** - Clear "done" criteria
4. **Project-specific** - No copy-paste templates
5. **Update as you go** - Mark `[x]` when complete

---

## When to Use

- New project from scratch
- Adding a feature
- Fixing a bug (if complex)
- Refactoring multiple files

---

## Wide Refactors: The Expand-Contract Migration Protocol

While standard feature development favors vertical tracer-bullet slices, **wide refactors** are the critical exception.

A wide refactor is a mechanical change with a vast blast radius (renaming a ubiquitous database column, modifying a core type signature, changing a foundational API contract) where a single edit breaks dozens or hundreds of call sites across the entire codebase. A vertical slice cannot land cleanly because intermediate states break compilation and CI.

---

### The Three-Phase Sequence

```
Phase 1: EXPAND              Phase 2: MIGRATE (Batches)          Phase 3: CONTRACT
┌──────────────────────┐     ┌────────────────────────────┐     ┌──────────────────────┐
│ Add new interface    │ ──► │ Migrate callers batch-by-  │ ──► │ Delete old interface │
│ beside old interface │     │ batch (per module/package) │     │ once 0 callers remain│
│ (CI stays 100% green)│     │ (CI stays green per batch) │     │ (Clean final state)  │
└──────────────────────┘     └────────────────────────────┘     └──────────────────────┘
```

#### 1. Expand Phase (Zero Breakage)
- Introduce the new signature, column, or type **alongside** the existing one.
- Maintain a temporary translation or forwarding adapter.
- Zero existing callers are modified in this phase.
- **Verification**: CI passes with 100% green tests; new interface is proven with isolated tests.

#### 2. Migrate Phase (Partitioned Batches)
- Migrate callers in batches partitioned by directory, package, or subsystem.
- Each batch is a discrete, verifiable task:
  - Migrate Module A callers → Verify tests pass.
  - Migrate Module B callers → Verify tests pass.
- The build remains continuously green after every batch because the legacy interface still exists.

#### 3. Contract Phase (Deprecation & Removal)
- Gated until all caller batches are verified complete (0 references to legacy interface).
- Delete the legacy interface, deprecated adapter, or old database column.
- **Verification**: Full static analysis, compilation, and test suite confirm zero legacy remnants.

