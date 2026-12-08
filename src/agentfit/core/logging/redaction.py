"""Automatic redaction of sensitive keys in log context."""

from collections.abc import Mapping
from typing import Any

REDACTED_VALUE = "[REDACTED]"

SENSITIVE_KEY_FRAGMENTS: tuple[str, ...] = (
    "password",
    "token",
    "authorization",
    "secret",
    "api_key",
    "cookie",
    "dni",
    "location",
)


def is_sensitive_key(key: str) -> bool:
    """Return True when the key name matches any sensitive fragment."""
    lowered = key.lower()
    return any(fragment in lowered for fragment in SENSITIVE_KEY_FRAGMENTS)


def redact_context(context: Mapping[str, Any]) -> dict[str, Any]:
    """Return a copy of context with sensitive values replaced."""
    return {
        key: (REDACTED_VALUE if is_sensitive_key(key) else value)
        for key, value in context.items()
    }
