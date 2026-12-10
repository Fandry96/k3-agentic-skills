---
name: grilling
description: "Stress-tests plans by interviewing across topological design-tree frontiers via ask_question rounds with recommended defaults."
disable-model-invocation: true
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Deliver each round as **one `ask_question` call** containing every frontier question:

- One entry per frontier question; the question text carries the title and any context the user needs.
- 2–5 options per question, phrased as the user's answer. Put your recommended answer **first**, prefixed `(Recommended)`.
- Never add an "Other" option; the modal always provides a write-in. For open-ended decisions, offer 2–4 plausible answers and rely on the write-in.
- Use `is_multi_select` only when the choices are not mutually exclusive.
- If `ask_question` is unavailable in the current harness, fall back to numbered markdown: `❓ **Q1** - **<title>**: <body>` followed by `➡️ <recommended answer>`.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
