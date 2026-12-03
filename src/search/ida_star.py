"""Generic BFS, IDDFS, A* and IDA* (docs/06, docs/07). Knows nothing about cubes.

A problem is given as functions:
  successors(state) -> iterable of (move, next_state)   (unit cost per move)
  is_goal(state) -> bool
  h(state) -> int, admissible for the optimality guarantees
  prune(prev_move, move) -> True to skip move after prev_move (prev_move is None at the root)
"""
import heapq
import itertools
import time
from collections import deque
from dataclasses import dataclass, field

INF = float("inf")


@dataclass
class SearchResult:
    path: list | None = None
    nodes: int = 0                      # nodes whose successors were generated
    nodes_per_iteration: list = field(default_factory=list)
    bound: int = 0                      # final depth / f-bound reached
    elapsed: float = 0.0                # seconds
    stop_reason: str = ""               # found | exhausted | budget


class _BudgetExceeded(Exception):
    pass


class _Stop(Exception):
    """Raised by the should_stop hook; carries the stop reason."""


def _stopper(deadline, should_stop):
    """Combine an absolute time.perf_counter() deadline with an optional should_stop() hook,
    which returns a reason string to stop (e.g. "time", "nodes") or None to continue."""
    if deadline is None:
        return should_stop

    def stop():
        if time.perf_counter() > deadline:
            return "time"
        return should_stop() if should_stop is not None else None
    return stop


def _expand(stats, node_budget):
    if node_budget is not None and stats.nodes >= node_budget:
        raise _BudgetExceeded
    stats.nodes += 1


def bfs(start, successors, is_goal, max_depth=None, node_budget=None):
    """Breadth-first graph search; optimal for unit costs. Memory O(states visited)."""
    t0, r = time.perf_counter(), SearchResult()
    parent = {start: None}
    frontier, depth = [start], 0
    try:
        while frontier:
            r.bound = depth
            hit = next((s for s in frontier if is_goal(s)), None)
            if hit is not None:
                path = []
                while parent[hit] is not None:
                    hit, move = parent[hit]
                    path.append(move)
                r.path, r.stop_reason = path[::-1], "found"
                break
            if max_depth is not None and depth >= max_depth:
                r.stop_reason = "exhausted"
                break
            nxt_frontier, before = [], r.nodes
            for s in frontier:
                _expand(r, node_budget)
                for move, t in successors(s):
                    if t not in parent:
                        parent[t] = (s, move)
                        nxt_frontier.append(t)
            r.nodes_per_iteration.append(r.nodes - before)
            frontier, depth = nxt_frontier, depth + 1
        else:
            r.stop_reason = "exhausted"
    except _BudgetExceeded:
        r.stop_reason = "budget"
    r.elapsed = time.perf_counter() - t0
    return r


def astar(start, successors, is_goal, h, node_budget=None):
    """A* graph search with re-opening; optimal with admissible h. Memory O(states generated)."""
    t0, r = time.perf_counter(), SearchResult()
    tie = itertools.count()
    g = {start: 0}
    parent = {start: None}
    open_heap = [(h(start), next(tie), start)]
    try:
        while open_heap:
            f, _, s = heapq.heappop(open_heap)
            if f - h(s) > g[s]:
                continue  # stale entry
            if is_goal(s):
                path = []
                while parent[s] is not None:
                    s, move = parent[s]
                    path.append(move)
                r.path, r.stop_reason, r.bound = path[::-1], "found", len(path)
                break
            _expand(r, node_budget)
            for move, t in successors(s):
                gt = g[s] + 1
                if gt < g.get(t, INF):
                    g[t], parent[t] = gt, (s, move)
                    heapq.heappush(open_heap, (gt + h(t), next(tie), t))
        else:
            r.stop_reason = "exhausted"
    except _BudgetExceeded:
        r.stop_reason = "budget"
    r.elapsed = time.perf_counter() - t0
    return r


def _dfs(state, g, bound, prev, path, c):
    """Yields solution paths; returns the smallest f that exceeded `bound`."""
    f = g + c["h"](state)
    if f > bound:
        return f
    if c["is_goal"](state) and (not c["all"] or g == bound):
        yield list(path)
        return bound + 1
    _expand(c["stats"], c["budget"])
    if c["stop"] is not None and (c["stats"].nodes - 1) & 255 == 0:  # polled every 256 nodes
        reason = c["stop"]()
        if reason:
            raise _Stop(reason)
    c["iter_nodes"] += 1
    prune, smallest = c["prune"], INF
    for move, nxt in c["successors"](state):
        if prune is not None and prune(prev, move):
            continue
        path.append(move)
        t = yield from _dfs(nxt, g + 1, bound, move, path, c)
        path.pop()
        if t < smallest:
            smallest = t
    return smallest


def _iterate(start, successors, is_goal, h, max_depth, prune, node_budget, enumerate_all, stats,
             stop=None):
    c = dict(successors=successors, is_goal=is_goal, h=h, prune=prune, budget=node_budget,
             all=enumerate_all, stats=stats, iter_nodes=0, stop=stop)
    limit = max_depth if callable(max_depth) else (lambda: max_depth)  # may shrink while running
    bound = h(start)
    t0 = time.perf_counter()
    try:
        while bound <= limit():
            stats.bound, c["iter_nodes"] = bound, 0
            try:
                t = yield from _dfs(start, 0, bound, None, [], c)
            finally:  # also records the final iteration when the consumer stops early
                stats.nodes_per_iteration.append(c["iter_nodes"])
            if t == INF:
                break
            bound = t
        stats.stop_reason = stats.stop_reason or "exhausted"
    except _BudgetExceeded:
        stats.stop_reason = "budget"
    except _Stop as stop_signal:
        stats.stop_reason = stop_signal.args[0]
    finally:
        stats.elapsed = time.perf_counter() - t0


def ida_star(start, successors, is_goal, h, max_depth=50, prune=None, node_budget=None, deadline=None,
             should_stop=None):
    """First solution found by IDA*; optimal for the move set when h is admissible.
    `deadline` is an absolute time.perf_counter() value (stop_reason "time" past it);
    `should_stop()` may return a reason string to stop early (polled every 256 nodes)."""
    r = SearchResult()
    gen = _iterate(start, successors, is_goal, h, max_depth, prune, node_budget, False, r,
                   _stopper(deadline, should_stop))
    for path in gen:
        r.path, r.stop_reason = path, "found"
        gen.close()
        break
    return r


def iddfs(start, successors, is_goal, max_depth=50, prune=None, node_budget=None, deadline=None,
          should_stop=None):
    """Iterative-deepening DFS: IDA* with h = 0."""
    return ida_star(start, successors, is_goal, lambda s: 0, max_depth, prune, node_budget, deadline,
                    should_stop)


def ida_star_all(start, successors, is_goal, h, max_depth, prune=None, node_budget=None, stats=None,
                 deadline=None, should_stop=None):
    """Lazily yield every solution of length d for d = h(start), ... max_depth (in that order).
    `max_depth` may be a callable, re-read before each deepening (it may shrink while running).
    Pass a SearchResult as `stats` to observe node counts and the stop reason."""
    return _iterate(start, successors, is_goal, h, max_depth, prune, node_budget, True,
                    stats if stats is not None else SearchResult(), _stopper(deadline, should_stop))
