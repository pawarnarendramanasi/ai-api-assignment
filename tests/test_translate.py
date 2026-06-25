"""Tests for the translate endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_translate_success() -> None:
    """Translate endpoint returns a successful response."""

    response = client.post(
        "/translate",
        json={"text": "Good morning, welcome to the internship program.", "language": "French"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert "translation" in body
    assert body["translation"]


def test_translate_rejects_invalid_language() -> None:
    """Translate endpoint rejects languages with invalid characters."""

    response = client.post(
        "/translate",
        json={"text": "Hello", "language": "123"},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False

