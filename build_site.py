"""Build the static website in site/ (published to GitHub Pages by .github/workflows/pages.yml)."""
from __future__ import annotations

import json
import re
import shutil
from itertools import product
from pathlib import Path
from string import ascii_uppercase, digits

from strucomp.structures import _one_letter
from strucomp.view import run

ROOT = Path(__file__).resolve().parent


def amino_acids() -> dict[str, str]:
    """Every residue name gemmi treats as an amino acid, with its one-letter code."""
    names = ("".join(p) for n in (1, 2, 3) for p in product(ascii_uppercase + digits, repeat=n))
    return {n: c for n in names if (c := _one_letter(n))}


def python_files() -> dict[str, str]:
    """The Python code as the browser sees it: strucomp/ with the gemmi-free structures.py."""
    files = {f"/app/strucomp/{p.name}": p.read_text() for p in (ROOT / "strucomp").glob("*.py")}
    files["/app/strucomp/structures.py"] = (ROOT / "browser/structures.py").read_text()
    files["/app/strucomp/amino_acids.json"] = json.dumps(amino_acids())
    for p in (ROOT / "config").glob("*.json"):
        files[f"/app/config/{p.name}"] = p.read_text()
    return files


def main() -> None:
    site = ROOT / "site"
    shutil.rmtree(site, ignore_errors=True)
    shutil.copytree(ROOT / "web", site)
    shutil.copy(ROOT / "browser/worker.js", site)
    page = (site / "index.html").read_text()
    static = page.replace('<meta name="mode" content="server">', '<meta name="mode" content="static">')
    assert static != page
    (site / "index.html").write_text(static)
    (site / "python.json").write_text(json.dumps(python_files()))
    (site / "examples").mkdir()
    for uniprot, exp in re.findall(r'data-u="(\w+)" data-p="([\w:]+)"', page):
        out = site / "examples" / f"{uniprot}_{exp.replace(':', '_')}.json"
        out.write_text(json.dumps(run(uniprot, exp)))
    print(f"Built {site}")


if __name__ == "__main__":
    main()
