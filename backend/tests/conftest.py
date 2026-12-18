import socket
import threading
import time

import pytest
import uvicorn
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

from .openai_stub import create_stub


@pytest.fixture(scope="session")
def stub_server():
    """Serve the OpenAI stand-in over real HTTP, so the real OpenAI SDK is under test."""
    stub = create_stub()
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    server = uvicorn.Server(uvicorn.Config(stub, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.01)
    stub.state.url = f"http://127.0.0.1:{sock.getsockname()[1]}/v1"
    yield stub
    server.should_exit = True
    thread.join(timeout=10)


@pytest.fixture
def ai_requests(stub_server):
    """The request bodies the stand-in received during this test."""
    stub_server.state.requests.clear()
    return stub_server.state.requests


@pytest.fixture
def settings(tmp_path, stub_server):
    # _env_file=None keeps the developer's real key out of the tests.
    return Settings(
        _env_file=None,
        openai_api_key="test-key",
        openai_base_url=stub_server.state.url,
        database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
    )


@pytest.fixture
def app(settings):
    return create_app(settings)


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        assert client.post("/api/guest").status_code == 200
        yield client


@pytest.fixture
def chat(client):
    """A new chat, as the URL of its API resource."""
    return f"/api/sessions/{client.post('/api/sessions').json()['id']}"
