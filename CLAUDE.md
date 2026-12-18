@AGENTS.md

# Claude Code

`AGENTS.md` above holds the rules shared by every AI assistant. This file adds what is
specific to Claude Code.

- `.claude/hooks/guard-git.mjs` enforces the git rules for Claude's shell commands.
- `.mcp.json` has three servers: `context7` for library docs, `playwright` for checking the UI in
  a browser, and `miniagent-tools`, which is this project's own MCP server. The last one needs
  the backend virtual environment, and its path is for Windows.
- After an architecture decision, a tricky bug or a refactor, suggest `/export-session`.

## Workflow

1. `/feature <description>`: agree a short plan, build it in small steps, test it.
2. Ask the `code-reviewer` subagent to review the diff, then fix real findings.
3. `/commit`: run the checks and commit.
4. Update `AI_USAGE.md` with the `ai-usage-log` skill when something is worth recording.
