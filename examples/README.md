# SkillHarness Examples

## Offline run
```bash
skillharness run "explain the code" --offline
```

## Local model (Ollama)
```bash
skillharness run "give a project overview" --model llama3.2 --base-url http://localhost:11434/v1
```

## Cloud model
```bash
export OPENAI_API_KEY=sk-...
skillharness run "explain how the agent loop works" --model gpt-4o-mini
```

## Using a config file
```bash
skillharness init
# edit skillharness.toml
skillharness run "your goal"
```
