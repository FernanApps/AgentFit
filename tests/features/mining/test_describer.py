"""Unit tests for the anti-leakage task describer."""

from agentfit.features.mining.domain.describer import (
    DESCRIPTION_SOURCE_COMMIT_MESSAGE,
    DESCRIPTION_SOURCE_ISSUE,
    DESCRIPTION_SOURCE_SANITIZED,
    DESCRIPTION_SOURCE_TESTS_SUMMARY,
    REDACTED_PLACEHOLDER,
    describe_task,
    detect_leaks,
    extract_solution_artifacts,
    extract_test_hints,
)

SOLUTION_PATCH = b"""diff --git a/src/calc.py b/src/calc.py
index 111..222 100644
--- a/src/calc.py
+++ b/src/calc.py
@@ -1,3 +1,8 @@
+def _guard_zero_divisor(value: float) -> float:
+    if value == 0:
+        raise ValueError("cannot divide by zero")
+    return value
+
 def divide(a: float, b: float) -> float:
-    return a / b
+    return a / _guard_zero_divisor(b)
"""

TESTS_PATCH = b"""diff --git a/tests/test_calc.py b/tests/test_calc.py
index 111..222 100644
--- a/tests/test_calc.py
+++ b/tests/test_calc.py
@@ -1,2 +1,6 @@
+def test_divide_by_zero_raises_value_error():
+    divide(10, 0)
+
+def test_divide_positive_numbers():
+    assert divide(10, 2) == 5
"""


def test_clean_commit_message_is_preserved() -> None:
    result = describe_task(
        subject="fix(calc): raise error when dividing by zero",
        solution_patch=SOLUTION_PATCH,
        tests_patch=TESTS_PATCH,
    )
    assert result.source == DESCRIPTION_SOURCE_COMMIT_MESSAGE
    assert result.sanitized is False
    assert not result.leak_report.has_leaks
    assert result.description == "fix(calc): raise error when dividing by zero"


def test_issue_text_has_priority_over_commit_message() -> None:
    result = describe_task(
        subject="fix(calc): add _guard_zero_divisor",
        solution_patch=SOLUTION_PATCH,
        tests_patch=TESTS_PATCH,
        issue_text="Dividing by zero crashes with ZeroDivisionError instead of ValueError.",
    )
    assert result.source == DESCRIPTION_SOURCE_ISSUE
    assert result.sanitized is False
    assert "ZeroDivisionError" in result.description


def test_detects_and_redacts_private_new_symbol() -> None:
    result = describe_task(
        subject="fix(calc): add _guard_zero_divisor helper to handle zero",
        solution_patch=SOLUTION_PATCH,
        tests_patch=TESTS_PATCH,
    )
    assert result.sanitized is True
    assert result.source == DESCRIPTION_SOURCE_SANITIZED
    assert "_guard_zero_divisor" in result.leak_report.leaked_symbols
    assert "_guard_zero_divisor" not in result.description
    assert REDACTED_PLACEHOLDER in result.description


def test_symbol_already_in_tests_is_not_flagged_as_leak() -> None:
    public_patch = b"""diff --git a/src/calc.py b/src/calc.py
+++ b/src/calc.py
+def safe_divide(a: float, b: float) -> float:
+    return a / b
"""
    public_tests = b"""diff --git a/tests/test_calc.py b/tests/test_calc.py
+++ b/tests/test_calc.py
+def test_safe_divide_works():
+    assert safe_divide(4, 2) == 2
"""
    report = detect_leaks("feat(calc): add safe_divide function", public_patch, public_tests)
    assert not report.has_leaks


def test_detects_and_redacts_solution_code_fragment() -> None:
    subject = 'fix(calc): raise ValueError("cannot divide by zero") on zero input'
    result = describe_task(subject, SOLUTION_PATCH, TESTS_PATCH)
    assert result.sanitized is True
    assert 'raise ValueError("cannot divide by zero")' in result.leak_report.leaked_fragments
    assert 'raise ValueError("cannot divide by zero")' not in result.description


def test_falls_back_to_tests_summary_when_sanitized_text_is_too_short() -> None:
    result = describe_task(
        subject="_guard_zero_divisor",
        solution_patch=SOLUTION_PATCH,
        tests_patch=TESTS_PATCH,
    )
    assert result.source == DESCRIPTION_SOURCE_TESTS_SUMMARY
    assert result.sanitized is True
    assert "divide by zero raises value error" in result.description
    assert "_guard_zero_divisor" not in result.description


def test_extracts_hints_across_kotlin_and_typescript_tests() -> None:
    multi_tests = b"""+++ b/Test.kt
+    fun `keeps form state on rotation`() {
+++ b/calc.test.ts
+  it("rejects negative quantities", () => {
"""
    hints = extract_test_hints(multi_tests)
    assert "keeps form state on rotation" in hints
    assert "rejects negative quantities" in hints


def test_extracts_solution_symbols_ignoring_preexisting_ones() -> None:
    artifacts = extract_solution_artifacts(SOLUTION_PATCH)
    assert "_guard_zero_divisor" in artifacts.new_symbols
    assert "divide" not in artifacts.new_symbols


def test_detects_js_symbol_even_with_utf8_bom() -> None:
    bom_patch = (
        b"diff --git a/src/pricing.js b/src/pricing.js\n"
        b"+++ b/src/pricing.js\n"
        b"+\xef\xbb\xbffunction _normalizeAmount(value) {\n"
        b"+  return value;\n"
        b"+}\n"
    )
    result = describe_task(
        subject="fix(pricing): add _normalizeAmount helper to reject negative values",
        solution_patch=bom_patch,
        tests_patch=b"",
    )
    assert result.sanitized is True
    assert "_normalizeAmount" in result.leak_report.leaked_symbols
    assert "_normalizeAmount" not in result.description
