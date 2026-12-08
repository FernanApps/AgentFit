"""Structured log message and entry types."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from agentfit.core.logging.levels import LogLevel


@dataclass(frozen=True)
class LogMessage:
    """Cataloged log message defined in a module's strings file."""

    code: str
    text: str


@dataclass(frozen=True)
class LogEntry:
    """Immutable record delivered to configured log sinks."""

    level: LogLevel
    scope: str
    message: LogMessage
    context: Mapping[str, Any]
    time: str
