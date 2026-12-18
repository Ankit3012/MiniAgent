import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.main import create_app

from .gemini_stub import SIGNATURE


def send(client, chat, content):
    return client.post(f"{chat}/messages", json={"content": content})


def declared_tools(request):
    return request["tools"][0]["functionDeclarations"]


def test_reply_is_saved_with_tokens_and_title(client, chat, ai_requests):
    body = send(client, chat, "  Hello   there ").json()
    assert [(m["role"], m["content"]) for m in body["messages"]] == [
        ("user", "Hello   there"),
        ("assistant", "Stub reply to: Hello   there"),
    ]
    assert body["title"] == "Hello there"
    assert body["tokens"] == {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120}
    assert client.get(chat).json() == body
    assert {t["name"] for t in declared_tools(ai_requests[0])} == {"calculator", "text_analyzer"}


def test_tool_call_runs_on_the_mcp_server_and_is_logged(client, chat, ai_requests):
    body = send(client, chat, "calc: 0.15 * 230").json()
    assert body["messages"][-1]["content"] == "Stub reply. The tool's output: 34.5"
    [call] = body["tool_calls"]
    assert (call["name"], call["arguments"]) == ("calculator", {"expression": "0.15 * 230"})
    assert (call["result"], call["is_error"]) == ("34.5", False)
    assert call["message_id"] == body["messages"][0]["id"]
    assert body["tokens"]["total_tokens"] == 240

    model_turn, tool_turn = ai_requests[1]["contents"][-2:]
    sent_back = tool_turn["parts"][0]["functionResponse"]
    assert sent_back["response"] == {"output": "34.5"}
    assert sent_back["id"] == model_turn["parts"][0]["functionCall"]["id"]
    assert model_turn["parts"][0]["thoughtSignature"] == SIGNATURE

    [logged] = client.get("/api/tool-calls").json()
    assert logged["id"] == call["id"]
    assert logged["session_title"] == "calc: 0.15 * 230"


def test_failed_tool_is_logged_and_the_model_is_told(client, chat):
    body = send(client, chat, "calc: 1 / 0").json()
    assert body["tool_calls"][0]["is_error"] is True
    assert "error" in body["messages"][-1]["content"]
    assert "divide by zero" in body["messages"][-1]["content"]


def test_earlier_messages_are_sent_as_context(client, chat, ai_requests):
    send(client, chat, "first")
    send(client, chat, "second")
    assert [(c["role"], c["parts"][0]["text"]) for c in ai_requests[-1]["contents"]] == [
        ("user", "first"),
        ("model", "Stub reply to: first"),
        ("user", "second"),
    ]


def test_endless_tool_calls_are_stopped(client, chat, settings):
    body = send(client, chat, "loop").json()
    assert len(body["tool_calls"]) == settings.max_tool_rounds
    assert body["messages"][-1]["role"] == "assistant"


@pytest.mark.parametrize(
    ("message", "status", "code"),
    [
        ("fail: key", 502, "ai_auth"),
        ("fail: 403", 502, "ai_auth"),
        ("fail: 404", 502, "ai_model"),
        ("fail: 400", 502, "ai_error"),
        ("fail: 402", 503, "ai_quota"),
        ("fail: 429", 503, "ai_rate_limit"),
        ("fail: 500", 502, "ai_error"),
        ("fail: 503", 503, "ai_overloaded"),
        ("blocked prompt", 502, "ai_blocked"),
        ("blocked reply", 502, "ai_blocked"),
        ("empty", 502, "ai_empty"),
    ],
)
def test_ai_errors_are_explained_and_saved(client, chat, message, status, code):
    response = send(client, chat, message)
    assert response.status_code == status
    error = response.json()["error"]
    assert error["code"] == code
    [saved] = client.get(chat).json()["messages"]
    assert (saved["content"], saved["error"]) == (message, error["message"])


