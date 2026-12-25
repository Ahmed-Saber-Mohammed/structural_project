"""Local web page for the comparison pipeline.

    uv run python app.py      # opens http://localhost:8765
"""
from __future__ import annotations

import argparse
import json
import threading
import urllib.error
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from strucomp import fetch
from strucomp.compare import compare
from strucomp.render import camera
from strucomp.structures import load_chain, pdb_text

ROOT = Path(__file__).resolve().parent
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/3Dmol-min.js": ("3Dmol-min.js", "text/javascript; charset=utf-8")}


def known_domains(uniprot: str) -> dict:
    for path in (ROOT / "config").glob("*.json"):
        cfg = json.loads(path.read_text())
        if cfg.get("uniprot") == uniprot:
            return cfg.get("domains", {})
    return {}


def run(uniprot: str, experimental: str) -> dict:
    uniprot = uniprot.strip().upper()
    pdb_id, _, chain = experimental.strip().partition(":")
    pdb_id, chain = pdb_id.upper(), chain or "A"
    data = ROOT / "data"
    with ThreadPoolExecutor(2) as pool:
        af_job = pool.submit(fetch.predicted, uniprot, data)
        exp_job = pool.submit(fetch.experimental, pdb_id, data)
        af, exp_path = af_job.result(), exp_job.result()
    pred, exp = load_chain(af["cif"], "A"), load_chain(exp_path, chain)
    domains = known_domains(uniprot)
    c = compare(pred, exp, f"AlphaFold {uniprot} vs {pdb_id}:{chain}", domains)

    # Turn everything so the first view shows the movement side-on (same rule as the PyMOL images).
    r, t = c.core_fit
    target = exp.ca[c.target_idx]
    turn = camera(target, pred.ca[c.mobile_idx] @ r.T + t)
    centre = target.mean(0)

    def moved(fit):
        return pdb_text(pred, turn @ fit[0], turn @ (fit[1] - centre), keep=c.mobile_idx)

    return {
        "protein": af["meta"].get("uniprotDescription") or uniprot,
        "organism": af["meta"].get("organismScientificName"),
        "uniprot": uniprot, "experimental": f"{pdb_id}:{chain}",
        "n_model": len(pred.sequence),
        "mean_plddt": float(pred.bfactor.mean()),
        "summary": c.summary, "domains": domains,
        "pdb": {"exp": pdb_text(exp, turn, -turn @ centre),
                "global": moved(c.global_fit), "core": moved(c.core_fit)},
        "residues": {
            "number": c.numbers,
            "exp_number": [exp.numbers[j] for j in c.target_idx],
            "aa": [pred.sequence[i] for i in c.mobile_idx],
            "plddt": pred.bfactor[c.mobile_idx].round(1).tolist(),
            "global": c.d_global.round(2).tolist(),
            "core": c.d_core.round(2).tolist(),
        },
    }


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
