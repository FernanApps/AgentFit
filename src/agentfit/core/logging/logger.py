"""Centralized logging wrapper (rule A7)."""

from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

from agentfit.core.logging.levels import LogLevel
from agentfit.core.logging.messages import LogEntry, LogMessage
from agentfit.core.logging.redaction import redact_context
from agentfit.core.logging.sinks import LogSink, StderrSink

_sinks: tuple[LogSink, ...] = (StderrSink(),)
_min_level: LogLevel = LogLevel.WARN


def configure_logging(
    sinks: Sequence[LogSink] | None = None,
    min_level: LogLevel | None = None,
) -> None:
    """Configure active log sinks and minimum level. Call from app startup."""
    global _sinks, _min_level
    if sinks is not None:
        _sinks = tuple(sinks)
    if min_level is not None:
        _min_level = min_level


class Logger:
    """Scoped logger that enforces message catalogs and automatic redaction."""

    def __init__(self, scope: str) -> None:
        self._scope = scope

    def _emit(self, level: LogLevel, message: LogMessage, context: dict[str, Any]) -> None:
        if level < _min_level:
            return
        entry = LogEntry(
            level=level,
            scope=self._scope,
            message=message,
            context=redact_context(context),
            time=datetime.now(timezone.utc).isoformat(),
        )
        for sink in _sinks:
            sink.write(entry)

    def debug(self, message: LogMessage, **context: Any) -> None:
        self._emit(LogLevel.DEBUG, message, context)

    def info(self, message: LogMessage, **context: Any) -> None:
        self._emit(LogLevel.INFO, message, context)

    def warn(self, message: LogMessage, **context: Any) -> None:
        self._emit(LogLevel.WARN, message, context)

    def error(self, message: LogMessage, **context: Any) -> None:
        self._emit(LogLevel.ERROR, message, context)


def get_logger(scope: str) -> Logger:
    """Return a scoped logger instance."""
    return Logger(scope)
