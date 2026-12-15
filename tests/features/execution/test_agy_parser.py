"""Unit tests for Antigravity CLI stream-json NDJSON parsing."""

from agentfit.features.execution.data.agy_parser import parse_agy_jsonl


def test_parses_agy_tool_steps_and_final_usage() -> None:
    lines = [
        '{"event":"init","init":{"model":"gemini-4-carbon-medium"}}',
        (
            '{"event":"step_update","step_update":{"state":"ACTIVE",'
            '"step_type":"tool","tool_name":"write_file"}}'
        ),
        (
            '{"event":"step_update","step_update":{"state":"DONE",'
            '"step_type":"tool","tool_name":"write_file"}}'
        ),
        (
            '{"event":"step_update","step_update":{"state":"DONE",'
            '"step_type":"agent_response","usage":{"input_tokens":1000,'
            '"output_tokens":50,"thinking_tokens":20}}}'
        ),
        (
            '{"event":"result","result":{"status":"SUCCESS","usage":'
            '{"input_tokens":1500,"output_tokens":90,"thinking_tokens":35}}}'
        ),
    ]
    metrics = parse_agy_jsonl(lines)

    assert metrics.steps == 1
    assert metrics.tokens_in == 1500
    assert metrics.tokens_out == 90
    assert metrics.thinking_tokens == 35
    assert metrics.error_detail is None


def test_falls_back_to_step_usage_when_result_event_missing() -> None:
    lines = [
        (
            '{"event":"step_update","step_update":{"state":"DONE",'
            '"step_type":"tool","tool_name":"edit_file"}}'
        ),
        (
            '{"event":"step_update","step_update":{"state":"DONE",'
            '"step_type":"agent_response","usage":{"input_tokens":400,'
            '"output_tokens":30,"thinking_tokens":10}}}'
        ),
        "malformed-line",
    ]
    metrics = parse_agy_jsonl(lines)

    assert metrics.steps == 1
    assert metrics.tokens_in == 400
    assert metrics.tokens_out == 30
    assert metrics.thinking_tokens == 10
