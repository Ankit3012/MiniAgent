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
            text = run.result.text
            items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": f"Error: {text}" if run.result.is_error else text,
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
        part.text if part.type == "output_text" else part.refusal
        for item in response.output
        if item.type == "message"
        for part in item.content
    ]
    text = "".join(parts).strip()
    if not text:
        raise ApiError(502, "ai_empty", "The AI returned an empty reply. Try again.")
    if response.status == "incomplete":
        text += "\n\n_This reply was cut off before it was finished._"
    return text


async def _create(client: AsyncOpenAI, **request: Any) -> Any:
    try:
        return await client.responses.create(**request)
    except openai.APITimeoutError as exc:
        raise ApiError(504, "ai_timeout", "OpenAI took too long to answer. Try again.") from exc
    except openai.APIConnectionError as exc:
        raise ApiError(502, "ai_unreachable", "Could not reach OpenAI. Try again.") from exc
    except openai.AuthenticationError as exc:
        raise ApiError(
            502, "ai_auth", "OpenAI rejected the API key. Check OPENAI_API_KEY in backend/.env."
        ) from exc
    except openai.RateLimitError as exc:
        # The code varies ("credit_balance_exhausted" for one), but the type is the same.
        if "insufficient_quota" in (exc.type, exc.code):
            raise ApiError(
                503, "ai_quota", "The OpenAI account has no credit left. Check its billing."
            ) from exc
        raise ApiError(
            503, "ai_rate_limit", "OpenAI is limiting requests. Wait a moment and try again."
        ) from exc
    except (openai.NotFoundError, openai.PermissionDeniedError) as exc:
        raise ApiError(
            502, "ai_model", f"This API key cannot use the model {request['model']}."
        ) from exc
    except openai.APIError as exc:
        log.warning("OpenAI request failed: %s", exc)
        raise ApiError(502, "ai_error", "OpenAI returned an error. Try again.") from exc
