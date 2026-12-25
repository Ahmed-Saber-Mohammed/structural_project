"""Local sequence alignment (Smith-Waterman, linear gaps), used to pair equivalent residues.

Adapted from alphafold-replica (backend/app/services/align.py).
"""
from __future__ import annotations

import numpy as np

MATCH, MISMATCH, GAP = 2.0, -1.0, 2.0


def align(a: str, b: str) -> list[tuple[int, int]]:
    """Aligned (index in a, index in b) pairs."""
    n, m = len(a), len(b)
    A = np.frombuffer(a.encode(), dtype=np.uint8)
    B = np.frombuffer(b.encode(), dtype=np.uint8)
    H = np.zeros((n + 1, m + 1))
    ks = GAP * np.arange(m + 1)
    for i in range(1, n + 1):
        s = np.where(B == A[i - 1], MATCH, MISMATCH)
        row = np.zeros(m + 1)
        row[1:] = np.maximum(0, np.maximum(H[i - 1, :-1] + s, H[i - 1, 1:] - GAP))
        # horizontal gaps: H[i,j] = max_k<=j (row[k] - GAP*(j-k))
        H[i] = np.maximum(0, np.maximum.accumulate(row + ks) - ks)

    i, j = np.unravel_index(int(np.argmax(H)), H.shape)
    pairs = []
    while i > 0 and j > 0 and H[i, j] > 0:
        s = MATCH if a[i - 1] == b[j - 1] else MISMATCH
        if np.isclose(H[i, j], H[i - 1, j - 1] + s):
            pairs.append((int(i - 1), int(j - 1)))
            i, j = i - 1, j - 1
        elif np.isclose(H[i, j], H[i - 1, j] - GAP):
            i -= 1
        else:
            j -= 1
    return pairs[::-1]
