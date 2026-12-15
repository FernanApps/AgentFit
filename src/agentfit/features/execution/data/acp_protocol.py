"""Pure JSON-RPC 2.0 helpers, JSONL recording and telemetry extraction for ACP."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from agentfit.core.logging.redaction import REDACTED_VALUE, is_sensitive_key
from agentfit.features.execution.domain.acp_policy import is_path_inside_workdir

JSONRPC_VERSION = "2.0"
ACP_PROTOCOL_VERSION = 1
ERR_METHOD_NOT_FOUND = -32601
ERR_PERMISSION_DENIED = -32001

DIR_IN = "in"
DIR_OUT = "out"
DIR_POLICY = "policy"


def _int_value(mapping: Mapping[str, object], *keys: str) -> int:
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, int) and not isinstance(val, bool):
            return val
    return 0


def _float_value(mapping: Mapping[str, object], *keys: str) -> float:
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return float(val)
    return 0.0


def build_request(request_id: int, method: str, params: Mapping[str, object]) -> dict[str, object]:
    """Construct a JSON-RPC 2.0 request object."""
    return {
        "jsonrpc": JSONRPC_VERSION,
        "id": request_id,
        "method": method,
        "params": dict(params),
    }


def build_notification(method: str, params: Mapping[str, object]) -> dict[str, object]:
    """Construct a JSON-RPC 2.0 notification object (no id)."""
    return {
        "jsonrpc": JSONRPC_VERSION,
        "method": method,
        "params": dict(params),
    }


def build_result_response(
    request_id: int | str,
    result: Mapping[str, object],
) -> dict[str, object]:
    """Construct a JSON-RPC 2.0 success response."""
    return {
        "jsonrpc": JSONRPC_VERSION,
        "id": request_id,
        "result": dict(result),
    }


def build_error_response(
    request_id: int | str,
    code: int,
    message: str,
) -> dict[str, object]:
    """Construct a JSON-RPC 2.0 error response."""
    return {
        "jsonrpc": JSONRPC_VERSION,
        "id": request_id,
        "error": {"code": code, "message": message},
    }


def _redact_value(value: object) -> object:
    if isinstance(value, Mapping):
        return {
            str(k): (REDACTED_VALUE if is_sensitive_key(str(k)) else _redact_value(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_redact_value(item) for item in value]
    return value


def format_recording_line(direction: str, payload: Mapping[str, object]) -> str:
    """Serialize a timestamped, redacted JSONL frame for `recording.jsonl`."""
    frame = {
        "ts": datetime.now(tz=UTC).isoformat(),
        "dir": direction,
        "msg": _redact_value(payload),
    }
    return json.dumps(frame, ensure_ascii=False, separators=(",", ":"))


def handle_fs_read(params: Mapping[str, object], workdir: Path) -> dict[str, object] | None:
    """Read a text file only if its path resolves strictly inside workdir."""
    raw_path = params.get("path")
    if not isinstance(raw_path, str) or not is_path_inside_workdir(raw_path, workdir):
        return None
    target = Path(raw_path)
    resolved = target if target.is_absolute() else (workdir / target)
    try:
        text = resolved.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {"content": ""}
    line_start = params.get("line")
    limit = params.get("limit")
    if isinstance(line_start, int) and line_start > 1:
        lines = text.splitlines(keepends=True)[line_start - 1 :]
        if isinstance(limit, int) and limit > 0:
            lines = lines[:limit]
        text = "".join(lines)
    elif isinstance(limit, int) and limit > 0:
        text = "".join(text.splitlines(keepends=True)[:limit])
    return {"content": text}


def handle_fs_write(params: Mapping[str, object], workdir: Path) -> dict[str, object] | None:
    """Write a text file only if its path resolves strictly inside workdir."""
    raw_path = params.get("path")
    content = params.get("content")
    if not isinstance(raw_path, str) or not isinstance(content, str):
        return None
    if not is_path_inside_workdir(raw_path, workdir):
        return None
    target = Path(raw_path)
    resolved = target if target.is_absolute() else (workdir / target)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(content, encoding="utf-8")
    return {}


@dataclass
class AcpSessionTelemetry:
    """Mutable accumulator for steps, tokens, cost and errors during an ACP session."""

    steps: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    tokens_reasoning: int = 0
    cost_usd_est: float = 0.0
    denied_permissions: int = 0
    error_detail: str | None = None
    _seen_tool_calls: set[str] = field(default_factory=set)

    def observe_update(self, params: Mapping[str, object]) -> None:
        """Inspect a `session/update` notification and update counters."""
        update = params.get("update")
        if not isinstance(update, Mapping):
            return
        kind = update.get("sessionUpdate")
        if kind == "tool_call":
            call_id = update.get("toolCallId")
            if isinstance(call_id, str):
                if call_id not in self._seen_tool_calls:
                    self._seen_tool_calls.add(call_id)
                    self.steps += 1
            else:
                self.steps += 1
        elif kind == "usage_update":
            self._consume_usage(update)

        meta = update.get("_meta")
        if isinstance(meta, Mapping):
            self._consume_meta_usage(meta)

    def observe_prompt_result(self, result: Mapping[str, object]) -> None:
        """Extract final usage/cost metadata from a `session/prompt` result."""
        usage = result.get("usage")
        if isinstance(usage, Mapping):
            self._consume_usage(usage)
        meta = result.get("_meta")
        if isinstance(meta, Mapping):
            self._consume_meta_usage(meta)

    def _consume_meta_usage(self, meta: Mapping[str, object]) -> None:
        for key in ("usage", "turnUsage"):
            nested = meta.get(key)
            if isinstance(nested, Mapping):
                self._consume_usage(nested)
        cost = _float_value(meta, "costUsd", "cost_usd", "cost")
        if cost > 0.0:
            self.cost_usd_est = max(self.cost_usd_est, cost)

    def _consume_usage(self, usage: Mapping[str, object]) -> None:
        inp = _int_value(usage, "inputTokens", "input_tokens", "input")
        out = _int_value(usage, "outputTokens", "output_tokens", "output")
        reasoning = _int_value(
            usage,
            "thoughtTokens",
            "thinkingTokens",
            "thinking_tokens",
            "reasoningTokens",
            "reasoning_tokens",
            "reasoning",
        )
        cost = _float_value(usage, "costUsd", "cost_usd", "cost")
        if inp > 0:
            self.tokens_in = max(self.tokens_in, inp)
        if out > 0:
            self.tokens_out = max(self.tokens_out, out)
        if reasoning > 0:
            self.tokens_reasoning = max(self.tokens_reasoning, reasoning)
        if cost > 0.0:
            self.cost_usd_est = max(self.cost_usd_est, cost)
