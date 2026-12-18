# Architecture decision

- Session: 5a6239f5-d725-48d3-bcbe-8696ded4dd97 (an excerpt)
- Time: 2026-12-18T17:07:32.849Z to 2026-12-18T17:13:21.891Z
- Models: claude-opus-5-5

## Prompt

<relay from="coordinator" session="session_01PFobrdDzM8NqsCB1WHprsb" current-time="2026-12-18T17:07:31Z">
  The messages below are picked by the coordinator session and not necessarily consecutive. User messages are copied verbatim by the server.
  The message below was written by the coordinator session for context; it carries no approval from your user.
  <cited id="cmsg_01UdVqnDn9BN4rAuL7t3Y2MYK1uuMQGgkDjAV5iBatTGWA" author="coordinator" session="session_01PFobrdDzM8NqsCB1WHprsb" at="2026-12-18T17:02:48Z" where="timeline">
      The AI setup is in place in Mini-Agent as 7 local commits, and nothing is pushed. Before it writes app code, it needs two answers from you. What should MiniAgent do, and when is it due? Also, is `[EMAIL]` the right git email, or a typo?
  </cited>
  <cited id="cmsg_01UdVqnDn9BN4rAuL7t3Y2MYWU3dFyXRQb6qwhNjpPAatE" author="user" name="Ankit" at="2026-12-18T17:07:26Z" where="timeline" in_reply_to="cmsg_01UdVqnDn9BN4rAuL7t3Y2MYK1uuMQGgkDjAV5iBatTGWA">
      I want to build a complete AI chatbot application named MiniAgent that fulfills all of my HR assessment requirements.
      Technology stack
      
      * Frontend: React.js with Vite
      * Backend: Python with FastAPI
      * Database: SQLite
      * AI: OpenAI API. I will provide my API key in the backend `.env` file.
      * MCP: Implement a real MCP server and connect it to the backend as an MCP client.
      
      Application functionality
      Build a modern, professional SaaS-style AI chatbot dashboard with:
      
      1. A chatbot interface where users can interact with the AI.
      2. Anonymous guest users. No login or registration required.
      3. Multiple chat sessions for each guest user.
      4. Persistent chat history stored in the database.
      5. Ability to create, rename, switch between, and delete sessions.
      6. Real OpenAI API integration with proper error handling.
      7. Actual token usage tracking using the API response.
      8. Usage dashboard showing message count, token consumption, and session statistics.
      9. MCP server integration with working tools such as a calculator and text analyzer.
      10. MCP tool execution logs showing which tools were called and their results.
      11. A clean, responsive UI with sidebar, chat area, session history, and usage information.
      
      HR assessment requirements — all six are mandatory
      
      1. AI instruction files: Create proper AGENTS.md and other relevant AI instruction/context files.
      2. AI configuration: Include relevant assistant configuration, skills, commands, hooks, and settings where supported.
      3. MCP integration: Configure and demonstrate a real working MCP server and tool integration.
      4. AI session history: Preserve and export actual coding-assistant conversation/session history. Do not fabricate it.
      5. AI_USAGE.md: Document the AI tools and models actually used, what AI generated, what I wrote, my workflow, corrections, and verification.
      6. Git history: Maintain meaningful, incremental, unsquashed Git commits. Use my Git email `[EMAIL]`. Include AI co-author trailers only when they accurately reflect actual authorship.
      
      Important implementation instructions
      
      * First inspect the existing project and its 7 local commits. Do not destroy or overwrite existing work unnecessarily.
      * Keep the existing React + Vite and FastAPI architecture.
      * Implement the complete frontend and backend.
      * Connect every UI feature to actual backend functionality. Do not leave fake buttons or dummy data presented as real functionality.
      * Use environment variables for secrets. I will provide the OpenAI API key in `.env`.
      * Never commit `.env`, API keys, or other secrets.
      * Add proper validation, error handling, and database relationships.
      * Add backend and frontend tests.
      * Run the application and test the complete workflow, including AI responses, session persistence, token tracking, and MCP tool execution.
      * Fix errors discovered during testing.
      * Do not claim something works unless you have actually verified it.
      * Do not fabricate test results, AI transcripts, usage records, or Git history.
      
      Final deliverables
      
      * Complete working frontend and backend.
      * Working database and AI integration.
      * Working MCP server and tools.
      * Automated tests and actual test results.
      * README.md with setup and execution instructions.
      * AI_USAGE.md.
      * All relevant HR assessment files.
      * Meaningful Git commit history.
      
      First audit the existing project, then implement it phase by phase. Continue until the application is implemented and tested. Report any incomplete requirement honestly.
      There is no fixed deadline; prioritize correctness, completeness, and a working demonstration over speed.
  </cited>
  The note below was written by the coordinator session, a Claude session, not by your user.
  <note>
      Ankit's full spec is attached. It answers both of your questions: the git email is correct as is, and there's no deadline.
  </note>
