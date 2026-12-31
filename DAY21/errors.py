"""Decides what a visitor sees when something fails.

The full error always goes to the server log with an ID. The visitor sees a simple
message with the same ID, so you can find the real reason in the log.
"""

import logging
import os
import uuid

import openai

from papers import PaperSearchError
from tools import SearchError

logger = logging.getLogger("ai-agent")

DEFAULT_MESSAGE = "Research is not available right now. Please try again later."


class NoFindingsError(Exception):
    """The web research ended without a verified finding."""


def show_real_errors():
    """Off unless SHOW_REAL_ERRORS=true, so a public site is safe by default."""
    return os.getenv("SHOW_REAL_ERRORS", "").strip().lower() == "true"


def describe_error(error):
    """Return the real reason of an error, for the developer."""
    if isinstance(error, openai.APIStatusError):
        body = error.body if isinstance(error.body, dict) else {}
        message = body.get("message") or error.message
        text = f"Model API error {error.status_code}: {message}"
    elif isinstance(error, openai.APIError):
        text = f"Model API error: {error.message}"
    elif isinstance(error, (SearchError, PaperSearchError, NoFindingsError, ValueError)):
        text = str(error)
    else:
        text = f"Unexpected error ({type(error).__name__}). See the server log."

    for name in ("API_KEY", "TAVILY_API_KEY", "OPENALEX_API_KEY"):
        secret = os.getenv(name, "").strip()
        if secret:
            text = text.replace(secret, "[hidden]")

    return text[:500]


def report_error(error, message=DEFAULT_MESSAGE):
    """Log the full error with an ID. Return the text to show on the page."""
    error_id = uuid.uuid4().hex[:8]
    logger.error("research_failed error_id=%s", error_id, exc_info=error)

    if show_real_errors():
        message = describe_error(error)
    elif isinstance(error, NoFindingsError):
        # The visitor can fix this one
        message = "Not enough reliable information was found. Try a more specific topic."

    return f"{message} (Error ID: {error_id})".strip()
