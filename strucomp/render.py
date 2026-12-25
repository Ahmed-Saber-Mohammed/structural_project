"""3D images with open-source PyMOL. Run as its own process: PyMOL keeps global state.

usage: python -m strucomp.render experimental.pdb predicted.pdb out.png {overlay|deviation} core_fitted.pdb
"""
from __future__ import annotations

import sys

import numpy as np


def camera(exp: np.ndarray, moved: np.ndarray) -> np.ndarray:
    """Camera axes (rows: right, up, towards viewer) that show the displacement side-on.

    The viewer looks along the direction in which the paired CA atoms move least.
    """
    d = moved - exp
    _, _, axes = np.linalg.svd(d, full_matrices=True)
    z = axes[2]
    flat = exp - exp.mean(0)
    flat = flat - np.outer(flat @ z, z)
    x = np.linalg.svd(flat, full_matrices=False)[2][0]  # longest direction goes left-right
    return np.array([x, np.cross(z, x), z])


def main(exp: str, pred: str, out: str, mode: str, core_fitted: str) -> None:
    from pymol import cmd

    cmd.load(exp, "exp")
    cmd.load(pred, "pred")
    cmd.hide("everything")
    cmd.show("cartoon")
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("antialias", 1)
    cmd.set_color("c_exp", [0x25, 0x7D, 0xE0])
    cmd.set_color("c_pred", [0xF4, 0x72, 0x30])
    if mode == "overlay":
        cmd.color("c_exp", "exp")
        cmd.color("c_pred", "pred")
    else:  # the predicted file carries the CA deviation in its B-factor column
        cmd.color("grey80", "exp")
        cmd.set("cartoon_transparency", 0.55, "exp")
        cmd.set_color("c_low", [0xE3, 0xE3, 0xE3])
        cmd.set_color("c_mid", [0xF4, 0x72, 0x30])
        cmd.set_color("c_high", [0x9C, 0x1C, 0x1C])
        cmd.spectrum("b", "c_low c_mid c_high", "pred", minimum=0, maximum=15)
    # The camera depends only on the core fit, so all pictures of one pair share a viewpoint.
    cmd.load(core_fitted, "ref")
    cmd.hide("everything", "ref")
    ca = {o: {int(a.resi): a.coord for a in cmd.get_model(f"{o} and name CA").atom}
          for o in ("exp", "ref")}
    both = sorted(ca["exp"].keys() & ca["ref"].keys())
    axes = camera(*(np.array([ca[o][k] for k in both]) for o in ("exp", "ref")))
    view = list(cmd.get_view())
    view[:9] = axes.T.flatten().tolist()  # PyMOL stores the rotation column by column
    cmd.set_view(view)
    cmd.delete("ref")
    cmd.zoom("all", 2, complete=1)
    cmd.png(out, width=1200, height=900, dpi=200, ray=1)


if __name__ == "__main__":
    main(*sys.argv[1:6])
