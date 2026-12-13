"""The M2 experiment harness (X1, X2) and environment metadata (design/09)."""
from hypothesis import given
from hypothesis import strategies as st

from benchmarks.environment import collect
from cube import moves as mv
from cube.state import SOLVED
from experiments import search_experiments as sx


def test_tree_level_counts_per_rule():
    assert sx.level_counts("none", 3) == [1, 18, 324, 5832]
    assert sx.level_counts("same-face", 3) == [1, 18, 270, 270 * 15]
    assert sx.level_counts("same-face+opposite-order", 2) == [1, 18, 243]


def test_orientation_pdb_zero_at_solved_and_positive_after_r():
    h = sx.orientation_pdb_heuristic()
    assert h(SOLVED) == 0 and h(mv.apply_sequence(SOLVED, "R")) == 1


@given(st.lists(st.integers(0, 17), max_size=15), st.integers(0, 17))
def test_orientation_pdb_admissible_and_consistent(seq, m):
    h = sx.orientation_pdb_heuristic()
    s = mv.apply_sequence(SOLVED, seq)
    assert h(s) <= len(seq)
    assert abs(h(s) - h(mv.apply_move(s, m))) <= 1


def test_x1_records_are_replay_verified():
    rows = sx.run_x1(depths=[2], per_depth=2, node_budget=10_000)
    assert {r["algorithm"] for r in rows} == set(sx.ALGORITHMS)
    for r in rows:
        assert r["stop_reason"] == "found" and r["replay_ok"] and r["length"] <= 2
        assert r["nodes"] >= 0 and r["seconds"] >= 0


def test_environment_metadata_fields():
    env = collect()
    for key in ("cpu", "cores", "ram_gb", "os", "python", "git_sha", "git_clean"):
        assert key in env
