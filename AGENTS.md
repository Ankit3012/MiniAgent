# MiniAgent

An AI chat app for anonymous guests, with tools served over MCP. It was built for an
interview challenge whose reviewers also grade how AI tools were used, so the AI workflow
files are deliverables, not extras. Design and trade-offs are in `docs/architecture.md`.

## Layout

- `backend/app/`: FastAPI app. `agent.py` is the Gemini tool loop, `mcp_client.py` keeps the
  MCP connection, `routes/` holds the HTTP API, `models.py` the SQLite tables.
- `backend/mcp_server/`: the MCP server, a separate process that must not import `app`.
- `backend/tests/`: `gemini_stub.py` is a local stand-in for Gemini. It is never used by the app.
- `frontend/src/`: React app. `useMiniAgent.js` holds the state, `views/` the three pages.

## Commands

Run backend commands in `backend/` with `.venv` active, and frontend commands in `frontend/`.

| Task | Backend | Frontend |
| --- | --- | --- |
| Install | `pip install -r requirements-dev.txt` | `npm install` |
| Run | `uvicorn app.main:app --port 8000` | `npm run dev` |
| Test | `pytest` | `npm test` |
| Lint | `ruff check .` and `ruff format --check .` | `npm run lint` |
| Build | | `npm run build` |

Test the git hook from the root with `node --test .claude/hooks/guard-git.test.mjs`.

## Code rules

- The stack is fixed: React with Vite in JavaScript, FastAPI, SQLite, Gemini, MCP. Ask Ankit
  before adding to it.
- The frontend talks to the backend only over `/api`.
- Every query for guest data must filter by the current guest.
- Raise `ApiError` for anything the user should read. Never send raw exceptions or keys.
- Save token counts and tool calls as they happen, so a failed turn still counts them.
- Raise `ToolError` in MCP tools. The SDK hides the message of any other exception.
- Never evaluate model output as code.
- Every endpoint has a test for success and for at least one failure.
- Fix the cause of a failing test. Do not weaken or skip the test.
- Show only real data in the UI. Never present stand-in replies as real AI output.
- Secrets live in `backend/.env`, which is ignored. Never read, print or commit it. Document
  variables in `backend/.env.example`.
- The Gemini and MCP SDKs change often. Check current docs instead of relying on memory.

## Git rules

- Small commits, one purpose each, with a message that says why.
- Commits that an AI wrote end with its co-author trailer. Commits Ankit writes without AI do not.
- Never squash, amend, rebase, force-push or hard-reset. The real history is a deliverable.
- Ask Ankit before every push.

## AI evidence

- Record only what happened in `AI_USAGE.md`. Never invent a bug, a check or hand-written work.
- Export real sessions to `prompts/` and change nothing in them except redactions.
