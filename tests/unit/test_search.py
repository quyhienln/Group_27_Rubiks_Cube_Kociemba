"""Generic search (docs/07 src/search contract) on toy problems with known answers."""
import itertools

import pytest

from search.ida_star import SearchResult, astar, bfs, ida_star, ida_star_all, iddfs

# Toy problem: sort a permutation by swapping adjacent items (move k swaps k and k+1).
# Optimal solution length = number of inversions (bubble-sort distance).


def succ(p):
    for k in range(len(p) - 1):
        q = list(p)
        q[k], q[k + 1] = q[k + 1], q[k]
        yield k, tuple(q)


def goal(p):
    return list(p) == sorted(p)


def inversions(p):
    return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p)))


def h_misplaced(p):  # one swap fixes at most 2 positions: admissible
    return (sum(x != i for i, x in enumerate(p)) + 1) // 2


def replay(p, path):
    for k in path:
        p = dict(succ(p))[k]
    return p


PERMS4 = list(itertools.permutations(range(4)))
SOLVERS = {
    "bfs": lambda p: bfs(p, succ, goal),
    "iddfs": lambda p: iddfs(p, succ, goal, max_depth=10),
    "astar": lambda p: astar(p, succ, goal, h_misplaced),
    "ida": lambda p: ida_star(p, succ, goal, h_misplaced, max_depth=10),
}


@pytest.mark.parametrize("name", SOLVERS)
@pytest.mark.parametrize("p", PERMS4)
def test_optimal_length_and_replay(name, p):
    r = SOLVERS[name](p)
    assert r.stop_reason == "found"
    assert len(r.path) == inversions(p)
    assert goal(replay(p, r.path))


@pytest.mark.parametrize("name", SOLVERS)
def test_start_is_goal_returns_empty_path(name):
    r = SOLVERS[name]((0, 1, 2))
    assert r.path == [] and r.stop_reason == "found"


def test_depth_limit_exhausts():
    r = ida_star((3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=5)  # needs 6
    assert r.path is None and r.stop_reason == "exhausted"
    r = iddfs((3, 2, 1, 0), succ, goal, max_depth=5)
    assert r.path is None and r.stop_reason == "exhausted"
    assert bfs((3, 2, 1, 0), succ, goal, max_depth=5).stop_reason == "exhausted"


@pytest.mark.parametrize("name", SOLVERS)
def test_node_budget_stops_search(name):
    fn = {
        "bfs": lambda: bfs((4, 3, 2, 1, 0), succ, goal, node_budget=5),
        "iddfs": lambda: iddfs((4, 3, 2, 1, 0), succ, goal, max_depth=12, node_budget=5),
        "astar": lambda: astar((4, 3, 2, 1, 0), succ, goal, lambda p: 0, node_budget=5),
        "ida": lambda: ida_star((4, 3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=12, node_budget=5),
    }[name]
    r = fn()
    assert r.path is None and r.stop_reason == "budget" and r.nodes <= 5


def test_prune_hook_is_respected():
    # forbid repeating the same swap twice in a row (it is an immediate undo): still optimal
    r = ida_star((2, 1, 0), succ, goal, lambda p: 0, max_depth=6, prune=lambda prev, k: prev == k)
    assert len(r.path) == 3 and all(a != b for a, b in zip(r.path, r.path[1:]))
    # forbidding swap 0 entirely makes (1, 0, 2) unsolvable
    r = ida_star((1, 0, 2), succ, goal, lambda p: 0, max_depth=6, prune=lambda prev, k: k == 0)
    assert r.path is None


def test_ida_star_statistics():
    r = ida_star((3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=10)
    assert r.bound == 6 and len(r.nodes_per_iteration) == 7
    assert r.nodes == sum(r.nodes_per_iteration) and r.elapsed >= 0
    done = r.nodes_per_iteration[:-1]  # the final iteration stops at the first solution
    assert done == sorted(done) and 0 < r.nodes_per_iteration[-1]


def test_heuristic_reduces_expansions():
    blind = ida_star((3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=10)
    informed = ida_star((3, 2, 1, 0), succ, goal, h_misplaced, max_depth=10)
    assert informed.nodes < blind.nodes


def brute_force_solutions(p, length):
    return sorted(list(path) for path in itertools.product(range(len(p) - 1), repeat=length)
                  if goal(replay(p, path)))


@pytest.mark.parametrize("p", [(1, 0, 2, 3), (2, 0, 1, 3), (3, 1, 2, 0)])
def test_enumerate_yields_every_solution_by_increasing_length(p):
    out = list(ida_star_all(p, succ, goal, h_misplaced, max_depth=inversions(p) + 2))
    lengths = [len(x) for x in out]
    assert lengths == sorted(lengths)
    for d in range(inversions(p), inversions(p) + 3):
        assert sorted(x for x in out if len(x) == d) == brute_force_solutions(p, d)


def test_enumerate_is_lazy():
    gen = ida_star_all((3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=30)
    assert len(next(gen)) == 6  # would take forever if it enumerated depth 30 eagerly


def test_max_depth_may_be_a_callable_that_shrinks_during_enumeration():
    limit = {"d": 10}
    seen = []
    for path in ida_star_all((1, 0, 2, 3), succ, goal, h_misplaced, lambda: limit["d"]):
        seen.append(len(path))
        limit["d"] = 3  # e.g. a better solution of length 4 was found elsewhere
    assert max(seen) <= 3 and seen[0] == 1  # nothing deeper than the lowered limit is searched


def test_deadline_in_the_past_stops_with_time():
    r = ida_star((4, 3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=12, deadline=0.0)
    assert r.path is None and r.stop_reason == "time"


def test_should_stop_hook_ends_search_with_its_reason():
    r = ida_star((4, 3, 2, 1, 0), succ, goal, lambda p: 0, max_depth=12, should_stop=lambda: "nodes")
    assert r.path is None and r.stop_reason == "nodes"


def test_should_stop_is_polled_dynamically_and_works_for_enumeration():
    state = {"stop": False}
    stats = SearchResult()
    # reversing 5 items has 768 optimal solutions of length 10 (reduced words of the longest
    # element of S5); with the exact heuristic they are enumerated quickly when unrestricted.
    gen = ida_star_all((4, 3, 2, 1, 0), succ, goal, inversions, 10, stats=stats,
                       should_stop=lambda: "time" if state["stop"] else None)
    assert len(next(gen)) == 10  # unrestricted until the hook starts answering
    state["stop"] = True
    rest = list(gen)  # the hook is polled every 256 nodes, so a few more may still arrive
    assert stats.stop_reason == "time" and len(rest) < 767


def test_unrestricted_enumeration_finds_all_768_optimal_solutions():
    stats = SearchResult()
    sols = list(ida_star_all((4, 3, 2, 1, 0), succ, goal, inversions, 10, stats=stats))
    assert len(sols) == 768 and stats.stop_reason == "exhausted"


def test_future_deadline_does_not_interfere():
    import time
    r = ida_star((2, 1, 0), succ, goal, lambda p: 0, max_depth=6, deadline=time.perf_counter() + 60)
    assert r.stop_reason == "found" and len(r.path) == 3


def test_states_are_not_mutated():
    start = (2, 0, 1)
    ida_star(start, succ, goal, h_misplaced, max_depth=5)
    assert start == (2, 0, 1)
