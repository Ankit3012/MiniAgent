---
name: ai-usage-log
description: Adds an honest entry to AI_USAGE.md. Use after a feature, an architecture decision, a tricky bug or a refactor, or when Claude's output had to be corrected.
---

# Record AI usage

1. Read `AI_USAGE.md`, then look at the commits and the conversation since the last entry.
2. Add to the section that fits:
   - **Who wrote what** when a new area of the code appears or its authorship changes
   - **Where AI helped** for a specific result, with its commit
   - **Where AI needed correcting** for what was wrong, how it was noticed and what fixed it
   - **How the output was checked** for a check that was really run, and its result
3. Keep each entry to one or two sentences and link a commit hash, file or `prompts/` export.

## Rules

- Write only what the history supports. If you do not know who wrote something, ask Ankit.
- Never describe AI-written code as hand-written.
- Keep mistakes in. Leave a section empty rather than filling it with something invented.
