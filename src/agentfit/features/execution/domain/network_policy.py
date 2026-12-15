"""Domain allowlist policy and telemetry for restricted sandbox egress (PLAN 10.3, B6)."""

import ipaddress
import json
from dataclasses import dataclass
from datetime import UTC, datetime

NETWORK_MODE_MODEL_API_ONLY = "model_api_only"
NETWORK_MODE_OPEN = "open"
SUPPORTED_NETWORK_MODES: tuple[str, ...] = (NETWORK_MODE_MODEL_API_ONLY, NETWORK_MODE_OPEN)

DIR_NETWORK = "network"

DEFAULT_ALLOWED_MODEL_DOMAINS: frozenset[str] = frozenset(
    {
        "api.anthropic.com",
        "api.openai.com",
        "generativelanguage.googleapis.com",
        "daily-cloudcode-pa.googleapis.com",
        "cloudcode-pa.googleapis.com",
        "oauth2.googleapis.com",
        "accounts.google.com",
        "api.opencode.ai",
        "opencode.ai",
        "openrouter.ai",
        "api.deepseek.com",
    }
)


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        return False


def normalize_host(raw_host: str) -> str:
    """Normalize a hostname to lowercase without trailing dot or surrounding spaces."""
    return raw_host.strip().rstrip(".").lower()


@dataclass(frozen=True)
class NetworkPolicy:
    """Fail-closed domain allowlist for outbound sandbox connections."""

    allowed_domains: frozenset[str] = DEFAULT_ALLOWED_MODEL_DOMAINS
    allow_subdomains: bool = False

    def is_host_allowed(self, raw_host: str) -> bool:
        """Return True only when raw_host matches the allowlist and is not a raw IP."""
        host = normalize_host(raw_host)
        if not host or "/" in host or " " in host or _is_ip_literal(host):
            return False
        if host in self.allowed_domains:
            return True
        if self.allow_subdomains:
            return any(host.endswith(f".{domain}") for domain in self.allowed_domains)
        return False


@dataclass(frozen=True)
class NetworkEvent:
    """Recorded outbound connection attempt intercepted by the egress proxy."""

    timestamp: str
    host: str
    port: int
    method: str
    allowed: bool
    reason: str

    @classmethod
    def now(
        cls,
        host: str,
        port: int,
        method: str,
        allowed: bool,
        reason: str,
    ) -> "NetworkEvent":
        return cls(
            timestamp=datetime.now(tz=UTC).isoformat(),
            host=normalize_host(host),
            port=port,
            method=method,
            allowed=allowed,
            reason=reason,
        )

    def to_recording_line(self) -> str:
        """Serialize as a JSONL recording frame compatible with recording.jsonl."""
        frame = {
            "ts": self.timestamp,
            "dir": DIR_NETWORK,
            "msg": {
                "host": self.host,
                "port": self.port,
                "method": self.method,
                "allowed": self.allowed,
                "reason": self.reason,
            },
        }
        return json.dumps(frame, ensure_ascii=False, separators=(",", ":"))
