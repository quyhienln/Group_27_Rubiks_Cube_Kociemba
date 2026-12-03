"""docs/08 section 5 (Phase 2): G1-only moves, optimal within G1, parity relation, G1 guard."""
import itertools

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube import problem as pb
from cube.state import SOLVED
from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES
from kociemba.phase1 import phase1_solutions
from kociemba.phase2 import phase2_solve
from search.ida_star import SearchResult, bfs

G1_MOVES = st.lists(st.sampled_from(PHASE2_MOVES), max_size=12)


def g1_successors(state):
    for m in PHASE2_MOVES:
        yield m, mv.apply_move(state, m)


@given(G1_MOVES)
@settings(max_examples=25)
def test_solution_replays_and_uses_only_phase2_moves(tables, seq):
    s = mv.apply_sequence(SOLVED, seq)
    sol = phase2_solve(s, tables, max_length=18)
    assert sol is not None and mv.apply_sequence(s, sol).is_solved()
    assert set(sol) <= set(PHASE2_MOVES)
    assert len(sol) <= len(seq)  # the inverse of the scramble is a solution


@given(st.lists(st.sampled_from(PHASE2_MOVES), max_size=4))
@settings(max_examples=25)
def test_optimal_within_g1(tables, seq):
    s = mv.apply_sequence(SOLVED, seq)
    ref = bfs(s, g1_successors, lambda x: x.is_solved())
    assert len(phase2_solve(s, tables, max_length=18)) == len(ref.path)


def test_solved_state_needs_no_moves(tables):
    assert phase2_solve(SOLVED, tables, max_length=0) == []


def test_returns_none_when_bound_too_small(tables):
    s = mv.apply_sequence(SOLVED, "U R2 D' F2 L2 U")
    optimum = len(bfs(s, g1_successors, lambda x: x.is_solved()).path)  # independent oracle
    assert optimum >= 1
    assert phase2_solve(s, tables, max_length=optimum - 1) is None
    assert len(phase2_solve(s, tables, max_length=optimum)) == optimum


def test_rejects_states_outside_g1(tables):
    with pytest.raises(co.NotInG1Error):
        phase2_solve(mv.apply_sequence(SOLVED, "R"), tables, max_length=18)


def test_statistics_are_observable(tables):
    stats = SearchResult()
    phase2_solve(mv.apply_sequence(SOLVED, "U R2 D' F2 L2 U"), tables, max_length=18, stats=stats)
    assert stats.nodes > 0 and stats.stop_reason == "found"


@pytest.mark.slow
def test_every_phase2_start_satisfies_the_parity_relation(tables):
    # docs/05 "Parity": parity(corners) = parity(ud_edges) xor parity(slice_sorted) inside G1
    for seed in range(12):
        s = mv.random_state(seed)
        for seq in itertools.islice(phase1_solutions(s, tables), 5):
            g1 = mv.apply_sequence(s, seq)
            assert co.in_g1(g1)
            pc = co.lehmer_parity(co.corners(g1), 8)
            pe = co.lehmer_parity(co.ud_edges(g1), 8)
            ps = co.lehmer_parity(co.slice_sorted(g1), 4)
            assert pc == pe ^ ps
