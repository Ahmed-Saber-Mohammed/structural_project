"""Pictures of the open (4AKE) and closed (1AKE) enzyme with its three domains coloured.

usage: python docs/guide/domains.py OUTPUT_FOLDER
"""
import sys
from pathlib import Path

import numpy as np
from pymol import cmd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from strucomp.metrics import core_fit  # noqa: E402
from strucomp.render import camera  # noqa: E402

out = Path(sys.argv[1])
s = ROOT / "results/structures"
cmd.load(str(s / "4AKE_A_experimental.pdb"), "open")
cmd.load(str(s / "1AKE_A_experimental.pdb"), "closed")
o, c = (np.array([a.coord for a in cmd.get_model(f"{n} and name CA").atom]) for n in ("open", "closed"))
(r, t), _ = core_fit(c, o)
cmd.transform_object("closed", [*r[0], t[0], *r[1], t[1], *r[2], t[2], 0, 0, 0, 1])
cmd.hide("everything")
cmd.bg_color("white")
cmd.set("ray_shadows", 0)
cmd.set("cartoon_fancy_helices", 1)
cmd.show("cartoon")
for name, rgb, sel in (("core", (0x25, 0x7D, 0xE0), "all"), ("nmp", (0x00, 0x9E, 0x73), "resi 30-59"),
                       ("lid", (0xD8, 0x3A, 0x7C), "resi 122-159")):
    cmd.set_color("k_" + name, list(rgb))
    cmd.color("k_" + name, sel)
view = list(cmd.get_view())
view[:9] = camera(o, c @ r.T + t).T.flatten().tolist()
cmd.set_view(view)
cmd.zoom("all", 1, complete=1)
for name in ("open", "closed"):
    cmd.disable("all")
    cmd.enable(name)
    cmd.png(str(out / f"{name}.png"), width=1000, height=800, ray=1)
