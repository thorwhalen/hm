"""Hermetic test setup: the CMU dictionary comes from a bundled slice, never the network.

The slice (``tests/data``) holds the entries the doctests use, plus the phones file.
It is copied into a temporary cache folder, so the code under test takes its normal
cache path; a download attempt fails the test loudly.
"""

import shutil
from pathlib import Path

import pytest

DATA = Path(__file__).parent / "tests" / "data"


@pytest.fixture(autouse=True, scope="session")
def _offline_cmu_cache(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    cache = tmp_path_factory.mktemp("hm_cache")
    for source in DATA.iterdir():
        shutil.copy(source, cache / source.name)
    mp.setenv("HM_CACHE_DIR", str(cache))

    def no_network(url):
        raise AssertionError(f"the test suite must not download {url}")

    mp.setattr("hm.phonemes._download", no_network)
    # the default argument of _get_cmu_raw_data_text was bound at import time
    from hm import phonemes

    defaults = list(phonemes._get_cmu_raw_data_text.__kwdefaults__.items())
    phonemes._get_cmu_raw_data_text.__kwdefaults__["download"] = no_network
    yield
    phonemes._get_cmu_raw_data_text.__kwdefaults__.update(dict(defaults))
    mp.undo()
