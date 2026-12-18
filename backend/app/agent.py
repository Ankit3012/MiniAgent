"""The loop that lets the model answer, calling MCP tools when it needs them."""

import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from typing import Any

import httpx2
from google import genai
from google.genai import errors, types

from .config import Settings
from .errors import ApiError
from .mcp_client import McpTool, ToolResult

log = logging.getLogger("uvicorn.error")

INSTRUCTIONS = """\
You are MiniAgent, a helpful and concise assistant. Format replies in Markdown.
Write maths as plain text, not LaTeX, because the app cannot show LaTeX.
Use the calculator tool for arithmetic and the text_analyzer tool to measure text, when they
are available, instead of working it out yourself. Reread the conversation first, and do not
recalculate a value the user already gave. If a tool fails, say so plainly.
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


BLOCKED = {
    types.FinishReason.SAFETY,
    types.FinishReason.BLOCKLIST,
    types.FinishReason.PROHIBITED_CONTENT,
    types.FinishReason.SPII,
    types.FinishReason.RECITATION,
}

CallTool = Callable[[str, dict[str, Any]], Awaitable[ToolResult]]


def make_client(settings: Settings) -> genai.Client | None:
    key = settings.gemini_api_key.get_secret_value().strip()
    if not key:
        return None
    return genai.Client(
        api_key=key,
        http_options=types.HttpOptions(
            base_url=settings.gemini_base_url or None,
            timeout=round(settings.gemini_timeout_seconds * 1000),
            retry_options=types.HttpRetryOptions(attempts=2),
        ),
    )


async def run_agent(
    client: genai.Client | None,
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
            "No Gemini API key is set. Add GEMINI_API_KEY to backend/.env and restart the backend.",
        )
    contents = [
        types.Content(
            role="model" if message["role"] == "assistant" else "user",
            parts=[types.Part(text=message["content"])],
        )
        for message in history
    ]
    for round_number in range(settings.max_tool_rounds + 1):
        last_round = round_number == settings.max_tool_rounds
        response = await _generate(
            client, settings.gemini_model, contents, _config(settings, tools, last_round)
        )
        if response.usage_metadata:
            yield _usage(response, settings.gemini_model)
        candidate = response.candidates[0] if response.candidates else None
        calls = response.function_calls or []
        if not calls or candidate.finish_reason != types.FinishReason.STOP:
            yield Reply(_final_text(response, candidate))
            return
        # Send the model's turn back unchanged. It carries signatures that Gemini requires.
        contents.append(candidate.content)
        results = []
        for call in calls:
            arguments = call.args or {}
            run = ToolRun(call.name, arguments, await call_tool(call.name, arguments))
            yield run
            results.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        id=call.id,
                        name=call.name,
                        response={"error" if run.result.is_error else "output": run.result.text},
                    )
                )
            )
        contents.append(types.Content(role="user", parts=results))
    raise ApiError(502, "ai_no_answer", "The AI kept calling tools without giving an answer.")


def _config(
    settings: Settings, tools: list[McpTool], last_round: bool
) -> types.GenerateContentConfig:
    config = types.GenerateContentConfig(
        system_instruction=INSTRUCTIONS,
        max_output_tokens=settings.max_output_tokens,
        # The loop below runs the tools, so that each call can be logged.
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
    if tools:
        config.tools = [
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name=tool.name,
                        description=tool.description,
                        parameters_json_schema=tool.input_schema,
                    )
                    for tool in tools
                ]
            )
        ]
        config.tool_config = types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode="NONE" if last_round else "AUTO"
            )
        )
    return config


def _usage(response: types.GenerateContentResponse, model: str) -> Usage:
    """Gemini reports thinking apart from the reply, but both are output."""
    usage = response.usage_metadata
    return Usage(
        model=response.model_version or model,
        input_tokens=(usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0),
        output_tokens=(usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0),
        total_tokens=usage.total_token_count or 0,
    )


def _final_text(response: types.GenerateContentResponse, candidate: types.Candidate | None) -> str:
    parts = candidate.content.parts if candidate and candidate.content else None
    text = "".join(p.text for p in parts or [] if p.text and not p.thought).strip()
    reason = candidate.finish_reason if candidate else None
    if text:
        if reason not in (None, types.FinishReason.STOP):
            text += "\n\n_This reply was cut off before it was finished._"
        return text
    log.warning("Gemini gave no text: finish=%s feedback=%s", reason, response.prompt_feedback)
    if response.prompt_feedback or reason in BLOCKED:
        raise ApiError(502, "ai_blocked", "Gemini declined to answer this message.")
    raise ApiError(502, "ai_empty", "The AI returned an empty reply. Try again.")


async def _generate(
    client: genai.Client, model: str, contents: list[types.Content], config: Any
) -> types.GenerateContentResponse:
    try:
        return await client.aio.models.generate_content(
            model=model, contents=contents, config=config
        )
    except httpx2.TimeoutException as exc:
        raise ApiError(504, "ai_timeout", "Gemini took too long to answer. Try again.") from exc
    except httpx2.RequestError as exc:
        raise ApiError(502, "ai_unreachable", "Could not reach Gemini. Try again.") from exc
    except errors.APIError as exc:
        raise _explain(exc, model) from exc


def _explain(exc: errors.APIError, model: str) -> ApiError:
    # An invalid key arrives as a general 400, so look for its specific reason too.
    if exc.code in (401, 403) or "API_KEY_INVALID" in str(exc.details):
        return ApiError(
            502, "ai_auth", "Gemini rejected the API key. Check GEMINI_API_KEY in backend/.env."
        )
    match exc.code:
        case 402:
            return ApiError(
                503, "ai_quota", "The Gemini account has no credit left. Check its billing."
            )
        case 404:
            return ApiError(502, "ai_model", f"This API key cannot use the model {model}.")
        case 429:
            return ApiError(
                503, "ai_rate_limit", "The Gemini usage limit was reached. Wait and try again."
            )
        case 503:
            return ApiError(503, "ai_overloaded", "Gemini is overloaded. Try again in a moment.")
        case 504:
            return ApiError(504, "ai_timeout", "Gemini took too long to answer. Try again.")
    log.warning("Gemini request failed: %s %s %s", exc.code, exc.status, exc.message)
    return ApiError(502, "ai_error", "Gemini returned an error. Try again.")
