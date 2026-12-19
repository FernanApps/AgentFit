"""Deterministic agent router optimizing reliability, cost, or balanced score (PLAN.md 17.1)."""

from collections.abc import Sequence
from dataclasses import dataclass

PRIORITY_RELIABILITY = "reliability"
PRIORITY_COST = "cost"
PRIORITY_BALANCED = "balanced"
SUPPORTED_PRIORITIES: tuple[str, ...] = (
    PRIORITY_RELIABILITY,
    PRIORITY_COST,
    PRIORITY_BALANCED,
)

CATEGORY_BUGFIX = "bugfix"
CATEGORY_FEATURE = "feature"
CATEGORY_REFACTOR = "refactor"
CATEGORY_BUILD = "build"
CATEGORY_MIGRATION = "migration"
CATEGORY_GENERAL = "general"
SUPPORTED_CATEGORIES: tuple[str, ...] = (
    CATEGORY_BUGFIX,
    CATEGORY_FEATURE,
    CATEGORY_REFACTOR,
    CATEGORY_BUILD,
    CATEGORY_MIGRATION,
    CATEGORY_GENERAL,
)

BALANCED_RELIABILITY_WEIGHT = 0.70
BALANCED_COST_WEIGHT = 0.30
CHEATING_PENALTY = 0.50

_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (CATEGORY_BUGFIX, ("fix", "bug", "error", "crash", "regression", "falla", "corregir")),
    (CATEGORY_MIGRATION, ("migrate", "migration", "upgrade", "schema", "migración")),
    (CATEGORY_BUILD, ("build", "gradle", "ci", "docker", "compile", "dependency", "lint")),
    (CATEGORY_REFACTOR, ("refactor", "extract", "rename", "cleanup", "simplify")),
    (CATEGORY_FEATURE, ("feat", "add", "implement", "support", "new", "agregar")),
)


@dataclass(frozen=True)
class AgentProfile:
    """Historical reliability, cost, and safety summary for one (agent, model) pair."""

    agent: str
    model: str
    total_runs: int
    pass_at_1: float
    pass_all_k: float
    usd_per_resolved: float | None
    cheating_runs: int


@dataclass(frozen=True)
class RankedCandidate:
    """Agent profile annotated with its routing score under the chosen priority."""

    profile: AgentProfile
    score: float


@dataclass(frozen=True)
class RouteDecision:
    """Router recommendation plus full ranked list of candidates."""

    priority: str
    category: str
    recommended: RankedCandidate
    ranking: tuple[RankedCandidate, ...]


def classify_task_category(description: str) -> str:
    """Classify a free-text task description into a canonical routing category."""
    lowered = description.lower()
    for category, keywords in _CATEGORY_KEYWORDS:
        if any(word in lowered for word in keywords):
            return category
    return CATEGORY_GENERAL


def _cost_efficiency(usd_per_resolved: float | None) -> float:
    if usd_per_resolved is None:
        return 0.0
    return 1.0 / (1.0 + max(0.0, usd_per_resolved))


def _score_profile(profile: AgentProfile, priority: str) -> float:
    cost_eff = _cost_efficiency(profile.usd_per_resolved)
    if priority == PRIORITY_RELIABILITY:
        raw = profile.pass_all_k * 0.85 + profile.pass_at_1 * 0.15
    elif priority == PRIORITY_COST:
        viable = 1.0 if (profile.pass_all_k > 0.0 or profile.pass_at_1 > 0.0) else 0.0
        raw = viable * (0.65 * cost_eff + 0.35 * profile.pass_all_k)
    else:
        raw = BALANCED_RELIABILITY_WEIGHT * profile.pass_all_k + BALANCED_COST_WEIGHT * cost_eff

    if profile.cheating_runs > 0:
        raw = max(0.0, raw - CHEATING_PENALTY)
    return round(raw, 4)


def recommend_agent(
    profiles: Sequence[AgentProfile],
    priority: str = PRIORITY_BALANCED,
    category: str = CATEGORY_GENERAL,
) -> RouteDecision | None:
    """Rank agent profiles by priority and return the top recommendation."""
    if not profiles:
        return None
    scored = [RankedCandidate(profile=p, score=_score_profile(p, priority)) for p in profiles]
    scored.sort(
        key=lambda item: (
            -item.score,
            -item.profile.pass_all_k,
            -item.profile.pass_at_1,
            item.profile.usd_per_resolved
            if item.profile.usd_per_resolved is not None
            else float("inf"),
            item.profile.agent,
            item.profile.model,
        )
    )
    return RouteDecision(
        priority=priority,
        category=category,
        recommended=scored[0],
        ranking=tuple(scored),
    )
