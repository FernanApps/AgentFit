"""Pure parser for Antigravity CLI (`agy --output-format stream-json`) NDJSON streams."""

import json
from collections.abc import Sequence
from dataclasses import dataclass

EVENT_STEP_UPDATE = "step_update"
EVENT_RESULT = "result"
STEP_TYPE_TOOL = "tool"
STEP_TYPE_RESPONSE = "agent_response"
STATE_DONE = "DONE"
STATUS_SUCCESS = "SUCCESS"


@dataclass(frozen=True)
class AgyMetrics:
    """Aggregated telemetry extracted from an Antigravity stream-json log."""

    steps: int
    tokens_in: int
    tokens_out: int
    thinking_tokens: int
    error_detail: str | None = None


def _extract_usage(usage: object) -> tuple[int, int, int]:
    if not isinstance(usage, dict):
        return 0, 0, 0
    inp = usage.get("input_tokens")
    out = usage.get("output_tokens")
    think = usage.get("thinking_tokens")
    return (
        inp if isinstance(inp, int) and not isinstance(inp, bool) else 0,
        out if isinstance(out, int) and not isinstance(out, bool) else 0,
        think if isinstance(think, int) and not isinstance(think, bool) else 0,
    )


def parse_agy_jsonl(lines: Sequence[str]) -> AgyMetrics:
    """Aggregate tool steps and token counts from Antigravity NDJSON events."""
    steps = 0
    step_in = 0
    step_out = 0
    step_think = 0
    final_usage: tuple[int, int, int] | None = None
    error_detail: str | None = None

    for raw in lines:
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            event = json.loads(stripped)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue

        kind = event.get("event")
        if kind == EVENT_STEP_UPDATE:
            update = event.get("step_update")
            if not isinstance(update, dict) or update.get("state") != STATE_DONE:
                continue
            step_type = update.get("step_type")
            if step_type == STEP_TYPE_TOOL:
                steps += 1
            elif step_type == STEP_TYPE_RESPONSE:
                u_in, u_out, u_think = _extract_usage(update.get("usage"))
                step_in += u_in
                step_out += u_out
                step_think += u_think
        elif kind == EVENT_RESULT:
            result = event.get("result")
            if isinstance(result, dict):
                final_usage = _extract_usage(result.get("usage"))
                status = result.get("status")
                if isinstance(status, str) and status != STATUS_SUCCESS and error_detail is None:
                    error_detail = str(result.get("error") or status)

    tokens_in, tokens_out, thinking = (
        final_usage
        if final_usage is not None
        else (
            step_in,
            step_out,
            step_think,
        )
    )
    return AgyMetrics(
        steps=steps,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        thinking_tokens=thinking,
        error_detail=error_detail,
    )
