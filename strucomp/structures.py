"""Parse a PDB/mmCIF file into one clean protein chain.

Adapted from alphafold-replica (backend/app/services/structures.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import gemmi
import numpy as np

BACKBONE = ("N", "CA", "C", "O")


@dataclass
class Chain:
    sequence: str
    numbers: list[int]         # author residue numbers
    ca: np.ndarray             # [L,3]
    bfactor: np.ndarray        # [L] CA B-factor (pLDDT in AlphaFold files)
    structure: gemmi.Structure  # one model, one chain, only these residues

    def atoms(self, i: int) -> dict[str, np.ndarray]:
        return {a.name: np.array(a.pos.tolist()) for a in self.structure[0][0][i]}


def _one_letter(name: str) -> str | None:
    if name == "MSE":  # selenomethionine, used for phasing
        return "M"
    info = gemmi.find_tabulated_residue(name)
    if info is None or not info.is_amino_acid():
        return None
    code = info.one_letter_code.upper()
    return code if code.isalpha() and code != "X" else None


def load_chain(path: Path, chain_id: str) -> Chain:
    """Keep the amino acids that have a CA atom; drop water, ligands, H and alternate conformers."""
    st = gemmi.read_structure(str(path))
    st.setup_entities()
    st.remove_hydrogens()
    source = st[0].find_chain(chain_id)
    if source is None:
        raise ValueError(f"{path.name} has no chain {chain_id}")

    chain = gemmi.Chain(chain_id)
    seq, numbers, ca, bfac = [], [], [], []
    for res in source:
        aa = _one_letter(res.name)
        ca_atom = res.find_atom("CA", "*")
        if aa is None or ca_atom is None:
            continue
        clean = gemmi.Residue()
        clean.name, clean.seqid, clean.het_flag = res.name, res.seqid, "A"
        seen = set()
        for a in res:
            if a.name in seen:  # first conformer only
                continue
            seen.add(a.name)
            b = a.clone()
            b.altloc = "\0"
            clean.add_atom(b)
        chain.add_residue(clean)
        seq.append(aa)
        numbers.append(res.seqid.num)
        ca.append(ca_atom.pos.tolist())
        bfac.append(ca_atom.b_iso)
    if not seq:
        raise ValueError(f"{path.name} chain {chain_id} has no protein residues")

    out = gemmi.Structure()
    model = gemmi.Model(1)
    model.add_chain(chain)
    out.add_model(model)
    out.setup_entities()
    return Chain("".join(seq), numbers, np.array(ca), np.array(bfac), out)


def pdb_text(chain: Chain, rot=np.eye(3), shift=np.zeros(3), bfactors=None, keep=None) -> str:
    """PDB text of the chain moved by x -> rot·x + shift. bfactors: optional {residue index: value}.

    keep: optional residue indices to write; the others are left out.
    """
    st = chain.structure.clone()
    for i, res in enumerate(st[0][0]):
        for a in res:
            a.pos = gemmi.Position(*(rot @ np.array(a.pos.tolist()) + shift))
            if bfactors is not None:
                a.b_iso = float(bfactors.get(i, -1.0))
    if keep is not None:
        keep = set(keep)
        for i in reversed(range(len(st[0][0]))):
            if i not in keep:
                del st[0][0][i]
    return st.make_pdb_string(gemmi.PdbWriteOptions(minimal=True))


def write_pdb(chain: Chain, path: Path, *args, **kwargs) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(pdb_text(chain, *args, **kwargs))
