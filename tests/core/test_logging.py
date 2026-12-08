"""Unit tests for the centralized logging wrapper."""

import unittest

from agentfit.core.logging import (
    LogLevel,
    LogMessage,
    MemorySink,
    REDACTED_VALUE,
    configure_logging,
    get_logger,
)

TEST_INFO_MSG = LogMessage(code="TEST-01", text="Evento de prueba")
TEST_DEBUG_MSG = LogMessage(code="TEST-D01", text="Detalle de depuración")


class LoggingWrapperTest(unittest.TestCase):
    def setUp(self) -> None:
        self.sink = MemorySink()
        configure_logging(sinks=[self.sink], min_level=LogLevel.DEBUG)

    def test_records_expected_code_in_memory_sink(self) -> None:
        logger = get_logger("sample")
        logger.info(TEST_INFO_MSG, task_id="t-01")

        self.assertEqual(len(self.sink.entries), 1)
        entry = self.sink.entries[0]
        self.assertEqual(entry.scope, "sample")
        self.assertEqual(entry.message.code, "TEST-01")
        self.assertEqual(entry.context["task_id"], "t-01")

    def test_redacts_sensitive_context_keys(self) -> None:
        logger = get_logger("auth")
        logger.warn(
            TEST_INFO_MSG,
            api_key="sk-fake",
            user_token="tok-123",
            password="secret-value",
            safe_field="visible",
        )

        entry = self.sink.entries[0]
        self.assertEqual(entry.context["api_key"], REDACTED_VALUE)
        self.assertEqual(entry.context["user_token"], REDACTED_VALUE)
        self.assertEqual(entry.context["password"], REDACTED_VALUE)
        self.assertEqual(entry.context["safe_field"], "visible")

    def test_suppresses_debug_when_min_level_is_warn(self) -> None:
        configure_logging(sinks=[self.sink], min_level=LogLevel.WARN)
        logger = get_logger("release")
        logger.debug(TEST_DEBUG_MSG, step=1)
        logger.info(TEST_INFO_MSG, step=2)
        logger.warn(TEST_INFO_MSG, step=3)

        self.assertEqual(len(self.sink.entries), 1)
        self.assertEqual(self.sink.entries[0].level, LogLevel.WARN)
        self.assertEqual(self.sink.entries[0].context["step"], 3)


if __name__ == "__main__":
    unittest.main()
