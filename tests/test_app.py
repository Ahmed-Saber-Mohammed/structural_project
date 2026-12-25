import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

import app
from strucomp import fetch

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture(scope="module")
def url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_page_is_served(url):
    assert b"<title>" in urllib.request.urlopen(url).read()


@pytest.mark.skipif(not (DATA / "4AKE.cif").exists(), reason="run run.py once to download data")
def test_ui_numbers_match_the_pipeline(url):
    got = json.load(urllib.request.urlopen(f"{url}/api/compare?uniprot=P69441&experimental=4ake:A"))
    assert round(got["summary"]["rmsd_ca"], 2) == 7.20
    assert len(got["residues"]["core"]) == 214


@pytest.mark.parametrize("query", ["uniprot=../x&experimental=4AKE:A", "uniprot=P69441&experimental=../../etc",
                                   ""])
def test_bad_ids_are_rejected(url, query, monkeypatch):
    monkeypatch.setattr(fetch, "_get", lambda u: pytest.fail("must not download"))
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(f"{url}/api/compare?{query}")
    assert e.value.code == 400


@pytest.mark.skipif(not (DATA / "1UBQ.cif").exists(), reason="compare ubiquitin once to download data")
def test_only_matched_residues_are_drawn(url):
    got = json.load(urllib.request.urlopen(f"{url}/api/compare?uniprot=P0CG48&experimental=1UBQ:A"))
    assert got["pdb"]["core"].count(" CA ") == got["summary"]["n_paired"] == 76
