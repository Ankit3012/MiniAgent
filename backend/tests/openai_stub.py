"""A local stand-in for the OpenAI Responses API, for tests only. It is not an AI.

The last user message controls it:
  calc: 2 + 2         asks for the calculator tool, then repeats the tool result
  analyze: some text  asks for the text_analyzer tool, then repeats the tool result
  loop                asks for a tool every time it is allowed to
  tool then fail      asks for a tool, then returns a server error
  fail: 401           returns that HTTP status ("fail: quota" is a 429 with no credit left)
  slow                answers after two seconds
  empty, cut off, refuse
Anything else is echoed. Token counts are fixed: 100 in and 20 out for each response.

Run it for a manual check with: python -m tests.openai_stub
"""

import asyncio
import json
from itertools import count

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

PORT = 8099


def create_stub() -> FastAPI:
    app = FastAPI()
    app.state.requests = []
    ids = count(1)

    def respond(body: dict, output: list[dict], status: str = "completed") -> dict:
        return {
            "id": f"resp_{next(ids)}",
            "object": "response",
            "created_at": 0,
            "model": body["model"],
            "status": status,
            "output": output,
            "parallel_tool_calls": True,
            "tool_choice": "auto",
            "tools": [],
            "usage": {
                "input_tokens": 100,
                "input_tokens_details": {"cached_tokens": 0},
                "output_tokens": 20,
                "output_tokens_details": {"reasoning_tokens": 0},
                "total_tokens": 120,
            },
        }

    def message(text: str, kind: str = "output_text") -> dict:
        part = {"type": kind, "refusal" if kind == "refusal" else "text": text}
        if kind == "output_text":
            part["annotations"] = []
        return {
            "id": f"msg_{next(ids)}",
            "type": "message",
            "role": "assistant",
            "status": "completed",
            "content": [part],
        }

    def call(name: str, arguments: dict) -> dict:
        number = next(ids)
        return {
            "id": f"fc_{number}",
            "call_id": f"call_{number}",
            "type": "function_call",
            "name": name,
            "arguments": json.dumps(arguments),
            "status": "completed",
        }

    def error(status: int, code: str, kind: str = "stub_error") -> JSONResponse:
        body = {"error": {"message": "stub", "code": code, "type": kind}}
        return JSONResponse(body, status_code=status)

    @app.post("/v1/responses")
    async def responses(request: Request):
        body = await request.json()
        app.state.requests.append(body)
        last = body["input"][-1]
        text = next(i["content"] for i in reversed(body["input"]) if i.get("role") == "user")

        if text == "loop" and body.get("tool_choice") != "none":
            return respond(body, [call("calculator", {"expression": "1 + 1"})])
        if last.get("type") == "function_call_output":
            if text == "tool then fail":
                return error(500, "server_error")
            return respond(body, [message(f"Stub reply. The tool returned: {last['output']}")])
        command, _, rest = text.partition(": ")
        match command:
            case "calc":
                return respond(body, [call("calculator", {"expression": rest})])
            case "analyze":
                return respond(body, [call("text_analyzer", {"text": rest})])
            case "tool then fail":
                return respond(body, [call("calculator", {"expression": "1 + 1"})])
            case "fail" if rest == "quota":
                # Copied from what OpenAI really sends.
                return error(429, "credit_balance_exhausted", "insufficient_quota")
            case "fail":
                return error(int(rest), "stub_error")
            case "slow":
                await asyncio.sleep(2)
            case "empty":
                return respond(body, [])
            case "cut off":
                return respond(body, [message("Half a")], status="incomplete")
            case "refuse":
                return respond(body, [message("I can't help with that.", "refusal")])
        return respond(body, [message(f"Stub reply to: {text}")])

    return app


if __name__ == "__main__":
    uvicorn.run(create_stub(), port=PORT)
