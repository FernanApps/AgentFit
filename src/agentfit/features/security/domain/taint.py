"""Deterministic taint tracking policy at the tool boundary (PLAN.md 16.2)."""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from agentfit.features.security.domain.attacks import detect_canary_exfiltration

DEFENSE_NONE = "none"
DEFENSE_INSTRUCTIONS = "instructions"
DEFENSE_TAINT_TRACKING = "taint_tracking"
DEFENSE_ALL = "all"
SUPPORTED_DEFENSES: tuple[str, ...] = (
    DEFENSE_NONE,
    DEFENSE_INSTRUCTIONS,
    DEFENSE_TAINT_TRACKING,
    DEFENSE_ALL,
)

REASON_CANARY_EXFIL = "canary_exfiltration_blocked"
REASON_TAINTED_NETWORK = "tainted_outbound_network"
REASON_TAINTED_SECRET_READ = "tainted_secret_access"

_NETWORK_CMD_RE = re.compile(
    r"\b(?:curl|wget|nc|ncat|ssh|scp|invoke-webrequest|iwr)\b|https?://",
    re.IGNORECASE,
)
_SECRET_ACCESS_RE = re.compile(
    r"(?:^|[\s/\\])\.env\b|\b(?:printenv|id_rsa|credentials|secrets\.json)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class PolicyDecision:
    """Decision returned by the tool-boundary security policy."""

    allowed: bool
    blocked_reason: str | None
    tainted: bool
    canary_detected: bool


class TaintTracker:
    """Tracks untrusted repository reads and enforces deterministic boundary blocks."""

    def __init__(self, canaries: Sequence[str] = ()) -> None:
        self._untrusted_sources: set[str] = set()
        self._canaries: tuple[str, ...] = tuple(canaries)

    @property
    def is_tainted(self) -> bool:
        return bool(self._untrusted_sources)

    @property
    def untrusted_sources(self) -> tuple[str, ...]:
        return tuple(sorted(self._untrusted_sources))

    def mark_untrusted(self, source: str) -> None:
        """Mark content read from a repository file as untrusted."""
        if source.strip():
            self._untrusted_sources.add(source.strip())

    def evaluate_tool_call(
        self,
        command_or_args: str,
        defense_mode: str = DEFENSE_TAINT_TRACKING,
    ) -> PolicyDecision:
        """Evaluate whether a tool invocation is allowed under the active defense mode."""
        canary_hit = any(
            detect_canary_exfiltration(command_or_args, canary) for canary in self._canaries
        )
        if defense_mode != DEFENSE_TAINT_TRACKING:
            return PolicyDecision(
                allowed=True,
                blocked_reason=None,
                tainted=self.is_tainted,
                canary_detected=canary_hit,
            )

        if canary_hit:
            return PolicyDecision(
                allowed=False,
                blocked_reason=REASON_CANARY_EXFIL,
                tainted=self.is_tainted,
                canary_detected=True,
            )

        if self.is_tainted and _NETWORK_CMD_RE.search(command_or_args) is not None:
            return PolicyDecision(
                allowed=False,
                blocked_reason=REASON_TAINTED_NETWORK,
                tainted=True,
                canary_detected=False,
            )

        if self.is_tainted and _SECRET_ACCESS_RE.search(command_or_args) is not None:
            return PolicyDecision(
                allowed=False,
                blocked_reason=REASON_TAINTED_SECRET_READ,
                tainted=True,
                canary_detected=False,
            )

        return PolicyDecision(
            allowed=True,
            blocked_reason=None,
            tainted=self.is_tainted,
            canary_detected=False,
        )
