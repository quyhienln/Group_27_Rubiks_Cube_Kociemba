"""Pattern-database builder and heuristic combination (docs/07 search/heuristics.py)."""
from search.heuristics import UNREACHED, bfs_distance_table, max_of


def test_cycle_distances_are_exact():
    n = 10  # Z_10 with moves +1 / -1: distance to 0 is min(k, n - k)
    t = bfs_distance_table(n, [0], 2, lambda x, m: (x + (1 if m == 0 else -1)) % n)
    assert list(t) == [min(k, n - k) for k in range(n)]


def test_multiple_goals():
    t = bfs_distance_table(10, [0, 5], 2, lambda x, m: (x + (1 if m == 0 else -1)) % 10)
    assert t[0] == t[5] == 0 and t[2] == 2 and t[3] == 2


def test_unreachable_entries_are_marked_not_zero():
    t = bfs_distance_table(10, [0], 1, lambda x, m: (x + 2) % 10)  # reaches even values only
    assert all(t[k] == UNREACHED for k in range(1, 10, 2))
    assert UNREACHED != 0 and t[0] == 0


def test_table_type_is_compact():
    assert isinstance(bfs_distance_table(4, [0], 1, lambda x, m: (x + 1) % 4), bytearray)


def test_max_of_takes_pointwise_maximum():
    h = max_of(lambda s: s % 3, lambda s: s // 3)
    assert [h(s) for s in range(9)] == [0, 1, 2, 1, 1, 2, 2, 2, 2]
