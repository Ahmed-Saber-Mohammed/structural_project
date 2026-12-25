"""Download structures once and keep them in data/, so later runs work offline."""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

RCSB = "https://files.rcsb.org/download/{}.cif"
AFDB = "https://alphafold.ebi.ac.uk/api/prediction/{}"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "structure-comparison/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _cached(path: Path, url: str) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_get(url))
    return path


def experimental(pdb_id: str, data: Path) -> Path:
    if not re.fullmatch(r"[0-9][A-Za-z0-9]{3}", pdb_id):
        raise ValueError(f"{pdb_id!r} is not a PDB ID")
    return _cached(data / f"{pdb_id.upper()}.cif", RCSB.format(pdb_id.upper()))


def predicted(uniprot: str, data: Path, with_pae: bool = True) -> dict:
    """Returns {"cif": path, "pae": path or None, "meta": dict} for the AlphaFold DB model."""
    if not re.fullmatch(r"[A-Z0-9]{6,10}", uniprot):
        raise ValueError(f"{uniprot!r} is not a UniProt accession")
    entries = json.loads(_cached(data / f"AF-{uniprot}-meta.json", AFDB.format(uniprot)).read_text())
    # The API may also list isoforms; keep the canonical entry.
    meta = next((e for e in entries if e.get("uniprotAccession") == uniprot), entries[0])
    return {
        "cif": _cached(data / f"AF-{uniprot}.cif", meta["cifUrl"]),
        "pae": _cached(data / f"AF-{uniprot}-pae.json", meta["paeDocUrl"]) if with_pae else None,
        "meta": meta,
    }
