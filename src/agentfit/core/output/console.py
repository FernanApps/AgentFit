"""Centralized user-facing output module (rule A7: user output is not a log)."""

import sys
from typing import TextIO


class Console:
    """Writes user-facing messages to stdout and errors to stderr."""

    def __init__(
        self,
        stdout: TextIO | None = None,
        stderr: TextIO | None = None,
    ) -> None:
        self._stdout = stdout
        self._stderr = stderr

    def say(self, text: str) -> None:
        """Write a normal user-facing line to stdout."""
        stream = sys.stdout if self._stdout is None else self._stdout
        stream.write(f"{text}\n")
        stream.flush()

    def fail(self, text: str) -> None:
        """Write a user-facing error line to stderr."""
        stream = sys.stderr if self._stderr is None else self._stderr
        stream.write(f"{text}\n")
        stream.flush()
