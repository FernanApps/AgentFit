"""Domain models and constants for stack adapters."""

from dataclasses import dataclass

from agentfit.shared.domain.testing import (
    ADAPTER_AUTO,
    ADAPTER_GRADLE,
    ADAPTER_NPM,
    ADAPTER_PYTHON,
    SUPPORTED_ADAPTERS,
)

__all__ = [
    "ADAPTER_AUTO",
    "ADAPTER_GRADLE",
    "ADAPTER_NPM",
    "ADAPTER_PYTHON",
    "SUPPORTED_ADAPTERS",
    "AdapterError",
    "CommandResult",
]


class AdapterError(Exception):
    """Raised when an adapter cannot be resolved or configured."""


@dataclass(frozen=True)
class CommandResult:
    """Outcome of a single build, prepare or lint command."""

    ok: bool
    exit_code: int
    stdout: str = ""
    stderr: str = ""
    timed_out: bool = False
