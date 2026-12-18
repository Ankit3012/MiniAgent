# Architecture

```
Browser (React + Vite)
   | HTTP JSON, guest cookie
   v
FastAPI backend ---- SQLite
   |        |
   |        +-- MCP client -- stdio --> MCP server (calculator, text_analyzer)
   v
Gemini API
```

## One chat turn

1. The backend saves the user's message.
2. It sends the recent history and the MCP tool list to Gemini.
3. If the model asks for a tool, the backend runs it on the MCP server, saves the call
   and its result, and sends the result back. This repeats for a limited number of rounds.
4. The final text is saved as the assistant's message.

Token counts are saved after every Gemini response, so a turn with a tool call has
at least two records, and a turn that fails halfway still counts what it used.

## Decisions

Ankit chose the product, React with Vite, FastAPI, SQLite, anonymous guests and a real
MCP server. Ankit first chose OpenAI, then switched to Gemini. Claude proposed the following within that.

| Decision | Why | Cost |
| --- | --- | --- |
| The MCP server is a separate process using stdio | It is a real MCP boundary, and Claude Code can use the same server | One more process to manage, so the backend reconnects if it dies |
| `gemini-3.8-flash` by default | In five tries at a follow-up question, the cheaper `gemini-3.5-flash-lite` was right once and this one every time | It answers more slowly |
| The `generateContent` API | The official SDK supports it well and it fits a loop that logs each tool call | Google calls it legacy and suggests its newer Interactions API |
| One long-lived MCP connection, owned by one task | Starting Python for every call is slow, and the SDK needs a connection closed by the task that opened it | A small supervisor loop |
| A guest is a random token in an HttpOnly cookie, stored as a hash | No login, page scripts cannot read it, and a leaked database does not expose it | Clearing cookies loses the history |
| Vite proxies `/api` to the backend | The cookie stays same-origin and no CORS setup is needed | Production needs the same routing |
| Token records outlive deleted chats | The tokens were spent, so totals should not shrink | The dashboard shows deleted chats as a separate figure |
| Replies arrive whole, not streamed | One simple request with clear error handling | Long replies show a waiting state |
| Tables are created at startup, with no migrations | There is one schema version | Add Alembic before the first schema change |
