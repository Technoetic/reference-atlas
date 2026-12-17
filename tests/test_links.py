import io
import json
from pathlib import Path
import socket
import ssl
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, call, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_links as links

URL = "https://example.org/public"
ADDRESS = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))


class LinkTests(unittest.TestCase):
    def setUp(self):
        # No test may contact a resolver or open a socket.
        for name in ("getaddrinfo", "socket"):
            guard = patch.object(socket, name, side_effect=AssertionError("Unexpected network access"))
            guard.start()
            self.addCleanup(guard.stop)
        self.now = 0

        def sleep(delay):
            self.now += delay

        for name, callback in (("sleep", sleep), ("monotonic", lambda: self.now)):
            mock = patch.object(links.time, name, callback)
            mock.start()
            self.addCleanup(mock.stop)

    def test_only_reviewed_source_destinations_are_scheduled(self):
        catalog = {"sources": [
            {"id": "z", "url": "https://example.org/excluded"},
            {"id": "a", "url": URL, "keys": ["https://example.org/alias"],
             "uses": [{"evidence": [{"url": "https://example.org/evidence"}]}]},
            {"id": "b", "url": URL},
            {"id": "c", "url": None},
        ]}
        with patch.object(links, "request", return_value=(200, None, None)) as send:
            result = links.audit(catalog, limit=2)
        send.assert_called_once_with("example.org", "/public", "HEAD")
        self.assertEqual(["a", "b"], [row["id"] for row in result["results"]])
        self.assertEqual((3, 2, 1), (result["available"], result["total"], result["attempts"]))
        self.assertEqual(result["counts"]["ok"], 2)
        self.assertEqual(sum(result["counts"].values()), 2)

    def test_reviewed_query_destinations_are_allowed(self):
        for url, target in [
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "/watch?v=dQw4w9WgXcQ"),
            ("https://www.cve.org/CVERecord?id=CVE-2026-126837", "/CVERecord?id=CVE-2026-126837"),
            ("https://www.cve.org/cverecord?id=CVE-2026-143941", "/cverecord?id=CVE-2026-143941"),
        ]:
            with self.subTest(url=url):
                self.assertEqual(links.destination(url)[1], target)
        with patch.object(links, "request") as send:
            for url in ["https://www.cve.org/CVERecord?id=CVE-2026-1", URL + "?x=1",
                        "https://www.cve.org/CVERecord?other=CVE-2026-126837"]:
                with self.subTest(url=url):
                    self.assertEqual(links.check(url, links.Pacer())["status"], "blocked")
        send.assert_not_called()

    def test_forbidden_destinations_never_reach_transport(self):
        with patch.object(links, "request") as send:
            for url in ["http://example.org", "https://127.0.0.1", "https://[::1]/",
                        "https://localhost", "https://foo.internal/", "https://example.org:8443/",
                        "https://me:secret@example.org", URL + "?token=secret", URL + "\\x",
                        URL + "\nheader", "https://example.org//host"]:
                with self.subTest(url=url):
                    self.assertEqual(links.check(url, links.Pacer())["status"], "blocked")
        send.assert_not_called()

    def test_redirects_are_never_followed_or_logged(self):
        for location, status in [
                ("/new", "redirected"), ("https://publisher.org/paper", "redirected"),
                ("//10.0.0.1/", "blocked"), ("javascript:alert()", "blocked"),
                ("http://example.org", "blocked"), ("https://user:secret@example.com/", "blocked")]:
            with self.subTest(location=location), patch.object(links, "request", return_value=(302, location, None)) as send:
                result = links.check(URL, links.Pacer())
                self.assertEqual(result["status"], status)
                send.assert_called_once()
                self.assertNotIn(location, json.dumps(result))

    def test_mixed_dns_rejected_before_connect(self):
        for family, ip in [(socket.AF_INET, "10.0.0.1"), (socket.AF_INET, "169.254.169.254"),
                           (socket.AF_INET, "224.0.0.1"), (socket.AF_INET6, "::1"),
                           (socket.AF_INET6, "::ffff:127.0.0.1")]:
            endpoints = [ADDRESS, (family, socket.SOCK_STREAM, 6, "", (ip, 443))]
            with self.subTest(ip=ip), patch.object(socket, "getaddrinfo", return_value=endpoints):
                self.assertEqual(links.check(URL, links.Pacer())["status"], "blocked")

    def test_connect_pins_validated_address_and_keeps_tls_hostname(self):
        conn = links.PublicHTTPS("example.org", timeout=links.TIMEOUT)
        with patch.object(socket, "getaddrinfo", return_value=[ADDRESS]) as resolve, \
                patch.object(socket, "socket") as create, patch.object(conn._context, "wrap_socket") as wrap:
            conn.connect()
        resolve.assert_called_once_with("example.org.", 443, type=socket.SOCK_STREAM)
        stream = create.return_value.__enter__.return_value
        stream.connect.assert_called_once_with(ADDRESS[-1])
        stream.settimeout.assert_called_once_with(links.TIMEOUT)
        wrap.assert_called_once_with(stream, server_hostname="example.org")

    def test_confirm_missing_with_get_and_classify_retry_separately(self):
        for first, second, expected in [(404, 404, "missing"), (410, 410, "missing"),
                                        (404, 200, "ok"), (405, 200, "ok"), (410, 503, "transient")]:
            replies = [(first, None, None), (second, None, None)]
            with self.subTest(replies=replies), patch.object(links, "request", side_effect=replies) as send:
                self.assertEqual(links.check(URL, links.Pacer())["status"], expected)
                self.assertEqual(send.call_args_list, [call("example.org", "/public", "HEAD"),
                                                      call("example.org", "/public", "GET")])

    def test_access_and_transport_errors_do_not_imply_removal(self):
        for error, status in [(TimeoutError(), "transient"), (socket.gaierror(), "unreachable"),
                              (ConnectionError(), "unreachable"), (ssl.SSLError(), "unreachable")]:
            with self.subTest(error=error), patch.object(links, "request", side_effect=error):
                self.assertEqual(links.check(URL, links.Pacer())["status"], status)
        with patch.object(links, "request", return_value=(403, None, None)):
            self.assertEqual(links.check(URL, links.Pacer())["status"], "blocked")

    def test_global_host_and_run_limits_and_backoff(self):
        pacer = links.Pacer()
        for host, expected in [("arxiv.org", 0), ("example.org", .25), ("example.org", 1.25), ("arxiv.org", 3)]:
            self.assertIsNone(pacer.wait(host))
            self.assertEqual(self.now, expected)
        with patch.object(links, "request", return_value=(429, None, "300")) as send:
            self.assertEqual(links.check(URL, pacer)["status"], "transient")
            self.assertEqual(links.check(URL + "/other", pacer)["reason"], "host_paused")
            self.now = pacer.deadline
            self.assertEqual(links.check("https://example.net", pacer)["reason"], "time_budget")
            send.assert_called_once()

    def test_checked_in_catalog_and_mock_cli_report(self):
        catalog = links.validate_catalog(json.loads(links.CATALOG.read_text(encoding="utf-8-sig")))
        for source in catalog["sources"]:
            if source.get("url"):
                links.destination(source["url"])
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()), \
                patch.object(links, "request", return_value=(204, None, None)):
            output = Path(directory) / "links" / "report.json"
            args = ["--report", str(output), "--limit", "2"]
            self.assertEqual(links.main(args), 0)
            initial = output.read_bytes()
            self.assertEqual(json.loads(initial)["counts"]["ok"], 2)
            self.assertEqual(links.main(args), 0)
            self.assertEqual(output.read_bytes(), initial)


if __name__ == "__main__":
    unittest.main()
