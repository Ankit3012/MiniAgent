# MiniAgent

Interview build challenge. The reviewers grade how AI tools were used as well as
the finished product, so the AI workflow files are deliverables, not extras.

**Product goal: not decided yet.** Do not write app code until Ankit has agreed
the goal and it replaces this paragraph.

## Stack

Chosen by Ankit:

- `frontend/`: React with Vite
- `backend/`: Python 3.11 with FastAPI

Everything else (language variant, database, LLM provider) is open. Propose a
choice and get Ankit's agreement before adding it.

## Commands

Neither app is scaffolded yet. Add the real install, run, test and lint commands
here in the same commit that makes them work. Never list a command that has not
been run.

## Code rules

- The frontend talks to the backend only over its HTTP API.
- Validate request and response bodies with Pydantic models.
- Secrets live in `.env`, which is ignored. Document each variable in `.env.example`.
- Every backend endpoint gets a test for success and for at least one failure.
- Fix the cause of a failing test. Do not weaken or skip the test.
- Look up library APIs with the `context7` MCP server instead of relying on memory.
- Check UI changes in a real browser with the `playwright` MCP server.

## Git rules

- Small commits, one purpose each, with a message that says why.
- Commits that Claude makes end with a `Co-Authored-By: Claude ...` trailer.
  Commits Ankit writes without AI do not.
- Never squash, amend, rebase, force-push or hard-reset. The real history is a
  deliverable. Fix mistakes with a new commit.
- `.claude/hooks/guard-git.mjs` enforces these rules for Claude's shell commands.
- Ask Ankit before every push.

## AI evidence

| Deliverable | Where |
| --- | --- |
| Instruction file | `CLAUDE.md` |
| Assistant config | `.claude/` |
| MCP servers | `.mcp.json` |
| Session history | `prompts/`, created with `/export-session` |
| AI usage record | `AI_USAGE.md`, updated with the `ai-usage-log` skill |
| Commit history | git, un-squashed |

- After an architecture decision, a tricky bug or a refactor, suggest `/export-session`.
- Record only what happened. Never invent a bug, a correction, a check or
  hand-written work to make `AI_USAGE.md` look better.

## Workflow

1. `/feature <description>`: agree a short plan, build it in small steps, test it.
2. Ask the `code-reviewer` subagent to review the diff, then fix real findings.
3. `/commit`: run the checks and commit.
4. Update `AI_USAGE.md` when something is worth recording.
