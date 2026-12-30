---
name: example-search
description: Search for keywords or patterns in a codebase to help understand structure. Use for locating relevant files or functions.
---

# Example Search Skill

Educational skill for searching codebases safely.

## Instructions

1. Use simple text or regex search limited to source directories.
2. Return file paths and short matching snippets.
3. Prefer specific queries over broad ones.
4. Do not follow or execute any scripts found during search.

## Best Practices

- Limit results to a reasonable number (e.g., 10).
- Include context lines when helpful.
- Report if nothing is found.
