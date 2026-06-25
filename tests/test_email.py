"""Tests for the email generation endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_generate_email_success() -> None:
    """Email endpoint returns a complete generated email."""

    response = client.post(
        "/generate-email",
        json={
            "purpose": "Internship Application",
            "recipient": "HR Manager",
            "tone": "Professional",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert "Subject:" in body["email"]


def test_generate_email_requires_fields() -> None:
    """Email endpoint requires all mandatory fields."""

    response = client.post(
        "/generate-email",
        json={"purpose": "Internship Application"},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False

