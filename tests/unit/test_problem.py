"""Cube search problem glue (successors, redundancy pruning, baseline heuristic; docs/06)."""
import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube import problem as pb
from cube.state import SOLVED


def test_successors_are_the_18_moves():
    s = mv.apply_sequence(SOLVED, "R U")
    out = list(pb.successors(s))
    assert [m for m, _ in out] == list(range(18))
    assert all(t == mv.apply_move(s, m) for m, t in out)


def surviving_pairs(rule):
    return sum(not rule(None, a) and not rule(a, b) for a, b in itertools.product(range(18), repeat=2))


def test_pair_counts_per_rule():
    assert surviving_pairs(pb.PRUNE_RULES["none"]) == 324
    assert surviving_pairs(pb.PRUNE_RULES["same-face"]) == 18 * 15
    assert surviving_pairs(pb.PRUNE_RULES["same-face+opposite-order"]) == 243


def test_opposite_order_keeps_u_d_and_drops_d_u():
    rule = pb.PRUNE_RULES["same-face+opposite-order"]
    U, D = mv.parse("U D")
    assert not rule(U, D) and rule(D, U)
    assert rule(U, mv.parse("U2")[0])


def test_rules_never_prune_at_root():
    for rule in pb.PRUNE_RULES.values():
        assert not any(rule(None, m) for m in range(18))


def test_baseline_heuristic_zero_only_at_solved():
    assert pb.misplaced_heuristic(SOLVED) == 0
    assert pb.misplaced_heuristic(mv.apply_sequence(SOLVED, "U")) == 1


@given(st.lists(st.integers(0, 17), max_size=20))
def test_baseline_heuristic_admissible(seq):
    # a sequence of length n solves its own inverse state, so the true distance is <= n
    assert pb.misplaced_heuristic(mv.apply_sequence(SOLVED, seq)) <= len(seq)


@given(st.lists(st.integers(0, 17), max_size=20), st.integers(0, 17))
def test_baseline_heuristic_consistent(seq, m):
    s = mv.apply_sequence(SOLVED, seq)
    assert abs(pb.misplaced_heuristic(s) - pb.misplaced_heuristic(mv.apply_move(s, m))) <= 1


@pytest.mark.parametrize("text", ["R U R' U'", "F2 B2 U D'"])
def test_baseline_heuristic_is_ceiling_of_quarter(text):
    s = mv.apply_sequence(SOLVED, text)
    bad_c = sum(s.cp[i] != i or s.co[i] != 0 for i in range(8))
    bad_e = sum(s.ep[i] != i or s.eo[i] != 0 for i in range(12))
    assert pb.misplaced_heuristic(s) == max(-(-bad_c // 4), -(-bad_e // 4))
