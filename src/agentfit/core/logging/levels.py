"""Log severity levels."""

from enum import IntEnum


class LogLevel(IntEnum):
    """Ordered log severity levels."""

    DEBUG = 10
    INFO = 20
    WARN = 30
    ERROR = 40
