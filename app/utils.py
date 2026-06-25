"""Utility helpers shared by routes and services."""


def normalize_whitespace(value: str) -> str:
    """Collapse repeated whitespace and trim the result."""

    return " ".join(value.split())


def build_prompt(task: str, instructions: str, user_content: str) -> str:
    """Create a compact LLM prompt with a clearly separated user payload."""

    return (
        f"Task: {task}\n"
        f"Instructions: {instructions}\n\n"
        "User content:\n"
        f"{user_content.strip()}"
    )

