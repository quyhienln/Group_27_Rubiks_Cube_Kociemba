"""Generic heuristic helpers: pattern-database construction and max-combination (docs/06)."""

UNREACHED = 255  # never 0: an unreached entry must not read as "at goal"


def bfs_distance_table(size, goals, n_moves, move_fn):
    """Exact distances from `goals` over states 0..size-1, where move_fn(state, m) -> state.

    The distance *to* the goal equals the distance *from* it when the move set is closed under
    inverses (true for every cube move set used here). Distances above 254 are not supported.
    """
    table = bytearray([UNREACHED]) * size
    frontier = list(goals)
    for g in frontier:
        table[g] = 0
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        for s in frontier:
            for m in range(n_moves):
                t = move_fn(s, m)
                if table[t] == UNREACHED:
                    table[t] = depth
                    nxt.append(t)
        frontier = nxt
    return table


def max_of(*heuristics):
    """Pointwise maximum; admissible if every component is admissible."""
    return lambda s: max(h(s) for h in heuristics)
