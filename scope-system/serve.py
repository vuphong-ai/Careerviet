#!/usr/bin/env python3
"""
Lightweight local server for the CareerViet SEO Scope Control Dashboard.
Run: python3 serve.py [port]
Provides:
  - Static UI at http://localhost:8765/
  - GET  /api/data  -> latest data/scope-data.json
  - POST /api/sync  -> runs sync_scope_data.py to pull live data from Google Sheets
"""

from __future__ import annotations

import json
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
DATA_JSON = BASE_DIR / "data" / "scope-data.json"
SYNC_SCRIPT = BASE_DIR / "sync_scope_data.py"


class ScopeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def do_GET(self):
        if self.path in {"/", "/index.html"}:
            self.path = "/web/index.html"
            return super().do_GET()
        if self.path == "/api/data":
            if DATA_JSON.exists():
                payload = DATA_JSON.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
            else:
                self.send_error(404, "scope-data.json not found. Run sync_scope_data.py first.")
            return
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/sync":
            proc = subprocess.run(
                [sys.executable, str(SYNC_SCRIPT)],
                capture_output=True,
                text=True,
                check=False,
            )
            ok = proc.returncode == 0
            resp = {
                "ok": ok,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "data": json.loads(DATA_JSON.read_text(encoding="utf-8")) if ok and DATA_JSON.exists() else None,
            }
            raw = json.dumps(resp, ensure_ascii=False).encode("utf-8")
            self.send_response(200 if ok else 500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(raw)
            return
        self.send_error(404, "Unknown endpoint")


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), ScopeHandler)
    print(f"CareerViet Scope Control Dashboard running at http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
