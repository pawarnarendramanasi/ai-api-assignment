"""Logging configuration for the application."""

import logging
import sys

from app.config import Settings


def configure_logging(settings: Settings) -> None:
    """Configure root logging with a consistent console formatter."""

    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

