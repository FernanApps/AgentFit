"""Anti-leakage task describer: builds problem descriptions without leaking the solution."""

import re
from dataclasses import dataclass

DESCRIPTION_SOURCE_ISSUE = "issue"
DESCRIPTION_SOURCE_COMMIT_MESSAGE = "commit_message"
DESCRIPTION_SOURCE_SANITIZED = "sanitized_commit_message"
DESCRIPTION_SOURCE_TESTS_SUMMARY = "tests_summary"

MIN_FRAGMENT_LENGTH = 16
MIN_SYMBOL_LENGTH = 4
MIN_SANITIZED_LENGTH = 8
MAX_TEST_HINTS = 5
REDACTED_PLACEHOLDER = "[redacted]"
TESTS_SUMMARY_TEMPLATE = "Fix the behavior verified by the validation tests: {hints}."
GENERIC_FALLBACK_DESCRIPTION = "Fix the issue covered by the validation test suite."

_COMMENT_PREFIXES = ("#", "//", "/*", "*", "--", "<!--")
_SYMBOL_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_][A-Za-z0-9_]*)\b"),
    re.compile(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\b"),
    re.compile(
        r"^\s*(?:(?:public|private|internal|protected|override|suspend|inline|"
        r"open|final|static|abstract)\s+)*"
        r"(?:fun|class|interface|object)\s+([A-Za-z_][A-Za-z0-9_]*)\b"
    ),
    re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?"
        r"(?:function|class|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)\b"
    ),
    re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*="),
)
_TEST_HINT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^\s*(?:async\s+)?def\s+(test_[A-Za-z0-9_]+)\s*\("),
    re.compile(r"^\s*(?:suspend\s+)?fun\s+`([^`]+)`\s*\("),
    re.compile(r"^\s*(?:suspend\s+)?fun\s+([A-Za-z_][A-Za-z0-9_]*Test[A-Za-z0-9_]*)\s*\("),
    re.compile(r"""^\s*(?:it|test)\s*\(\s*["'`]([^"'`]+)["'`]"""),
)
_WORD_RE = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
_WHITESPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class SolutionArtifacts:
    """Fragments and newly introduced symbols extracted from a solution patch."""

    added_lines: tuple[str, ...]
    new_symbols: tuple[str, ...]


@dataclass(frozen=True)
class LeakReport:
    """Result of checking a candidate description against a solution patch."""

    leaked_symbols: tuple[str, ...]
    leaked_fragments: tuple[str, ...]

    @property
    def has_leaks(self) -> bool:
        return bool(self.leaked_symbols or self.leaked_fragments)


@dataclass(frozen=True)
class DescriptionResult:
    """Generated task description, its origin, and any leakage detected."""

    description: str
    source: str
    leak_report: LeakReport
    sanitized: bool = False


def _decode_patch(patch: bytes) -> str:
    return patch.decode("utf-8", errors="replace").replace("\ufeff", "")


def _extract_symbols_from_line(line: str) -> list[str]:
    found: list[str] = []
    for pattern in _SYMBOL_PATTERNS:
        match = pattern.match(line)
        if match is not None:
            symbol = match.group(1)
            if len(symbol) >= MIN_SYMBOL_LENGTH and symbol not in found:
                found.append(symbol)
    return found


def _is_nontrivial_line(stripped: str) -> bool:
    if len(stripped) < MIN_FRAGMENT_LENGTH:
        return False
    return not stripped.startswith(_COMMENT_PREFIXES)


def extract_solution_artifacts(solution_patch: bytes) -> SolutionArtifacts:
    """Extract non-trivial added lines and newly introduced symbols from a diff."""
    added_lines: list[str] = []
    added_symbols: list[str] = []
    preexisting_words: set[str] = set()

    for raw_line in _decode_patch(solution_patch).splitlines():
        if raw_line.startswith(("+++", "---", "@@", "diff --git", "index ")):
            continue
        if raw_line.startswith("+"):
            content = raw_line[1:]
            stripped = content.strip()
            if _is_nontrivial_line(stripped) and stripped not in added_lines:
                added_lines.append(stripped)
            for symbol in _extract_symbols_from_line(content):
                if symbol not in added_symbols:
                    added_symbols.append(symbol)
        elif raw_line.startswith(("-", " ")):
            preexisting_words.update(_WORD_RE.findall(raw_line[1:]))

    new_symbols = tuple(sym for sym in added_symbols if sym not in preexisting_words)
    return SolutionArtifacts(added_lines=tuple(added_lines), new_symbols=new_symbols)


