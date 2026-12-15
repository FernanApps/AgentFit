"""Pure parser for OpenCode `--format json` JSONL event streams."""

import json
from collections.abc import Sequence
from dataclasses import dataclass

EVENT_TOOL_USE = "tool_use"
EVENT_STEP_FINISH = "step_finish"


@dataclass(frozen=True)
class OpenCodeMetrics:
    """Aggregated telemetry extracted from an OpenCode JSONL stream."""

    steps: int
    tokens_in: int
    tokens_out: int
    cost_usd_est: float
    tokens_reasoning: int = 0
    error_detail: str | None = None


def parse_opencode_jsonl(lines: Sequence[str]) -> OpenCodeMetrics:
    """Aggregate tool steps, token counts and cost from OpenCode JSONL events."""
    steps = 0
    tokens_in = 0
    tokens_out = 0
    tokens_reasoning = 0
    cost_usd = 0.0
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

        event_type = event.get("type")
        if event_type == EVENT_TOOL_USE:
            steps += 1
        elif event_type == EVENT_STEP_FINISH:
            part = event.get("part")
            if isinstance(part, dict):
                cost = part.get("cost")
                if isinstance(cost, (int, float)):
                    cost_usd += float(cost)
                tokens = part.get("tokens")
                if isinstance(tokens, dict):
                    inp = tokens.get("input")
                    out = tokens.get("output")
                    reasoning = tokens.get("reasoning")
                    if isinstance(inp, int) and not isinstance(inp, bool):
                        tokens_in += inp
                    if isinstance(out, int) and not isinstance(out, bool):
                        tokens_out += out
                    if isinstance(reasoning, int) and not isinstance(reasoning, bool):
                        tokens_reasoning += reasoning
        elif event_type == "error" and error_detail is None:
            error_detail = str(event.get("error") or event.get("message") or "opencode error")

    return OpenCodeMetrics(
        steps=steps,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        tokens_reasoning=tokens_reasoning,
        cost_usd_est=cost_usd,
        error_detail=error_detail,
    )
