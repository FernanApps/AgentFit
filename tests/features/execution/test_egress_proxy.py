"""Unit and integration tests for NetworkPolicy, EgressProxyServer and Docker proxy wiring."""

import json
import socket
import threading
import unittest
from pathlib import Path

from agentfit.features.execution.data.docker_opencode import _build_docker_command
from agentfit.features.execution.data.egress_proxy import EgressProxyServer
from agentfit.features.execution.domain.network_policy import NetworkPolicy


class NetworkPolicyTest(unittest.TestCase):
    def test_allowlist_accepts_known_model_domains_and_rejects_ips_and_unknowns(self) -> None:
        policy = NetworkPolicy()
        self.assertTrue(policy.is_host_allowed("api.anthropic.com"))
        self.assertTrue(policy.is_host_allowed("API.OPENAI.COM."))
        self.assertTrue(policy.is_host_allowed("generativelanguage.googleapis.com"))
        self.assertFalse(policy.is_host_allowed("evil.example.test"))
        self.assertFalse(policy.is_host_allowed("127.0.0.1"))
        self.assertFalse(policy.is_host_allowed("::1"))
        self.assertFalse(policy.is_host_allowed(""))

    def test_subdomain_matching_is_opt_in(self) -> None:
        strict = NetworkPolicy(allowed_domains=frozenset({"example.com"}), allow_subdomains=False)
        loose = NetworkPolicy(allowed_domains=frozenset({"example.com"}), allow_subdomains=True)
        self.assertFalse(strict.is_host_allowed("sub.example.com"))
        self.assertTrue(loose.is_host_allowed("sub.example.com"))
        self.assertFalse(loose.is_host_allowed("notexample.com"))


class EgressProxyIntegrationTest(unittest.TestCase):
    def test_proxy_blocks_and_records_unlisted_connect_and_http_requests(self) -> None:
        policy = NetworkPolicy(allowed_domains=frozenset({"api.openai.com"}))
        with EgressProxyServer(policy=policy) as proxy:
            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as sock:
                sock.sendall(
                    b"CONNECT attacker.example.test:443 HTTP/1.1\r\n"
                    b"Host: attacker.example.test:443\r\n\r\n"
                )
                resp_connect = sock.recv(1024)
            self.assertIn(b"403 Forbidden", resp_connect)

            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as sock:
                sock.sendall(
                    b"GET http://exfil.example.test/leak HTTP/1.1\r\n"
                    b"Host: exfil.example.test\r\n\r\n"
                )
                resp_http = sock.recv(1024)
            self.assertIn(b"403 Forbidden", resp_http)

            self.assertEqual(len(proxy.blocked_events), 2)
            hosts = [ev.host for ev in proxy.blocked_events]
            self.assertEqual(hosts, ["attacker.example.test", "exfil.example.test"])
            frame = json.loads(proxy.blocked_events[0].to_recording_line())
            self.assertEqual(frame["dir"], "network")
            self.assertFalse(frame["msg"]["allowed"])

    def test_proxy_tunnels_allowed_domain_to_upstream_socket(self) -> None:
        echo_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        echo_sock.bind(("127.0.0.1", 0))
        echo_sock.listen(1)
        echo_port = echo_sock.getsockname()[1]

        def _serve_once() -> None:
            conn, _ = echo_sock.accept()
            with conn:
                data = conn.recv(1024)
                conn.sendall(b"echo:" + data)
            echo_sock.close()

        thread = threading.Thread(target=_serve_once, daemon=True)
        thread.start()

        policy = NetworkPolicy(allowed_domains=frozenset({"localhost"}))
        with EgressProxyServer(policy=policy) as proxy:
            with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as sock:
                req = (
                    f"CONNECT localhost:{echo_port} HTTP/1.1\r\nHost: localhost:{echo_port}\r\n\r\n"
                )
                sock.sendall(req.encode("ascii"))
                head = sock.recv(1024)
                self.assertIn(b"200 Connection Established", head)
                sock.sendall(b"ping")
                body = sock.recv(1024)
                self.assertEqual(body, b"echo:ping")

            self.assertEqual(len(proxy.blocked_events), 0)
            self.assertEqual(len(proxy.events), 1)
            self.assertTrue(proxy.events[0].allowed)
        thread.join(timeout=2.0)

    def test_docker_command_injects_proxy_env_when_proxy_port_provided(self) -> None:
        cmd = _build_docker_command(
            container_name="c1",
            image="img:1",
            workdir=Path("."),
            model="m1",
            config_copy=None,
            share_copy=None,
            proxy_port=45678,
        )
        self.assertIn("host.docker.internal:host-gateway", cmd)
        self.assertIn("HTTPS_PROXY=http://host.docker.internal:45678", cmd)
        self.assertIn("HTTP_PROXY=http://host.docker.internal:45678", cmd)


if __name__ == "__main__":
    unittest.main()