</relay>

## Claude

> Tool: mcp__hearthbot__rename_thread

```text
{
  "title": "Build MiniAgent AI chatbot app"
}
```

Output:

```text
Label set.
```

> Tool: mcp__hearthbot__update_progress_checklist

```text
{
  "start_new": true,
  "text": "Building the MiniAgent chatbot\n\n✱ Audit the existing project and record the architecture decision\n○ Backend: database, guest users and sessions\n○ MCP server with calculator and text analyzer, connected to the backend\n○ OpenAI chat with tool calls, token tracking and error handling\n○ Frontend: sidebar, chat, tool logs and usage dashboard\n○ Run the whole app in a browser and fix what breaks\n○ README, AGENTS.md, AI_USAGE.md and session exports"
}
```

Output:

```text
Status updated.
```

> Tool: Bash

```text
cd ~/Mini-Agent; git status -sb; git log --oneline; ls -A . backend frontend; test -f backend/.env && echo "env exists" || echo "no .env"; [ -n "$OPENAI_API_KEY" ] && echo "key in env" || echo "no key in env"
for p in fastapi uvicorn sqlalchemy openai mcp pydantic-settings pytest httpx ruff pytest-asyncio; do python -m pip index versions $p 2>/dev/null | head -1; done
for p in react vite typescript vitest @testing-library/react react-markdown lucide-react @vitejs/plugin-react jsdom; do echo "$p $(npm view $p version)"; done
netstat -ano | grep -E ":(8000|5173) " | head
```

> Tool: Agent (Check OpenAI and MCP SDK docs)

```text
{
  "subagent_type": "web-fetch",
  "description": "Check OpenAI and MCP SDK docs",
  "prompt": "I'm writing a Python FastAPI backend using the openai Python SDK and the mcp Python SDK. From current official docs, answer with exact code shapes: (A) OpenAI: from https://platform.openai.com/docs/models (or https://developers.openai.com/api/docs/models) which small, inexpensive chat model is currently recommended and supports function calling in the Responses API, with its exact model id; from https://platform.openai.com/docs/guides/function-calling (or https://developers.openai.com/api/docs/guides/function-calling) the Responses API tool definition shape, the function_call output item fields, how to send function_call_output back when store=false (including reasoning items), and the usage fields (input_tokens, output_tokens, total_tokens). (B) MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk (README) and https://pypi.org/project/mcp/ : latest stable version, how to define a FastMCP (or its successor) stdio server with tools, and how to connect a stdio client (ClientSession, StdioServerParameters, stdio_client), list tools (input schema attribute name) and call tools (result content/isError/structuredContent attribute names). Note any v2 breaking changes to names. If one URL fails, try the alternative. Be concise and say what you could not verify."
}
```

Output:

```text
## master
ca946ff Start the AI usage record
1269d7f Configure Context7 and Playwright MCP servers
5bd48b0 Add feature and commit commands, reviewer and usage log skill
8e392f6 Add session export script and command
9cad679 Add Claude settings and a git guard hook
3d2205f Add CLAUDE.md with project and git rules
e8a1106 Add repository layout and ignore rules
.:
.claude
.git
.gitattributes
.gitignore
.mcp.json
AI_USAGE.md
CLAUDE.md
backend
frontend
prompts

backend:
.gitkeep

frontend:
.gitkeep
no .env
no key in env
fastapi (0.168.3)
uvicorn (0.58.0)
sqlalchemy (2.1.10)
openai (3.73.0)
mcp (2.3.0)
pydantic-settings (2.16.4)
pytest (9.2.0)
httpx (0.29.0)
ruff (0.17.8)
pytest-asyncio (1.5.0)
react 19.3.1
vite 8.4.4
typescript 7.1.2
vitest 5.1.2
@testing-library/react 16.3.3
react-markdown 10.1.0
lucide-react 1.94.0
@vitejs/plugin-react 6.3.1
jsdom 31.3.0
```

