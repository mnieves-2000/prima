import httpx
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

_AVATAR = ("avatar.png", b"fake-image-bytes", "image/png")


def _post_user(name: str = "Alice", email: str = "alice@example.com") -> httpx.Response:
    response = client.post(
        "/v1/users/",
        data={"name": name, "email": email},
        files={"avatar": _AVATAR},
    )
    return response


def test_list_users_empty():
    response = client.get("/v1/users/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_user_returns_201():
    response = _post_user()
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Alice"
    assert body["email"] == "alice@example.com"
    assert "avatar_url" in body
    assert "id" not in body
    assert "created_at" not in body


def test_get_user_by_email():
    _post_user()

    response = client.get("/v1/users/alice@example.com")
    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"


def test_get_user_not_found():
    response = client.get("/v1/users/nobody@example.com")
    assert response.status_code == 404
    assert "detail" in response.json()


def test_create_user_invalid_email():
    response = client.post(
        "/v1/users/",
        data={"name": "Bad", "email": "not-an-email"},
        files={"avatar": _AVATAR},
    )
    assert response.status_code == 422


def test_create_user_missing_avatar():
    response = client.post("/v1/users/", data={"name": "No Avatar", "email": "x@example.com"})
    assert response.status_code == 422


def test_list_users_after_create():
    _post_user(name="Alice", email="alice2@example.com")
    _post_user(name="Bob", email="bob@example.com")

    response = client.get("/v1/users/")
    assert response.status_code == 200
    assert len(response.json()) >= 2
