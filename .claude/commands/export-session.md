---
description: Export a Claude Code session to prompts/ as build evidence
argument-hint: <title, for example "Architecture decision">
---

Export a session with the title: $ARGUMENTS

1. Run `node .claude/scripts/export-session.mjs --list`. Use the session Ankit means, which is usually the current one. Ask if it is unclear.
2. Run `node .claude/scripts/export-session.mjs <session-id> "<title>"`. For one key part, add `--full --from <time> --to <time>` to show what the tools did.
3. Read the whole exported file. Check for secrets, personal details and private messages that the redaction missed, and show Ankit anything doubtful.
4. Do not rewrite or improve what was said. Redaction is the only edit allowed.
5. Add a row to the table in `prompts/README.md`.
6. Ask Ankit to confirm before committing the file.
