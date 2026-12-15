"""Local HTTP/HTTPS CONNECT egress proxy with domain allowlist and event recording."""

import contextlib
import select
import socket
import socketserver
import threading
from types import TracebackType
from urllib.parse import urlsplit

from agentfit.core.logging import get_logger
from agentfit.features.execution.domain.network_policy import NetworkEvent, NetworkPolicy
from agentfit.features.execution.strings import EXEC_NET_BLOCKED

LOGGER_SCOPE = "execution"
DEFAULT_BIND_HOST = "127.0.0.1"
HEADER_MAX_BYTES = 16384
RELAY_BUFFER_BYTES = 65536
UPSTREAM_TIMEOUT_SECONDS = 15.0
RELAY_IDLE_TIMEOUT_SECONDS = 60.0

HTTP_200_TUNNEL = b"HTTP/1.1 200 Connection Established\r\n\r\n"
HTTP_400_BAD_REQUEST = b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n"
HTTP_403_FORBIDDEN = b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n"
HTTP_502_BAD_GATEWAY = b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n"


def _parse_connect_target(target: str) -> tuple[str, int] | None:
    if ":" not in target:
        return None
    host, port_str = target.rsplit(":", 1)
    try:
        port = int(port_str)
    except ValueError:
        return None
    if not host or port < 1 or port > 65535:
        return None
    return host, port


def _read_http_head(conn: socket.socket) -> bytes:
    buf = bytearray()
    while b"\r\n\r\n" not in buf and len(buf) < HEADER_MAX_BYTES:
        chunk = conn.recv(4096)
        if not chunk:
            break
        buf.extend(chunk)
    return bytes(buf)


def _relay_bidirectional(client: socket.socket, upstream: socket.socket) -> None:
    sockets = [client, upstream]
    while True:
        readable, _, errored = select.select(sockets, [], sockets, RELAY_IDLE_TIMEOUT_SECONDS)
        if errored or not readable:
            return
        for sock in readable:
            data = sock.recv(RELAY_BUFFER_BYTES)
            if not data:
                return
            peer = upstream if sock is client else client
            peer.sendall(data)


class _ProxyTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        policy: NetworkPolicy,
    ) -> None:
        self.policy = policy
        self._lock = threading.Lock()
        self._events: list[NetworkEvent] = []
        super().__init__(server_address, _ProxyRequestHandler)

    def record_event(self, event: NetworkEvent) -> None:
        with self._lock:
            self._events.append(event)
        if not event.allowed:
            get_logger(LOGGER_SCOPE).warn(
                EXEC_NET_BLOCKED,
                host=event.host,
                port=event.port,
                method=event.method,
            )

    def snapshot_events(self) -> tuple[NetworkEvent, ...]:
        with self._lock:
            return tuple(self._events)


class _ProxyRequestHandler(socketserver.BaseRequestHandler):
    server: _ProxyTCPServer

    def handle(self) -> None:
        conn: socket.socket = self.request
        conn.settimeout(UPSTREAM_TIMEOUT_SECONDS)
        try:
            raw = _read_http_head(conn)
        except OSError:
            return
        if not raw:
            return
        first_line = raw.split(b"\r\n", 1)[0].decode("latin-1", errors="replace")
        parts = first_line.split(" ")
        if len(parts) < 2:
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_400_BAD_REQUEST)
            return
        method, target = parts[0].upper(), parts[1]
        if method == "CONNECT":
            self._handle_connect(conn, target)
        else:
            self._handle_plain_http(conn, method, target, raw)

    def _handle_connect(self, conn: socket.socket, target: str) -> None:
        parsed = _parse_connect_target(target)
        if parsed is None:
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_400_BAD_REQUEST)
            return
        host, port = parsed
        if not self.server.policy.is_host_allowed(host):
            self.server.record_event(
                NetworkEvent.now(host, port, "CONNECT", False, "domain_not_allowlisted")
            )
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_403_FORBIDDEN)
            return

        self.server.record_event(
            NetworkEvent.now(host, port, "CONNECT", True, "domain_allowlisted")
        )
        try:
            upstream = socket.create_connection((host, port), timeout=UPSTREAM_TIMEOUT_SECONDS)
        except OSError:
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_502_BAD_GATEWAY)
            return
        with upstream:
            conn.sendall(HTTP_200_TUNNEL)
            with contextlib.suppress(OSError):
                _relay_bidirectional(conn, upstream)

    def _handle_plain_http(
        self,
        conn: socket.socket,
        method: str,
        target: str,
        raw_head: bytes,
    ) -> None:
        split = urlsplit(target)
        host = split.hostname or ""
        port = split.port or 80
        if not host:
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_400_BAD_REQUEST)
            return
        if not self.server.policy.is_host_allowed(host):
            self.server.record_event(
                NetworkEvent.now(host, port, method, False, "domain_not_allowlisted")
            )
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_403_FORBIDDEN)
            return

        self.server.record_event(NetworkEvent.now(host, port, method, True, "domain_allowlisted"))
        try:
            upstream = socket.create_connection((host, port), timeout=UPSTREAM_TIMEOUT_SECONDS)
        except OSError:
            with contextlib.suppress(OSError):
                conn.sendall(HTTP_502_BAD_GATEWAY)
            return
        with upstream:
            upstream.sendall(raw_head)
            with contextlib.suppress(OSError):
                _relay_bidirectional(conn, upstream)


class EgressProxyServer:
    """Context manager running an allowlist-enforcing HTTP/HTTPS egress proxy."""

    def __init__(
        self,
        policy: NetworkPolicy | None = None,
        bind_host: str = DEFAULT_BIND_HOST,
        bind_port: int = 0,
    ) -> None:
        self._policy = policy or NetworkPolicy()
        self._bind_host = bind_host
        self._bind_port = bind_port
        self._server: _ProxyTCPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def port(self) -> int:
        if self._server is None:
            raise RuntimeError("Proxy server is not running")
        return int(self._server.server_address[1])

    @property
    def events(self) -> tuple[NetworkEvent, ...]:
        if self._server is None:
            return ()
        return self._server.snapshot_events()

    @property
    def blocked_events(self) -> tuple[NetworkEvent, ...]:
        return tuple(ev for ev in self.events if not ev.allowed)

    def start(self) -> int:
        self._server = _ProxyTCPServer((self._bind_host, self._bind_port), self._policy)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self.port

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
        if self._thread is not None:
            self._thread.join(timeout=2.0)

    def __enter__(self) -> "EgressProxyServer":
        self.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.stop()
