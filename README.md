# MiniAgent

An AI chat dashboard for anonymous guests. The assistant runs on the Gemini API and can call
tools on MiniAgent's own MCP server: a calculator and a text analyzer.

- Several chats for each guest, saved in SQLite, with create, rename, switch and delete
- Real token counts from Gemini's responses, and a usage dashboard
- A log of every MCP tool call with its input, result, time and errors
- Failed replies stay in the chat with a clear reason and a retry button

**Stack:** React with Vite, FastAPI, SQLite, Gemini API, MCP over stdio.

## Set up

You need Python 3.11 or newer, Node.js 22.12 or newer, and a
[Gemini API key](https://aistudio.google.com/apikey).
The commands are for Windows PowerShell. On macOS or Linux, activate with
`source .venv/bin/activate` and copy with `cp`.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Put your key after `GEMINI_API_KEY=` in `backend\.env`. Git ignores this file. Then install
the frontend:

```powershell
cd frontend
npm install
```

## Run

Start the backend in one terminal. It starts the MCP server itself.

```powershell
cd backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --port 8000
```

Start the frontend in another, then open http://localhost:5173.

```powershell
cd frontend
npm run dev
```

API documentation is at http://localhost:8000/docs. Restart the backend after changing `.env`.

## Test

| Where | Tests | Lint |
| --- | --- | --- |
| `backend` | `pytest` | `ruff check .` |
| `frontend` | `npm test` | `npm run lint` |

The tests need no API key. They run the real Gemini SDK against a local stand-in
(`backend/tests/gemini_stub.py`) and start the real MCP server.

## Settings

Set these in `backend/.env`.

| Name | Default | Meaning |
| --- | --- | --- |
| `GEMINI_API_KEY` | none | Required for replies |
| `GEMINI_MODEL` | `gemini-3.8-flash` | A Gemini model that supports function calling |
| `DATABASE_URL` | `backend/miniagent.db` | SQLAlchemy URL of the SQLite database |
| `COOKIE_SECURE` | `false` | Set to `true` behind HTTPS |

## Good to know

- A guest is identified by a cookie. Clearing cookies starts a new guest, and the old chats
  can no longer be opened.
- Deleting a chat removes its messages and tool log. Its token count stays in the total.
- The last 30 messages of a chat are sent to Gemini with each request.
- There is no rate limit for guests, so add one before putting this on the public internet.
- The lock that allows one reply at a time is in memory, so run a single backend process.

## How AI was used

| What | Where |
| --- | --- |
| Instructions for AI assistants | [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) |
| Assistant settings, hook, commands, skill, subagent | [.claude/](.claude) |
| MCP servers used while developing | [.mcp.json](.mcp.json) |
| Session history | [prompts/](prompts) |
| Tools, authorship, corrections and checks | [AI_USAGE.md](AI_USAGE.md) |
| Architecture and trade-offs | [docs/architecture.md](docs/architecture.md) |
