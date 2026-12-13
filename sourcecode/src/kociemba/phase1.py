"""Phase 1: enumerate sequences taking a cube state into G1 (design/05 §2, §4).

The search runs over (twist, flip, slice) coordinates with the generic IDA* from src/search.
"""
from cube.problem import PRUNE_RULES
from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES
from kociemba.pruning_tables import h1c
from search.ida_star import ida_star_all

_PHASE2_SET = frozenset(PHASE2_MOVES)
_PRUNE = PRUNE_RULES["same-face+opposite-order"]


def phase1_solutions(state, tables, max_depth=12, stats=None, should_stop=None):
    """Lazily yield move lists (HTM indices) that take `state` into G1, shortest first, every
    solution of each length before the next length. A sequence whose last move is a Phase 2 move
    is skipped: its prefix already reached G1 (design/05 redundancy rule). `max_depth` may be a
    callable (re-read before each deepening). `stats` is an optional SearchResult that observes
    nodes, bound and stop reason; `should_stop()` may return a reason string to end the search."""
    mtw, mfl, msl = tables.move["twist"], tables.move["flip"], tables.move["slice"]

    def successors(c):
        t, f, s = c
        for m in range(18):
            yield m, (mtw[t * 18 + m], mfl[f * 18 + m], msl[s * 18 + m])

    start = (co.twist(state), co.flip(state), co.slice_coord(state))
    for seq in ida_star_all(start, successors, lambda c: c == (0, 0, 0), lambda c: h1c(tables, *c),
                            max_depth, prune=_PRUNE, stats=stats, should_stop=should_stop):
        if seq and seq[-1] in _PHASE2_SET:
            continue
        yield seq
