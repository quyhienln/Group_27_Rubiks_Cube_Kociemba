"""Deterministic, versioned benchmark datasets (design/09)."""
import pathlib

import pytest

from benchmarks import datasets as ds
from cube import moves as mv
from cube.facelets import from_facelets

COMMITTED = pathlib.Path(__file__).resolve().parents[2] / "benchmarks" / "datasets"


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    out = tmp_path_factory.mktemp("ds")
    ds.generate_all(out)
    return out


def test_generation_is_deterministic(generated, tmp_path):
    ds.generate_all(tmp_path)
    for f in generated.iterdir():
        assert (tmp_path / f.name).read_bytes() == f.read_bytes()


def test_expected_files_and_headers(generated):
    names = sorted(p.stem for p in generated.iterdir())
    assert names == sorted([f"shallow-d{n}" for n in range(1, 9)]
                           + ["random-move-25", "random-state", "reference"])
    header = ds.read_header(generated / "random-state.txt")
    assert header["kind"] == "random-state" and header["format"] == "facelets"
    assert {"generator", "seed", "version", "count"} <= header.keys()


def test_shallow_scrambles_have_exact_length_without_same_face_repeats(generated):
    rows = ds.load("shallow-d5", generated)
    assert len(rows) == 100 and len({i for i, _ in rows}) == 100
    for _, text in rows:
        seq = mv.parse(text)
        assert len(seq) == 5 and all(a // 3 != b // 3 for a, b in zip(seq, seq[1:]))


def test_random_state_rows_are_legal_facelets(generated):
    rows = ds.load("random-state", generated)
    assert len(rows) == 1000
    for _, f in rows[:50]:
        from_facelets(f)


def test_reference_contains_superflip(generated):
    rows = dict(ds.load("reference", generated))
    sf = from_facelets(rows["superflip"])
    assert sf.eo == (1,) * 12 and sf.ep == tuple(range(12))


def test_committed_datasets_match_generator(generated):
    if not COMMITTED.exists() or not any(COMMITTED.glob("*.txt")):
        pytest.fail("benchmarks/datasets/*.txt missing: run python -m benchmarks.datasets")
    for f in generated.iterdir():
        assert (COMMITTED / f.name).read_bytes() == f.read_bytes(), f.name
