"""Reusable AI service layer for LLM-powered tasks."""

import logging
from abc import ABC, abstractmethod

from app.config import Settings
from app.exceptions import LLMConfigurationError, LLMServiceError
from app.utils import build_prompt

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """Abstract interface implemented by supported LLM providers."""

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """Generate text from a prompt."""


class MockLLMClient(LLMClient):
    """Deterministic local fallback for tests and development without API keys."""

    async def generate(self, prompt: str) -> str:
        """Return a simple deterministic response based on the requested task."""

        if "Task: Summarize" in prompt:
            content = prompt.split("User content:", maxsplit=1)[-1].strip()
            words = content.split()
            return " ".join(words[:30]) + ("..." if len(words) > 30 else "")
        if "Task: Translate" in prompt:
            language = prompt.split("into ", maxsplit=1)[-1].split(".", maxsplit=1)[0]
            content = prompt.split("User content:", maxsplit=1)[-1].strip()
            return f"[{language} translation] {content}"
        if "Task: Generate Email" in prompt:
            return (
                "Subject: Internship Application\n\n"
                "Dear HR Manager,\n\n"
                "I am writing to express my interest in the internship opportunity. "
                "I would be grateful for the chance to contribute, learn, and discuss "
                "how my skills align with your team's needs.\n\n"
                "Sincerely,\n"
                "Your Name"
            )
        return "Generated response."


class OpenAIClient(LLMClient):
    """OpenAI implementation using the official async client."""

    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is required for the OpenAI provider.")

        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise LLMConfigurationError("The openai package is not installed.") from exc

        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.request_timeout_seconds,
        )
        self._model = settings.openai_model

    async def generate(self, prompt: str) -> str:
        """Generate text using OpenAI chat completions."""

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a precise writing assistant. Return only the final "
                            "answer requested by the user, without extra commentary."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
            )
            content = response.choices[0].message.content
        except Exception as exc:
            logger.exception("OpenAI request failed.")
            raise LLMServiceError() from exc

        if not content:
            raise LLMServiceError("The AI service returned an empty response.")
        return content.strip()


class GeminiClient(LLMClient):
    """Google Gemini implementation using the google-generativeai package."""

    def __init__(self, settings: Settings) -> None:
        if not settings.gemini_api_key:
            raise LLMConfigurationError("GEMINI_API_KEY is required for the Gemini provider.")

        try:
            import google.generativeai as genai
        except ImportError as exc:
            raise LLMConfigurationError("The google-generativeai package is not installed.") from exc

        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel(settings.gemini_model)

    async def generate(self, prompt: str) -> str:
        """Generate text using Gemini."""

        try:
            response = await self._model.generate_content_async(prompt)
            content = response.text
        except Exception as exc:
            logger.exception("Gemini request failed.")
            raise LLMServiceError() from exc

        if not content:
            raise LLMServiceError("The AI service returned an empty response.")
        return content.strip()


def create_llm_client(settings: Settings) -> LLMClient:
    """Factory that returns the configured LLM provider implementation."""

    providers: dict[str, type[LLMClient]] = {
        "mock": MockLLMClient,
        "openai": OpenAIClient,
        "gemini": GeminiClient,
    }
    provider = providers[settings.llm_provider]

    if provider is MockLLMClient:
        return provider()
    return provider(settings)


class AIService:
    """Application service exposing assignment-specific AI operations."""

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    async def summarize(self, text: str) -> str:
        """Summarize text concisely."""

        prompt = build_prompt(
            "Summarize",
            "Summarize the text in 2-3 concise sentences. Preserve the main idea.",
            text,
        )
        logger.info("Generating summary for %d characters.", len(text))
        return await self._client.generate(prompt)

    async def translate(self, text: str, language: str) -> str:
        """Translate text into the requested language."""

        prompt = build_prompt(
            "Translate",
            f"Translate the text into {language}. Return only the translation.",
            text,
        )
        logger.info("Translating %d characters into %s.", len(text), language)
        return await self._client.generate(prompt)

    async def generate_email(self, purpose: str, recipient: str, tone: str) -> str:
        """Generate a complete professional email."""

        user_content = (
            f"Purpose: {purpose}\n"
            f"Recipient: {recipient}\n"
            f"Tone: {tone}"
        )
        prompt = build_prompt(
            "Generate Email",
            (
                "Write a complete email with a subject line, greeting, body, "
                "polite closing, and signature placeholder."
            ),
            user_content,
        )
        logger.info("Generating %s email for %s.", tone, recipient)
        return await self._client.generate(prompt)

