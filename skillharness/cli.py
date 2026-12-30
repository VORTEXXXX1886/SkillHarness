"""CLI for SkillHarness."""

import argparse
import os
import sys
from pathlib import Path

from .discovery import discover_skills
from .loop import AgentLoop
from .models import ModelClient
from . import __version__


def main() -> None:
    parser = argparse.ArgumentParser(description="SkillHarness — lightweight skill-based agent harness")
    parser.add_argument("--version", action="version", version=f"skillharness {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    list_p = sub.add_parser("list", help="List discovered skills")
    list_p.add_argument("--skills", type=Path, default=Path("skills"), help="Skills root directory")

    val_p = sub.add_parser("validate", help="Validate skills")
    val_p.add_argument("--skills", type=Path, default=Path("skills"))

    run_p = sub.add_parser("run", help="Run a goal through the agent loop")
    run_p.add_argument("goal", help="User goal / task")
    run_p.add_argument("--skills", type=Path, default=Path("skills"))
    run_p.add_argument("--model", default=None, help="Model name (e.g. gpt-4o-mini, llama3.2, qwen2.5)")
    run_p.add_argument("--base-url", default=None, help="API base URL (OpenAI-compatible). Default: https://api.openai.com/v1")
    run_p.add_argument("--api-key", default=None, help="API key (or set OPENAI_API_KEY / API_KEY env var)")
    run_p.add_argument("--offline", action="store_true", help="Force the built-in keyword matcher (no model call)")

    args = parser.parse_args()

    skills = discover_skills(args.skills)
    if not skills and args.command != "list":
        print(f"No skills found in {args.skills}", file=sys.stderr)
        sys.exit(1)

    if args.command == "list":
        if not skills:
            print("No skills found.")
            return
        for s in skills:
            print(f"- {s.name}: {s.description}")
        return

    if args.command == "validate":
        print(f"Validated {len(skills)} skill(s).")
        for s in skills:
            print(f"  OK  {s.name}")
        return

    if args.command == "run":
        model_client = None
        if not args.offline and (args.model or args.base_url or args.api_key or os.getenv("OPENAI_API_KEY")):
            model_client = ModelClient(
                model=args.model or "gpt-4o-mini",
                api_key=args.api_key,
                base_url=args.base_url or "https://api.openai.com/v1",
            )
            print(f"Using model: {model_client.model} @ {model_client.base_url}")

        loop = AgentLoop(skills, model_client=model_client)
        result = loop.run(args.goal)
        print(f"\nGoal: {result['goal']}")
        print(f"Steps taken: {len(result['trace'])}")
        for t in result["trace"]:
            print(f"  Step {t['step']}: {t['decision']}")


if __name__ == "__main__":
    main()
