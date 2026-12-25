"""Pair two chains, superpose them and collect every number the report uses."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from strucomp import metrics as m
from strucomp.align import align
from strucomp.structures import BACKBONE, Chain

MIN_IDENTITY = 0.9


@dataclass
class Comparison:
    name: str
    mobile_idx: list[int]
    target_idx: list[int]
    numbers: list[int]           # residue numbers taken from the mobile chain
    global_fit: tuple
    core_fit: tuple
    core: np.ndarray             # mask: residues used in the core fit
    d_global: np.ndarray         # CA deviation after the global fit
    d_core: np.ndarray           # CA deviation after the core fit
    lddt: np.ndarray
    summary: dict


def _paired_atoms(mobile: Chain, target: Chain, pairs, names=None):
    p, q = [], []
    for i, j in pairs:
        a, b = mobile.atoms(i), target.atoms(j)
        for name in a:
            if name in b and (names is None or name in names):
                p.append(a[name])
                q.append(b[name])
    return np.array(p), np.array(q)


def compare(mobile: Chain, target: Chain, name: str, domains: dict | None = None) -> Comparison:
    """`mobile` is moved onto `target`; residues are paired by sequence alignment."""
    pairs = align(mobile.sequence, target.sequence)
    identity = np.mean([mobile.sequence[i] == target.sequence[j] for i, j in pairs]) if pairs else 0
    if len(pairs) < 20 or identity < MIN_IDENTITY:
        raise ValueError(f"{name}: not the same protein ({len(pairs)} pairs, identity {identity:.0%})")
    pi, ti = map(list, zip(*pairs))
    p, t = mobile.ca[pi], target.ca[ti]
    numbers = [mobile.numbers[i] for i in pi]

    gfit = m.kabsch(p, t)
    cfit, core = m.core_fit(p, t)
    dg, dc = m.distances(p, t, gfit), m.distances(p, t, cfit)
    lddt_all, lddt_res = m.lddt(p, t)

    summary = {
        "name": name,
        "n_mobile": len(mobile.sequence),
        "n_target": len(target.sequence),
        "n_paired": len(pairs),
        "identity": float(identity),
        "residue_range": [numbers[0], numbers[-1]],
        "rmsd_ca": m.rmsd(dg),
        "rmsd_backbone": m.fitted_rmsd(*_paired_atoms(mobile, target, pairs, BACKBONE)),
        "rmsd_all_atom": m.fitted_rmsd(*_paired_atoms(mobile, target, pairs)),
        "core_n": int(core.sum()),
        "core_rmsd_ca": m.rmsd(dc[core]),
        "rmsd_ca_after_core_fit": m.rmsd(dc),
        "median_deviation_core_fit": float(np.median(dc)),
        "lddt_ca": lddt_all,
        "tm_score": max(m.tm_score(dg, len(t)), m.tm_score(dc, len(t))),
        "regions": m.regions(dc, numbers),
        "domains": {},
    }
    nums = np.array(numbers)
    for dom, ranges in (domains or {}).items():
        sel = np.any([(nums >= a) & (nums <= b) for a, b in ranges], axis=0)
        if sel.sum() < 3:
            continue
        own = m.kabsch(p[sel], t[sel])
        summary["domains"][dom] = {
            "n": int(sel.sum()),
            "rmsd_own_fit": m.rmsd(m.distances(p[sel], t[sel], own)),
            "rmsd_after_core_fit": m.rmsd(dc[sel]),
            # extra rotation the domain needs once the cores already coincide
            "rotation_deg": m.rotation_angle(own[0] @ cfit[0].T),
        }
    return Comparison(name, pi, ti, numbers, gfit, cfit, core, dg, dc, lddt_res, summary)
