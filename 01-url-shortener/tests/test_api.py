import pytest
from fastapi.testclient import TestClient

from src.app import app


@pytest.fixture
def client(clean_db):
    # `with` runs the app's lifespan (startup/shutdown), where you open the pool.
    with TestClient(app, follow_redirects=False) as c:
        yield c


def test_shorten_returns_201_and_code(client):
    r = client.post("/shorten", json={"url": "https://example.com/a"})
    assert r.status_code == 201
    body = r.json()
    assert body["code"]
    assert body["code"] in body["short_url"]


def test_redirect_is_302_with_location(client):
    code = client.post("/shorten", json={"url": "https://example.com/a"}).json()["code"]
    r = client.get(f"/{code}")
    assert r.status_code == 302
    assert r.headers["location"] == "https://example.com/a"


def test_unknown_code_is_404(client):
    assert client.get("/nope").status_code == 404


def test_code_with_invalid_characters_is_404(client):
    assert client.get("/no-pe").status_code == 404


def test_huge_code_is_404_not_500(client):
    assert client.get("/" + "z" * 30).status_code == 404


@pytest.mark.parametrize("bad", ["not a url", "ftp://x.com"])
def test_invalid_url_is_422(client, bad):
    assert client.post("/shorten", json={"url": bad}).status_code == 422


def test_missing_body_is_422(client):
    assert client.post("/shorten", json={}).status_code == 422


def test_codes_are_unique(client):
    codes = {client.post("/shorten", json={"url": f"https://e.com/{i}"}).json()["code"] for i in range(200)}
    assert len(codes) == 200


def test_data_survives_app_restart(clean_db):
    with TestClient(app, follow_redirects=False) as c1:
        code = c1.post("/shorten", json={"url": "https://example.com/persist"}).json()["code"]
    with TestClient(app, follow_redirects=False) as c2:
        assert c2.get(f"/{code}").headers["location"] == "https://example.com/persist"
