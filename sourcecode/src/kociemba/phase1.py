from cube.problem import PRUNE_RULES
from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES
from kociemba.pruning_tables import h1c
from search.ida_star import ida_star_all

_PHASE2_SET = frozenset(PHASE2_MOVES)
_PRUNE = PRUNE_RULES["same-face+opposite-order"]


def phase1_solutions(state, tables, max_depth=12, stats=None, should_stop=None):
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
