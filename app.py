"""Local web page for the comparison pipeline.

    uv run python app.py      # opens http://localhost:8765
"""
from __future__ import annotations

import argparse
import json
import threading
import urllib.error
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from strucomp.view import run

ROOT = Path(__file__).resolve().parent
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/3Dmol-min.js": ("3Dmol-min.js", "text/javascript; charset=utf-8")}


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path in STATIC:
            name, ctype = STATIC[url.path]
            return self._send(200, (ROOT / "web" / name).read_bytes(), ctype)
        if url.path != "/api/compare":
            return self._send(404, b"Not found", "text/plain")
        q = parse_qs(url.query)
        status, body = 200, {}
        try:
            body = run(q.get("uniprot", [""])[0], q.get("experimental", [""])[0])
        except ValueError as e:
            status, body = 400, {"error": str(e)}
        except urllib.error.HTTPError as e:
            where = "AlphaFold DB" if "alphafold" in e.url else "the PDB"
            status, body = 404, {"error": f"{where} has no entry for that ID (HTTP {e.code})."}
        except OSError as e:
            status, body = 502, {"error": f"Could not download the structures: {e}"}
        except Exception as e:  # keep the page usable and say what broke
            status, body = 500, {"error": f"Comparison failed: {type(e).__name__}: {e}"}
        self._send(status, json.dumps(body).encode(), "application/json")

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://localhost:{args.port}"
    print(f"Open {url}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
