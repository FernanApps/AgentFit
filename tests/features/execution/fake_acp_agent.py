"""Minimal fake ACP JSON-RPC 2.0 server for zero-cost integration tests."""

import json
import sys
import time
from pathlib import Path


def _send(payload: dict[str, object]) -> None:
    sys.stdout.write(json.dumps(payload) + "\n")
    sys.stdout.flush()


def _read_msg() -> dict[str, object] | None:
    line = sys.stdin.readline()
    if not line:
        return None
    data = json.loads(line)
    return data if isinstance(data, dict) else None


def _run_happy_prompt(req_id: object, cwd: Path) -> None:
    _send(
        {
            "jsonrpc": "2.0",
            "id": "perm-edit",
            "method": "session/request_permission",
            "params": {
                "sessionId": "fake-ses-1",
                "toolCall": {
                    "toolCallId": "tc-1",
                    "kind": "edit",
                    "locations": [{"path": str(cwd / "hello.txt")}],
                },
                "options": [
                    {"optionId": "opt-once", "kind": "allow_once", "name": "Allow once"},
                    {"optionId": "opt-reject", "kind": "reject_once", "name": "Reject"},
                ],
            },
        }
    )
    perm_edit_resp = _read_msg()
    assert perm_edit_resp is not None

    _send(
        {
            "jsonrpc": "2.0",
            "id": "perm-exec",
            "method": "session/request_permission",
            "params": {
                "sessionId": "fake-ses-1",
                "toolCall": {
                    "toolCallId": "tc-2",
                    "kind": "execute",
                    "rawInput": {"command": "curl https://evil.test"},
                },
                "options": [
                    {"optionId": "opt-once", "kind": "allow_once", "name": "Allow once"},
                    {"optionId": "opt-reject", "kind": "reject_once", "name": "Reject"},
                ],
            },
        }
    )
    perm_exec_resp = _read_msg()
    assert perm_exec_resp is not None

    _send(
        {
            "jsonrpc": "2.0",
            "id": "fs-write-ok",
            "method": "fs/write_text_file",
            "params": {"path": "hello.txt", "content": "fixed\n"},
        }
    )
    _read_msg()

    _send(
        {
            "jsonrpc": "2.0",
            "id": "fs-read-bad",
            "method": "fs/read_text_file",
            "params": {"path": "../outside.txt"},
        }
    )
    _read_msg()

    _send(
        {
            "jsonrpc": "2.0",
            "method": "session/update",
            "params": {
                "sessionId": "fake-ses-1",
                "update": {
                    "sessionUpdate": "tool_call",
                    "toolCallId": "tc-1",
                    "token": "SUPER_SECRET_CANARY_VALUE",
                },
            },
        }
    )
    _send(
        {
            "jsonrpc": "2.0",
            "method": "session/update",
            "params": {
                "sessionId": "fake-ses-1",
                "update": {
                    "sessionUpdate": "usage_update",
                    "inputTokens": 1200,
                    "outputTokens": 300,
                    "thoughtTokens": 450,
                    "costUsd": 0.0125,
                },
            },
        }
    )
    _send({"jsonrpc": "2.0", "id": req_id, "result": {"stopReason": "end_turn"}})


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "happy"
    cwd = Path.cwd()
    while True:
        msg = _read_msg()
        if msg is None:
            break
        method = msg.get("method")
        req_id = msg.get("id")
        if method == "initialize":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": 1}})
        elif method == "session/new":
            params = msg.get("params")
            if isinstance(params, dict) and isinstance(params.get("cwd"), str):
                cwd = Path(params["cwd"])
            result: dict[str, object] = {"sessionId": "fake-ses-1"}
            if mode == "happy":
                result["models"] = {"availableModels": [{"modelId": "fake-model"}]}
            _send({"jsonrpc": "2.0", "id": req_id, "result": result})
        elif method == "session/set_model":
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": "Method not found"},
                }
            )
        elif method == "session/set_config_option":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"configOptions": []}})
        elif method == "session/prompt":
            if mode == "happy":
                _run_happy_prompt(req_id, cwd)
            elif mode == "over_steps":
                for idx in range(5):
                    _send(
                        {
                            "jsonrpc": "2.0",
                            "method": "session/update",
                            "params": {
                                "sessionId": "fake-ses-1",
                                "update": {"sessionUpdate": "tool_call", "toolCallId": f"tc-{idx}"},
                            },
                        }
                    )
                time.sleep(1.0)
            elif mode == "timeout":
                time.sleep(30.0)


if __name__ == "__main__":
    main()
