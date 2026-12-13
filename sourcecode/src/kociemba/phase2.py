"""Phase 2: solve a G1 state using only the 10 G1 moves (design/05 §3).

IDA* over (corners, ud_edges, slice_sorted) coordinates. Since M5 this is a specialized search
(plain recursion, flat table lookups, precomputed move lists) instead of the generic generator
based IDA* in src/search: same algorithm, same move order, same pruning rule, so it returns
exactly the same solutions (tests/integration/test_phase2_equivalence.py) with less overhead
(experiments/reports/2026-12-03-M5-phase2-specialization.md).
"""
import time

from kociemba import coordinates as co
from kociemba.move_tables import PHASE2_MOVES

_FOUND = -1
_INF = 1 << 30


def _allowed(prev_face):
    """(column, move, face) triples allowed after a move on prev_face: no same-face repeat and
    opposite faces only in U-D, R-L, F-B order (cube.problem 'same-face+opposite-order')."""
    out = []
    for k, m in enumerate(PHASE2_MOVES):
        f = m // 3
        if prev_face is not None and (f == prev_face or prev_face - f == 3):
            continue
        out.append((k, m, f))
    return tuple(out)


_ALLOWED = {f: _allowed(f) for f in (None, 0, 1, 2, 3, 4, 5)}


class _Stop(Exception):
    pass


def phase2_solve(state, tables, max_length, stats=None, should_stop=None):
    """Shortest solution of `state` (must be in G1) using G1 moves, of at most `max_length`
    moves; None if there is none within the bound or `should_stop()` returned a reason (then
    recorded in `stats.stop_reason` when a SearchResult is passed). Raises NotInG1Error outside G1.
    """
    c0, e0, s0 = co.corners(state), co.ud_edges(state), co.slice_sorted(state)
    tc, te, ts = tables.move["corners"], tables.move["ud_edges"], tables.move["slice_sorted"]
    pc, pe = tables.prune["corners_slice_sorted"], tables.prune["ud_edges_slice_sorted"]
    allowed = _ALLOWED
    nodes = 0
    path = []

    def dfs(c, e, s, g, bound, prev):
        nonlocal nodes
        a, b = pc[c * 24 + s], pe[e * 24 + s]
        f = g + (a if a > b else b)
        if f > bound:
            return f
        if c == 0 and e == 0 and s == 0:
            return _FOUND
        nodes += 1
        if should_stop is not None and (nodes - 1) & 255 == 0:
            reason = should_stop()
            if reason:
                raise _Stop(reason)
        smallest = _INF
        c10, e10, s10 = c * 10, e * 10, s * 10
        for k, m, face in allowed[prev]:
            t = dfs(tc[c10 + k], te[e10 + k], ts[s10 + k], g + 1, bound, face)
            if t == _FOUND:
                path.append(m)
                return _FOUND
            if t < smallest:
                smallest = t
        return smallest

    t0 = time.perf_counter()
    per_iteration, bound, result, reason = [], max(pc[c0 * 24 + s0], pe[e0 * 24 + s0]), None, "exhausted"
    try:
        while bound <= max_length:
            before = nodes
            t = dfs(c0, e0, s0, 0, bound, None)
            per_iteration.append(nodes - before)
            if t == _FOUND:
                result, reason = path[::-1], "found"
                break
            if t >= _INF:
                break
            bound = t
    except _Stop as stop:
        per_iteration.append(nodes - sum(per_iteration))
        reason = stop.args[0]
    if stats is not None:
        stats.path, stats.nodes, stats.nodes_per_iteration = result, nodes, per_iteration
        stats.bound, stats.stop_reason = min(bound, max_length), reason
        stats.elapsed = time.perf_counter() - t0
    return result
