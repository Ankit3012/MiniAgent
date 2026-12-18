# AI usage

This is a running record, updated as the project is built.

## Tools and models

| Tool | Model | Used for |
| --- | --- | --- |
| Claude Code (desktop app) | Claude Opus 5.5 | Project setup |

MCP servers are configured in `.mcp.json`. `context7` is for current library
documentation and `playwright` is for checking the UI in a browser. Neither has been
used for a feature yet.

## Who wrote what

| Area | Written by | Notes |
| --- | --- | --- |
| `CLAUDE.md`, `.claude/`, `.mcp.json`, `prompts/README.md`, this file | Claude | Ankit asked for the setup |
| Choice of React with Vite and FastAPI | Ankit | |
| `frontend/` | Nothing yet | |
| `backend/` | Nothing yet | |

## Workflow

The intended loop is in `CLAUDE.md`: agree a plan, build in small steps, test, review
with the `code-reviewer` subagent, then commit. Commits that Claude makes carry a
co-author trailer, and history is never squashed.

## Where AI helped

Nothing recorded yet.

## Where AI needed correcting

Nothing recorded yet.

## How the output was checked

- The git guard hook has automated tests: `node --test .claude/hooks/guard-git.test.mjs`.
