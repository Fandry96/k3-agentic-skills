---
name: verification-before-completion
description: "Runs fresh build, test, and lint gates and inspects exit codes and anti-tautology seams before claiming completion."
risk: unknown
source: community
date_added: "2026-02-27"
---

# Verification Before Completion

## Overview

Claiming work is complete without verification is dishonesty, not efficiency.

**Core principle:** Evidence before claims, always.

**Violating the letter of this rule is violating the spirit of this rule.**

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying
```

## Common Failures

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Regression test works | Red-green cycle verified | Test passes once |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |

## Red Flags - STOP

- Using "should", "probably", "seems to"
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!", etc.)
- About to commit/push/PR without verification
- Trusting agent success reports
- Relying on partial verification
- Thinking "just this once"
- Tired and wanting work over
- **ANY wording implying success without having run verification**

## Rationalization Prevention

| Excuse | Reality |
|--------|---------|
| "Should work now" | RUN the verification |
| "I'm confident" | Confidence ≠ evidence |
| "Just this once" | No exceptions |
| "Linter passed" | Linter ≠ compiler |
| "Agent said success" | Verify independently |
| "I'm tired" | Exhaustion ≠ excuse |
| "Partial check is enough" | Partial proves nothing |
| "Different words so rule doesn't apply" | Spirit over letter |

## Key Patterns

**Tests:**
```
✅ [Run test command] [See: 34/34 pass] "All tests pass"
❌ "Should pass now" / "Looks correct"
```

**Regression tests (TDD Red-Green):**
```
✅ Write → Run (pass) → Revert fix → Run (MUST FAIL) → Restore → Run (pass)
❌ "I've written a regression test" (without red-green verification)
```

**Build:**
```
✅ [Run build] [See: exit 0] "Build passes"
❌ "Linter passed" (linter doesn't check compilation)
```

**Requirements:**
```
✅ Re-read plan → Create checklist → Verify each → Report gaps or completion
❌ "Tests pass, phase complete"
```

**Agent delegation:**
```
✅ Agent reports success → Check VCS diff → Verify changes → Report actual state
❌ Trust agent report
```

## Why This Matters

From 24 failure memories:
- your human partner said "I don't believe you" - trust broken
- Undefined functions shipped - would crash
- Missing requirements shipped - incomplete features
- Time wasted on false completion → redirect → rework
- Violates: "Honesty is a core value. If you lie, you'll be replaced."

## When To Apply

**ALWAYS before:**
- ANY variation of success/completion claims
- ANY expression of satisfaction
- ANY positive statement about work state
- Committing, PR creation, task completion
- Moving to next task
- Delegating to agents

**Rule applies to:**
- Exact phrases
- Paraphrases and synonyms
- Implications of success
- ANY communication suggesting completion/correctness

## The Bottom Line

**No shortcuts for verification.**

Run the command. Read the output. THEN claim the result.

This is non-negotiable.

## When to Use
This skill is applicable to execute the workflow or actions described in the overview.

---

## Test Integrity: Pre-Agreed Seams & Anti-Tautology Verification Gate

Running a test suite only proves correctness if the tests themselves possess integrity. Before claiming verification, test assertions must pass two architectural gates:

---

### 1. Pre-Agreed Test Seams

A **seam** is a public boundary where system behavior can be observed without reaching into internal state or private methods.

- **Mandate**: Tests must execute at pre-agreed public seams (API endpoints, public class methods, CLI commands).
- **Prohibition**: Never test internal private methods, mock internal collaborator functions, or assert on execution order. Tests coupled to implementation break during refactoring even when behavior is unchanged.
- **Check**: *"Does this test verify observable caller behavior through the public interface, and will it survive an internal rewrite?"*

---

### 2. Anti-Tautological Test Detection Heuristic

A test is **tautological** when its assertion recomputes the expected value using the same logic or formula as the code under test. Tautological tests pass by construction and can never catch bugs.

#### Tautology vs. Ground Truth Patterns

| Pattern | Tautological Anti-Pattern (REJECT) | Ground Truth Verification (ACCEPT) |
|---|---|---|
| **Arithmetic / Formula** | `expect(add(a, b)).toBe(a + b)` | `expect(add(2, 3)).toBe(5)` |
| **Data Transformation** | `expect(parse(str)).toEqual(myHelper(str))` | `expect(parse("raw")).toEqual({ valid: true })` |
| **Array Aggregation** | `expect(total(items)).toBe(items.reduce(...))` | `expect(total([{price:10},{price:5}])).toBe(15)` |
| **Snapshot Generation** | Snapshot generated from unverified output | Snapshot manually verified against external spec |
| **Database Query** | Asserting mock DB was called with query string | Asserting created entity is retrievable via public API |

#### Ground Truth Mandate:
Expected values must come from an **independent source of truth**:
1. Hardcoded literal constants from worked examples.
2. Verbatim values from the project specification or RFC.
3. Independently computed golden reference fixtures.

