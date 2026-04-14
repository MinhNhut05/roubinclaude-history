"""Shared retry policy contract for API-backed LiteLLM traffic."""

from collections.abc import Sequence


MAX_ATTEMPTS = 6
BACKOFF_SECONDS = (1, 2, 4, 8, 16, 32)


def get_backoff_schedule() -> Sequence[int]:
    """Return the committed retry schedule in retry order."""
    return BACKOFF_SECONDS
