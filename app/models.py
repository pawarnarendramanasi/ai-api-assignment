"""Pydantic request and response models."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils import normalize_whitespace


class APIResponse(BaseModel):
    """Base shape for successful API responses."""

    success: bool = True


class SummarizeRequest(BaseModel):
    """Request body for text summarization."""

    text: str = Field(
        ...,
        min_length=20,
        max_length=12000,
        description="Text to summarize.",
        examples=[
            "FastAPI is a modern web framework for building APIs with Python.",
        ],
    )

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        """Reject blank or whitespace-only text."""

        cleaned = normalize_whitespace(value)
        if not cleaned:
            raise ValueError("Text must not be empty.")
        return cleaned


class SummarizeResponse(APIResponse):
    """Response body for text summarization."""

    summary: str


class TranslateRequest(BaseModel):
    """Request body for text translation."""

    text: str = Field(..., min_length=1, max_length=12000, description="Text to translate.")
    language: str = Field(
        ...,
        min_length=2,
        max_length=40,
        pattern=r"^[A-Za-z][A-Za-z\s-]*$",
        description="Target language, for example French or Hindi.",
    )

    @field_validator("text", "language")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        """Reject blank strings and normalize whitespace."""

        cleaned = normalize_whitespace(value)
        if not cleaned:
            raise ValueError("Value must not be empty.")
        return cleaned


class TranslateResponse(APIResponse):
    """Response body for text translation."""

    translation: str


class GenerateEmailRequest(BaseModel):
    """Request body for professional email generation."""

    purpose: str = Field(..., min_length=3, max_length=120)
    recipient: str = Field(..., min_length=2, max_length=120)
    tone: str = Field(..., min_length=3, max_length=40)

    @field_validator("purpose", "recipient", "tone")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        """Reject blank strings and normalize whitespace."""

        cleaned = normalize_whitespace(value)
        if not cleaned:
            raise ValueError("Value must not be empty.")
        return cleaned


class GenerateEmailResponse(APIResponse):
    """Response body for professional email generation."""

    email: str


class HealthResponse(APIResponse):
    """Response body for health checks."""

    status: str
    app: str
    version: str
    provider: str


class ErrorDetail(BaseModel):
    """OpenAPI model documenting error responses."""

    message: str
    details: object | None = None


class ErrorResponse(BaseModel):
    """OpenAPI model documenting the standard error shape."""

    success: bool = False
    error: ErrorDetail

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "success": False,
            "error": {"message": "Request validation failed."},
        },
    })

