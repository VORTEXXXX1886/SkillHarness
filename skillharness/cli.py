"""CLI for SkillHarness — developer-focused agent harness."""

import argparse
import sys
from pathlib import Path

from .discovery import discover_skills
from .loop import AgentLoop
from .ui import serve
from .models import ModelClient
from .config import Config
from . import __version__


def main() -> None:
    parser = argparse.ArgumentParser(
        description="SkillHarness — lightweight skill-based agent harness for developers"
    )
    parser.add_argument("--version", action="version", version=f"skillharness {__version__}")
    parser.add_argument("--config", type=Path, help="Path to skillharness.toml")

    sub = parser.add_subparsers(dest="command", required=True)

    list_p = sub.add_parser("list", help="List discovered skills")
    list_p.add_argument("--skills", type=Path)

    val_p = sub.add_parser("validate", help="Validate all skills")
    val_p.add_argument("--skills", type=Path)

    run_p = sub.add_parser("run", help="Run a goal")
    run_p.add_argument("goal")
    run_p.add_argument("--skills", type=Path)
    run_p.add_argument("--model")
    run_p.add_argument("--base-url")
    run_p.add_argument("--api-key")
    run_p.add_argument("--offline", action="store_true")
    run_p.add_argument("--max-steps", type=int)

    init_p = sub.add_parser("init", help="Create a starter skillharness.toml")

    ui_p = sub.add_parser("ui", help="Start a simple local web interface")
    ui_p.add_argument("--port", type=int, default=7860)

    test_p = sub.add_parser("test-model", help="Test connection to a model")
    test_p.add_argument("--model", default="gpt-4o-mini")
    test_p.add_argument("--base-url", default="https://api.openai.com/v1")
    test_p.add_argument("--api-key")

    args = parser.parse_args()
    cfg = Config.load(getattr(args, "config", None))

    # Only commands that need skills path
    if args.command in ("list", "validate", "run"):
        skills_path = getattr(args, "skills", None) or Path(cfg.get("skills.path", "skills"))
        skills = discover_skills(skills_path)
    else:
        skills_path = None
        skills = []

    if args.command == "list":
        if not skills:
            print(f"No skills found in {skills_path}")
            return
        for s in skills:
            print(f"- {s.name}: {s.description}")
        return

    if args.command == "validate":
        print(f"Found {len(skills)} skill(s) in {skills_path}")
        for s in skills:
            print(f"  OK  {s.name}")
        return

    if args.command == "init":
        starter = """[model]
name = "gpt-4o-mini"
base_url = "https://api.openai.com/v1"
# api_key = "sk-..."   # or set OPENAI_API_KEY

[skills]
path = "skills"

[loop]
max_steps = 8
"""
        Path("skillharness.toml").write_text(starter)
        print("Created skillharness.toml")
        return

    if args.command == "ui":
        serve(args.port)
        return

    if args.command == "test-model":
        client = ModelClient(
            model=args.model,
            api_key=args.api_key,
            base_url=args.base_url,
        )
        print(f"Testing {client.model} at {client.base_url} ...")
        try:
            reply = client.chat([{"role": "user", "content": "Reply with the single word: ok"}])
            print("Success! Model replied:", reply.strip()[:200])
        except Exception as e:
            print("Connection failed:", e)
            sys.exit(1)
        return

    if args.command == "run":
        if not skills:
            print(f"No skills found in {skills_path}", file=sys.stderr)
            sys.exit(1)

        model_client = None
        if not args.offline:
            model_client = ModelClient(
                model=args.model or cfg.get("model.name", "gpt-4o-mini"),
                api_key=args.api_key or cfg.get("model.api_key"),
                base_url=args.base_url or cfg.get("model.base_url", "https://api.openai.com/v1"),
            )
            print(f"Model: {model_client.model} @ {model_client.base_url}")

        loop = AgentLoop(
            skills,
            model_client=model_client,
            max_steps=args.max_steps or cfg.get("loop.max_steps", 8),
        )
        result = loop.run(args.goal)

        print(f"\nGoal: {result['goal']}")
        print(f"Steps: {result['steps']}")
        for t in result["trace"]:
            print(f"  [{t['step']}] {t['decision']}")
        print(f"\nAnswer:\n{result.get('final_answer', '')}")


if __name__ == "__main__":
    main()