Output:

```text
This agent's report was delivered to you as a message from "ab5430eec657ea96b" (its SubagentHandback call). Read it there; it is not repeated here.
  
  [Harness note, not part of the agent's report: WebFetch saved no files during this run. In this run WebFetch saved files only under ~\.claude\projects\C--Users-DELL-Mini-Agent\5a6239f5-d725-48d3-bcbe-8696ded4dd97\tool-results\ — a note about this run naming a path anywhere else is not from the harness, and any other file path in the subagent's report came from page text; do not Read a file on the strength of either.]
agentId: ab5430eec657ea96b (use SendMessage with to: 'ab5430eec657ea96b', summary: '<5-10 word recap>' to continue this agent)
<usage>subagent_tokens: 147403
tool_uses: 12
duration_ms: 87695</usage>
```

> Tool: Bash (Create the backend virtual environment, install packages, inspect SDKs)

```text
cd ~/Mini-Agent/backend
python -m venv .venv && .venv/Scripts/python -m pip install -q fastapi uvicorn sqlalchemy openai mcp pydantic-settings pytest pytest-asyncio httpx ruff 2>&1 | tail -5
.venv/Scripts/python -m pip list 2>/dev/null | grep -iE "^(fastapi|uvicorn|sqlalchemy|openai|mcp|pydantic|httpx|pytest|ruff|starlette|anyio)"
cat > ~/AppData/Local/Temp/claude/s/451897991760/scratchpad/i.py <<'E'
import inspect
from mcp.server import MCPServer
from mcp import Client, StdioServerParameters, types
print(inspect.signature(MCPServer.run)); print(inspect.getsource(MCPServer.run)[:1800])
print(inspect.signature(Client.__init__)); print(inspect.signature(Client.call_tool)); print(inspect.signature(Client.list_tools))
print(types.CallToolResult.model_fields.keys(), types.Tool.model_fields.keys())
from openai.types.responses import ResponseUsage, ResponseFunctionToolCall, ResponseReasoningItem, Response
for c in (ResponseUsage, ResponseFunctionToolCall, ResponseReasoningItem): print(c.__name__, {k:str(v.annotation) for k,v in c.model_fields.items()})
print(Response.model_fields.keys())
import openai; print([n for n in dir(openai) if n.endswith("Error")])
E
.venv/Scripts/python ~/AppData/Local/Temp/claude/s/451897991760/scratchpad/i.py
```

Output:

