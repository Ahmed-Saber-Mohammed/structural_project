# Experimental vs. predicted protein structure comparison

Compares a PDB structure with its AlphaFold DB model: superposition, RMSD, per-residue and per-domain differences, and aligned structure images. The worked example is *E. coli* adenylate kinase; the findings are in [REPORT.md](REPORT.md).

**Live site: https://ahmed-saber-mohammed.github.io/structural_project/**

**New to the topic?** Read the [beginner's guide in English and Arabic (PDF)](docs/Beginner_Guide_EN_AR.pdf) · [دليل المبتدئين بالعربية والإنجليزية](docs/Beginner_Guide_EN_AR.pdf)

## Run

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync --all-extras
```

### Web page

```bash
uv run python app.py
```

This opens http://localhost:8765 with a 3D view, the results and a form for comparing other proteins. Stop it with Ctrl+C. It runs only on this computer.

The live site is the same page without a server: `build_site.py` packs the Python code, and Pyodide runs it in the visitor's browser. Every push to `main` tests and republishes it.

### Command line

This writes the tables, images and superposed files in `results/`:

```bash
uv run python run.py
```

```bash
uv run pytest
```

The input files are kept in `data/`, so the example also runs offline. Delete `data/` to download them again. `uv.lock` fixes the package versions.

To compare another protein, give its UniProt accession and a PDB chain:

```bash
uv run python run.py --uniprot P0CG48 --experimental 1UBQ:A --out results/ubiquitin
```

For per-domain results, copy `config/adenylate_kinase.json`, edit it and pass it with `--config`. `--no-render` skips the PyMOL images.

## Files

| Path | Contents |
|---|---|
| `app.py`, `web/` | Web page and its local server (3D view by 3Dmol.js) |
| `build_site.py`, `browser/` | Builds the live site; file parser without gemmi and the web worker |
| `run.py` | Runs the whole pipeline |
| `strucomp/fetch.py` | Downloads from RCSB PDB and AlphaFold DB |
| `strucomp/structures.py` | Cleans a file down to one protein chain |
| `strucomp/align.py` | Pairs residues by sequence alignment |
| `strucomp/metrics.py` | Kabsch superposition, RMSD, core fit, lDDT, TM-score |
| `strucomp/compare.py` | Combines them for one pair of chains |
| `strucomp/plots.py`, `render.py` | Charts and PyMOL images |
| `results/summary.md`, `metrics.json` | All numbers |
| `results/per_residue.csv` | Deviation, pLDDT and lDDT for each residue |
| `results/structures/` | Superposed PDB files, to open in PyMOL or ChimeraX |

Parsing and sequence alignment are adapted from `alphafold-replica`; Kabsch and lDDT from `mini-alphafold`.
