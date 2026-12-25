"""Charts (matplotlib)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.edgecolor": AXIS, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 11,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
})


def _shade(ax, domains: dict, skip=("CORE",)):
    for name, ranges in domains.items():
        if name in skip:
            continue
        for a, b in ranges:
            ax.axvspan(a - 0.5, b + 0.5, color="#f1f1f1", zorder=0, lw=0)
            ax.text((a + b) / 2, 0.97, name, transform=ax.get_xaxis_transform(), ha="center",
                    va="top", color=MUTED, fontsize=9)


def _broken(numbers, values):
    """Insert NaN where residues are missing, so the line does not bridge a gap."""
    full = np.arange(numbers[0], numbers[-1] + 1)
    y = np.full(len(full), np.nan)
    y[np.array(numbers) - numbers[0]] = values
    return full, y


def deviation(comps, titles, domains, path: Path):
    fig, axes = plt.subplots(len(comps), 1, figsize=(8, 2.7 * len(comps)), sharex=True,
                             sharey=True, squeeze=False, layout="constrained")
    top = max(max(c.d_core.max(), c.d_global.max()) for c in comps) * 1.18
    for ax, c, title in zip(axes[:, 0], comps, titles):
        _shade(ax, domains)
        ax.plot(*_broken(c.numbers, c.d_global), color=ORANGE, lw=2, label="Fitted on all residues")
        ax.plot(*_broken(c.numbers, c.d_core), color=BLUE, lw=2, label="Fitted on the rigid core")
        ax.set(title=title, ylabel="Cα deviation (Å)", ylim=(0, top),
               xlim=(c.numbers[0] - 1, c.numbers[-1] + 1))
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    axes[0, 0].legend(loc="upper right", fontsize=9)
    axes[-1, 0].set_xlabel("Residue number")
    fig.savefig(path)
    plt.close(fig)


def domain_rmsd(comp, path: Path):
    doms = comp.summary["domains"]
    names = [f"{k}\n({v['n']} residues)" for k, v in doms.items()]
    y = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(7, 0.8 * len(names) + 1.3), layout="constrained")
    for off, key, color, label in ((-0.19, "rmsd_after_core_fit", ORANGE, "Position: after the core fit"),
                                   (0.19, "rmsd_own_fit", BLUE, "Shape: domain fitted on its own")):
        vals = [v[key] for v in doms.values()]
        ax.barh(y + off, vals, height=0.34, color=color, label=label)
        for yy, v in zip(y + off, vals):
            ax.text(v, yy, f" {v:.2f}", va="center", color=INK, fontsize=9)
    ax.set_yticks(y, names)
    ax.tick_params(axis="y", length=0)
    ax.invert_yaxis()
    ax.margins(x=0.1)
    ax.set_xlabel("Cα RMSD (Å)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=9)
    fig.savefig(path)
    plt.close(fig)


def plddt_scatter(comp, plddt, path: Path):
    fig, ax = plt.subplots(figsize=(5.5, 4), layout="constrained")
    ax.scatter(plddt, comp.d_core, s=34, color=BLUE, edgecolor="white", lw=0.8)
    ax.set(xlabel="AlphaFold confidence (pLDDT)", ylabel="Cα deviation after core fit (Å)")
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.savefig(path)
    plt.close(fig)


def pae(matrix, domains, path: Path):
    n = len(matrix)
    cmap = LinearSegmentedColormap.from_list("blue", ["#0e3d7e", "#257de0", "#9dc8f7", "#ffffff"])
    fig, ax = plt.subplots(figsize=(5.6, 4.6), layout="constrained")
    im = ax.imshow(matrix, cmap=cmap, vmin=0, extent=(0.5, n + 0.5, n + 0.5, 0.5))
    for name, ranges in domains.items():
        if name == "CORE":
            continue
        for a, b in ranges:
            ax.add_patch(plt.Rectangle((a, a), b - a, b - a, fill=False, ec=ORANGE, lw=1.5))
            ax.text(b + 4, a + 2, name, color=INK, fontsize=9, va="top",
                    bbox={"fc": "white", "ec": "none", "pad": 1.5, "alpha": 0.85})
    ax.set(xlabel="Scored residue", ylabel="Aligned residue")
    fig.colorbar(im, label="Predicted aligned error (Å)", shrink=0.85)
    fig.savefig(path)
    plt.close(fig)
