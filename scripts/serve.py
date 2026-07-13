# Dev server for local testing (the game itself is pure static files).
# Usage: python3 scripts/serve.py [port]
import http.server
import os
import sys
from functools import partial

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5180


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", PORT), partial(Handler, directory=ROOT)
    )
    print(f"serving {ROOT} on http://127.0.0.1:{PORT}")
    server.serve_forever()
