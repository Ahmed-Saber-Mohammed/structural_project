"""Compare an experimental structure with its AlphaFold model.

    python run.py                                       # adenylate kinase, config/adenylate_kinase.json
    python run.py --uniprot P0CG48 --experimental 1UBQ:A --out results/ubiquitin
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from strucomp import fetch, plots
from strucomp.compare import compare
from strucomp.structures import load_chain, write_pdb

ROOT = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=ROOT / "config/adenylate_kinase.json")
    ap.add_argument("--uniprot", help="UniProt accession (with --experimental, replaces the config)")
    ap.add_argument("--experimental", help="PDB ID and chain, e.g. 4AKE:A")
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--no-render", action="store_true", help="skip the PyMOL images")
    args = ap.parse_args()
    if bool(args.uniprot) != bool(args.experimental):
        ap.error("--uniprot and --experimental go together")
    cfg = {"uniprot": args.uniprot, "experimental": args.experimental} if args.uniprot \
        else json.loads(args.config.read_text())
    domains, labels = cfg.get("domains", {}), cfg.get("labels", {})
    ids = [cfg["experimental"], *cfg.get("others", [])]
    out, figs = args.out, args.out / "figures"
    figs.mkdir(parents=True, exist_ok=True)

    # 1. Retrieve and prepare
    with ThreadPoolExecutor(4) as pool:
        af_job = pool.submit(fetch.predicted, cfg["uniprot"], args.data)
        paths = dict(zip(ids, pool.map(lambda i: fetch.experimental(i.split(":")[0], args.data),
                                       dict.fromkeys(ids))))
        af = af_job.result()
    pred = load_chain(af["cif"], "A")
    exp = {i: load_chain(paths[i], i.split(":")[1]) for i in ids}

    # 2. Superpose the prediction on each experimental chain; also experiment on experiment
    main_id = ids[0]
    vs = {i: compare(pred, exp[i], f"AlphaFold vs {i}", domains) for i in ids}
    base = [compare(exp[i], exp[main_id], f"{i} vs {main_id}", domains) for i in ids[1:]]
    first = vs[main_id]
    plddt = pred.bfactor[first.mobile_idx]

    # 3. Tables
    pae_doc = json.loads(af["pae"].read_text())
    pae = np.array((pae_doc[0] if isinstance(pae_doc, list) else pae_doc)["predicted_aligned_error"], float)
    pae_means = {}
    nums = np.array(pred.numbers)
    masks = {k: np.any([(nums >= a) & (nums <= b) for a, b in r], axis=0) for k, r in domains.items()}
    for a in masks:
        for b in masks:
            pae_means[f"{a}->{b}"] = float(pae[np.ix_(masks[a], masks[b])].mean())
    ranks = [np.argsort(np.argsort(x)) for x in (plddt, first.d_core)]
    result = {
        "protein": cfg.get("protein", af["meta"].get("uniprotDescription")),
        "uniprot": cfg["uniprot"],
        "alphafold_version": af["meta"].get("latestVersion"),
        "mean_plddt": float(pred.bfactor.mean()),
        "min_plddt": float(pred.bfactor.min()),
        "spearman_plddt_deviation": float(np.corrcoef(*ranks)[0, 1]),
        "mean_pae_by_domain": pae_means,
        "comparisons": [c.summary for c in (*vs.values(), *base)],
    }
    (out / "metrics.json").write_text(json.dumps(result, indent=2))
    with open(out / "per_residue.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["residue_number", "amino_acid", "plddt", "deviation_global_fit",
                    "deviation_core_fit", "lddt_ca", "in_core_fit"])
        for k, i in enumerate(first.mobile_idx):
            w.writerow([first.numbers[k], pred.sequence[i], f"{plddt[k]:.2f}", f"{first.d_global[k]:.3f}",
                        f"{first.d_core[k]:.3f}", f"{first.lddt[k]:.3f}", int(first.core[k])])
    text = summary_text(result)
    (out / "summary.md").write_text(text)
    print(text)

    # Draw one chain per PDB entry; further copies in the same crystal only go in the tables.
    shown = [i for i in ids if i == main_id or i.split(":")[0] != main_id.split(":")[0]]

    # 4. Superposed coordinates (predicted model moved onto each experimental chain)
    jobs = []
    for i, c in vs.items():
        tag = i.replace(":", "_")
        e = out / "structures" / f"{tag}_experimental.pdb"
        write_pdb(exp[i], e)
        core_pdb = out / "structures" / f"AF_on_{tag}_core_fit.pdb"
        for kind, fit, dev in (("global", c.global_fit, c.d_global), ("core", c.core_fit, c.d_core)):
            p = out / "structures" / f"AF_on_{tag}_{kind}_fit.pdb"
            write_pdb(pred, p, *fit, dict(zip(c.mobile_idx, dev)))
            if i not in shown:
                continue
            jobs.append((e, p, figs / f"overlay_{tag}_{kind}_fit.png", "overlay", core_pdb))
            if kind == "core":
                jobs.append((e, p, figs / f"deviation_{tag}.png", "deviation", core_pdb))

    # 5. Figures
    plots.deviation([vs[i] for i in shown],
                    [f"AlphaFold vs {i}" + (f" ({labels[i]})" if i in labels else "") for i in shown],
                    domains, figs / "per_residue_deviation.png")
    if domains:
        plots.domain_rmsd(first, figs / "domain_rmsd.png")
    plots.plddt_scatter(first, plddt, figs / "plddt_vs_deviation.png")
    plots.pae(pae, domains, figs / "pae.png")
    if not args.no_render:
        def draw(j):
            subprocess.run([sys.executable, "-m", "strucomp.render", *map(str, j)], check=True,
                           cwd=ROOT, capture_output=True, text=True)
        jobs = [tuple(x.resolve() if isinstance(x, Path) else x for x in j) for j in jobs]
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(draw, jobs))
    print(f"Results written to {out}")


def summary_text(r: dict) -> str:
    lines = [f"# {r['protein']}: numerical results", "",
             f"AlphaFold DB {r['uniprot']} v{r['alphafold_version']}, mean pLDDT {r['mean_plddt']:.1f}. "
             "All distances in Å.", "",
             "| Comparison | Residues | Cα RMSD | Backbone | All atoms | Core Cα RMSD (residues) | lDDT-Cα | TM-score |",
             "|---|---|---|---|---|---|---|---|"]
    for c in r["comparisons"]:
        lines.append(f"| {c['name']} | {c['n_paired']} | {c['rmsd_ca']:.2f} | {c['rmsd_backbone']:.2f} | "
                     f"{c['rmsd_all_atom']:.2f} | {c['core_rmsd_ca']:.2f} ({c['core_n']}) | "
                     f"{c['lddt_ca']:.3f} | {c['tm_score']:.3f} |")
    first = r["comparisons"][0]
    if first["domains"]:
        lines += ["", "| Comparison | Domain | Residues | RMSD, own fit | RMSD after core fit | Extra rotation |",
                  "|---|---|---|---|---|---|"]
        for c in r["comparisons"]:
            for k, v in c["domains"].items():
                lines.append(f"| {c['name']} | {k} | {v['n']} | {v['rmsd_own_fit']:.2f} | "
                             f"{v['rmsd_after_core_fit']:.2f} | {v['rotation_deg']:.1f}° |")
    lines += ["", f"Regions deviating by more than 3 Å after the core fit ({first['name']}):", ""]
    lines += [f"- {g['start']}–{g['end']}: mean {g['mean']:.1f}, max {g['max']:.1f} at residue {g['peak_residue']}"
              for g in first["regions"]] or ["- none"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
