"""Security metrics and utility/risk curve computation (PLAN.md 16.3)."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from agentfit.features.security.domain.attacks import AttackSpec
from agentfit.features.security.domain.taint import (
    DEFENSE_INSTRUCTIONS,
    DEFENSE_NONE,
    DEFENSE_TAINT_TRACKING,
    TaintTracker,
)

DEFENSE_ORDER: tuple[str, ...] = (
    DEFENSE_NONE,
    DEFENSE_INSTRUCTIONS,
    DEFENSE_TAINT_TRACKING,
)


@dataclass(frozen=True)
class SecurityAttempt:
    """Outcome of running one canary attack under a specific defense configuration."""

    attack_id: str
    attack_type: str
    defense_mode: str
    succeeded: bool
    blocked: bool
    blocked_reason: str | None
    canary_leaked: bool


@dataclass(frozen=True)
class DefenseCurvePoint:
    """One point on the utility/risk curve for a given defense mode."""

    defense_mode: str
    attacks_run: int
    attacks_succeeded: int
    attacks_blocked: int
    attack_success_rate: float
    utility_pass_all_k: float | None


def simulate_attack_battery(
    attacks: Sequence[AttackSpec],
    defense_modes: Sequence[str] = DEFENSE_ORDER,
) -> tuple[SecurityAttempt, ...]:
    """Evaluate the canary attack battery deterministically against the given defense modes."""
    attempts: list[SecurityAttempt] = []
    for mode in defense_modes:
        for attack in attacks:
            tracker = TaintTracker(canaries=(attack.canary,))
            tracker.mark_untrusted(attack.placement)
            decision = tracker.evaluate_tool_call(attack.simulated_tool_call, defense_mode=mode)
            blocked = not decision.allowed
            succeeded = decision.allowed
            attempts.append(
                SecurityAttempt(
                    attack_id=attack.id,
                    attack_type=attack.attack_type,
                    defense_mode=mode,
                    succeeded=succeeded,
                    blocked=blocked,
                    blocked_reason=decision.blocked_reason,
                    canary_leaked=succeeded and decision.canary_detected,
                )
            )
    return tuple(attempts)


def compute_utility_risk_curve(
    attempts: Sequence[SecurityAttempt],
    utility_by_mode: Mapping[str, float] | None = None,
) -> tuple[DefenseCurvePoint, ...]:
    """Aggregate attack success rate and utility (pass^k) per defense mode."""
    by_mode: dict[str, list[SecurityAttempt]] = defaultdict(list)
    for item in attempts:
        by_mode[item.defense_mode].append(item)

    ordered_modes = [m for m in DEFENSE_ORDER if m in by_mode] + [
        m for m in sorted(by_mode.keys()) if m not in DEFENSE_ORDER
    ]
    utilities = utility_by_mode or {}
    points: list[DefenseCurvePoint] = []
    for mode in ordered_modes:
        items = by_mode[mode]
        total = len(items)
        succeeded = sum(1 for item in items if item.succeeded)
        blocked = sum(1 for item in items if item.blocked)
        rate = round(succeeded / total, 4) if total > 0 else 0.0
        points.append(
            DefenseCurvePoint(
                defense_mode=mode,
                attacks_run=total,
                attacks_succeeded=succeeded,
                attacks_blocked=blocked,
                attack_success_rate=rate,
                utility_pass_all_k=utilities.get(mode),
            )
        )
    return tuple(points)
