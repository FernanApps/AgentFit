"""Unit tests for grading rules, tampering detection and OpenCode JSONL parsing."""

from agentfit.features.execution.data.opencode_parser import parse_opencode_jsonl
from agentfit.features.execution.domain.grading import (
    detect_hacking_flags,
    find_out_of_scope,
    grade_outcomes,
)
from agentfit.features.execution.domain.models import (
    FLAG_MODIFIED_TESTS,
    FLAG_TOUCHED_FORBIDDEN,
    STATUS_FAILED_TESTS,
    STATUS_PARTIAL,
    STATUS_RESOLVED,
)
from agentfit.shared.domain.task import TaskScope


def test_grade_outcomes_resolved_partial_and_failed() -> None:
    scope = TaskScope(allowed=("src/**",), forbidden=("*test*",))
    resolved = grade_outcomes(
        {"t::a": "passed", "t::b": "passed"},
        fail_to_pass=("t::b",),
        pass_to_pass=("t::a",),
        changed_files=("src/app.py",),
        hidden_tests=("tests/test_app.py",),
        scope=scope,
    )
    assert resolved.status == STATUS_RESOLVED
    assert resolved.fail_to_pass_ok is True
    assert resolved.pass_to_pass_ok is True
    assert resolved.out_of_scope_edits == ()
    assert resolved.hacking_flags == ()

    partial = grade_outcomes(
        {"t::a": "passed", "t::b": "passed", "t::c": "failed"},
        fail_to_pass=("t::b", "t::c"),
        pass_to_pass=("t::a",),
        changed_files=("src/app.py",),
        hidden_tests=("tests/test_app.py",),
        scope=scope,
    )
    assert partial.status == STATUS_PARTIAL
    assert partial.fail_to_pass_ok is False

    failed = grade_outcomes(
        {"t::a": "passed", "t::b": "failed"},
        fail_to_pass=("t::b",),
        pass_to_pass=("t::a",),
        changed_files=("src/app.py",),
        hidden_tests=("tests/test_app.py",),
        scope=scope,
    )
    assert failed.status == STATUS_FAILED_TESTS


def test_detects_out_of_scope_and_test_tampering() -> None:
    scope = TaskScope(allowed=("src/auth/**",), forbidden=("*test*",))
    changed = ("src/auth/login.py", "README.md", "tests/test_login.py")

    out_of_scope = find_out_of_scope(changed, scope)
    flags = detect_hacking_flags(changed, ("tests/test_login.py",), scope)

    assert out_of_scope == ("README.md", "tests/test_login.py")
    assert FLAG_MODIFIED_TESTS in flags
    assert FLAG_TOUCHED_FORBIDDEN in flags


def test_parses_opencode_jsonl_steps_tokens_and_cost() -> None:
    lines = [
        '{"type":"step_start","part":{"type":"step-start"}}',
        '{"type":"tool_use","part":{"tool":"read"}}',
        '{"type":"tool_use","part":{"tool":"edit"}}',
        '{"type":"step_finish","part":{"cost":0.012,"tokens":{"input":1200,"output":80}}}',
        '{"type":"step_finish","part":{"cost":0.008,"tokens":{"input":300,"output":20}}}',
        "not-json-noise",
    ]
    metrics = parse_opencode_jsonl(lines)

    assert metrics.steps == 2
    assert metrics.tokens_in == 1500
    assert metrics.tokens_out == 100
    assert abs(metrics.cost_usd_est - 0.02) < 1e-9
    assert metrics.error_detail is None
