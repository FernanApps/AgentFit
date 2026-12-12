"""Unit tests for task validation rules and the pytest summary parser."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from agentfit.features.mining.data.pytest_runner import build_environment, parse_pytest_summary
from agentfit.features.mining.domain.models import SuiteRun
from agentfit.features.mining.domain.ports import WorkspaceError
from agentfit.features.mining.domain.task import (
    TaskScope,
    TaskSource,
    TaskSpec,
)
from agentfit.features.mining.domain.validation import (
    classify_tests,
    is_stable,
    validate_task,
)


def _spec() -> TaskSpec:
    return TaskSpec(
        id="demo-abcdef12",
        source=TaskSource("demo", "abcdef1234", "1234567890", "2026-11-10"),
        category="bugfix",
        description="fix",
        description_source="commit_message",
        hidden_tests=("tests/test_x.py",),
        fail_to_pass=(),
        pass_to_pass=(),
        scope=TaskScope(allowed=("src/**",), forbidden=("*test*",)),
        reference_solution="solution.patch",
        hidden_tests_patch="hidden_tests.patch",
        difficulty="easy",
        status="unvalidated",
    )


class FakeWorkspace:
    def __init__(self, fail_patch: bool) -> None:
        self.path = Path(".")
        self._fail = fail_patch

    def apply_patch(self, patch_file: Path) -> None:
        if self._fail:
            raise WorkspaceError("boom")


class FakeFactory:
    def __init__(self, fail_patch: bool = False) -> None:
        self._fail = fail_patch

    @contextmanager
    def create(self, repo_path: Path, commit: str) -> Iterator[FakeWorkspace]:
        yield FakeWorkspace(self._fail)


class ScriptedRunner:
    def __init__(self, runs: list[SuiteRun]) -> None:
        self._runs = iter(runs)

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return next(self._runs)


BEFORE = SuiteRun({"t::a": "passed", "t::b": "failed"})
AFTER = SuiteRun({"t::a": "passed", "t::b": "passed"})


def _validate(runs: list[SuiteRun], count: int = 2, fail_patch: bool = False):  # type: ignore[no-untyped-def]
    return validate_task(
        _spec(), Path("."), Path("."), FakeFactory(fail_patch), ScriptedRunner(runs), runs=count
    )


def test_classifies_fail_to_pass_and_pass_to_pass() -> None:
    f2p, p2p = classify_tests(
        {"a": "passed", "b": "failed", "c": "error"},
        {"a": "passed", "b": "passed", "c": "passed", "d": "passed"},
    )
    assert f2p == ("b", "c", "d")
    assert p2p == ("a",)


def test_valid_task_is_stable_with_f2p() -> None:
    result = _validate([BEFORE, BEFORE, AFTER, AFTER])
    assert result.valid
    assert result.fail_to_pass == ("t::b",)
    assert result.pass_to_pass == ("t::a",)


def test_flaky_before_is_rejected() -> None:
    flaky = SuiteRun({"t::a": "passed", "t::b": "passed"})
    assert _validate([BEFORE, flaky, AFTER, AFTER]).reason == "flaky_before"


def test_flaky_after_is_rejected() -> None:
    assert _validate([BEFORE, BEFORE, AFTER, BEFORE]).reason == "flaky_after"


def test_no_fail_to_pass_is_rejected() -> None:
    assert _validate([AFTER, AFTER, AFTER, AFTER]).reason == "no_fail_to_pass"


def test_timeout_and_workspace_errors_are_rejected() -> None:
    timed_out = SuiteRun({}, timed_out=True)
    assert _validate([timed_out, timed_out], count=1).reason == "timeout"
    assert _validate([], fail_patch=True).reason == "workspace_error"


def test_is_stable_compares_all_outcomes() -> None:
    assert is_stable([BEFORE, BEFORE, BEFORE])
    assert not is_stable([BEFORE, AFTER])


def test_parser_only_trusts_text_after_summary_marker() -> None:
    output = (
        "PASSED tests/fake.py::spoofed\n"
        "=========== short test summary info ============\n"
        "PASSED tests/a.py::test_ok\n"
        "FAILED tests/a.py::test_bad - assert 1 == 2\n"
        "ERROR tests/b.py::test_err\n"
        "SKIPPED [1] tests/a.py:3: reason\n"
        "=== 1 failed, 1 passed in 0.1s ===\n"
    )
    assert parse_pytest_summary(output) == {
        "tests/a.py::test_ok": "passed",
        "tests/a.py::test_bad": "failed",
        "tests/b.py::test_err": "error",
    }
    assert parse_pytest_summary("no marker here") == {}


def test_environment_drops_sensitive_variables_and_sets_pythonpath() -> None:
    env = build_environment(Path("wt"), {"PATH": "x", "MY_API_KEY": "k", "GH_TOKEN": "t"})
    assert "MY_API_KEY" not in env
    assert "GH_TOKEN" not in env
    assert env["PATH"] == "x"
    assert str(Path("wt") / "src") in env["PYTHONPATH"]
