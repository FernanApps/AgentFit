"""Deterministic quality gates required before opening a Pull Request (PLAN.md 17.3)."""

from dataclasses import dataclass

GATE_BUILD = "build"
GATE_TESTS = "tests"
GATE_LINT = "lint"
GATE_SCOPE = "scope"
GATE_NO_CHEATING = "no_cheating"


@dataclass(frozen=True)
class GateOutcome:
    """Result of all 5 mandatory quality gates for one factory task."""

    build_ok: bool
    tests_ok: bool
    lint_ok: bool
    scope_ok: bool
    no_cheating: bool

    @property
    def failed_gates(self) -> tuple[str, ...]:
        failed: list[str] = []
        if not self.build_ok:
            failed.append(GATE_BUILD)
        if not self.tests_ok:
            failed.append(GATE_TESTS)
        if not self.lint_ok:
            failed.append(GATE_LINT)
        if not self.scope_ok:
            failed.append(GATE_SCOPE)
        if not self.no_cheating:
            failed.append(GATE_NO_CHEATING)
        return tuple(failed)

    @property
    def all_passed(self) -> bool:
        return len(self.failed_gates) == 0

    @property
    def requires_rollback(self) -> bool:
        return not self.no_cheating or not self.build_ok
