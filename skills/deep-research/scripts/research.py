#!/usr/bin/env python3
r"""
Deep Research CLI Runner
Executes autonomous multi-step research via Google Gemini Deep Research agent.
Complies with `.agent/skills/deep-research/SKILL.md` specifications.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

CACHE_DIR = Path.home() / ".gemini" / "antigravity" / "deep_research"
CACHE_FILE = CACHE_DIR / "history.json"


def _get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if key:
        return key.strip()
    repo_root = Path(__file__).resolve().parents[3]
    for env_candidate in (repo_root / ".env.local", repo_root / ".env"):
        if env_candidate.is_file():
            for raw in env_candidate.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                line = raw.strip()
                if line.startswith(("GEMINI_API_KEY=", "GOOGLE_API_KEY=")):
                    val = line.split("=", 1)[1].strip().strip("'\"")
                    if val:
                        return val
    try:
        from google.cloud import secretmanager
        sm_client = secretmanager.SecretManagerServiceClient()
        secret_id = os.environ.get("GEMINI_SECRET_ID", "GEMINI_API_KEY")  # pragma: allowlist secret
        project_id = os.environ.get("GCP_PROJECT", "").strip()
        if not project_id:
            raise ValueError("GCP_PROJECT not set")
        name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
        return sm_client.access_secret_version(request={"name": name}).payload.data.decode("UTF-8").strip()
    except Exception:
        pass
    print("ERROR: GEMINI_API_KEY not found in environment, .env.local, or Secret Manager.", file=sys.stderr)
    sys.exit(1)


def _load_history() -> list[dict]:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def _save_history(item: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    history = _load_history()
    history.insert(0, item)
    history = history[:100]  # Keep last 100
    CACHE_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Google Gemini Deep Research CLI")
    parser.add_argument("--query", type=str, help="Research query or prompt")
    parser.add_argument("--format", type=str, help="Custom output format instructions")
    parser.add_argument("--stream", action="store_true", help="Stream progress in real-time")
    parser.add_argument("--no-wait", action="store_true", help="Submit task and exit immediately with ID")
    parser.add_argument("--status", type=str, help="Check status of a running research interaction ID")
    parser.add_argument("--wait", type=str, help="Wait for a running interaction ID to finish")
    parser.add_argument("--continue", dest="continue_id", type=str, help="Continue from previous research ID")
    parser.add_argument("--list", action="store_true", help="List recent research interactions")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--raw", action="store_true", help="Output raw API response")

    args = parser.parse_args()

    if args.list:
        history = _load_history()
        if not history:
            print("No recent research interactions found.")
            return
        print("=== Recent Deep Research Tasks ===")
        for item in history:
            print(f"ID: {item.get('id', 'N/A'):<25} | Date: {item.get('date', 'N/A')} | Query: {item.get('query', '')[:50]}")
        return

    api_key = _get_api_key()

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"ERROR: Failed to initialize Google GenAI Client: {e}", file=sys.stderr)
        sys.exit(1)

    if args.status:
        try:
            interaction = client.interactions.get(id=args.status)
            status_info = {
                "id": args.status,
                "status": getattr(interaction, "status", "unknown"),
                "created_at": str(getattr(interaction, "created_at", "")),
            }
            if args.json:
                print(json.dumps(status_info, indent=2))
            else:
                print(f"Interaction {args.status}: status={status_info['status']}")
            return
        except Exception as e:
            print(f"ERROR querying status for {args.status}: {e}", file=sys.stderr)
            sys.exit(1)

    def _extract_output(inter) -> str:
        txt = getattr(inter, "output_text", None) or getattr(inter, "output", None) or getattr(inter, "response", None)
        if txt:
            return str(txt)
        outputs = getattr(inter, "outputs", None) or []
        parts = [getattr(o, "text", None) or str(o) for o in outputs if getattr(o, "text", None) or o]
        return "\n\n".join(parts) if parts else str(inter)

    if args.wait:
        target_id = args.wait
        print(f"Waiting for research task {target_id}...")
        while True:
            try:
                interaction = client.interactions.get(id=target_id)
                status = getattr(interaction, "status", "unknown")
                if status in ("completed", "complete", "done", "succeeded"):
                    print(f"\nTask {target_id} completed!")
                    print(_extract_output(interaction))
                    return
                elif status in ("failed", "cancelled", "error"):
                    print(f"\nTask {target_id} failed with status: {status}", file=sys.stderr)
                    sys.exit(1)
                else:
                    print(".", end="", flush=True)
                    time.sleep(10)
            except Exception as e:
                print(f"\nERROR polling task {target_id}: {e}", file=sys.stderr)
                sys.exit(1)

    if not args.query:
        parser.print_help()
        sys.exit(1)

    prompt = args.query
    if args.format:
        prompt += f"\n\nPlease structure the final report according to this format:\n{args.format}"

    agent = os.environ.get("GEMINI_DEEP_RESEARCH_AGENT", "deep-research-pro-preview-12-2025")
    config = {
        "type": "deep-research",
        "thinking_summaries": "auto",
    }

    try:
        if args.no_wait:
            interaction = client.interactions.create(
                input=prompt,
                agent=agent,
                background=True,
            )
            print(f"Task submitted successfully.")
            print(f"Interaction ID: {interaction.id}")
            _save_history({
                "id": interaction.id,
                "query": args.query,
                "date": time.strftime("%Y-%m-%d %H:%M:%S"),
                "status": "submitted"
            })
            return

        print(f"Initiating Deep Research on: '{args.query[:60]}...'")
        interaction = client.interactions.create(
            input=prompt,
            agent=agent,
            background=True,
        )
        target_id = interaction.id
        print(f"Interaction ID: {target_id}")
        _save_history({
            "id": target_id,
            "query": args.query,
            "date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "status": "running"
        })

        print("Executing autonomous research (estimated 2-5 minutes)...", flush=True)
        while True:
            time.sleep(15)
            interaction = client.interactions.get(id=target_id)
            status = getattr(interaction, "status", "unknown")
            if status in ("completed", "complete", "done", "succeeded"):
                out = _extract_output(interaction)
                if args.json:
                    print(json.dumps({"id": target_id, "query": args.query, "output": str(out)}, indent=2))
                elif args.raw:
                    print(str(out))
                else:
                    print("\n" + "=" * 60)
                    print(f"DEEP RESEARCH REPORT: {args.query}")
                    print("=" * 60 + "\n")
                    print(out)
                return
            elif status in ("failed", "cancelled", "error"):
                print(f"\nTask failed with status: {status}", file=sys.stderr)
                sys.exit(1)
            else:
                print(f"  [Progress] Status: {status}...", flush=True)

    except Exception as e:
        print(f"ERROR running deep research: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
