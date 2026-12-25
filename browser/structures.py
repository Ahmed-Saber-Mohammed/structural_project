"""Browser version of strucomp/structures.py: same functions, without gemmi.

gemmi has no WebAssembly build, so build_site.py puts this file in its place on the published
site. tests/test_browser.py checks that both versions give the same result.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

BACKBONE = ("N", "CA", "C", "O")
TOKEN = re.compile(r"""'((?:[^']|'(?=\S))*)'(?=\s|$)|"((?:[^"]|"(?=\S))*)"(?=\s|$)|(\S+)""")
_letters: dict | None = None


def _one_letter(name: str) -> str | None:
    global _letters
    if _letters is None:  # table exported from gemmi by build_site.py
        _letters = json.loads((Path(__file__).parent / "amino_acids.json").read_text())
    return _letters.get(name)


@dataclass
class Atom:
    name: str
    element: str
    pos: np.ndarray
    occ: float
    b: float


@dataclass
class Residue:
    name: str
    number: int
    icode: str
    atoms: dict[str, Atom]


@dataclass
class Chain:
    sequence: str
    numbers: list[int]
    ca: np.ndarray
    bfactor: np.ndarray
    name: str
    residues: list[Residue]

    def atoms(self, i: int) -> dict[str, np.ndarray]:
        return {k: a.pos for k, a in self.residues[i].atoms.items()}


def _atom_rows(text: str):
    """Rows of the mmCIF _atom_site loop as dictionaries."""
    lines = iter(text.splitlines())
    columns = []
    for line in lines:
        if line.startswith("_atom_site."):
            columns.append(line.split()[0][len("_atom_site."):])
        elif columns:
            break
    else:
        line = "#"
    values = []
    while line is not None and not line.startswith(("#", "loop_", "_", "data_")):
        values += [a or b or c for a, b, c in TOKEN.findall(line)]
        while len(values) >= len(columns):
            yield dict(zip(columns, values))
            values = values[len(columns):]
        line = next(lines, None)


def load_chain(path: Path, chain_id: str) -> Chain:
    residues: dict[tuple, Residue] = {}
    model, found = None, False
    for r in _atom_rows(Path(path).read_text()):
        model = model or r.get("pdbx_PDB_model_num")
        if r.get("pdbx_PDB_model_num") != model or r["auth_asym_id"] != chain_id:
            continue
        found = True
        if r["type_symbol"].upper() in ("H", "D") or _one_letter(r["auth_comp_id"]) is None:
            continue
        icode = r.get("pdbx_PDB_ins_code", "?")
        key = (int(r["auth_seq_id"]), "" if icode in "?." else icode, r["auth_comp_id"])
        res = residues.setdefault(key, Residue(key[2], key[0], key[1], {}))
        name = r["auth_atom_id"]
        if name not in res.atoms:  # first conformer only
            pos = np.array([float(r[f"Cartn_{x}"]) for x in "xyz"])
            res.atoms[name] = Atom(name, r["type_symbol"].upper(), pos, float(r["occupancy"]),
                                   float(r["B_iso_or_equiv"]))
    if not found:
        raise ValueError(f"{Path(path).name} has no chain {chain_id}")
    kept = [r for r in residues.values() if "CA" in r.atoms]
    if not kept:
        raise ValueError(f"{Path(path).name} chain {chain_id} has no protein residues")
    return Chain("".join(_one_letter(r.name) for r in kept), [r.number for r in kept],
                 np.array([r.atoms["CA"].pos for r in kept]),
                 np.array([r.atoms["CA"].b for r in kept]), chain_id, kept)


def pdb_text(chain: Chain, rot=np.eye(3), shift=np.zeros(3), bfactors=None, keep=None) -> str:
    keep = None if keep is None else set(keep)
    out, serial = [], 0
    for i, res in enumerate(chain.residues):
        if keep is not None and i not in keep:
            continue
        for a in res.atoms.values():
            serial += 1
            x, y, z = rot @ a.pos + shift
            b = a.b if bfactors is None else float(bfactors.get(i, -1.0))
            name = a.name if len(a.name) > 3 or len(a.element) > 1 else " " + a.name
            out.append(f"ATOM  {serial % 100000:5d} {name:<4} {res.name:>3} {chain.name[:1]}"
                       f"{res.number:4d}{res.icode or ' '}   {x:8.3f}{y:8.3f}{z:8.3f}"
                       f"{a.occ:6.2f}{b:6.2f}          {a.element:>2}")
    return "\n".join([*out, "TER", "END", ""])
