"""Interchangeable log destinations (sinks)."""

import sys
from typing import Protocol

from agentfit.core.logging.messages import LogEntry


class LogSink(Protocol):
    """Contract for log output destinations."""

    def write(self, entry: LogEntry) -> None:
        """Persist or display a single log entry."""
        ...


class StderrSink:
    """Default sink that writes formatted log lines to stderr."""

    def write(self, entry: LogEntry) -> None:
        header = f"{entry.time} {entry.level.name} [{entry.scope}]"
        base = f"{header} {entry.message.code} {entry.message.text}"
        line = f"{base} {dict(entry.context)}\n" if entry.context else f"{base}\n"
        sys.stderr.write(line)


class MemorySink:
    """In-memory sink for inspecting emitted entries in tests."""

    def __init__(self) -> None:
        self.entries: list[LogEntry] = []

    def write(self, entry: LogEntry) -> None:
        self.entries.append(entry)

    def clear(self) -> None:
        self.entries.clear()
