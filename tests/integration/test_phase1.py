"""docs/08 section 5 (Phase 1): outputs reach G1 on the real cube state; redundancy rule."""
import itertools

from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube import problem as pb
from cube.state import SOLVED
from kociemba.coordinates import in_g1
from kociemba.move_tables import PHASE2_MOVES
from kociemba.phase1 import phase1_solutions
from search.ida_star import bfs


def check_candidates(tables, state, count):
    sols = list(itertools.islice(phase1_solutions(state, tables, max_depth=14), count))
    assert sols, "no phase 1 solution found"
    assert [len(x) for x in sols] == sorted(len(x) for x in sols)
    for seq in sols:
        assert in_g1(mv.apply_sequence(state, seq))  # on the real state, not on coordinates
        assert all(a // 3 != b // 3 for a, b in zip(seq, seq[1:]))
        assert seq == [] or seq[-1] not in PHASE2_MOVES
    return sols


@given(st.integers(0, 2**32))
@settings(max_examples=15)
def test_random_states_reach_g1(tables, seed):
    check_candidates(tables, mv.random_state(seed), 20)


def test_g1_state_yields_empty_solution_first(tables):
    s = mv.apply_sequence(SOLVED, "U R2 D' F2")
    assert next(phase1_solutions(s, tables)) == []


def test_candidates_are_distinct(tables):
    sols = check_candidates(tables, mv.random_state(11), 200)
    assert len({tuple(x) for x in sols}) == len(sols)


@given(st.lists(st.integers(0, 17), max_size=4))
@settings(max_examples=20)
def test_first_solution_is_shortest_way_into_g1(tables, seq):
    s = mv.apply_sequence(SOLVED, seq)
    first = next(phase1_solutions(s, tables))
    ref = bfs(s, pb.successors, in_g1)
    assert len(first) == len(ref.path)


def test_stats_are_reported(tables):
    from search.ida_star import SearchResult
    stats = SearchResult()
    next(phase1_solutions(mv.random_state(5), tables, stats=stats))
    assert stats.nodes > 0 and stats.bound > 0
