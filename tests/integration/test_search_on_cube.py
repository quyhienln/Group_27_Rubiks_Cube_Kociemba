"""docs/08 section 4: IDA* and BFS agree on optimal lengths for shallow cube scrambles; replay."""
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube import problem as pb
from cube.state import SOLVED
from search.ida_star import astar, bfs, ida_star, iddfs

PRUNE = pb.PRUNE_RULES["same-face+opposite-order"]


def is_goal(s):
    return s.is_solved()


def check_all_agree(seq):
    start = mv.apply_sequence(SOLVED, seq)
    ref = bfs(start, pb.successors, is_goal)
    results = [
        ida_star(start, pb.successors, is_goal, pb.misplaced_heuristic, max_depth=len(seq), prune=PRUNE),
        iddfs(start, pb.successors, is_goal, max_depth=len(seq), prune=PRUNE),
        astar(start, pb.successors, is_goal, pb.misplaced_heuristic),
    ]
    for r in [ref] + results:
        assert r.stop_reason == "found"
        assert mv.apply_sequence(start, r.path).is_solved()  # replay verification (C5)
        assert len(r.path) == len(ref.path) <= len(seq)


@given(st.lists(st.integers(0, 17), max_size=3))
@settings(max_examples=25)
def test_agree_on_shallow_scrambles(seq):
    check_all_agree(seq)


@pytest.mark.slow
@given(st.lists(st.integers(0, 17), min_size=4, max_size=5))
@settings(max_examples=6)
def test_agree_on_depth_4_and_5(seq):
    check_all_agree(seq)


def test_cancelling_scramble_is_solved_shorter():
    check_all_agree(mv.parse("R R'"))
    start = mv.apply_sequence(SOLVED, "R U U' R'")
    assert ida_star(start, pb.successors, is_goal, pb.misplaced_heuristic, prune=PRUNE).path == []
