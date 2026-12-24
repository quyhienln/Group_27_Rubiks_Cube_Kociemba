UNREACHED = 255


def bfs_distance_table(size, goals, n_moves, move_fn):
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
    return lambda s: max(h(s) for h in heuristics)