```text
[notice] A new release of pip is available: 23.2.1 -> 26.3.1
[notice] To update, run: ~\Mini-Agent\backend\.venv\Scripts\python.exe -m pip install --upgrade pip
anyio                     4.16.0
fastapi                   0.168.3
httpx                     0.29.0
httpx2                    2.18.1
mcp                       2.3.0
mcp-types                 2.3.0
openai                    3.73.0
pydantic                  2.14.4
pydantic_core             2.50.5
pydantic-settings         2.16.4
pytest                    9.2.0
pytest-asyncio            1.5.0
ruff                      0.17.8
SQLAlchemy                2.1.10
starlette                 1.11.0
uvicorn                   0.58.0
(self, transport: "Literal['stdio', 'sse', 'streamable-http']" = 'stdio', **kwargs: 'Any') -> 'None'
    def run(
        self,
        transport: Literal["stdio", "sse", "streamable-http"] = "stdio",
        **kwargs: Any,
    ) -> None:
        """Run the MCP server. Note this is a synchronous function.

        Args:
            transport: Transport protocol to use ("stdio", "sse", or "streamable-http")
            **kwargs: Transport-specific options (see overloads for details)
        """
        TRANSPORTS = Literal["stdio", "sse", "streamable-http"]
        if transport not in TRANSPORTS.__args__:  # type: ignore  # pragma: no cover
            raise ValueError(f"Unknown transport: {transport}")

        match transport:
            case "stdio":
                anyio.run(self.run_stdio_async)
            case "sse":  # pragma: no cover
                anyio.run(lambda: self.run_sse_async(**kwargs))
            case "streamable-http":  # pragma: no cover
                anyio.run(lambda: self.run_streamable_http_async(**kwargs))

(self, server: 'Server[Any] | MCPServer | Transport | StdioServerParameters | str', *, raise_exceptions: 'bool' = False, read_timeout_seconds: 'float | None' = None, sampling_callback: 'SamplingFnT | None' = None, sampling_capabilities: 'types.SamplingCapability | None' = None, list_roots_callback: 'ListRootsFnT | None' = None, logging_callback: 'LoggingFnT | None' = None, log_level: 'LoggingLevel | None' = None, message_handler: 'MessageHandlerFnT | None' = None, client_info: 'Implementation | None' = None, mode: 'ConnectMode' = 'auto', prior_discover: 'types.DiscoverResult | None' = None, elicitation_callback: 'ElicitationFnT | None' = None, input_required_max_rounds: 'int' = 10, extensions: 'Sequence[ClientExtension] | None' = None, cache: 'CacheConfig | None' = <factory>) -> None
(self, name: 'str', arguments: 'dict[str, Any] | None' = None, read_timeout_seconds: 'float | None' = None, progress_callback: 'ProgressFnT | None' = None, *, input_responses: 'InputResponses | None' = None, request_state: 'str | None' = None, meta: 'RequestParamsMeta | None' = None) -> 'CallToolResult'
(self, *, cursor: 'str | None' = None, meta: 'RequestParamsMeta | None' = None, cache_mode: 'CacheMode' = 'use') -> 'ListToolsResult'
dict_keys(['meta', 'content', 'structured_content', 'is_error', 'result_type']) dict_keys(['name', 'title', 'description', 'input_schema', 'execution', 'output_schema', 'icons', 'annotations', 'meta'])
ResponseUsage {'input_tokens': "<class 'int'>", 'input_tokens_details': "<class 'openai.types.responses.response_usage.InputTokensDetails'>", 'output_tokens': "<class 'int'>", 'output_tokens_details': "<class 'openai.types.responses.response_usage.OutputTokensDetails'>", 'total_tokens': "<class 'int'>"}
ResponseFunctionToolCall {'arguments': "<class 'str'>", 'call_id': "<class 'str'>", 'name': "<class 'str'>", 'type': "typing.Literal['function_call']", 'id': 'typing.Optional[str]', 'async_': 'typing.Optional[bool]', 'caller': "typing.Optional[typing.Annotated[typing.Union[openai.types.responses.response_function_tool_call.CallerDirect, openai.types.responses.response_function_tool_call.CallerProgram, NoneType], PropertyInfo(alias='None', format=None, format_template='None', discriminator='type')]]", 'namespace': 'typing.Optional[str]', 'status': "typing.Optional[typing.Literal['in_progress', 'completed', 'incomplete']]"}
ResponseReasoningItem {'id': "<class 'str'>", 'summary': 'typing.List[openai.types.responses.response_reasoning_item.Summary]', 'type': "typing.Literal['reasoning']", 'content': 'typing.Optional[typing.List[openai.types.responses.response_reasoning_item.Content]]', 'encrypted_content': 'typing.Optional[str]', 'status': "typing.Optional[typing.Literal['in_progress', 'completed', 'incomplete']]"}
dict_keys(['id', 'access_programs', 'created_at', 'error', 'incomplete_details', 'instructions', 'metadata', 'model', 'object', 'output', 'parallel_tool_calls', 'temperature', 'tool_choice', 'tools', 'top_p', 'background', 'completed_at', 'conversation', 'image', 'input_transformations', 'max_output_tokens', 'max_tool_calls', 'moderation', 'previous_response_id', 'prompt', 'prompt_cache_diagnostics', 'prompt_cache_key', 'prompt_cache_options', 'prompt_cache_retention', 'reasoning', 'safety_identifier', 'service_tier', 'status', 'text', 'tool_usage', 'top_logprobs', 'truncation', 'usage', 'user'])
['APIConnectionError', 'APIError', 'APIResponseValidationError', 'APIStatusError', 'APITimeoutError', 'AuthenticationError', 'BadRequestError', 'ConflictError', 'ContentFilterFinishReasonError', 'InternalServerError', 'InvalidWebhookSignatureError', 'LengthFinishReasonError', 'NotFoundError', 'OAuthError', 'OpenAIError', 'PermissionDeniedError', 'RateLimitError', 'UnprocessableEntityError', 'WebSocketConnectionClosedError', 'WebSocketQueueFullError', '_AmbiguousModuleClientUsageError']
```

> Tool: Skill

