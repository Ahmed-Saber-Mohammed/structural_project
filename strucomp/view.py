"""One comparison as plain data for the web page. Used by app.py and, unchanged, in the browser."""
from __future__ import annotations

import json
from pathlib import Path

from strucomp import fetch
from strucomp.compare import compare
from strucomp.render import camera
from strucomp.structures import load_chain, pdb_text

ROOT = Path(__file__).resolve().parents[1]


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
    af, exp_path = fetch.predicted(uniprot, data, with_pae=False), fetch.experimental(pdb_id, data)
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
