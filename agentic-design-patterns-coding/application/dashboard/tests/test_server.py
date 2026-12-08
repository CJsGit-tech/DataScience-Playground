"""Verify read-only HTTP behavior without Docker or a database."""

from contextlib import contextmanager
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import re
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from application.dashboard.__main__ import handler
from application.dashboard.data import snapshot

STATIC_DIRECTORY = Path(__file__).resolve().parents[1] / "static"


@contextmanager
def dashboard_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler(5))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class DashboardServerTests(unittest.TestCase):
    def test_snapshot_preserves_empty_state_and_threshold(self):
        data = {"device_id": "rack-test-001", "server_time": "2026-01-01T00:00:00Z",
                "current": None, "last_received": None, "recent": [], "latest_test": None, "tests": [], "orders": [], "order_events": [], "materials": []}
        with patch("application.dashboard.__main__.snapshot", return_value=data), dashboard_server() as url:
            with urlopen(url + "/api/snapshot") as response:
                self.assertEqual(json.load(response), data | {"stale_after": 5})
                self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_database_failure_is_sanitized(self):
        with patch("application.dashboard.__main__.snapshot", side_effect=RuntimeError("private connection details")), dashboard_server() as url:
            with self.assertRaises(HTTPError) as caught:
                urlopen(url + "/api/snapshot")
            with caught.exception as error:
                self.assertEqual(error.code, 503)
                self.assertNotIn("private", error.read().decode())

    def test_page_loads_and_write_requests_are_rejected(self):
        with dashboard_server() as url:
            with urlopen(url) as response:
                self.assertIn("Temperature monitoring", response.read().decode())
                self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
            with self.assertRaises(HTTPError) as caught:
                urlopen(Request(url + "/api/snapshot", data=b"{}", method="POST"))
            caught.exception.close()
            self.assertEqual(caught.exception.code, 501)


class DashboardStaticAndQueryTests(unittest.TestCase):
    def test_script_element_ids_exist_in_page(self):
        # A missing ID makes render() throw, which the page reports as "Unavailable".
        script = (STATIC_DIRECTORY / "dashboard.js").read_text(encoding="utf-8")
        page = (STATIC_DIRECTORY / "index.html").read_text(encoding="utf-8")
        page_ids = set(re.findall(r'\bid="([^"]+)"', page))
        script_ids = set(re.findall(r'element\("([^"]+)"\)', script))
        script_ids |= {"temperature-held", "held-count", "material-held", "order-distribution", "material-flow"}
        script_ids |= {f"{view}-screen" for view in ("temperature", "orders", "materials")}
        self.assertTrue(script_ids)
        self.assertEqual(script_ids - page_ids, set())

    def test_invalid_device_id_is_rejected_before_querying(self):
        with patch("application.dashboard.data.query") as query:
            with self.assertRaises(ValueError):
                snapshot("rack'; DROP TABLE factory_events; --")
            query.assert_not_called()