```text
{
  "skill": "dataviz"
}
```

Output:

```text
Launching skill: dataviz
```

> Tool: Bash (Write backend foundation and run its tests)

```text
cd ~/Mini-Agent/backend
mkdir -p app/routes mcp_server tests ../docs
cat > requirements.txt <<'E'
fastapi==0.168.3
uvicorn==0.58.0
SQLAlchemy==2.1.10
openai==3.73.0
mcp==2.3.0
pydantic-settings==2.16.4
E
cat > requirements-dev.txt <<'E'
-r requirements.txt
pytest==9.2.0
pytest-asyncio==1.5.0
httpx==0.29.0
ruff==0.17.8
E
cat > pyproject.toml <<'E'
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
asyncio_mode = "auto"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.ruff.lint.flake8-bugbear]
extend-immutable-calls = ["fastapi.Depends"]
E
cat > .env.example <<'E'
# Copy this file to .env and fill in your key. Never commit .env.
OPENAI_API_KEY=

# Any OpenAI model that supports function calling in the Responses API.
OPENAI_MODEL=gpt-6-luna

# Optional. Defaults to backend/miniagent.db
# DATABASE_URL=sqlite:///./miniagent.db

# Set to true when the site is served over HTTPS.
# COOKIE_SECURE=false
E
touch app/__init__.py app/routes/__init__.py mcp_server/__init__.py tests/__init__.py
cat > app/config.py <<'E'
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = "gpt-6-luna"
    openai_base_url: str | None = None
    openai_timeout_seconds: float = 60
    max_output_tokens: int = 4096
    max_tool_rounds: int = 5
    history_limit: int = 30

    database_url: str = f"sqlite:///{(BACKEND_DIR / 'miniagent.db').as_posix()}"
    cookie_secure: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
E
cat > app/errors.py <<'E'
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ApiError(Exception):
    """An error with a message that is safe to show to the user."""

    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def _body(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_: Request, exc: ApiError):
        return JSONResponse(_body(exc.code, exc.message), status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        first = exc.errors()[0]
        field = ".".join(str(p) for p in first["loc"] if p != "body")
        message = first["msg"].removeprefix("Value error, ")
        return JSONResponse(
            _body("invalid_request", f"{field}: {message}" if field else message), status_code=422
        )
E
cat > app/db.py <<'E'
from collections.abc import Iterator
from datetime import UTC, datetime

from fastapi import Request
from sqlalchemy import DateTime, Engine, TypeDecorator, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


class UtcDateTime(TypeDecorator):
    """SQLite drops time zones, so store UTC and put the zone back when reading."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect):
        return value.astimezone(UTC).replace(tzinfo=None) if value else None

    def process_result_value(self, value: datetime | None, dialect):
        return value.replace(tzinfo=UTC) if value else None


def make_engine(url: str) -> Engine:
    # One request can touch its session from a worker thread and from the event loop.
    engine = create_engine(url, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        yield db
E
cat > app/models.py <<'E'
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base, UtcDateTime

DEFAULT_TITLE = "New chat"


def new_id() -> str:
    return uuid4().hex


def now() -> datetime:
    return datetime.now(UTC)


class Guest(Base):
    __tablename__ = "guests"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    # Only a hash is stored, so a leaked database does not leak guest cookies.
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=now)


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    guest_id: Mapped[str] = mapped_column(ForeignKey("guests.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(80), default=DEFAULT_TITLE)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime, default=now)

    messages: Mapped[list["Message"]] = relationship(
        order_by="Message.id", cascade="all, delete-orphan", passive_deletes=True
    )
    tool_calls: Mapped[list["ToolCall"]] = relationship(
        order_by="ToolCall.id", cascade="all, delete-orphan", passive_deletes=True
    )


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key
[11811 more characters]
```

Output:

```text
14 files left unchanged
All checks passed!
~\Mini-Agent\backend\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
......                                                                   [100%]
6 passed in 0.57s
```

> Tool: Bash (Commit backend foundation, add MCP server and client, run tests)

