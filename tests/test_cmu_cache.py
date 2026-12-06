"""The CMU dictionary is fetched once and cached; the suite never touches the network."""

import pytest

from hm import MajorSystem
from hm import phonemes


def test_the_bundled_slice_serves_the_major_system():
    assert MajorSystem().term_to_nums("wild cat") == [5, 1, 7, 1]


def test_download_happens_once_then_the_cache_is_used(tmp_path):
    calls = []

    def fake(url):
        calls.append(url)
        return b"AA\tvowel\n"

    text = phonemes._get_cmu_raw_data_text(
        phonemes.url_phones, cache=tmp_path, download=fake
    )
    again = phonemes._get_cmu_raw_data_text(
        phonemes.url_phones, cache=tmp_path, download=fake
    )
    assert text == again == "AA\tvowel\n" and len(calls) == 1
    assert [p.name for p in tmp_path.iterdir()] == ["cmudict-0.7b.phones"]  # no temp left


def test_cache_false_always_downloads(tmp_path):
    calls = []
    phonemes._get_cmu_raw_data_text("http://x/f", cache=False, download=lambda u: calls.append(u) or b"")
    phonemes._get_cmu_raw_data_text("http://x/f", cache=False, download=lambda u: calls.append(u) or b"")
    assert len(calls) == 2


def test_a_real_download_attempt_fails_the_suite():
    with pytest.raises(AssertionError, match="must not download"):
        phonemes._get_cmu_raw_data_text("http://x/never-cached")


def test_cache_dir_resolution(monkeypatch, tmp_path):
    monkeypatch.delenv("HM_CACHE_DIR")
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    assert phonemes.cache_dir() == tmp_path / "hm"
    monkeypatch.setenv("HM_CACHE_DIR", str(tmp_path / "x"))
    assert phonemes.cache_dir() == tmp_path / "x"
