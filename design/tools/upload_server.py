# Uploader server: serves the project (so uploader.html can import the game's
# own modules) plus a tiny inbox API. Usage:
#   python3 design/tools/upload_server.py [port]     # default 5187
# Then open  http://127.0.0.1:<port>/design/tools/uploader.html
# (preview name "uploader" in .claude/launch.json).
#
# POST /api/inbox   {"name": "acc-wizardhat", "png": dataURL, "sidecar": {...},
#                    "overwrite": false}
#   -> writes design/inbox/<name>.png + <name>.json  (409 if exists w/o overwrite)
# GET  /api/inbox   -> {"items": [sidecar, ...]}  (pending, not processed/)
#
# Claude ingests design/inbox/* on the next "sync the design" (PROTOCOL.md,
# Direction C) and archives processed items to design/inbox/processed/.

import base64
import json
import http.server
import os
import re
import sys
from functools import partial

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INBOX = os.path.join(ROOT, "design", "inbox")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5187
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,40}$")


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/inbox":
            os.makedirs(INBOX, exist_ok=True)
            items = []
            for fn in sorted(os.listdir(INBOX)):
                if fn.endswith(".json"):
                    try:
                        with open(os.path.join(INBOX, fn)) as f:
                            items.append(json.load(f))
                    except Exception:
                        items.append({"id": fn, "error": "unreadable sidecar"})
            return self._json(200, {"items": items})
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/inbox":
            return self._json(404, {"ok": False, "error": "unknown endpoint"})
        try:
            payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            name = payload["name"]
            if not NAME_RE.fullmatch(name):
                return self._json(400, {"ok": False, "error": f"bad name: {name!r}"})
            os.makedirs(INBOX, exist_ok=True)
            png_path = os.path.join(INBOX, name + ".png")
            json_path = os.path.join(INBOX, name + ".json")
            if (os.path.exists(png_path) or os.path.exists(json_path)) and not payload.get("overwrite"):
                return self._json(409, {"ok": False, "error": "exists", "hint": "resubmit with overwrite"})
            raw = base64.b64decode(payload["png"].split(",", 1)[1])
            if raw[:8] != b"\x89PNG\r\n\x1a\n":
                return self._json(400, {"ok": False, "error": "not a PNG"})
            with open(png_path, "wb") as f:
                f.write(raw)
            with open(json_path, "w") as f:
                json.dump(payload["sidecar"], f, indent=1, ensure_ascii=False)
            return self._json(200, {"ok": True, "written": [os.path.basename(png_path), os.path.basename(json_path)],
                                    "bytes": len(raw)})
        except Exception as e:  # noqa: BLE001 — report to the page
            return self._json(500, {"ok": False, "error": str(e)})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    os.makedirs(INBOX, exist_ok=True)
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=ROOT))
    print(f"uploader on http://127.0.0.1:{PORT}/design/tools/uploader.html")
    server.serve_forever()
