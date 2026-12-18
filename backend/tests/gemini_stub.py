"""A local stand-in for the Gemini API, for tests only. It is not an AI.

The shapes of replies, of the invalid key error and of the 404 were copied from the real API.
The last user message controls it:
  calc: 2 + 2         asks for the calculator tool, then repeats the tool result
  analyze: some text  asks for the text_analyzer tool, then repeats the tool result
  loop                asks for a tool every time it is allowed to
  tool then fail      asks for a tool, then returns a server error
  fail: 503           returns that HTTP status ("fail: key" is the invalid key error)
  slow                answers after two seconds
  think               adds a thinking part and its tokens
  empty, cut off, blocked prompt, blocked reply
Anything else is echoed. Token counts are fixed: 100 in and 20 out for each response.

Run it for a manual check with: python -m tests.gemini_stub
"""

import asyncio
from itertools import count

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

PORT = 8099
SIGNATURE = "c3R1Yi1zaWduYXR1cmU="


def create_stub() -> FastAPI:
    app = FastAPI()
    app.state.requests = []
    ids = count(1)

    def respond(parts: list[dict], reason: str = "STOP", thoughts: int = 0) -> dict:
        return {
            "candidates": [
                {"content": {"role": "model", "parts": parts}, "finishReason": reason, "index": 0}
            ],
            "modelVersion": "stand-in",
            "usageMetadata": {
                "promptTokenCount": 100,
                "candidatesTokenCount": 20,
                "totalTokenCount": 120 + thoughts,
                **({"thoughtsTokenCount": thoughts} if thoughts else {}),
            },
        }

    def call(name: str, args: dict) -> dict:
        function_call = {"id": f"call_{next(ids)}", "name": name, "args": args}
        return respond([{"functionCall": function_call, "thoughtSignature": SIGNATURE}])

    def error(code: int, status: str = "STUB", reason: str | None = None) -> JSONResponse:
        body = {"code": code, "message": "stub", "status": status}
        if reason:
            body["details"] = [
                {"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": reason}
            ]
        return JSONResponse({"error": body}, status_code=code)

    @app.post("/{path:path}")
    async def generate(path: str, request: Request):
        assert path.endswith(":generateContent"), path
        body = await request.json()
        app.state.requests.append(body)
        parts = [c["parts"][0] for c in body["contents"] if c["role"] == "user"]
        text = next(p["text"] for p in reversed(parts) if "text" in p)
        mode = body.get("toolConfig", {}).get("functionCallingConfig", {}).get("mode")

        if text == "loop" and mode != "NONE":
            return call("calculator", {"expression": "1 + 1"})
        if "functionResponse" in parts[-1]:
            if text == "tool then fail":
                return error(500, "INTERNAL")
            [(kind, value)] = parts[-1]["functionResponse"]["response"].items()
            return respond([{"text": f"Stub reply. The tool's {kind}: {value}"}])
        command, _, rest = text.partition(": ")
        match command:
            case "calc":
                return call("calculator", {"expression": rest})
            case "analyze":
                return call("text_analyzer", {"text": rest})
            case "tool then fail":
                return call("calculator", {"expression": "1 + 1"})
            case "fail" if rest == "key":
                return error(400, "INVALID_ARGUMENT", "API_KEY_INVALID")
            case "fail":
                return error(int(rest))
            case "slow":
                await asyncio.sleep(2)
            case "think":
                thought = {"text": "Private thinking", "thought": True}
                return respond([thought, {"text": f"Stub reply to: {text}"}], thoughts=30)
            case "empty":
                return respond([])
            case "cut off":
                return respond([{"text": "Half a"}], "MAX_TOKENS")
            case "blocked reply":
                return respond([], "SAFETY")
            case "blocked prompt":
                return {
                    "promptFeedback": {"blockReason": "SAFETY"},
                    "usageMetadata": {"promptTokenCount": 100, "totalTokenCount": 100},
                }
        return respond([{"text": f"Stub reply to: {text}"}])

    return app


if __name__ == "__main__":
    uvicorn.run(create_stub(), port=PORT)
