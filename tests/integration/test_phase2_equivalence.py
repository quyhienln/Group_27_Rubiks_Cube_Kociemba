"""The specialized Phase 2 search (M5) must return exactly what the generic IDA* returns on the
same coordinate problem: same solutions, same move order, same `None` cases."""
import itertools

from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube.problem import PRUNE_RULES
from cube.state import SOLVED
from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES
from kociemba.phase1 import phase1_solutions
from kociemba.phase2 import phase2_solve
from kociemba.pruning_tables import h2c
from search.ida_star import SearchResult, ida_star


def generic_phase2(state, tables, max_length):
    """The M4 implementation, kept here as the reference oracle."""
    tc, te, ts = tables.move["corners"], tables.move["ud_edges"], tables.move["slice_sorted"]

    def successors(c):
        a, b, s = c
        for k, m in enumerate(PHASE2_MOVES):
            yield m, (tc[a * 10 + k], te[b * 10 + k], ts[s * 10 + k])

    start = (co.corners(state), co.ud_edges(state), co.slice_sorted(state))
    r = ida_star(start, successors, lambda c: c == (0, 0, 0), lambda c: h2c(tables, *c),
                 max_depth=max_length, prune=PRUNE_RULES["same-face+opposite-order"])
    return r.path, r.nodes


@given(st.lists(st.sampled_from(PHASE2_MOVES), max_size=20), st.integers(0, 18))
@settings(max_examples=60)
def test_same_result_and_node_count_as_generic(tables, seq, bound):
    s = mv.apply_sequence(SOLVED, seq)
    stats = SearchResult()
    path, nodes = generic_phase2(s, tables, bound)
    assert phase2_solve(s, tables, bound, stats) == path
    assert stats.nodes == nodes


def test_same_result_on_real_phase2_starts(tables):
    for seed in range(4):
        s = mv.random_state(300 + seed)
        for p1 in itertools.islice(phase1_solutions(s, tables), 3):
            g1 = mv.apply_sequence(s, p1)
            assert phase2_solve(g1, tables, 18) == generic_phase2(g1, tables, 18)[0]


def test_should_stop_reason_is_reported(tables):
    stats = SearchResult()
    s = mv.apply_sequence(SOLVED, "U R2 D' F2 L2 U B2 D2 R2 U'")
    assert phase2_solve(s, tables, 18, stats, should_stop=lambda: "time") is None
    assert stats.stop_reason == "time"
