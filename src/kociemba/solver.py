"""The integrated Two-Phase solver (docs/05 §4, docs/07 solver.py).

Terminology (docs/05): every returned solution is *valid* (replayed before returning); it is
*short* if it reaches the target or is the best found within the limits; it is *optimal* only
when `proven_optimal` is True, i.e. the candidate loop ran to exhaustion.
"""
import dataclasses
import time

from cube.moves import apply_sequence, format_moves, simplify
from kociemba.phase1 import phase1_solutions
from kociemba.phase2 import phase2_solve
from kociemba.tables import load_tables
from search.ida_star import SearchResult

MAX_PHASE1 = 12   # docs/05: every state reaches G1 within 12 moves
MAX_PHASE2 = 18   # docs/05: every G1 state is solved within 18 G1 moves

_tables = None


class SolverError(RuntimeError):
    """An internal inconsistency (a bug): e.g. a computed solution failed its replay check."""


@dataclasses.dataclass
class SolveResult:
    moves: list
    text: str
    length: int                 # HTM
    phase1_length: int
    phase2_length: int
    candidates: int             # Phase 1 solutions passed to Phase 2
    nodes_phase1: int
    nodes_phase2: int
    stop_reason: str            # target | time | nodes | exhausted
    proven_optimal: bool
    table_seconds: float        # table build/load time, reported apart from solve time
    solve_seconds: float

    def as_dict(self):
        return dataclasses.asdict(self)


def get_tables():
    global _tables
    if _tables is None:
        _tables = load_tables()
    return _tables


def solve(state, tables=None, target_length=None, time_budget=None, node_budget=None):
    """Return a SolveResult for `state` (a CubeState).

    target_length: stop as soon as a solution of at most this many moves is found.
    time_budget (seconds) / node_budget: limits that apply once a first solution exists; the
        first solution (at most 12 + 18 moves) is always completed so a valid answer is returned.
    With no target and no limits the search runs to exhaustion and the result is optimal.
    """
    state.validate()  # reject illegal cubes before touching any table
    if tables is None:
        tables = get_tables()
    t0 = time.perf_counter()
    deadline = None if time_budget is None else t0 + time_budget

    best, best_p1, candidates = None, 0, 0
    nodes1, nodes2 = SearchResult(), [0]

    def should_stop():  # limits only bind once a valid solution is in hand
        if best is None:
            return None
        if deadline is not None and time.perf_counter() >= deadline:
            return "time"
        if node_budget is not None and nodes1.nodes + nodes2[0] >= node_budget:
            return "nodes"
        return None

    # Only candidates shorter than the best solution can improve it, so the depth limit shrinks.
    def depth_limit():
        return MAX_PHASE1 if best is None else len(best) - 1

    stop = "exhausted"
    for p1 in phase1_solutions(state, tables, depth_limit, nodes1, should_stop):
        d1 = len(p1)
        if best is not None and d1 >= len(best):
            break
        candidates += 1
        s2 = SearchResult()
        bound = MAX_PHASE2 if best is None else len(best) - d1 - 1
        p2 = phase2_solve(apply_sequence(state, p1), tables, bound, s2, should_stop)
        nodes2[0] += s2.nodes
        if p2 is not None:
            # Merging at the junction (e.g. Phase 1 ends in R, Phase 2 starts with R2) never
            # shortens below d1, because quarter turns cannot cancel against half turns.
            best, best_p1 = simplify(p1 + p2), d1
            if target_length is not None and len(best) <= target_length:
                stop = "target"
                break
        stop = should_stop() or "exhausted"
        if stop != "exhausted":
            break
    else:
        if nodes1.stop_reason in ("time", "nodes"):  # Phase 1 itself was interrupted
            stop = nodes1.stop_reason

    if best is None:
        raise SolverError("no solution found; the Phase 1/2 bounds were violated (bug)")
    if not apply_sequence(state, best).is_solved():
        raise SolverError(f"replay check failed for solution {format_moves(best)!r}")
    return SolveResult(
        moves=best, text=format_moves(best), length=len(best), phase1_length=best_p1,
        phase2_length=len(best) - best_p1, candidates=candidates, nodes_phase1=nodes1.nodes,
        nodes_phase2=nodes2[0], stop_reason=stop,
        proven_optimal=stop == "exhausted" or not best,  # an empty solution cannot be beaten
        table_seconds=getattr(tables, "seconds", 0.0), solve_seconds=time.perf_counter() - t0)
