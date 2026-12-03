"""Phase 2: solve a G1 state using only the 10 G1 moves (docs/05 §3).

The search runs over (corners, ud_edges, slice_sorted) coordinates with the generic IDA*.
"""
from cube.problem import PRUNE_RULES
from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES
from kociemba.pruning_tables import h2c
from search.ida_star import ida_star

_PRUNE = PRUNE_RULES["same-face+opposite-order"]


def phase2_solve(state, tables, max_length, stats=None, should_stop=None):
    """Shortest solution of `state` (must be in G1) using G1 moves, of at most `max_length`
    moves; None if there is none within the bound (or a node/time limit stopped the search; the
    reason is in `stats.stop_reason` when a SearchResult is passed). Raises NotInG1Error outside G1.
    """
    start = (co.corners(state), co.ud_edges(state), co.slice_sorted(state))
    tc, te, ts = tables.move["corners"], tables.move["ud_edges"], tables.move["slice_sorted"]

    def successors(c):
        a, b, s = c
        for k, m in enumerate(PHASE2_MOVES):
            yield m, (tc[a * 10 + k], te[b * 10 + k], ts[s * 10 + k])

    r = ida_star(start, successors, lambda c: c == (0, 0, 0), lambda c: h2c(tables, *c),
                 max_depth=max_length, prune=_PRUNE, should_stop=should_stop)
    if stats is not None:
        vars(stats).update(vars(r))
    return r.path
