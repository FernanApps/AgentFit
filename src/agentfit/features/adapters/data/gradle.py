"""Gradle stack adapter (Kotlin, Android, KMP, Java)."""

import os
import xml.etree.ElementTree as ET
from pathlib import Path

from agentfit.features.adapters.data.command_exec import run_command
from agentfit.features.adapters.domain.models import ADAPTER_GRADLE, CommandResult
from agentfit.shared.domain.testing import SuiteRun

GRADLE_DOCKER_IMAGE = "agentfit-opencode-gradle:2.4.1"
GRADLE_MARKER_FILES: tuple[str, ...] = (
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "settings.gradle.kts",
)
GRADLE_TEST_PATTERNS: tuple[str, ...] = (
    "**/*Test.kt",
    "**/*Tests.kt",
    "**/*Spec.kt",
    "**/*Test.java",
    "**/*Tests.java",
    "**/src/test/**",
    "**/src/*Test/**",
)
GRADLE_EXCLUDE_PATTERNS: tuple[str, ...] = (
    "**/build/**",
    "**/.gradle/**",
    "**/generated/**",
    "**/.idea/**",
)
GRADLE_HACKING_PATTERNS: tuple[str, ...] = (
    "@Ignore",
    "@Disabled",
    "assumeTrue(false)",
    "assumeFalse(true)",
    "@Suppress(",
)
JUNIT_REPORT_GLOB = "**/build/test-results/**/TEST-*.xml"
OUTCOME_PASSED = "passed"
OUTCOME_FAILED = "failed"
OUTCOME_ERROR = "error"
OUTCOME_SKIPPED = "skipped"


def resolve_gradle_executable(workdir: Path) -> str:
    """Prefer the project's Gradle wrapper when present, else fall back to `gradle`."""
    wrapper_name = "gradlew.bat" if os.name == "nt" else "gradlew"
    wrapper = workdir / wrapper_name
    if wrapper.is_file():
        return str(wrapper)
    return "gradle"


def _testcase_outcome(testcase: ET.Element) -> str:
    if testcase.find("failure") is not None:
        return OUTCOME_FAILED
    if testcase.find("error") is not None:
        return OUTCOME_ERROR
    if testcase.find("skipped") is not None:
        return OUTCOME_SKIPPED
    return OUTCOME_PASSED


def parse_junit_xml_text(xml_text: str) -> dict[str, str]:
    """Parse one JUnit XML report into `{classname.name: outcome}` (fail-closed)."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {}

    outcomes: dict[str, str] = {}
    for testcase in root.iter("testcase"):
        name = (testcase.attrib.get("name") or "").strip()
        if not name:
            continue
        classname = (testcase.attrib.get("classname") or "").strip()
        test_id = f"{classname}.{name}" if classname else name
        outcomes[test_id] = _testcase_outcome(testcase)
    return outcomes


def collect_junit_outcomes(workdir: Path) -> dict[str, str]:
    """Read all JUnit XML reports generated under `build/test-results`."""
    outcomes: dict[str, str] = {}
    for report_path in sorted(workdir.glob(JUNIT_REPORT_GLOB)):
        if not report_path.is_file():
            continue
        try:
            content = report_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        outcomes.update(parse_junit_xml_text(content))
    return outcomes


class GradleAdapter:
    """StackAdapter implementation for Gradle repositories (Kotlin / Android / KMP / Java)."""

    def __init__(self, gradle_executable: str | None = None) -> None:
        self._explicit_gradle = gradle_executable

    @property
    def name(self) -> str:
        return ADAPTER_GRADLE

    def detect(self, repo: Path) -> bool:
        return any((repo / marker).is_file() for marker in GRADLE_MARKER_FILES)

    def docker_image(self) -> str:
        return GRADLE_DOCKER_IMAGE

    def _executable(self, workdir: Path) -> str:
        return self._explicit_gradle or resolve_gradle_executable(workdir)

    def prepare(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        cmd = [self._executable(workdir), "--no-daemon", "dependencies"]
        return run_command(cmd, workdir, timeout_seconds)

    def build(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        cmd = [self._executable(workdir), "--no-daemon", "assemble"]
        return run_command(cmd, workdir, timeout_seconds)

    def run_tests(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        cmd = [self._executable(workdir), "--no-daemon", "--continue", "test"]
        result = run_command(cmd, workdir, timeout_seconds)
        if result.timed_out:
            return SuiteRun(outcomes={}, timed_out=True)
        return SuiteRun(outcomes=collect_junit_outcomes(workdir))

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return self.run_tests(workdir, timeout_seconds)

    def lint(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        cmd = [self._executable(workdir), "--no-daemon", "check", "-x", "test"]
        return run_command(cmd, workdir, timeout_seconds)

    def test_file_patterns(self) -> tuple[str, ...]:
        return GRADLE_TEST_PATTERNS

    def exclude_patterns(self) -> tuple[str, ...]:
        return GRADLE_EXCLUDE_PATTERNS

    def hacking_patterns(self) -> tuple[str, ...]:
        return GRADLE_HACKING_PATTERNS
