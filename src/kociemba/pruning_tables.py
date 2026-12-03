"""Pruning tables: exact BFS distances in projected coordinate spaces (docs/05).

Each entry is a lower bound on the moves needed for the full problem, because a solution of the
full problem solves every projection; hence each table is admissible and consistent, and so is
their maximum (docs/06). Index of a two-coordinate table: `first * size_second + second`.
"""
from kociemba import coordinates as co
from search.heuristics import bfs_distance_table

N_SLICE = co.N_SLICE
N_SLICE_SORTED = co.N_SLICE_SORTED

# name -> (first coordinate size, second coordinate size, first move table, second move table, #moves)
SPECS = {
    "twist_slice": (co.N_TWIST, co.N_SLICE, "twist", "slice", 18),
    "flip_slice": (co.N_FLIP, co.N_SLICE, "flip", "slice", 18),
    "corners_slice_sorted": (co.N_CORNERS, co.N_SLICE_SORTED, "corners", "slice_sorted", 10),
    "ud_edges_slice_sorted": (co.N_UD_EDGES, co.N_SLICE_SORTED, "ud_edges", "slice_sorted", 10),
}


def build_prune(name, move):
    n_a, n_b, key_a, key_b, nm = SPECS[name]
    ta, tb = move[key_a], move[key_b]

    def step(idx, m):
        a, b = divmod(idx, n_b)
        return ta[a * nm + m] * n_b + tb[b * nm + m]

    return bfs_distance_table(n_a * n_b, [0], nm, step)


def h1c(tables, t, f, s):
    """Phase 1 heuristic from coordinates: max of the two projected distances to G1."""
    p = tables.prune
    return max(p["twist_slice"][t * N_SLICE + s], p["flip_slice"][f * N_SLICE + s])


def h1(tables, state):
    return h1c(tables, co.twist(state), co.flip(state), co.slice_coord(state))


def h2c(tables, c, e, s):
    p = tables.prune
    return max(p["corners_slice_sorted"][c * N_SLICE_SORTED + s],
               p["ud_edges_slice_sorted"][e * N_SLICE_SORTED + s])


def h2(tables, state):
    return h2c(tables, co.corners(state), co.ud_edges(state), co.slice_sorted(state))
