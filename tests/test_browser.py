"""The gemmi-free parser used on the website must agree with the gemmi one."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

import build_site
from strucomp import structures as native
from strucomp.compare import compare

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted((ROOT / "data").glob("*.cif"))


@pytest.fixture(scope="module")
def web():
    spec = importlib.util.spec_from_file_location("web_structures", ROOT / "browser/structures.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    mod._letters = build_site.amino_acids()
    return mod


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_same_chain(web, path):
    a, b = native.load_chain(path, "A"), web.load_chain(path, "A")
    assert a.sequence == b.sequence and a.numbers == b.numbers
    assert np.allclose(a.ca, b.ca) and np.allclose(a.bfactor, b.bfactor)
    for i in range(len(a.sequence)):
        p, q = a.atoms(i), b.atoms(i)
        assert p.keys() == q.keys() and all(np.allclose(p[k], q[k]) for k in p)


def test_same_metrics(web):
    paths = [ROOT / "data" / f for f in ("AF-P69441.cif", "4AKE.cif")]
    a, b = (compare(*(m.load_chain(p, "A") for p in paths), "x").summary for m in (native, web))
    assert a["regions"] and [r["start"] for r in a["regions"]] == [r["start"] for r in b["regions"]]
    numbers = [k for k, v in a.items() if isinstance(v, (int, float))]
    assert [a[k] for k in numbers] == pytest.approx([b[k] for k in numbers])


def test_pdb_text_reads_back(web, tmp_path):
    chain = web.load_chain(ROOT / "data/4AKE.cif", "A")
    (tmp_path / "x.pdb").write_text(web.pdb_text(chain, keep=range(50)))
    back = native.load_chain(tmp_path / "x.pdb", "A")
    assert back.numbers == list(range(1, 51)) and np.allclose(back.ca, chain.ca[:50], atol=6e-4)
