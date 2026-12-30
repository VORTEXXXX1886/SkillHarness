# SkillHarness

A lightweight, professional open-source harness for agentic workflows built around the open Agent Skills standard (`SKILL.md`).

SkillHarness provides a clean, readable agent loop that discovers skills, validates them, and executes them with safety and transparency in mind. It is designed as a learning and contribution-friendly reference for agent harness design.

## Features

- Discovers skills from directories containing `SKILL.md` (compatible with the emerging Agent Skills format)
- Validates skill frontmatter (`name`, `description`)
- Minimal agent loop with explicit tool/skill invocation
- Safe-by-default: no unrestricted shell or network by default
- Example educational skills (file reading, code search)
- Fully typed, tested, and packaged for easy installation
- Professional maintainer docs and CI

## Why This Exists

Agentic systems (Codex-style harnesses, multi-agent frameworks) rely on modular capabilities. The open skills standard makes those capabilities portable. SkillHarness contributes a small, auditable implementation that others can study, extend, or use as a baseline.

## Quick Start

```bash
pip install -e .
skillharness list
skillharness validate
skillharness run "Explain the purpose of this project" --skills skills/
```

## Installation

```bash
git clone https://github.com/VORTEXXXX1886/SkillHarness.git
cd SkillHarness
pip install -e ".[dev]"
pytest
```

## Project Structure

```
skillharness/          # Core library
  discovery.py         # Find and load SKILL.md files
  loop.py              # Minimal transparent agent loop
  cli.py               # Command-line interface
skills/                # Example skills
  example-read/
  example-search/
tests/
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). We welcome improvements to the loop, more example skills, better validation, and documentation.

## License

MIT
