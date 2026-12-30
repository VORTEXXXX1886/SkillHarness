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

## Easy Install

### Windows
```powershell
git clone https://github.com/VORTEXXXX1886/SkillHarness.git
cd SkillHarness
.\install.ps1
```

### macOS / Linux
```bash
git clone https://github.com/VORTEXXXX1886/SkillHarness.git
cd SkillHarness
chmod +x install.sh
./install.sh
```

### Manual
```bash
pip install -e .
# or
py -m pip install -e .
```

## Easy Run

**Web interface (recommended):**
```bash
py -m skillharness.cli ui
# then open http://127.0.0.1:7860
```

**Command line:**
```bash
py -m skillharness.cli list
py -m skillharness.cli run "your goal" --offline
```

## Connecting Models

**Test a local model (Ollama example):**
```bash
py -m skillharness.cli test-model --model llama3.2 --base-url http://localhost:11434/v1
```

**Test a cloud model:**
```bash
py -m skillharness.cli test-model --model gpt-4o-mini --api-key sk-...
```

**Use in the web UI:**  
Open the UI, fill in Model + Base URL + API Key (if needed), and click Run.

**Use from CLI:**
```bash
py -m skillharness.cli run "explain the project" --model llama3.2 --base-url http://localhost:11434/v1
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
