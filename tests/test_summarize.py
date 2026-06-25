"""Tests for the summarize endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_summarize_success() -> None:
    """Summarize endpoint returns a successful response."""

    response = client.post(
        "/summarize",
        json={
            "text": (
                "FastAPI is a modern Python web framework designed for building "
                "fast APIs with automatic validation, documentation, and strong "
                "developer ergonomics."
            )
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["summary"]


def test_summarize_rejects_short_text() -> None:
    """Summarize endpoint validates input length."""

    response = client.post("/summarize", json={"text": "too short"})

    assert response.status_code == 422
    assert response.json()["success"] is False

