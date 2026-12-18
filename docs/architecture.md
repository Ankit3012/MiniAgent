# Architecture

```
Browser (React + Vite)
   | HTTP JSON, guest cookie
   v
FastAPI backend ---- SQLite
   |        |
   |        +-- MCP client -- stdio --> MCP server (calculator, text_analyzer)
   v
OpenAI Responses API
```

## One chat turn

1. The backend saves the user's message.
2. It sends the recent history and the MCP tool list to OpenAI.
3. If the model asks for a tool, the backend runs it on the MCP server, saves the call
   and its result, and sends the result back. This repeats for a limited number of rounds.
4. The final text is saved as the assistant's message.

Token counts are saved after every OpenAI response, so a turn with a tool call has
at least two records, and a turn that fails halfway still counts what it used.

## Decisions

Ankit chose the product, React with Vite, FastAPI, SQLite, OpenAI, anonymous guests
and a real MCP server. Claude proposed the following within that.

| Decision | Why | Cost |
| --- | --- | --- |
| The MCP server is a separate process using stdio | It is a real MCP boundary, and Claude Code can use the same server | One more process to manage, so the backend reconnects if it dies |
| One long-lived MCP connection, owned by one task | Starting Python for every call is slow, and the SDK needs a connection closed by the task that opened it | A small supervisor loop |
| A guest is a random token in an HttpOnly cookie, stored as a hash | No login, page scripts cannot read it, and a leaked database does not expose it | Clearing cookies loses the history |
| Vite proxies `/api` to the backend | The cookie stays same-origin and no CORS setup is needed | Production needs the same routing |
| Token records outlive deleted chats | The tokens were spent, so totals should not shrink | The dashboard shows deleted chats as a separate figure |
| Replies arrive whole, not streamed | One simple request with clear error handling | Long replies show a waiting state |
| Tables are created at startup, with no migrations | There is one schema version | Add Alembic before the first schema change |
