"""Superposition and similarity measures on paired coordinates.

kabsch and lddt are adapted from mini-alphafold (miniaf/geometry.py, miniaf/metrics.py).
"""
from __future__ import annotations

import numpy as np


def kabsch(mobile: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rotation R and translation t minimising |R·mobile + t - target| (no reflection)."""
    mc, tc = mobile.mean(0), target.mean(0)
    u, _, vt = np.linalg.svd((mobile - mc).T @ (target - tc))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    r = vt.T @ np.diag([1.0, 1.0, d]) @ u.T
    return r, tc - r @ mc


def distances(mobile, target, fit) -> np.ndarray:
    r, t = fit
    return np.linalg.norm(mobile @ r.T + t - target, axis=-1)


def rmsd(d: np.ndarray) -> float:
    return float(np.sqrt((np.asarray(d) ** 2).mean()))


def fitted_rmsd(mobile, target) -> float:
    return rmsd(distances(mobile, target, kabsch(mobile, target)))


def core_fit(mobile, target, cutoff: float = 2.0, max_cycles: int = 100):
    """Refit on the pairs closer than `cutoff` until the set stops changing.

    Starts from every 20-residue window as well as the full set and keeps the largest core, so a
    moving domain cannot drag the result to a compromise fit. Returns ((R, t), core mask).
    """
    n = len(mobile)
    starts = [np.ones(n, bool)]
    for s in range(0, max(n - 19, 0), 5):
        m = np.zeros(n, bool)
        m[s:s + 20] = True
        starts.append(m)
    best_fit, best = kabsch(mobile, target), np.zeros(n, bool)
    for mask in starts:
        for _ in range(max_cycles):
            fit = kabsch(mobile[mask], target[mask])
            new = distances(mobile, target, fit) < cutoff
            if new.sum() < 3 or (new == mask).all():
                break
            mask = new
        if new.sum() > best.sum():
            best_fit, best = fit, new
    return best_fit, best


def rotation_angle(r: np.ndarray) -> float:
    return float(np.degrees(np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))))


def lddt(pred, true, cutoff: float = 15.0) -> tuple[float, np.ndarray]:
    """lDDT on CA atoms: (global, per residue). Compares internal distances, so needs no fit."""
    dt = np.linalg.norm(true[:, None] - true[None], axis=-1)
    dp = np.linalg.norm(pred[:, None] - pred[None], axis=-1)
    pairs = (dt < cutoff) & ~np.eye(len(true), dtype=bool)
    score = np.mean([np.abs(dt - dp) < t for t in (0.5, 1.0, 2.0, 4.0)], axis=0) * pairs
    count = pairs.sum(1)
    per = np.where(count > 0, score.sum(1) / np.maximum(count, 1), 0.0)
    return float(score.sum() / max(pairs.sum(), 1)), per


def tm_score(d: np.ndarray, length: int) -> float:
    """TM-score for one given superposition (a lower bound on the optimised TM-score)."""
    d0 = 1.24 * (length - 15) ** (1 / 3) - 1.8 if length > 21 else 0.5
    return float((1 / (1 + (d / d0) ** 2)).sum() / length)


def regions(d: np.ndarray, numbers, threshold: float = 3.0, min_len: int = 3) -> list[dict]:
    """Runs of at least `min_len` neighbouring residues whose deviation exceeds `threshold`."""
    out, run = [], []
    for i in range(len(d) + 1):
        inside = i < len(d) and d[i] > threshold
        if inside and (not run or numbers[i] == numbers[run[-1]] + 1):
            run.append(i)
            continue
        if len(run) >= min_len:
            peak = max(run, key=lambda k: d[k])
            out.append({"start": numbers[run[0]], "end": numbers[run[-1]], "length": len(run),
                        "mean": float(d[run].mean()), "max": float(d[peak]),
                        "peak_residue": numbers[peak]})
        run = [i] if inside else []
    return out
