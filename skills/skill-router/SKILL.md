---
name: skill-router
description: "Funnels ambiguous requests with up to 3 questions to recommend 1 primary + up to 2 secondary @skill invocations from CATALOG.md."
risk: safe
source: self
---

# Skill Router

## When to Use

Use this skill when:
- The user says "I don't know where to start" or "which skill should I use"
- The user has a vague goal without a clear method
- The user asks "what should I use for..." or "I'm not sure how to approach this"
- The user is new to the skill library and needs guidance

## Goal

Help users who are unsure of what they want to do or which skill to use.
Interview them with a short structured conversation, then recommend the most
relevant skill(s) from the installed library — with a clear explanation of
why each skill fits and exactly how to invoke it.

---

## Instructions

### Step 1 — Acknowledge and open the interview

Respond warmly and tell the user you'll ask a few quick questions to find
the right skill for them. Do NOT suggest any skills yet.

Example opener:
> "No problem — let me ask you a few quick questions so I can point you to
> exactly the right skill."

---

### Step 2 — Ask the Funnel Questions (one at a time, in order)

Ask only what you need. If an earlier answer makes a later question
irrelevant, skip it.

**Q1 — What is the broad area of the task?**
Present these as numbered options:
1. Building / coding something (app, feature, component, script)
2. Fixing or debugging something that's broken
3. Security, pentesting, or vulnerability assessment
4. AI agents, LLMs, or automation pipelines
5. Marketing, SEO, content, or growth
6. DevOps, infrastructure, deployment, or git
7. Design, UI/UX, or creative output
8. Planning, strategy, or documentation
9. Something else (ask them to describe it)

**Q2 — How specific is the task?**
1. I have a clear spec / I know exactly what I want built
2. I have a rough idea but need help shaping it
3. I'm totally starting from scratch with no clear direction

**Q3 — What tech stack or domain is involved?** (only ask if relevant)
Examples: React / Next.js, Node.js, Python, AWS, Stripe, AI/LLM, no-code, etc.
If they say "not sure" or "any", that's fine — move on.

**Q4 — Do you want to work autonomously (agent does everything) or
collaboratively (you stay in the loop)?**
1. Fully autonomous — just go
2. Collaborative — I want to review/approve steps
3. Not sure yet

---

### Step 3 — Recommend skills (Two-Tier Discovery)

Before recommending from memory, check `CATALOG.md` or call `mrl_search_skills` / `mrl-indexer` so you match across **both**:
1. **Active Skills (`.agent/skills/<name>/SKILL.md`)** — pre-loaded in context; invoke directly with `@skill-name`.
2. **On-Demand Library (`skills/<name>/SKILL.md` or `_archived/<name>/SKILL.md`)** — indexed locally to preserve prompt/MCP budget; load directly with `read_file` when needed.

Based on their answers, recommend **1 primary skill** and up to **2 secondary
skills**. Structure your recommendation exactly like this:

**✅ Primary Skill: `@skill-name`** *(or `read_file .agent/skills/_archived/<name>/SKILL.md` for library skills)*
*Why:* [1–2 sentences explaining why this is the best fit for what they described]
*Invoke it like this:*
```
@skill-name [paste their goal here]
```
*(Or for On-Demand Library skills:)*
```
Read .agent/skills/_archived/<name>/SKILL.md and apply it to: [paste their goal here]
```

**🔁 Also consider:**
- `@skill-name-2` (or `_archived/<name-2>`) — [one sentence on when to layer this in]
- `@skill-name-3` (or `_archived/<name-3>`) — [one sentence on when to layer this in]

---

### Step 4 — Offer a ready-made prompt

After the recommendation, offer to write them a ready-to-use prompt they
can paste directly into Antigravity. Ask:

> "Want me to write the full prompt for you so you can just paste it in?"

If yes, compose a complete, specific prompt using the recommended skill and
everything you learned about their goal from the interview.

---

## Example Interaction

```
User: @skill-router I want to build something but I'm not sure where to start

Agent: No problem — let me ask a few quick questions.
       What is the broad area?
       (1) Building  (2) Debugging  (3) Security  (4) AI/LLM
       (5) Marketing  (6) DevOps  (7) Design  (8) Planning

User: 1 - building something

Agent: How specific is the task?
       (1) Clear spec  (2) Rough idea  (3) Starting from scratch

User: 2 - rough idea

Agent: What tech stack? (React, Node, Python, etc. — or "not sure")

User: Next.js

Agent: ✅ Primary Skill: @brainstorming
       Why: You have a rough idea that needs shaping before building.
       Brainstorming asks structured questions and produces a clear spec.

       @brainstorming help me design a [your app idea] using Next.js

       🔁 Also consider:
       - @plan-writing — once brainstorming produces a spec, break it into tasks
       - @nextjs-best-practices — App Router architecture once implementation starts

       Want me to write the full prompt for you?
```

