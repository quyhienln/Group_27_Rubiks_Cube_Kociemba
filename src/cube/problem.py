"""The cube as a search problem (docs/06): successors, redundancy pruning, a baseline heuristic.
Imports nothing from src/search; search code receives these functions as arguments."""
from cube.moves import MOVES


def successors(state):
    for m, mv in enumerate(MOVES):
        yield m, state * mv


def _same_face(prev, m):
    return prev is not None and prev // 3 == m // 3


def _same_face_or_opposite_order(prev, m):
    # opposite faces commute; allow them only in the order U-D, R-L, F-B
    return prev is not None and (prev // 3 == m // 3 or prev // 3 - m // 3 == 3)


PRUNE_RULES = {
    "none": lambda prev, m: False,
    "same-face": _same_face,
    "same-face+opposite-order": _same_face_or_opposite_order,
}


def misplaced_heuristic(s):
    """Admissible and consistent: one move changes at most 4 corners and 4 edges."""
    bad_c = sum(s.cp[i] != i or s.co[i] != 0 for i in range(8))
    bad_e = sum(s.ep[i] != i or s.eo[i] != 0 for i in range(12))
    return max(-(-bad_c // 4), -(-bad_e // 4))
