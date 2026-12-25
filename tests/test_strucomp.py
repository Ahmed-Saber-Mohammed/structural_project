import numpy as np
import pytest

from strucomp import metrics as m
from strucomp.align import align
from strucomp.compare import compare
from strucomp.structures import load_chain, write_pdb

DATA = __import__("pathlib").Path(__file__).resolve().parents[1] / "data"


def helix(n):
    t = np.arange(n) * 100 / 180 * np.pi
    return np.stack([2.3 * np.cos(t), 2.3 * np.sin(t), 1.5 * np.arange(n)], -1)


def rot_y(t):
    return np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])


def test_rmsd_ignores_rotation_and_translation():
    x = helix(30)
    assert m.fitted_rmsd(x @ rot_y(0.7).T + 4.0, x) < 1e-6


def test_mirror_image_is_not_superposed():
    x = helix(30)
    r, _ = m.kabsch(x * [1, 1, -1], x)
    assert np.isclose(np.linalg.det(r), 1)
    assert m.fitted_rmsd(x * [1, 1, -1], x) > 1


def test_rmsd_known_value():
    assert np.isclose(m.rmsd([3, 4]), np.sqrt(12.5))


def test_core_fit_ignores_a_moved_domain():
    x = np.random.default_rng(0).normal(scale=15, size=(100, 3))
    y = x.copy()
    y[70:] += [0, 0, 20]
    (r, t), core = m.core_fit(x, y)
    assert core[:70].all() and not core[70:].any()
    assert np.allclose(m.distances(x, y, (r, t))[70:], 20)


def test_rotation_angle():
    assert np.isclose(m.rotation_angle(rot_y(np.radians(40))), 40)


def test_lddt():
    x = helix(40)
    assert m.lddt(x @ rot_y(1).T, x)[0] == 1.0
    noisy = x + np.random.default_rng(0).normal(scale=3, size=x.shape)
    assert m.lddt(noisy, x)[0] < 0.6


def test_regions_respect_numbering_gaps_and_length():
    d = np.array([1, 5, 6, 7, 1, 5, 5, 5, 5, 5], float)
    nums = [1, 2, 3, 4, 5, 6, 7, 20, 21, 22]
    assert [(g["start"], g["end"]) for g in m.regions(d, nums)] == [(2, 4), (20, 22)]


def test_align_pairs_around_missing_loop():
    full = "MRIILLGAPGAGKGTQAQFIMEKYG"
    pairs = align(full, full[:8] + full[13:])
    assert len(pairs) == 20 and all(full[i] == (full[:8] + full[13:])[j] for i, j in pairs)


@pytest.mark.skipif(not (DATA / "4AKE.cif").exists(), reason="run run.py once to download data")
def test_real_chain(tmp_path):
    a = load_chain(DATA / "4AKE.cif", "A")
    assert len(a.sequence) == 214 and a.numbers == list(range(1, 215))
    write_pdb(a, tmp_path / "moved.pdb", rot_y(1.0), np.array([5.0, 6, 7]))
    b = load_chain(tmp_path / "moved.pdb", "A")
    assert compare(b, a, "self").summary["rmsd_all_atom"] < 0.002  # PDB files keep 3 decimals


@pytest.mark.skipif(not (DATA / "1AKE.cif").exists(), reason="run run.py once to download data")
def test_agrees_with_gemmi():
    import gemmi
    a, b = load_chain(DATA / "4AKE.cif", "A"), load_chain(DATA / "1AKE.cif", "A")
    ref = gemmi.superpose_positions([gemmi.Position(*x) for x in a.ca], [gemmi.Position(*x) for x in b.ca])
    assert np.isclose(compare(b, a, "x").summary["rmsd_ca"], ref.rmsd, atol=1e-4)


def test_different_proteins_are_rejected(tmp_path):
    if not (DATA / "4AKE.cif").exists():
        pytest.skip("no data")
    a = load_chain(DATA / "4AKE.cif", "A")
    b = load_chain(DATA / "4AKE.cif", "A")
    b.sequence = b.sequence[::-1]
    with pytest.raises(ValueError):
        compare(b, a, "x")
