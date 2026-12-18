# Bug hidden tool errors

- Session: 5a6239f5-d725-48d3-bcbe-8696ded4dd97 (an excerpt)
- Time: 2026-12-18T17:13:27.114Z to 2026-12-18T17:15:02.676Z
- Models: claude-opus-5-5

## Claude

Output:

```text
{"message_id":"cmsg_01UdVqnDn9BN4rAuL7t3Y2MYUd6SgvfDGn48WWGHZoyMbn","thread_id":"cmsg_01UdVqnDn9BN4rAuL7t3Y2MY8xkyzZH9hDG3RFUpH7izwJ"}
```

> Tool: Bash (Run backend lint and tests)

```text
cd ~/Mini-Agent/backend; export PATH="$PWD/.venv/Scripts:$PATH"; ruff format -q .; ruff check .; timeout 200 pytest -q 2>&1 | tail -60
```

Output:

```text
All checks passed!
..F........................................                              [100%]
================================== FAILURES ===================================
____________ test_tool_errors_are_reported_and_keep_the_connection ____________

mcp = <app.mcp_client.McpService object at 0x00000214D1624810>

    async def test_tool_errors_are_reported_and_keep_the_connection(mcp):
        bad = await mcp.call_tool("calculator", {"expression": "1 / 0"})
>       assert bad.is_error and "divide by zero" in bad.text
E       AssertionError: assert (True and 'divide by zero' in 'Error executing tool calculator')
E        +  where True = ToolResult(text='Error executing tool calculator', is_error=True, duration_ms=9).is_error
E        +  and   'Error executing tool calculator' = ToolResult(text='Error executing tool calculator', is_error=True, duration_ms=9).text

tests\test_mcp.py:37: AssertionError
---------------------------- Captured stderr call -----------------------------
Tool 'calculator' raised an unexpected exception
Traceback (most recent call last):
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\tools\base.py", line 179, in run
    result = await self.fn_metadata.call_fn(self.fn, self.is_async, validated, pass_directly)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\utilities\func_metadata.py", line 164, in call_fn
    return await anyio.to_thread.run_sync(functools.partial(fn, **kwargs))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\anyio\to_thread.py", line 65, in run_sync
    return await get_async_backend().run_sync_in_worker_thread(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2779, in run_sync_in_worker_thread
    return await future
           ^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 1124, in run
    result = context.run(func, *args)
             ^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\mcp_server\server.py", line 24, in calculator
    return calculate(expression)
           ^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\mcp_server\calculator.py", line 79, in calculate
    raise ValueError("Cannot divide by zero") from None
ValueError: Cannot divide by zero

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\server.py", line 442, in _handle_call_tool
    return await self.call_tool(params.name, params.arguments or {}, context)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\server.py", line 548, in call_tool
    return await self._tool_manager.call_tool(name, arguments, context, convert_result=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\tools\tool_manager.py", line 87, in call_tool
    return await tool.run(arguments, context, convert_result=convert_result)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "~\Mini-Agent\backend\.venv\Lib\site-packages\mcp\server\mcpserver\tools\base.py", line 213, in run
    raise UnexpectedToolError(f"Error executing tool {self.name}") from exc
mcp.server.mcpserver.exceptions.UnexpectedToolError: Error executing tool calculator
=========================== short test summary info ===========================
FAILED tests/test_mcp.py::test_tool_errors_are_reported_and_keep_the_connection
1 failed, 42 passed in 8.90s
```

> Tool: Bash (Commit MCP work, add the AI chat, usage and tool log APIs, run tests)

