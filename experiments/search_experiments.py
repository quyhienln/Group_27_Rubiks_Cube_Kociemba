"""Experiments X1 (algorithms vs depth) and X2 (redundancy pruning), docs/09.
Run: python -m experiments.search_experiments  (raw JSON goes to experiments/tmp/, ignored by Git)"""
import functools
import json
import pathlib
import statistics

from benchmarks import datasets
from benchmarks.environment import as_markdown, collect
from cube import moves as mv
from cube import problem as pb
from cube.state import SOLVED
from search.heuristics import bfs_distance_table, max_of
from search.ida_star import astar, bfs, ida_star, iddfs

PRUNE = pb.PRUNE_RULES["same-face+opposite-order"]


def _goal(s):
    return s.is_solved()


@functools.cache
def _orientation_tables():
    def twist_move(x, m):
        co = []
        for _ in range(7):
            co.append(x % 3)
            x //= 3
        co = co[::-1]
        co.append(-sum(co) % 3)
        M = mv.MOVES[m]
        new = [(co[M.cp[i]] + M.co[i]) % 3 for i in range(8)]
        return functools.reduce(lambda a, b: 3 * a + b, new[:7], 0)

    def flip_move(x, m):
        eo = [(x >> (10 - i)) & 1 for i in range(11)]
        eo.append(sum(eo) % 2)
        M = mv.MOVES[m]
        new = [(eo[M.ep[i]] + M.eo[i]) % 2 for i in range(12)]
        return functools.reduce(lambda a, b: 2 * a + b, new[:11], 0)

    return bfs_distance_table(2187, [0], 18, twist_move), bfs_distance_table(2048, [0], 18, flip_move)


def orientation_pdb_heuristic():
    """max(corner-twist PDB, edge-flip PDB): exact projected distances, hence admissible."""
    tw, fl = _orientation_tables()
    return lambda s: max(tw[functools.reduce(lambda a, b: 3 * a + b, s.co[:7], 0)],
                         fl[functools.reduce(lambda a, b: 2 * a + b, s.eo[:11], 0)])


def level_counts(rule, depth):
    """Number of move sequences of each length 0..depth that survive `rule` (measured by search)."""
    r = iddfs(SOLVED, pb.successors, lambda s: False, max_depth=depth, prune=pb.PRUNE_RULES[rule])
    cum = r.nodes_per_iteration  # cum[b] = nodes with g <= b
    return [cum[0]] + [cum[k] - cum[k - 1] for k in range(1, len(cum))]


def _algorithms():
    h_pdb = max_of(pb.misplaced_heuristic, orientation_pdb_heuristic())
    return {
        "BFS": lambda s, b: bfs(s, pb.successors, _goal, node_budget=b),
        "IDDFS": lambda s, b: iddfs(s, pb.successors, _goal, max_depth=20, prune=PRUNE, node_budget=b),
        "A*-pdb": lambda s, b: astar(s, pb.successors, _goal, h_pdb, node_budget=b),
        "IDA*-misplaced": lambda s, b: ida_star(s, pb.successors, _goal, pb.misplaced_heuristic,
                                                max_depth=20, prune=PRUNE, node_budget=b),
        "IDA*-pdb": lambda s, b: ida_star(s, pb.successors, _goal, h_pdb, max_depth=20, prune=PRUNE,
                                          node_budget=b),
    }


ALGORITHMS = list(_algorithms())


def run_x1(depths, per_depth, node_budget):
    algos, rows = _algorithms(), []
    for d in depths:
        for item_id, text in datasets.load(f"shallow-d{d}")[:per_depth]:
            start = mv.apply_sequence(SOLVED, text)
            for name, fn in algos.items():
                r = fn(start, node_budget)
                found = r.stop_reason == "found"
                rows.append(dict(depth=d, id=item_id, algorithm=name, stop_reason=r.stop_reason,
                                 length=len(r.path) if found else None, nodes=r.nodes,
                                 seconds=r.elapsed,
                                 replay_ok=mv.apply_sequence(start, r.path).is_solved() if found else None))
                if found and not rows[-1]["replay_ok"]:
                    raise AssertionError(f"replay failed: {rows[-1]}")  # invalidates the run
    return rows


def _x1_table(rows):
    out = ["| Depth | Algorithm | Solved | Median nodes (solved) | Max nodes | Median ms | Max ms |",
           "|---|---|---|---|---|---|---|"]
    for d in sorted({r["depth"] for r in rows}):
        for a in ALGORITHMS:
            rs = [r for r in rows if r["depth"] == d and r["algorithm"] == a]
            ok = [r for r in rs if r["stop_reason"] == "found"]
            med_n = statistics.median(r["nodes"] for r in ok) if ok else "-"
            med_t = f'{statistics.median(r["seconds"] for r in ok) * 1000:.1f}' if ok else "-"
            out.append(f"| {d} | {a} | {len(ok)}/{len(rs)} | {med_n} | {max(r['nodes'] for r in rs)} "
                       f"| {med_t} | {max(r['seconds'] for r in rs) * 1000:.1f} |")
    return "\n".join(out)


def _optimal_agreement(rows):
    lines = []
    for d in sorted({r["depth"] for r in rows}):
        by_id = {}
        for r in rows:
            if r["depth"] == d and r["length"] is not None:
                by_id.setdefault(r["id"], set()).add(r["length"])
        agree = sum(len(v) == 1 for v in by_id.values())
        lens = [min(v) for v in by_id.values()]
        hist = {k: lens.count(k) for k in sorted(set(lens))}
        lines.append(f"- depth {d}: optimal lengths agree across solving algorithms on {agree}/{len(by_id)} "
                     f"items; optimal-length histogram {hist}")
    return "\n".join(lines)


def main():
    tmp = pathlib.Path(__file__).resolve().parent / "tmp"
    tmp.mkdir(exist_ok=True)
    print("## Environment\n" + as_markdown(collect()))
    import time
    x2 = {}
    for rule, depth in [("none", 4), ("same-face", 5), ("same-face+opposite-order", 5)]:
        t0 = time.perf_counter()
        x2[rule] = dict(counts=level_counts(rule, depth), seconds=time.perf_counter() - t0)
    print("\n## X2 level counts\n| Rule | N_0..N_d | Ratios N_k/N_(k-1) | Seconds |\n|---|---|---|---|")
    for rule, v in x2.items():
        c = v["counts"]
        ratios = ", ".join(f"{c[k] / c[k - 1]:.3f}" for k in range(1, len(c)))
        print(f"| {rule} | {c} | {ratios} | {v['seconds']:.1f} |")
    rows = run_x1(depths=range(1, 7), per_depth=20, node_budget=100_000)
    (tmp / "x1_raw.json").write_text(json.dumps(dict(x1=rows, x2=x2), indent=1), encoding="utf-8")
    print("\n## X1\n" + _x1_table(rows) + "\n\n" + _optimal_agreement(rows))


if __name__ == "__main__":
    main()