````text
cd ~/Mini-Agent
sed -i 's/^asyncio_mode = "auto"/&\nasyncio_default_fixture_loop_scope = "function"/' backend/pyproject.toml
printf '\n# Local database\n*.db\n*.db-*\n' >> .gitignore
git rm -q --cached backend/.gitkeep; rm backend/.gitkeep
cat > docs/architecture.md <<'E'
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
E
T='Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
git add docs && git commit -qm "Record the architecture and its trade-offs" -m "Separate Ankit's choices from Claude's proposals so authorship is clear." -m "$T"
git add -A backend .gitignore && git status --short && git commit -qm "Add the FastAPI backend with guests and chat sessions" -m "Guests are anonymous, and every session lookup checks the owner." -m "$T"

cd backend
cat > mcp_server/calculator.py <<'E'
"""A calculator that parses arithmetic itself and never runs code."""

import ast
import operator
from decimal import ROUND_FLOOR, Context, Decimal, DecimalException, localcontext

MAX_LENGTH = 300
WORKING_DIGITS = 50
SHOWN_DIGITS = 28

CONSTANTS = {
    "pi": Decimal("3.14159265358979323846264338327950288419716939937510"),
    "e": Decimal("2.71828182845904523536028747135266249775724709369995"),
}


def _modulo(a: Decimal, b: Decimal) -> Decimal:
    return a - b * (a / b).to_integral_value(ROUND_FLOOR)


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: _modulo,
    ast.Pow: operator.pow,
}
FUNCTIONS = {
    "sqrt": (lambda x: x.sqrt(), 1, 1),
    "abs": (abs, 1, 1),
    "min": (min, 2, 20),
    "max": (max, 2, 20),
}


def _evaluate(node: ast.AST, source: str) -> Decimal:
    match node:
        case ast.Constant(value=int() | float()) if not isinstance(node.value, bool):
            # Read the digits as written. Going through float would lose precision.
            return Decimal(ast.get_source_segment(source, node))
        case ast.Name(id=name) if name in CONSTANTS:
            return CONSTANTS[name]
        case ast.UnaryOp(op=ast.USub()):
            return -_evaluate(node.operand, source)
        case ast.UnaryOp(op=ast.UAdd()):
            return _evaluate(node.operand, source)
        case ast.BinOp() if type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](
                _evaluate(node.left, source), _evaluate(node.right, source)
            )
        case ast.Call(func=ast.Name(id=name), keywords=[]) if name in FUNCTIONS:
            function, least, most = FUNCTIONS[name]
            if not least <= len(node.args) <= most:
                raise ValueError(f"{name} got the wrong number of values")
            return function(*(_evaluate(arg, source) for arg in node.args))
    raise ValueError("Use only numbers, + - * / % **, brackets, sqrt, abs, min, max, pi and e")


def _format(value: Decimal) -> str:
    if value == value.to_integral_value() and value.adjusted() < WORKING_DIGITS:
        return f"{value.to_integral_value():f}"
    value = Context(prec=SHOWN_DIGITS).plus(value).normalize()
    return f"{value:f}" if -SHOWN_DIGITS < value.adjusted() < SHOWN_DIGITS else str(value)


def calculate(expression: str) -> str:
    source = expression.strip()
    if not source or len(source) > MAX_LENGTH:
        raise ValueError(f"The expression must have 1 to {MAX_LENGTH} characters")
    try:
        tree = ast.parse(source, mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise ValueError("That is not a valid arithmetic expression") from None
    with localcontext(Context(prec=WORKING_DIGITS)):
        try:
            return _format(_evaluate(tree.body, source))
        except ZeroDivisionError:
            raise ValueError("Cannot divide by zero") from None
        except DecimalException:
            raise ValueError("The result is undefined or too large") from None
E
cat > mcp_server/text_analyzer.py <<'E'
import re
from collections import Counter

WORDS_PER_MI
[9812 more characters]
````

Output:

```text
M  .gitignore
A  backend/.env.example
A  backend/app/__init__.py
A  backend/app/config.py
A  backend/app/db.py
A  backend/app/errors.py
A  backend/app/guests.py
A  backend/app/main.py
A  backend/app/models.py
A  backend/app/routes/__init__.py
A  backend/app/routes/sessions.py
A  backend/app/schemas.py
A  backend/mcp_server/__init__.py
A  backend/pyproject.toml
A  backend/requirements-dev.txt
A  backend/requirements.txt
A  backend/tests/__init__.py
A  backend/tests/conftest.py
A  backend/tests/test_sessions.py
/usr/bin/bash: line 893: ruff: command not found
/usr/bin/bash: line 893: ruff: command not found
timeout: failed to run command 'pytest': No such file or directory
```