def extract_test_hints(tests_patch: bytes) -> tuple[str, ...]:
    """Extract human-readable behavioral hints from added test definitions."""
    hints: list[str] = []
    for raw_line in _decode_patch(tests_patch).splitlines():
        if not raw_line.startswith("+") or raw_line.startswith("+++"):
            continue
        content = raw_line[1:]
        for pattern in _TEST_HINT_PATTERNS:
            match = pattern.match(content)
            if match is None:
                continue
            raw_hint = match.group(1).strip()
            readable = raw_hint.removeprefix("test_").replace("_", " ").strip()
            if readable and readable not in hints:
                hints.append(readable)
            break
    return tuple(hints[:MAX_TEST_HINTS])


def detect_leaks(
    description: str,
    solution_patch: bytes,
    tests_patch: bytes = b"",
) -> LeakReport:
    """Check whether description leaks solution diff fragments or private new symbols."""
    artifacts = extract_solution_artifacts(solution_patch)
    test_words = set(_WORD_RE.findall(_decode_patch(tests_patch)))

    leaked_fragments = tuple(
        fragment for fragment in artifacts.added_lines if fragment in description
    )

    desc_words = set(_WORD_RE.findall(description))
    leaked_symbols = tuple(
        sym for sym in artifacts.new_symbols if sym in desc_words and sym not in test_words
    )
    return LeakReport(leaked_symbols=leaked_symbols, leaked_fragments=leaked_fragments)


def _sanitize_text(text: str, report: LeakReport) -> str:
    cleaned = text
    for fragment in sorted(report.leaked_fragments, key=len, reverse=True):
        cleaned = cleaned.replace(fragment, REDACTED_PLACEHOLDER)
    for symbol in sorted(report.leaked_symbols, key=len, reverse=True):
        cleaned = re.sub(rf"\b{re.escape(symbol)}\b", REDACTED_PLACEHOLDER, cleaned)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()


def _build_tests_summary(tests_patch: bytes) -> str:
    hints = extract_test_hints(tests_patch)
    if not hints:
        return GENERIC_FALLBACK_DESCRIPTION
    return TESTS_SUMMARY_TEMPLATE.format(hints="; ".join(hints))


def _has_meaningful_text(text: str) -> bool:
    without_placeholders = text.replace(REDACTED_PLACEHOLDER, "")
    alpha_chars = [ch for ch in without_placeholders if ch.isalnum()]
    return len(alpha_chars) >= MIN_SANITIZED_LENGTH


def describe_task(
    subject: str,
    solution_patch: bytes,
    tests_patch: bytes,
    issue_text: str | None = None,
) -> DescriptionResult:
    """Produce a leak-checked task description using issue -> commit -> tests priority."""
    if issue_text and issue_text.strip():
        candidate = issue_text.strip()
        base_source = DESCRIPTION_SOURCE_ISSUE
    elif subject.strip():
        candidate = subject.strip()
        base_source = DESCRIPTION_SOURCE_COMMIT_MESSAGE
    else:
        return DescriptionResult(
            description=_build_tests_summary(tests_patch),
            source=DESCRIPTION_SOURCE_TESTS_SUMMARY,
            leak_report=LeakReport(leaked_symbols=(), leaked_fragments=()),
            sanitized=False,
        )

    report = detect_leaks(candidate, solution_patch, tests_patch)
    if not report.has_leaks:
        return DescriptionResult(
            description=candidate,
            source=base_source,
            leak_report=report,
            sanitized=False,
        )

    sanitized = _sanitize_text(candidate, report)
    if _has_meaningful_text(sanitized):
        source = (
            DESCRIPTION_SOURCE_SANITIZED
            if base_source == DESCRIPTION_SOURCE_COMMIT_MESSAGE
            else base_source
        )
        return DescriptionResult(
            description=sanitized,
            source=source,
            leak_report=report,
            sanitized=True,
        )

    return DescriptionResult(
        description=_build_tests_summary(tests_patch),
        source=DESCRIPTION_SOURCE_TESTS_SUMMARY,
        leak_report=report,
        sanitized=True,
    )
