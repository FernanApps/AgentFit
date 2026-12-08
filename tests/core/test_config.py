"""Unit tests for fail-closed environment configuration."""

import unittest

from agentfit.core.config import (
    ENV_DEVELOPMENT,
    ENV_RELEASE,
    ENV_VAR_NAME,
    LOG_LEVEL_VAR_NAME,
    load_config,
)
from agentfit.core.logging import LogLevel


class ConfigLoaderTest(unittest.TestCase):
    def test_defaults_to_release_and_warn_when_empty(self) -> None:
        result = load_config({})

        self.assertEqual(result.config.environment, ENV_RELEASE)
        self.assertEqual(result.config.log_level, LogLevel.WARN)
        self.assertEqual(result.issues, ())

    def test_loads_valid_development_and_explicit_level(self) -> None:
        result = load_config({ENV_VAR_NAME: "development", LOG_LEVEL_VAR_NAME: "info"})

        self.assertEqual(result.config.environment, ENV_DEVELOPMENT)
        self.assertEqual(result.config.log_level, LogLevel.INFO)
        self.assertEqual(result.issues, ())

    def test_development_defaults_to_debug_log_level(self) -> None:
        result = load_config({ENV_VAR_NAME: "development"})

        self.assertEqual(result.config.environment, ENV_DEVELOPMENT)
        self.assertEqual(result.config.log_level, LogLevel.DEBUG)
        self.assertEqual(result.issues, ())

    def test_invalid_values_fail_closed_and_report_issues(self) -> None:
        result = load_config({ENV_VAR_NAME: "staging", LOG_LEVEL_VAR_NAME: "verbose"})

        self.assertEqual(result.config.environment, ENV_RELEASE)
        self.assertEqual(result.config.log_level, LogLevel.WARN)
        self.assertEqual(len(result.issues), 2)
        self.assertEqual(result.issues[0].variable, ENV_VAR_NAME)
        self.assertEqual(result.issues[1].variable, LOG_LEVEL_VAR_NAME)


if __name__ == "__main__":
    unittest.main()
