"""API route definitions."""

from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.config import Settings, get_settings
from app.models import (
    ErrorResponse,
    GenerateEmailRequest,
    GenerateEmailResponse,
    HealthResponse,
    SummarizeRequest,
    SummarizeResponse,
    TranslateRequest,
    TranslateResponse,
)
from app.services import AIService, create_llm_client

router = APIRouter()


@lru_cache
def get_cached_ai_service() -> AIService:
    """Create and cache the AI service for reuse across requests."""

    settings = get_settings()
    return AIService(create_llm_client(settings))


def get_ai_service() -> AIService:
    """FastAPI dependency that provides the AI service."""

    return get_cached_ai_service()


COMMON_ERROR_RESPONSES = {
    422: {"model": ErrorResponse, "description": "Validation error"},
    500: {"model": ErrorResponse, "description": "Unexpected server error"},
    502: {"model": ErrorResponse, "description": "AI provider error"},
    503: {"model": ErrorResponse, "description": "AI provider configuration error"},
}


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    tags=["Health"],
)
async def health_check(
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse:
    """Return basic service health and configuration information."""

    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        provider=settings.llm_provider,
    )


@router.post(
    "/summarize",
    response_model=SummarizeResponse,
    status_code=status.HTTP_200_OK,
    responses=COMMON_ERROR_RESPONSES,
    tags=["AI Utilities"],
)
async def summarize_text(
    payload: SummarizeRequest,
    ai_service: Annotated[AIService, Depends(get_ai_service)],
) -> SummarizeResponse:
    """Generate a concise summary for the provided text."""

    summary = await ai_service.summarize(payload.text)
    return SummarizeResponse(summary=summary)


@router.post(
    "/translate",
    response_model=TranslateResponse,
    status_code=status.HTTP_200_OK,
    responses=COMMON_ERROR_RESPONSES,
    tags=["AI Utilities"],
)
async def translate_text(
    payload: TranslateRequest,
    ai_service: Annotated[AIService, Depends(get_ai_service)],
) -> TranslateResponse:
    """Translate text into the requested language."""

    translation = await ai_service.translate(payload.text, payload.language)
    return TranslateResponse(translation=translation)


@router.post(
    "/generate-email",
    response_model=GenerateEmailResponse,
    status_code=status.HTTP_200_OK,
    responses=COMMON_ERROR_RESPONSES,
    tags=["AI Utilities"],
)
async def generate_email(
    payload: GenerateEmailRequest,
    ai_service: Annotated[AIService, Depends(get_ai_service)],
) -> GenerateEmailResponse:
    """Generate a complete professional email."""

    email = await ai_service.generate_email(
        purpose=payload.purpose,
        recipient=payload.recipient,
        tone=payload.tone,
    )
    return GenerateEmailResponse(email=email)
