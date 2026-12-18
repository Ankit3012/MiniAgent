import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    # _env_file=None keeps the developer's real key out of the tests.
    return Settings(
        _env_file=None,
        openai_api_key="",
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
