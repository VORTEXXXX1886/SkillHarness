"""CLI for SkillHarness."""

import argparse
import sys
from pathlib import Path

from .discovery import discover_skills
from .loop import AgentLoop
from . import __version__


def main() -> None:
    parser = argparse.ArgumentParser(description="SkillHarness — lightweight skill-based agent harness")
    parser.add_argument("--version", action="version", version=f"skillharness {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    list_p = sub.add_parser("list", help="List discovered skills")
    list_p.add_argument("--skills", type=Path, default=Path("skills"), help="Skills root directory")

    val_p = sub.add_parser("validate", help="Validate skills")
    val_p.add_argument("--skills", type=Path, default=Path("skills"))

    run_p = sub.add_parser("run", help="Run a simple goal through the loop")
    run_p.add_argument("goal", help="User goal / task")
    run_p.add_argument("--skills", type=Path, default=Path("skills"))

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
        loop = AgentLoop(skills)
        result = loop.run(args.goal)
        print(f"Goal: {result['goal']}")
        print(f"Steps taken: {len(result['trace'])}")
        for t in result["trace"]:
            print(f"  Step {t['step']}: {t['decision']}")


if __name__ == "__main__":
    main()
