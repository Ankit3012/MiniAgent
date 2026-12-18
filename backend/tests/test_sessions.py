from fastapi.testclient import TestClient

from app.main import create_app


def test_requests_without_a_guest_are_rejected(client, app):
    response = TestClient(app).get("/api/sessions")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "no_guest"


def test_guest_cookie_is_http_only_and_reused(app):
    with TestClient(app) as browser:
        first = browser.post("/api/guest")
        assert "httponly" in first.headers["set-cookie"].lower()
        second = browser.post("/api/guest")
        assert second.json()["id"] == first.json()["id"]
        assert "set-cookie" not in second.headers


def test_create_rename_and_delete(client):
    created = client.post("/api/sessions")
    assert created.status_code == 201
    url = f"/api/sessions/{created.json()['id']}"

    assert client.patch(url, json={"title": "  Trip ideas "}).json()["title"] == "Trip ideas"
    assert [s["title"] for s in client.get("/api/sessions").json()] == ["Trip ideas"]

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.get("/api/sessions").json() == []


def test_rename_rejects_blank_and_long_titles(client):
    url = f"/api/sessions/{client.post('/api/sessions').json()['id']}"
    for title in ["   ", "x" * 81]:
        response = client.patch(url, json={"title": title})
        assert response.status_code == 422
        assert response.json()["error"]["message"].startswith("title:")


def test_guests_cannot_reach_each_others_sessions(client, app):
    url = f"/api/sessions/{client.post('/api/sessions').json()['id']}"
    other = TestClient(app)
    other.post("/api/guest")
    assert other.get("/api/sessions").json() == []
    assert other.get(url).status_code == 404
    assert other.patch(url, json={"title": "mine"}).status_code == 404
    assert other.delete(url).status_code == 404
    assert client.get(url).status_code == 200


def test_sessions_survive_a_restart(client, settings):
    session_id = client.post("/api/sessions").json()["id"]
    with TestClient(create_app(settings), cookies=dict(client.cookies)) as restarted:
        assert [s["id"] for s in restarted.get("/api/sessions").json()] == [session_id]
