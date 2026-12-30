# SkillHarness

A practical, developer-focused open-source agent harness built around the open Agent Skills standard (`SKILL.md`).

It gives you a clean, auditable loop that discovers skills, decides when to use them, and works with both local and cloud models through any OpenAI-compatible API.

## Features

- Discovers and validates skills in the standard `SKILL.md` format
- Transparent agent loop with structured JSON decisions
- OpenAI-compatible model client (stdlib only) for local and cloud models
- Config file support (`skillharness.toml`)
- Offline mode for testing without an API key
- Example skills useful for real development work
- Tests, CI, and professional maintainer documentation

## Installation

```bash
git clone https://github.com/VORTEXXXX1886/SkillHarness.git
cd SkillHarness
pip install -e .
```

## Quick Start

```bash
skillharness list
skillharness run "give me a project overview" --offline
```

### With a local model (Ollama)
```bash
skillharness run "explain the agent loop" --model llama3.2 --base-url http://localhost:11434/v1
```

### With a cloud model
```bash
export OPENAI_API_KEY=sk-...
skillharness run "explain the skills system" --model gpt-4o-mini
```

### Using a config file
```bash
skillharness init
# edit skillharness.toml if needed
skillharness run "your goal"
```

## Architecture

```
CLI → Config → Discovery → AgentLoop → ModelClient (optional)
                     ↓
                 Skills (SKILL.md)
```

The loop is intentionally simple so developers can read and extend it.

## Adding Your Own Skills

Create a folder with a `SKILL.md`:

```markdown
---
name: my-skill
description: What this skill does and when to use it.
---

# Instructions
...
```

Then place it under `skills/` (or the path in your config).

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). We welcome new skills, better decision logic, additional model providers, and documentation improvements.

## License

MIT
