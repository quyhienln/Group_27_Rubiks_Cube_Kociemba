"""Phase 1 and Phase 2 coordinates (docs/05, rankings fixed by ADR-0004). Solved is 0 everywhere.

Each coordinate has `x(state) -> int` and `x_state(int) -> CubeState`, a representative whose
other fields are solved. Phase 2 coordinates are only defined inside G1 and refuse other states.
"""
from math import comb

from cube.state import SOLVED, CubeState

N_TWIST, N_FLIP, N_SLICE = 3**7, 2**11, comb(12, 4)
N_CORNERS, N_UD_EDGES, N_SLICE_SORTED = 40320, 40320, 24


class NotInG1Error(ValueError):
    """A Phase 2 coordinate was requested for a state outside G1."""


def in_g1(s):
    """G1 = all orientations solved and the four slice edges (cubies 8..11) inside the slice."""
    return not any(s.co) and not any(s.eo) and all(e >= 8 for e in s.ep[8:])


# --- Phase 1 -------------------------------------------------------------------------------

def twist(s):
    x = 0
    for o in s.co[:7]:
        x = 3 * x + o
    return x


def twist_state(x):
    co = [0] * 8
    for i in range(6, -1, -1):
        co[i] = x % 3
        x //= 3
    co[7] = -sum(co[:7]) % 3
    return CubeState(SOLVED.cp, tuple(co), SOLVED.ep, SOLVED.eo)


def flip(s):
    x = 0
    for o in s.eo[:11]:
        x = 2 * x + o
    return x


def flip_state(x):
    eo = [0] * 12
    for i in range(10, -1, -1):
        eo[i] = x % 2
        x //= 2
    eo[11] = sum(eo[:11]) % 2
    return CubeState(SOLVED.cp, SOLVED.co, SOLVED.ep, tuple(eo))


def slice_coord(s):
    cs = sorted(11 - p for p, e in enumerate(s.ep) if e >= 8)
    return sum(comb(c, k + 1) for k, c in enumerate(cs))


def slice_state(x):
    positions = []
    for k in (3, 2, 1, 0):
        c = k  # comb(c, k + 1) = 0 for c <= k
        while comb(c + 1, k + 1) <= x:
            c += 1
        x -= comb(c, k + 1)
        positions.append(11 - c)
    slots = set(positions)
    slice_edges, others = iter(range(8, 12)), iter(range(8))
    ep = tuple(next(slice_edges) if p in slots else next(others) for p in range(12))
    return CubeState(SOLVED.cp, SOLVED.co, ep, SOLVED.eo)


# --- Lehmer ranking (ADR-0004) -------------------------------------------------------------

def lehmer_rank(p):
    n, r = len(p), 0
    for i in range(n):
        r = r * (n - i) + sum(p[j] < p[i] for j in range(i + 1, n))
    return r


def _digits(rank, n):
    d = [0] * n
    for i in range(n - 1, -1, -1):
        d[i] = rank % (n - i)
        rank //= n - i
    return d


def lehmer_unrank(rank, n):
    avail, out = list(range(n)), []
    for d in _digits(rank, n):
        out.append(avail.pop(d))
    return out


def lehmer_parity(rank, n):
    return sum(_digits(rank, n)) % 2


# --- Phase 2 (G1 only) ---------------------------------------------------------------------

def _require_g1(s):
    if not in_g1(s):
        raise NotInG1Error("Phase 2 coordinates are only defined for states in G1")


def corners(s):
    _require_g1(s)
    return lehmer_rank(s.cp)


def corners_state(x):
    return CubeState(tuple(lehmer_unrank(x, 8)), SOLVED.co, SOLVED.ep, SOLVED.eo)


def ud_edges(s):
    _require_g1(s)
    return lehmer_rank(s.ep[:8])


def ud_edges_state(x):
    ep = tuple(lehmer_unrank(x, 8)) + (8, 9, 10, 11)
    return CubeState(SOLVED.cp, SOLVED.co, ep, SOLVED.eo)


def slice_sorted(s):
    _require_g1(s)
    return lehmer_rank([e - 8 for e in s.ep[8:]])


def slice_sorted_state(x):
    ep = tuple(range(8)) + tuple(8 + d for d in lehmer_unrank(x, 4))
    return CubeState(SOLVED.cp, SOLVED.co, ep, SOLVED.eo)
