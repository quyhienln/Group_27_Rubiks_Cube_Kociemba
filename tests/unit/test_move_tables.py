"""docs/08 section 3: move-table consistency, inverse round trips, checksums."""
import json

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube.state import SOLVED
from kociemba import coordinates as co
from kociemba import move_tables as mt

G1_SEQ = st.lists(st.sampled_from(mt.PHASE2_MOVES), max_size=30)
PHASE1 = [("twist", co.twist), ("flip", co.flip), ("slice", co.slice_coord)]
PHASE2 = [("corners", co.corners), ("ud_edges", co.ud_edges), ("slice_sorted", co.slice_sorted)]


def test_phase2_move_set():
    assert mv.format_moves(mt.PHASE2_MOVES) == "U U2 U' R2 F2 D D2 D' L2 B2"


@given(st.integers(0, 2**32), st.integers(0, 17))
def test_phase1_tables_match_real_states(tables, seed, m):
    s = mv.random_state(seed)
    t = mv.apply_move(s, m)
    for name, enc in PHASE1:
        assert tables.move[name][enc(s) * 18 + m] == enc(t), name


@given(G1_SEQ, st.integers(0, 9))
def test_phase2_tables_match_real_g1_states(tables, seq, k):
    s = mv.apply_sequence(SOLVED, seq)
    t = mv.apply_move(s, mt.PHASE2_MOVES[k])
    for name, enc in PHASE2:
        assert tables.move[name][enc(s) * 10 + k] == enc(t), name


@pytest.mark.parametrize("name, size, nm", [("twist", 2187, 18), ("flip", 2048, 18), ("slice", 495, 18),
                                            ("corners", 40320, 10), ("ud_edges", 40320, 10),
                                            ("slice_sorted", 24, 10)])
def test_move_then_inverse_returns_every_entry(tables, name, size, nm):
    t = tables.move[name]
    moves = range(18) if nm == 18 else mt.PHASE2_MOVES
    col = {m: k for k, m in enumerate(moves)}
    for k, m in enumerate(moves):
        inv = col[mv.inverse_move(m)]
        assert all(t[t[c * nm + k] * nm + inv] == c for c in range(size)), (name, m)


def test_checksums_recorded_for_every_table():
    recorded = json.loads(mt.CHECKSUM_FILE.read_text(encoding="utf-8"))
    assert set(recorded) == set(mt.TABLE_NAMES)


def test_corrupted_cache_file_is_rebuilt(tmp_path):
    path = tmp_path / "move_slice_sorted.bin"
    first = mt.cached("move_slice_sorted", lambda: mt.build_move_table(
        co.slice_sorted, co.slice_sorted_state, 24, mt.PHASE2_MOVES), tmp_path)
    path.write_bytes(b"garbage")
    again = mt.cached("move_slice_sorted", lambda: mt.build_move_table(
        co.slice_sorted, co.slice_sorted_state, 24, mt.PHASE2_MOVES), tmp_path)
    assert again == first and path.read_bytes() != b"garbage"


def test_builder_disagreeing_with_recorded_checksum_raises(tmp_path):
    with pytest.raises(mt.ChecksumError):
        mt.cached("move_slice_sorted", lambda: mt.build_move_table(
            co.slice_sorted, co.slice_sorted_state, 24, mt.PHASE2_MOVES[::-1]), tmp_path)


@pytest.mark.slow
@settings(max_examples=1)
@given(st.just(None))
def test_full_regeneration_matches_recorded_checksums(tmp_path_factory, _):
    from kociemba.tables import load_tables
    load_tables(tmp_path_factory.mktemp("regen"))  # raises ChecksumError on any mismatch
