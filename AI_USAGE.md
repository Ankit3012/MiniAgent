# AI usage

This is a running record. It lists only what happened.

## Tools and models

| Tool | Model | Used for |
| --- | --- | --- |
| Claude Code (desktop app), started from a Claude project chat | Claude Opus 5.5 | Planning, all code, tests, documents and commits |
| Claude Code web-fetch subagent | Not recorded | Reading current Claude Code, OpenAI, Gemini and MCP SDK documentation |
| Claude Code built-in browser | | Checking the running app |

MiniAgent itself calls the Gemini API with `gemini-3.8-flash` by default. That model is part
of the product and did not write any code.

The `context7` and `playwright` servers in `.mcp.json` are configured but were not used for
this build. Documentation was read with the subagent, and the UI was checked with the
built-in browser.

## Who wrote what

| Area | Written by |
| --- | --- |
| Product idea, feature list, stack, the switch from OpenAI to Gemini, rules for honesty and verification | Ankit |
| `backend/`, `frontend/`, including tests | Claude |
| `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.mcp.json`, `docs/`, `README.md`, this file | Claude |
| `backend/.env` with the API key, not committed | Ankit |

No application code was written by hand. Ankit directed the work through the prompts in
`prompts/`.

## Workflow

1. Ankit wrote the specification. Claude asked about the goal and the git email before starting.
2. Claude checked current package versions and SDK documentation, then inspected the
   installed SDKs, because both SDKs had new major versions.
3. Claude built one layer at a time: database and guests, MCP server, OpenAI loop, frontend.
   Each was tested before its commit.
4. Claude ran the whole app in a browser and fixed what it found.
5. The OpenAI account had no credit, so Ankit switched to Gemini. Claude tried the real Gemini
   API first, including its errors, and then replaced the OpenAI code and the stand-in.

## Where AI helped

- It read the MCP SDK 2 migration guide first, so the code uses the new names
  (`MCPServer`, `Client`, `input_schema`) and not the version 1 names.
- It wrote a local stand-in for the AI provider, which let the tests cover failures that are hard to
  cause on purpose, such as a server error halfway through a tool call.

## Where AI needed correcting

| What was wrong | How it was noticed | Fix |
| --- | --- | --- |
| The calculator's error messages never reached the AI, because MCP SDK 2 hides ordinary exceptions | A test against the real MCP server failed | Raise `ToolError`, in `d3127ee` |
| An OpenAI account without credit was reported as a rate limit. Claude had assumed the error code, and its own stand-in repeated the mistake, so the tests passed | A request with Ankit's real key | Check the error type, and copy the real error into the stand-in |
| Start-up code changed React state directly in an effect | ESLint | Rewritten before the first frontend commit |
| Hidden buttons cut chat names short, and one usage tile wrapped onto its own row | Looking at the app in a browser | Layout changes |
| The session exporter left out Claude's replies and tool output | Reading a trial export | Exporter rewritten |
| The app said a jacket's original price was 2,871.17, although the user had just said 2,340. `gemini-3.5-flash-lite`, the model Claude picked first, recalculated it with the calculator | Reading a real reply in the browser | Compared two models and two instructions, five tries each. The old setup was right 1 time in 5, the new one 5 in 5 |
| Google's documentation says an invalid key returns 401, but the API returned a plain 400 | Trying a false key before writing the code | Look for the `API_KEY_INVALID` reason |
| The path to MiniAgent's MCP server in `.mcp.json` did not work on Windows | Starting the server from that config | Start it through `cmd` |

## How the output was checked

Results from 18 December 2026 on Windows 11:

| Check | Result |
| --- | --- |
| Backend tests, `pytest` | 69 passed |
| Frontend tests, `npm test` | 10 passed |
| Git hook tests | 23 passed |
| Lint (`ruff`, `eslint`) and frontend build | No errors |
| Browser check with an OpenAI stand-in, before the switch: send, tool call, failure, rename, reload, switch chats while waiting, delete, usage, phone width, light and dark | Worked after the fixes above |
| Stopping the MCP server process while the backend ran | The call failed with a clear message, and the backend reconnected in about 5 seconds |
| Real Gemini API, from a script | Five messages worked. They covered a plain reply, both tools, remembering a name, a failed tool call, and two tools in one turn |
| Real Gemini API, in the browser | Replies, both tools, the tool log, token counts and chat history after a reload worked |

Not checked against the real service: running out of Gemini quota or credit, and blocked
content. Only the stand-in covers those.
