"""docs/08 section 4: pruning-table correctness, admissibility, consistency."""
import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube.state import SOLVED
from kociemba import pruning_tables as pt
from search.heuristics import UNREACHED

TABLES = [("twist_slice", 1_082_565, 12), ("flip_slice", 1_013_760, 12),
          ("corners_slice_sorted", 967_680, 18), ("ud_edges_slice_sorted", 967_680, 18)]


@pytest.mark.parametrize("name, size, bound", TABLES)
def test_size_goal_and_reachability(tables, name, size, bound):
    t = tables.prune[name]
    assert len(t) == size and t[0] == 0
    assert UNREACHED not in t  # every projected state is reachable
    assert t.count(0) == 1 and max(t) <= bound  # Kociemba's 12 / 18 bounds hold per projection


@given(st.integers(0, 2**32), st.integers(0, 17))
def test_phase1_heuristic_consistent(tables, seed, m):
    s = mv.random_state(seed)
    assert abs(pt.h1(tables, s) - pt.h1(tables, mv.apply_move(s, m))) <= 1


@given(st.lists(st.integers(0, 17), max_size=12))
def test_phase1_heuristic_admissible(tables, seq):
    # applying the inverse sequence reaches solved (in G1), so the G1 distance is <= len(seq)
    assert pt.h1(tables, mv.apply_sequence(SOLVED, seq)) <= len(seq)


G1 = st.lists(st.sampled_from(mv.parse("U U2 U' D D2 D' R2 L2 F2 B2")), max_size=25)


@given(G1, st.sampled_from(mv.parse("U U2 U' D D2 D' R2 L2 F2 B2")))
def test_phase2_heuristic_admissible_and_consistent(tables, seq, m):
    s = mv.apply_sequence(SOLVED, seq)
    assert pt.h2(tables, s) <= len(seq)
    assert abs(pt.h2(tables, s) - pt.h2(tables, mv.apply_move(s, m))) <= 1