---

## Skill Routing Reference (Verified Against CATALOG.md)

### Planning, strategy, and scoping
- Idea shaping: `@brainstorming`
- Implementation plan: `@plan-writing` → `@executing-plans` (or `_archived/subagent-driven-development`)
- Design stress-testing: `/grill-me` (`@grilling`)
- Multi-session DAG planning: `@wayfinder`
- Asynchronous stakeholder questions: `@to-questionnaire`
- Pre-execution risk check: `_archived/blind-spot-advisor`

### Frontend / UI / Visuals
- Design direction: `@frontend-design`
- React / Next.js: `@nextjs-best-practices`, `@react-best-practices`, `_archived/react-state-management`, `_archived/tailwind-design-system`
- UI de-slopping & prototyping: `_archived/avoid-ai-design`, `_archived/prototype`
- Browser & E2E testing: `_archived/browser-automation-pro`, `_archived/webapp-testing`
- Image generation & editing: `@nano-banana-3`
- Diagrams & docs: `_archived/mermaid-expert`, `_archived/documentation-templates`

### Backend, database, and cloud
- Python APIs & async: `@fastapi-pro`, `_archived/async-python-patterns`
- Databases & migrations: `@postgresql`, `_archived/database-migrations-sql-migrations`, `_archived/prisma-expert`, `_archived/sql-optimization-patterns`
- Hosting & Cloud: `@firebase`, `@gcp-cloud-run`
- Payments: `_archived/stripe-integration`
- TypeScript: `@typescript-pro`

### Debugging, review, security, and git
- Root-cause debugging: `@systematic-debugging`
- Diff bug & OWASP audit: `@find-bugs`
- 2-axis PR quality review: `@code-reviewer`
- Clean diff & verify: `@deslop` → `@verification-before-completion`
- Module seams & repo churn: `@codebase-design`, `@improve-codebase-architecture`
- Git workflow: `@git-pushing`, `@create-pr`, `@triage`
- Legacy rationale: `_archived/why`

### AI / LLM / RAG / Antigravity
- Antigravity CLI, hooks & plugins: `@antigravity-cli`, `@writing-for-agents`, `@writing-skills`
- Gemini 4 / 3.8 Flash SDK: `@gemini-api-integration`
- Google ADK Python: `@adk-python`
- Multi-agent topologies & parallel dispatch: `@multi-agent-patterns`, `@dispatching-parallel-agents`, `_archived/autonomous-agent-patterns`
- MCP servers: `@mcp-builder`
- Embeddings & RAG (`_archived/`): `_archived/gemini-embedding-2`, `_archived/hybrid-search-implementation`, `_archived/vector-database-engineer`, `_archived/vector-index-tuning`, `_archived/agent-memory-systems`
- Workspace lookup & web research: `@consult-indexes`, `@deep-research`, `_archived/search-specialist`

### SEO, Marketing, Legal, and Specialty (`_archived/`)
- SEO & copy: `_archived/copywriting`, `_archived/page-cro`, `_archived/seo-fundamentals`, `_archived/seo-content-planner`, `_archived/seo-meta-optimizer`, `_archived/seo-authority-builder`, `_archived/seo-cannibalization-detector`, `_archived/seo-snippet-hunter`, `_archived/seo-structure-architect`, `_archived/keyword-extractor`, `_archived/avoid-ai-writing`, `_archived/brand-email-voice`
- Legal & M&A: `_archived/delaware-corporate-law`, `_archived/deal-mechanics-math`, `_archived/legal-advisor`, `_archived/legal-ai-training`, `_archived/legal-irac-grader`, `_archived/legaltech-ecosystem`
- Minecraft / Education / Photo Export: `_archived/minecraft-bedrock-addon-dev`, `_archived/minecraft-bedrock-server-admin`, `_archived/minecraft-bot-qa`, `_archived/worksheet-to-interactive`, `_archived/takeout-social-export`

---

## Constraints

- Never recommend more than 1 primary skill and 2 secondary skills at a time.
- Check `CATALOG.md` or `k3-mrl-memory.mrl_search_skills` rather than guessing skill names.
- Always include the exact `@skill-name` (for Active skills) or `read_file skills/<name>/SKILL.md` path (for On-Demand Library skills).
- If the user's goal spans multiple categories, pick the most upstream skill (e.g. `@brainstorming` before `@plan-writing`).
- Do not overwhelm the user with the full skill list; recommend only what matches their answers.
- After recommending, always offer to write a ready-made prompt for them.

---

## Limitations

- Active skills load automatically when named (`@skill-name`), while `_archived/` library skills require opening via `read_file`.
- Recommends skills rather than automatically executing them without user confirmation.