```text
cd ~/Mini-Agent/backend; export PATH="$PWD/.venv/Scripts:$PATH"
python - <<'E'
import inspect, mcp.server.mcpserver.exceptions as e; print([n for n in dir(e) if 'Error' in n]); print(inspect.getsource(e.ToolError))
p='mcp_server/server.py'; s=open(p).read()
s=s.replace('from mcp.server import MCPServer\n','from mcp.server import MCPServer\nfrom mcp.server.mcpserver.exceptions import ToolError\n')
s=s.replace('    return calculate(expression)\n','''    try:
        return calculate(expression)
    except ValueError as exc:
        # The SDK hides the message of any other exception from the caller.
        raise ToolError(str(exc)) from exc
''')
open(p,'w',newline='\n').write(s)
p='app/main.py'; s=open(p).read()
s=s.replace('from .routes import sessions\n','from .mcp_client import McpService\nfrom .routes import sessions\n')
s=s.replace('''        yield
        engine.dispose()''','''        app.state.mcp = McpService()
        await app.state.mcp.start()
        try:
            yield
        finally:
            await app.state.mcp.stop()
            engine.dispose()''')
open(p,'w',newline='\n').write(s)
E
ruff format -q .; ruff check --fix -q .; timeout 200 pytest -q 2>&1 | tail -12
T='Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
git add -A . && git commit -qm "Add an MCP server with two tools and connect the backend to it" -m "The server runs as its own process over stdio. The calculator parses arithmetic itself, so model output is never executed." -m "$T"

cat > app/agent.py <<'E'
"""The loop that lets the model answer, calling MCP tools when it needs them."""

import json
import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from typing import Any

import openai
from openai import AsyncOpenAI

from .config import Settings
from .errors import ApiError
from .mcp_client import McpTool, ToolResult

log = logging.getLogger("uvicorn.error")

INSTRUCTIONS = """\
You are MiniAgent, a helpful and concise assistant. Format replies in Markdown.
Use the calculator tool for arithmetic and the text_analyzer tool to measure text, when they
are available, instead of working it out yourself. If a tool fails, say so plainly.
Never claim to have used a tool that you did not call."""


@dataclass(frozen=True)
class Usage:
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


@dataclass(frozen=True)
class ToolRun:
    name: str
    arguments: dict[str, Any]
    result: ToolResult


@dataclass(frozen=True)
class Reply:
    text: str


CallTool = Callable[[str, dict[str, Any]], Awaitable[ToolResult]]


def make_client(settings: Settings) -> AsyncOpenAI | None:
    key = settings.openai_api_key.get_secret_value().strip()
    if not key:
        return None
    return AsyncOpenAI(
        api_key=key,
        base_url=settings.openai_base_url or None,
        timeout=settings.openai_timeout_seconds,
        max_retries=1,
    )


async def run_agent(
    client: AsyncOpenAI | None,
    settings: Settings,
    history: list[dict[str, str]],
    tools: list[McpTool],
    call_tool: CallTool,
) -> AsyncIterator[Usage | ToolRun | Reply]:
    """Yield what happens as it happens, so the caller can save it before any later failure."""
    if client is None:
        raise ApiError(
            503,
            "ai_not_configured",
            "No OpenAI API key is set. Add OPENAI_API_KEY to backend/.env and restart the backend.",
        )
    tool_definitions = [
        {
            "type": "function",
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
            "strict": False,
        }
        for tool in tools
    ]
    items: list[Any] = list(history)
    for round_number in range(settings.max_tool_rounds + 1):
        request: dict[str, Any] = {}
        if tool_definitions:
            last_round = round_number == settings.max_tool_rounds
            request = {"tools": tool_definitions, "tool_choice": "none" if last_round else "auto"}
        response = await _create(
            client,
            model=settings.openai_model,
            instructions=INSTRUCTIONS,
            input=items,
            max_output_tokens=settings.max_output_tokens,
            **request,
        )
        if response.usage:
            yield Usage(
                response.model,
                response.usage.input_tokens,
                response.usage.output_tokens,
                response.usage.total_tokens,
            )
        calls = [item for item in response.output if item.type == "function_call"]
        if response.status != "completed" or not calls:
            yield Reply(_final_text(response))
            return
        items += response.output
        for call in calls:
            run = await _run_tool(call.name, call.arguments, call_tool)
            yield run
            items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": f"Error: {run.result.text}" if run.result.is_error else run.result.text,
                }
            )
    raise ApiError(502, "ai_no_answer", "The AI kept calling tools without giving an answer.")


async def _run_tool(name: str, raw_arguments: str, call_tool: CallTool) -> ToolRun:
    try:
        arguments = json.loads(raw_arguments)
    except json.JSONDecodeError:
        arguments = None
    if not isinstance(arguments, dict):
        message = "The arguments were not a valid JSON object."
        return ToolRun(name, {"raw": raw_arguments}, ToolResult(message, True, 0))
    return ToolRun(name, arguments, await call_tool(name, arguments))


def _final_text(response: Any) -> str:
    if response.status == "failed":
        log.warning("OpenAI response failed: %s", response.error)
        raise ApiError(502, "ai_error", "OpenAI could not finish the reply. Try again.")
    parts = [
        par
[24354 more characters]
```

Output:

```text
Claude Code did not run this command: it is too long to hand to the shell on Windows in one piece, and it does not fit when sent in pieces either. Save it as a script file outside /tmp, with the Write tool for example, then run that file with a short command.
```

> Tool: Bash (Fix tool error messages, connect MCP at startup, run tests)

```text
cd ~/Mini-Agent/backend; export PATH="$PWD/.venv/Scripts:$PATH"
python - <<'E'
p='mcp_server/server.py'; s=open(p).read()
s=s.replace('from mcp.server import MCPServer\n','from mcp.server import MCPServer\nfrom mcp.server.mcpserver.exceptions import ToolError\n')
s=s.replace('    return calculate(expression)\n','''    try:
        return calculate(expression)
    except ValueError as exc:
        # The SDK hides the message of any other exception from the caller.
        raise ToolError(str(exc)) from exc
''')
open(p,'w',newline='\n').write(s)
p='app/main.py'; s=open(p).read()
s=s.replace('from .routes import sessions\n','from .mcp_client import McpService\nfrom .routes import sessions\n')
s=s.replace('''        yield
        engine.dispose()''','''        app.state.mcp = McpService()
        await app.state.mcp.start()
        try:
            yield
        finally:
            await app.state.mcp.stop()
            engine.dispose()''')
open(p,'w',newline='\n').write(s)
E
ruff format -q .; ruff check --fix .; timeout 200 pytest -q 2>&1 | tail -12
T='Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
git status --short | head -20
```
