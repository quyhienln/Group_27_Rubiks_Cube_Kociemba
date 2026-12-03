"""docs/08 section 5: replay on every solve, illegal input rejected first, report consistency."""
import dataclasses

import pytest

from cube import moves as mv
from cube.state import SOLVED, CubeState
from cube.validation import InvalidCubeError
from kociemba import solver
from kociemba.solver import SolverError, solve
from search.ida_star import bfs
from cube import problem as pb

SUPERFLIP = CubeState(tuple(range(8)), (0,) * 8, tuple(range(12)), (1,) * 12)


def check(state, r):
    assert mv.apply_sequence(state, r.moves).is_solved()  # replay verification (C5)
    assert r.length == len(r.moves) == r.phase1_length + r.phase2_length
    assert r.text == mv.format_moves(r.moves)
    assert r.stop_reason in ("target", "time", "nodes", "exhausted")
    assert r.table_seconds >= 0 and r.solve_seconds >= 0


def test_solved_cube_has_empty_proven_optimal_solution(tables):
    r = solve(SOLVED, tables)
    assert r.moves == [] and r.length == 0 and r.proven_optimal and r.stop_reason == "exhausted"
    check(SOLVED, r)


@pytest.mark.parametrize("seed", range(5))
def test_random_states_are_solved_and_replayed(tables, seed):
    s = mv.random_state(seed)
    r = solve(s, tables, target_length=26, time_budget=20)
    check(s, r)
    assert r.length <= 30  # docs/05: first solution <= 12 + 18, and we only ever improve on it


def test_first_solution_is_within_the_12_plus_18_bound(tables):
    s = mv.random_state(99)
    r = solve(s, tables, target_length=100)  # accept the first solution found
    assert r.stop_reason == "target" and r.candidates == 1
    assert r.phase1_length <= 12 and r.phase2_length <= 18
    check(s, r)


@pytest.mark.parametrize("scramble", ["R", "R U", "R U F", "R U F' L2", "U2 R' D2 F"])
def test_exhaustive_search_matches_bfs_optimum_and_claims_optimality(tables, scramble):
    s = mv.apply_sequence(SOLVED, scramble)
    r = solve(s, tables)
    ref = bfs(s, pb.successors, lambda x: x.is_solved())
    assert r.proven_optimal and r.stop_reason == "exhausted" and r.length == len(ref.path)
    check(s, r)


def test_solutions_never_contain_cancelling_moves(tables):
    r = solve(mv.apply_sequence(SOLVED, "R"), tables, target_length=100)
    assert r.text == "R'" and r.length == 1  # not the equivalent "R R2" found as a first candidate
    for seed in range(6):
        r = solve(mv.random_state(seed), tables, target_length=100)
        assert mv.simplify(r.moves) == r.moves
        check(mv.random_state(seed), r)


def test_target_is_inclusive(tables):
    s = mv.random_state(17)
    first = solve(s, tables, target_length=100)
    again = solve(s, tables, target_length=first.length)  # exactly met: stop immediately
    assert again.stop_reason == "target" and again.candidates == 1 and again.moves == first.moves


def test_optimality_is_not_claimed_when_a_limit_stops_the_search(tables):
    r = solve(mv.random_state(3), tables, target_length=100)
    assert not r.proven_optimal


def test_time_budget_stops_after_a_valid_first_solution(tables):
    s = mv.random_state(8)
    r = solve(s, tables, time_budget=0.0)
    assert r.stop_reason == "time" and not r.proven_optimal
    check(s, r)


def test_node_budget_stops_after_a_valid_first_solution(tables):
    s = mv.random_state(9)
    r = solve(s, tables, node_budget=1)
    assert r.stop_reason == "nodes"
    check(s, r)


def test_longer_search_never_returns_a_longer_solution(tables):
    s = mv.random_state(21)
    first = solve(s, tables, target_length=100)
    better = solve(s, tables, time_budget=3)
    assert better.length <= first.length
    check(s, better)


def test_superflip_is_solved(tables):
    r = solve(SUPERFLIP, tables, target_length=26, time_budget=30)
    check(SUPERFLIP, r)


def test_illegal_states_are_rejected_before_any_search():
    twisted = CubeState(SOLVED.cp, (1,) + (0,) * 7, SOLVED.ep, SOLVED.eo)
    with pytest.raises(InvalidCubeError) as info:
        solve(twisted, tables=object())  # a real search would touch `tables` and fail differently
    assert info.value.code == "V3"
    swapped = CubeState((1, 0) + SOLVED.cp[2:], SOLVED.co, SOLVED.ep, SOLVED.eo)
    with pytest.raises(InvalidCubeError) as info:
        solve(swapped, tables=object())
    assert info.value.code == "V5"


def test_a_failed_replay_raises_instead_of_returning(tables, monkeypatch):
    monkeypatch.setattr(solver, "phase2_solve", lambda *a, **k: [0])  # a wrong "solution"
    with pytest.raises(SolverError):
        solve(mv.random_state(4), tables)


def test_report_is_serialisable(tables):
    r = solve(mv.apply_sequence(SOLVED, "R U"), tables)
    d = r.as_dict()
    assert d["text"] == r.text and d["length"] == r.length
    assert set(d) == {f.name for f in dataclasses.fields(r)}
