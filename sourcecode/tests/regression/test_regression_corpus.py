"""design/08 section 7: fixed inputs solved and replay-verified on every run.

Fast tier: the `reference` dataset (superflip, checkerboard, six-spot, t-perm, solved).
Slow tier: 30 `random-move-25` scrambles and 200 `random-state` states (items 200..399, disjoint
from the benchmark and M5 subsets), each solved with target 24 and replay-verified.
"""
import pytest

from benchmarks import datasets
from cube.facelets import from_facelets
from cube.moves import apply_sequence, simplify
from cube.state import SOLVED
from kociemba.solver import solve


def check(state, r):
    assert apply_sequence(state, r.text).is_solved()
    assert r.length == r.phase1_length + r.phase2_length == len(r.moves)
    assert simplify(r.moves) == r.moves
    assert r.length <= 30


@pytest.mark.parametrize("item_id, facelets", datasets.load("reference"))
def test_reference_positions(tables, item_id, facelets):
    s = from_facelets(facelets)
    r = solve(s, tables, target_length=24, time_budget=10)
    check(s, r)
    if item_id == "solved":
        assert r.length == 0 and r.proven_optimal


@pytest.mark.slow
@pytest.mark.parametrize("item_id, text", datasets.load("random-move-25")[:30])
def test_random_move_25(tables, item_id, text):
    s = apply_sequence(SOLVED, text)
    check(s, solve(s, tables, target_length=24, time_budget=10))


@pytest.mark.slow
@pytest.mark.parametrize("item_id, facelets", datasets.load("random-state")[200:400])
def test_random_states(tables, item_id, facelets):
    s = from_facelets(facelets)
    check(s, solve(s, tables, target_length=24, time_budget=10))
