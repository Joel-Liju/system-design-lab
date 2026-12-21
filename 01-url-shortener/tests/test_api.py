import pytest
from fastapi.testclient import TestClient
from src.app import app, STORE

client = TestClient(app, follow_redirects=False)


@pytest.fixture(autouse=True)
def clear():
    STORE.clear()


def test_shorten_returns_201_and_code():
    r = client.post("/shorten", json={"url": "https://example.com/a"})
    assert r.status_code == 201
    body = r.json()
    assert body["code"]
    assert body["code"] in body["short_url"]


def test_redirect_is_302_with_location():
    code = client.post("/shorten", json={"url": "https://example.com/a"}).json()["code"]
    r = client.get(f"/{code}")
    assert r.status_code == 302
    assert r.headers["location"] == "https://example.com/a"


def test_unknown_code_is_404():
    assert client.get("/nope").status_code == 404


@pytest.mark.parametrize("bad", ["not a url", "ftp://x.com", ""])
def test_invalid_url_is_422(bad):
    assert client.post("/shorten", json={"url": bad}).status_code == 422


def test_missing_body_is_422():
    assert client.post("/shorten", json={}).status_code == 422


def test_codes_are_unique():
    codes = {client.post("/shorten", json={"url": f"https://e.com/{i}"}).json()["code"] for i in range(200)}
    assert len(codes) == 200
