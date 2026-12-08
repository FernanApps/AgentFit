"""Environment-based application configuration with fail-closed validation (rule A6)."""

from collections.abc import Mapping
from dataclasses import dataclass
import os

from agentfit.core.logging.levels import LogLevel

ENV_VAR_NAME = "AGENTFIT_ENV"
LOG_LEVEL_VAR_NAME = "AGENTFIT_LOG_LEVEL"

ENV_DEVELOPMENT = "development"
ENV_RELEASE = "release"
VALID_ENVIRONMENTS: frozenset[str] = frozenset({ENV_DEVELOPMENT, ENV_RELEASE})

LOG_LEVEL_BY_NAME: Mapping[str, LogLevel] = {
    "debug": LogLevel.DEBUG,
    "info": LogLevel.INFO,
    "warn": LogLevel.WARN,
    "error": LogLevel.ERROR,
}

DEFAULT_LOG_LEVEL_BY_ENV: Mapping[str, LogLevel] = {
    ENV_DEVELOPMENT: LogLevel.DEBUG,
    ENV_RELEASE: LogLevel.WARN,
}

SAFE_FALLBACK_ENV = ENV_RELEASE
SAFE_FALLBACK_LOG_LEVEL = LogLevel.WARN


@dataclass(frozen=True)
class ConfigIssue:
    """Validation problem found while reading environment configuration."""

    variable: str
    received: str


@dataclass(frozen=True)
class AppConfig:
    """Validated runtime configuration."""

    environment: str
    log_level: LogLevel


@dataclass(frozen=True)
class ConfigLoadResult:
    """Result of loading configuration, including any fail-closed issues."""

    config: AppConfig
    issues: tuple[ConfigIssue, ...]


def _parse_environment(raw_value: str | None) -> tuple[str, ConfigIssue | None]:
    if raw_value is None or raw_value.strip() == "":
        return SAFE_FALLBACK_ENV, None
    normalized = raw_value.strip().lower()
    if normalized in VALID_ENVIRONMENTS:
        return normalized, None
    return SAFE_FALLBACK_ENV, ConfigIssue(variable=ENV_VAR_NAME, received=raw_value)


def _parse_log_level(
    raw_value: str | None,
    environment: str,
) -> tuple[LogLevel, ConfigIssue | None]:
    if raw_value is None or raw_value.strip() == "":
        return DEFAULT_LOG_LEVEL_BY_ENV[environment], None
    normalized = raw_value.strip().lower()
    parsed = LOG_LEVEL_BY_NAME.get(normalized)
    if parsed is not None:
        return parsed, None
    return SAFE_FALLBACK_LOG_LEVEL, ConfigIssue(variable=LOG_LEVEL_VAR_NAME, received=raw_value)


def load_config(environ: Mapping[str, str] | None = None) -> ConfigLoadResult:
    """Load and validate configuration from environment variables.

    Invalid values fail closed to release/WARN and are reported in `issues`
    so the startup layer can log them once logging is configured.
    """
    source = os.environ if environ is None else environ
    issues: list[ConfigIssue] = []

    environment, env_issue = _parse_environment(source.get(ENV_VAR_NAME))
    if env_issue is not None:
        issues.append(env_issue)

    log_level, level_issue = _parse_log_level(source.get(LOG_LEVEL_VAR_NAME), environment)
    if level_issue is not None:
        issues.append(level_issue)

    return ConfigLoadResult(
        config=AppConfig(environment=environment, log_level=log_level),
        issues=tuple(issues),
    )