def test_work_done_before_a_failure_is_kept(client, chat):
    assert send(client, chat, "tool then fail").status_code == 502
    body = client.get(chat).json()
    assert len(body["tool_calls"]) == 1
    assert body["tokens"]["total_tokens"] == 120


def test_cut_off_replies_are_shown(client, chat):
    assert "cut off" in send(client, chat, "cut off").json()["messages"][-1]["content"]


def test_thinking_counts_as_output_and_is_not_shown(client, chat):
    body = send(client, chat, "think").json()
    assert body["tokens"] == {"input_tokens": 100, "output_tokens": 50, "total_tokens": 150}
    assert body["messages"][-1]["content"] == "Stub reply to: think"


def test_unreachable_gemini_then_retry(settings):
    working_url = settings.gemini_base_url
    settings.gemini_base_url = "http://127.0.0.1:1"
    with TestClient(create_app(settings)) as client:
        client.post("/api/guest")
        chat = f"/api/sessions/{client.post('/api/sessions').json()['id']}"
        assert send(client, chat, "hi").json()["error"]["code"] == "ai_unreachable"
        cookies = dict(client.cookies)
    settings.gemini_base_url = working_url
    with TestClient(create_app(settings), cookies=cookies) as client:
        body = client.post(f"{chat}/retry").json()
        assert [m["role"] for m in body["messages"]] == ["user", "assistant"]
        assert body["messages"][0]["error"] is None
        again = client.post(f"{chat}/retry")
        assert (again.status_code, again.json()["error"]["code"]) == (409, "nothing_to_retry")


def test_missing_key_is_explained(settings):
    settings.gemini_api_key = SecretStr("")
    with TestClient(create_app(settings)) as client:
        client.post("/api/guest")
        assert client.get("/api/status").json()["ai_configured"] is False
        chat = f"/api/sessions/{client.post('/api/sessions').json()['id']}"
        response = send(client, chat, "hi")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "ai_not_configured"


def test_message_validation(client, chat):
    for content in ["   ", "x" * 8001]:
        assert send(client, chat, content).status_code == 422
    assert client.get(chat).json()["messages"] == []


def test_one_reply_at_a_time(client, chat):
    with ThreadPoolExecutor() as pool:
        first = pool.submit(send, client, chat, "slow")
        time.sleep(0.7)
        assert send(client, chat, "second").json()["error"]["code"] == "session_busy"
        assert client.delete(chat).status_code == 409
        assert first.result().status_code == 200
    assert send(client, chat, "third").status_code == 200


def test_usage_adds_up_and_keeps_tokens_of_deleted_chats(client, chat):
    send(client, chat, "hello")
    other = f"/api/sessions/{client.post('/api/sessions').json()['id']}"
    send(client, other, "calc: 1 + 1")

    usage = client.get("/api/usage").json()
    assert (usage["session_count"], usage["message_count"]) == (2, 4)
    assert (usage["ai_call_count"], usage["tool_call_count"]) == (3, 1)
    assert usage["tokens"]["total_tokens"] == 360
    assert sorted(s["total_tokens"] for s in usage["sessions"]) == [120, 240]
    assert usage["deleted_session_tokens"] == 0

    client.delete(other)
    usage = client.get("/api/usage").json()
    assert (usage["session_count"], usage["message_count"]) == (1, 2)
    assert usage["tokens"]["total_tokens"] == 360
    assert usage["deleted_session_tokens"] == 240
    assert client.get("/api/tool-calls").json() == []


def test_insights_are_private_to_each_guest(client, chat, app):
    send(client, chat, "calc: 1 + 1")
    other = TestClient(app)
    other.post("/api/guest")
    assert other.get("/api/tool-calls").json() == []
    assert other.get("/api/usage").json()["tokens"]["total_tokens"] == 0


def test_status_lists_the_connected_tools(client):
    status = client.get("/api/status").json()
    assert status["ai_configured"] and status["mcp_connected"]
    assert {t["name"] for t in status["tools"]} == {"calculator", "text_analyzer"}
