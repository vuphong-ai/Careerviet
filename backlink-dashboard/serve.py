#!/usr/bin/env python3
"""Local real-time server for CareerViet Backlink Health Dashboard.

Run:
  python3 serve.py --port 8765
Endpoints:
  GET  /                  -> serves web/index.html
  GET  /data/...          -> serves synced data snapshots
  POST /api/sync-sheet    -> runs sync_backlink_data.py to pull latest Google Sheets data
  POST /api/sync-ahrefs   -> runs sync_backlink_data.py --with-ahrefs to pull live Ahrefs + competitors
"""

import argparse
import http.server
import json
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SYNC_SCRIPT = os.path.join(BASE_DIR, "sync_backlink_data.py")
DATA_JSON = os.path.join(BASE_DIR, "data", "backlink-data.json")


class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = path.split("?", 1)[0]
        if clean == "/" or clean == "":
            clean = "/web/index.html"
        elif not clean.startswith("/web/") and not clean.startswith("/data/"):
            clean = "/web" + clean
        return os.path.join(BASE_DIR, clean.lstrip("/"))

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path in ("/api/sync-sheet", "/api/sync-ahrefs"):
            cmd = [sys.executable, SYNC_SCRIPT]
            if self.path == "/api/sync-ahrefs":
                cmd.append("--with-ahrefs")
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
                if proc.returncode != 0:
                    return self._send_json(500, {"ok": False, "error": proc.stderr or proc.stdout})
                with open(DATA_JSON, encoding="utf-8") as fh:
                    data = json.load(fh)
                return self._send_json(200, {"ok": True, "log": proc.stdout.strip(), "data": data})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})
        self._send_json(404, {"ok": False, "error": "Unknown endpoint"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    os.chdir(BASE_DIR)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), DashboardHandler)
    print(f"CareerViet Backlink Health Dashboard running at http://127.0.0.1:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
