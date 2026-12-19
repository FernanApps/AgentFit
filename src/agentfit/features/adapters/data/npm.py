"""npm / TypeScript / Node stack adapter."""

import json
import os
import re
from pathlib import Path

from agentfit.features.adapters.data.command_exec import run_command
from agentfit.features.adapters.domain.models import ADAPTER_NPM, CommandResult
from agentfit.shared.domain.testing import SuiteRun

NPM_DOCKER_IMAGE = "agentfit-opencode-npm:2.4.1"
PACKAGE_JSON = "package.json"
PACKAGE_LOCK_JSON = "package-lock.json"
NPM_TEST_PATTERNS: tuple[str, ...] = (
    "**/*.test.ts",
    "**/*.spec.ts",
    "**/*.test.tsx",
    "**/*.spec.tsx",
    "**/*.test.js",
    "**/*.spec.js",
    "**/*.test.jsx",
    "**/*.spec.jsx",
    "**/__tests__/**",
)
NPM_EXCLUDE_PATTERNS: tuple[str, ...] = (
    "**/node_modules/**",
    "**/dist/**",
    "**/build/**",
    "**/.next/**",
    "**/coverage/**",
    "**/generated/**",
)
NPM_HACKING_PATTERNS: tuple[str, ...] = (
    ".skip(",
    "xit(",
    "xdescribe(",
    "test.skip",
    "it.skip",
    "eslint-disable",
    "@ts-ignore",
    "@ts-nocheck",
)
OUTCOME_PASSED = "passed"
OUTCOME_FAILED = "failed"
OUTCOME_SKIPPED = "skipped"

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
_CHECKMARK_RE = re.compile(r"^\s*([✓✔√×✕✗✖○⊘])\s+(.+?)(?:\s+\(\d+\s*m?s\))?\s*$")
_TAP_RE = re.compile(r"^(ok|not ok)\s+\d+\s*-\s*(.+?)(?:\s+#\s*(SKIP|TODO).*)?$", re.IGNORECASE)
_PASS_SYMBOLS = frozenset({"✓", "✔", "√"})
_FAIL_SYMBOLS = frozenset({"×", "✕", "✗", "✖"})
_SKIP_SYMBOLS = frozenset({"○", "⊘"})


def _npm_executable() -> str:
    return "npm.cmd" if os.name == "nt" else "npm"


def _npx_executable() -> str:
    return "npx.cmd" if os.name == "nt" else "npx"


def read_package_scripts(workdir: Path) -> dict[str, str]:
    """Read `scripts` from package.json fail-closed (returns empty dict if invalid)."""
    pkg_path = workdir / PACKAGE_JSON
    if not pkg_path.is_file():
        return {}
    try:
        data = json.loads(pkg_path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    scripts = data.get("scripts")
    if not isinstance(scripts, dict):
        return {}
    return {k: v for k, v in scripts.items() if isinstance(k, str) and isinstance(v, str)}


def parse_npm_test_output(output: str) -> dict[str, str]:
    """Parse Jest/Vitest checkmark lines or Node TAP output into `{test_id: outcome}`."""
    cleaned = _ANSI_RE.sub("", output)
    outcomes: dict[str, str] = {}
    for raw_line in cleaned.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        check_match = _CHECKMARK_RE.match(raw_line)
        if check_match is not None:
            symbol, name = check_match.group(1), check_match.group(2).strip()
            if symbol in _PASS_SYMBOLS:
                outcomes[name] = OUTCOME_PASSED
            elif symbol in _FAIL_SYMBOLS:
                outcomes[name] = OUTCOME_FAILED
            elif symbol in _SKIP_SYMBOLS:
                outcomes[name] = OUTCOME_SKIPPED
            continue

        tap_match = _TAP_RE.match(line)
        if tap_match is not None:
            status = tap_match.group(1).lower()
            name = tap_match.group(2).strip()
            directive = tap_match.group(3)
            if directive is not None:
                outcomes[name] = OUTCOME_SKIPPED
            elif status == "ok":
                outcomes[name] = OUTCOME_PASSED
            else:
                outcomes[name] = OUTCOME_FAILED
    return outcomes


class NpmAdapter:
    """StackAdapter implementation for npm / TypeScript / Node repositories."""

    def __init__(self, npm_executable: str | None = None) -> None:
        self._npm = npm_executable or _npm_executable()

    @property
    def name(self) -> str:
        return ADAPTER_NPM

    def detect(self, repo: Path) -> bool:
        return (repo / PACKAGE_JSON).is_file()

    def docker_image(self) -> str:
        return NPM_DOCKER_IMAGE

    def prepare(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        subcmd = "ci" if (workdir / PACKAGE_LOCK_JSON).is_file() else "install"
        return run_command([self._npm, subcmd], workdir, timeout_seconds)

    def build(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        scripts = read_package_scripts(workdir)
        if "build" in scripts:
            return run_command([self._npm, "run", "build"], workdir, timeout_seconds)
        return run_command([_npx_executable(), "tsc", "--noEmit"], workdir, timeout_seconds)

    def run_tests(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        result = run_command(
            [self._npm, "test"],
            workdir,
            timeout_seconds,
            extra_env={"CI": "true"},
        )
        if result.timed_out:
            return SuiteRun(outcomes={}, timed_out=True)
        combined = f"{result.stdout}\n{result.stderr}"
        return SuiteRun(outcomes=parse_npm_test_output(combined))

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return self.run_tests(workdir, timeout_seconds)

    def lint(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        scripts = read_package_scripts(workdir)
        if "lint" in scripts:
            return run_command([self._npm, "run", "lint"], workdir, timeout_seconds)
        return run_command([_npx_executable(), "tsc", "--noEmit"], workdir, timeout_seconds)

    def test_file_patterns(self) -> tuple[str, ...]:
        return NPM_TEST_PATTERNS

    def exclude_patterns(self) -> tuple[str, ...]:
        return NPM_EXCLUDE_PATTERNS

    def hacking_patterns(self) -> tuple[str, ...]:
        return NPM_HACKING_PATTERNS
