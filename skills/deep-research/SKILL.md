---
name: deep-research
description: "Runs autonomous multi-step Gemini Deep Research via $0.00 live browser automation (Google AI Ultra) or paid GEMINI_API_KEY CLI fallback to generate cited reports."
risk: safe
source: "https://github.com/sanjay3290/ai-skills/tree/main/skills/deep-research"
date_added: "2026-02-27"
---

# Gemini Deep Research Skill

Run autonomous research tasks that plan, search, read, and synthesize information into comprehensive, cited reports.

## K3 Cost-Routing Mandate (Read First!)

> **IMPORTANT — Lead with Option 0 ($0.00 Live Browser Automation):**
> The Principal's Google AI Ultra subscription includes **unlimited $0.00 Deep Research in the browser (`gemini.google.com`)**, whereas the CLI runners below (`scripts/research.py` and `gemini-api agent run --agent deep-research-*`) authenticate with `GEMINI_API_KEY` and bill **$2–$5+ per run** in pay-as-you-go API tokens.
>
> **Default Workflow (Always Offer First):**
> 1. **Option 0 — Drive the Browser for the User ($0.00)**: Do NOT dump a prompt and make the user copy-paste it manually without offering to run it in the browser for them. Offer to open/drive their authenticated `gemini.google.com` tab directly via `chrome-devtools-mcp` (after checking `DevToolsActivePort` liveness per `GEMINI.md` Rule 4) or the `browser` subagent, select **Deep Research**, submit the prompt, click **Start research**, and harvest the finished report (or exported Google Doc via `gdocs`) automatically.
> 2. **Option 1 / 2 — Paid Headless API ($2–$5+ per task)**: Only run `scripts/research.py` or `gemini-api agent run --agent deep-research-max-preview-04-2026` when headless/CI execution is needed AND the user explicitly approves paid `GEMINI_API_KEY` spend.

## When to Use This Skill

Use this skill when:
- Performing hardware/software capability audits or technical research
- Performing market analysis or competitive landscaping
- Creating literature reviews or due diligence reports
- Need detailed, multi-source cited research reports

---

## Paid Headless CLI Fallback (`$2–$5/run` via `GEMINI_API_KEY`)

### Requirements

- Python 3.8+
- httpx: `pip install -r requirements.txt`
- `GEMINI_API_KEY` environment variable (or `.env.local` / GCP Secret Manager fallback)

### Usage

#### Start a research task
```bash
python scripts/research.py --query "Research the history of Kubernetes"
```

#### With structured output format
```bash
python scripts/research.py --query "Compare Python web frameworks" \
  --format "1. Executive Summary\n2. Comparison Table\n3. Recommendations"
```

#### Stream progress in real-time
```bash
python scripts/research.py --query "Analyze EV battery market" --stream
```

#### Start without waiting
```bash
python scripts/research.py --query "Research topic" --no-wait
```

#### Check status of running research
```bash
python scripts/research.py --status <interaction_id>
```

#### Wait for completion
```bash
python scripts/research.py --wait <interaction_id>
```

#### Continue from previous research
```bash
python scripts/research.py --query "Elaborate on point 2" --continue <interaction_id>
```

#### List recent research
```bash
python scripts/research.py --list
```

## Output Formats

- **Default**: Human-readable markdown report
- **JSON** (`--json`): Structured data for programmatic use
- **Raw** (`--raw`): Unprocessed API response

## Cost & Time Comparison

| Route | Cost | Quota Impact | Time |
|-------|------|--------------|------|
| **Option 0: Live Browser (`gemini.google.com` via `chrome-devtools-mcp` / `browser`)** | **$0.00** | Zero API spend & zero Antigravity 5h coding quota burn | 3–10 minutes |
| **Option 1: `scripts/research.py` (`GEMINI_API_KEY`)** | **$2–$5+ / task** | Bills GCP/AI Studio API (~250K–900K in, ~60K–80K out) | 2–10 minutes |
| **Option 2: `gemini-api` (`deep-research-max-preview-04-2026`)** | **$2–$5+ / task** | Bills GCP/AI Studio API (`GEMINI_API_KEY`) | 2–10 minutes |

## Exit Codes

- **0**: Success
- **1**: Error (API error, config issue, timeout)
- **130**: Cancelled by user (Ctrl+C)
