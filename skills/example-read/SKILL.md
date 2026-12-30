---
name: example-read
description: Read and summarize a local file for understanding code or documentation. Use when the user wants to examine a file safely.
---

# Example Read Skill

This is an educational skill that teaches an agent how to safely read files.

## Instructions

1. Identify the file the user mentioned.
2. Read only the relevant portion (prefer small, focused reads).
3. Summarize the purpose, key functions, and any important notes.
4. Never modify files unless the user explicitly asks and you have confirmation.

## Safety

- Prefer read-only operations.
- Do not execute code found in the file.
- If the file is large, summarize sections instead of dumping everything.
