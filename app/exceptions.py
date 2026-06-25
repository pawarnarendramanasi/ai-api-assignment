"""Custom exceptions and FastAPI exception handlers."""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base exception for expected application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Any | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(message)


class LLMConfigurationError(AppError):
    """Raised when the selected LLM provider is not configured."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status.HTTP_503_SERVICE_UNAVAILABLE)


class LLMServiceError(AppError):
    """Raised when an LLM provider request fails."""

    def __init__(self, message: str = "The AI service is currently unavailable.") -> None:
        super().__init__(message, status.HTTP_502_BAD_GATEWAY)


def error_response(
    message: str,
    status_code: int,
    details: Any | None = None,
) -> JSONResponse:
    """Build the API's consistent error response shape."""

    payload: dict[str, Any] = {
        "success": False,
        "error": {
            "message": message,
        },
    }
    if details is not None:
        payload["error"]["details"] = details

    return JSONResponse(status_code=status_code, content=payload)


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application."""

    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        logger.warning("Application error: %s", exc.message)
        return error_response(exc.message, exc.status_code, exc.details)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning("Validation error: %s", exc.errors())
        return error_response(
            "Request validation failed.",
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            exc.errors(),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        _: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        logger.warning("HTTP error: %s", exc.detail)
        return error_response(str(exc.detail), exc.status_code)

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        _: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unexpected server error: %s", exc)
        return error_response(
            "An unexpected server error occurred.",
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

