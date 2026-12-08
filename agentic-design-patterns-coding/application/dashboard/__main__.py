"""Serve the local read-only dashboard and its snapshot endpoint."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from .data import snapshot


STATIC = Path(__file__).with_name("static")
ASSETS = {"/": ("index.html", "text/html"), "/dashboard.css": ("dashboard.css", "text/css"),
          "/dashboard.js": ("dashboard.js", "text/javascript")}


def handler(stale_after: float):
    class DashboardHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/api/snapshot":
                try:
                    data = snapshot() | {"stale_after": stale_after}
                    self.respond(200, json.dumps(data).encode(), "application/json")
                except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired):
                    self.respond(503, b'{"error":"Factory data unavailable. Check PostgreSQL and schema setup."}', "application/json")
            elif path in ASSETS:
                filename, mime = ASSETS[path]
                self.respond(200, (STATIC / filename).read_bytes(), mime)
            elif path == "/favicon.ico":
                self.respond(204, b"", "image/x-icon")
            else:
                self.respond(404, b"Not found", "text/plain")

        def respond(self, status, body, mime):
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, format, *args):
            # Polling is intentionally quiet; startup and errors remain visible.
            pass

    return DashboardHandler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--stale-after", type=float, default=5)
    args = parser.parse_args()
    if not math.isfinite(args.stale_after) or args.stale_after <= 0:
        parser.error("--stale-after must be finite and positive")
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler(args.stale_after)) as server:
        print(f"Factory dashboard: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Dashboard stopped.")


if __name__ == "__main__":
    main()
