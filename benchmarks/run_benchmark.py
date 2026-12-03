"""Solver benchmark following docs/09. Example:

    python -m benchmarks.run_benchmark random-state --limit 100 --target 22 --time 5

Raw per-input rows go to benchmarks/results/raw/ (ignored by Git); a Markdown summary with
environment metadata is printed and, with --out, written to a file.
"""
import argparse
import json
import math
import pathlib
import statistics
import time

from benchmarks import datasets
from benchmarks.environment import as_markdown, collect
from cube.facelets import from_facelets
from cube.moves import apply_sequence
from cube.state import SOLVED

RAW_DIR = pathlib.Path(__file__).resolve().parent / "results" / "raw"
WARMUP = ["R U R' U' F2", "L2 D B' R2 U F'"]


class BenchmarkInvalid(RuntimeError):
    """A solution failed replay: the whole run is invalid (docs/09 step 7)."""


def _percentile(sorted_xs, q):
    """Linear interpolation between closest ranks (same as numpy's default)."""
    pos = (len(sorted_xs) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * (pos - lo)


def summarize(xs):
    s = sorted(xs)
    return dict(n=len(s), median=statistics.median(s), mean=statistics.fmean(s),
                sd=statistics.stdev(s) if len(s) > 1 else 0.0, min=s[0], max=s[-1],
                p90=_percentile(s, 0.90), p99=_percentile(s, 0.99))


def _state_of(item, fmt):
    return from_facelets(item) if fmt == "facelets" else apply_sequence(SOLVED, item)


def _replays(state, text):
    return apply_sequence(state, text).is_solved()


def run(name, tables, target, time_budget, limit=None, node_budget=None):
    from kociemba.solver import solve

    fmt = datasets.read_header(datasets.DATASET_DIR / f"{name}.txt")["format"]
    for w in WARMUP:  # docs/09 step 3: excluded from results
        solve(apply_sequence(SOLVED, w), tables, target_length=target, time_budget=time_budget)
    rows = []
    for item_id, item in datasets.load(name)[:limit]:
        state = _state_of(item, fmt)
        t0 = time.perf_counter()
        r = solve(state, tables, target_length=target, time_budget=time_budget, node_budget=node_budget)
        ms = (time.perf_counter() - t0) * 1000
        ok = _replays(state, r.text)
        rows.append(dict(id=item_id, solution=r.text, length=r.length, phase1=r.phase1_length,
                         phase2=r.phase2_length, candidates=r.candidates, nodes_phase1=r.nodes_phase1,
                         nodes_phase2=r.nodes_phase2, stop_reason=r.stop_reason,
                         proven_optimal=r.proven_optimal, solve_ms=ms, replay_ok=ok))
        if not ok:
            raise BenchmarkInvalid(f"replay failed for {item_id}: {r.text}")
    return rows


def _stat_row(label, xs, fmt="{:.1f}"):
    s = summarize(xs)
    cells = [fmt.format(s[k]) for k in ("median", "mean", "sd", "min", "max", "p90", "p99")]
    return f"| {label} | " + " | ".join(cells) + " |"


def report_markdown(name, rows, config, env, table_seconds):
    lengths = [r["length"] for r in rows]
    hist = {k: lengths.count(k) for k in sorted(set(lengths))}
    stops = {k: sum(r["stop_reason"] == k for r in rows) for k in sorted({r["stop_reason"] for r in rows})}
    return "\n".join([
        f"### Dataset `{name}` ({len(rows)} inputs)",
        "",
        f"- Configuration: {config}",
        f"- Replay success: {sum(r['replay_ok'] for r in rows)}/{len(rows)}",
        f"- Table load time (separate from solve time): {table_seconds:.2f} s",
        f"- Stop reasons: {stops}",
        f"- Solution-length histogram (HTM): {hist}",
        "",
        "| Metric | median | mean | sd | min | max | p90 | p99 |",
        "|---|---|---|---|---|---|---|---|",
        _stat_row("Solution length (HTM)", lengths, "{:.2f}"),
        _stat_row("Solve time (ms)", [r["solve_ms"] for r in rows]),
        _stat_row("Phase 1 candidates", [r["candidates"] for r in rows]),
        _stat_row("Nodes phase 1", [r["nodes_phase1"] for r in rows], "{:.0f}"),
        _stat_row("Nodes phase 2", [r["nodes_phase2"] for r in rows], "{:.0f}"),
        "",
        "Environment:",
        as_markdown(env),
    ])


def write_raw(rows, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=1), encoding="utf-8")


def main(argv=None):
    from kociemba.tables import load_tables

    p = argparse.ArgumentParser()
    p.add_argument("dataset")
    p.add_argument("--limit", type=int)
    p.add_argument("--target", type=int)
    p.add_argument("--time", type=float)
    p.add_argument("--nodes", type=int)
    p.add_argument("--out")
    a = p.parse_args(argv)
    env = collect()
    tables = load_tables()
    rows = run(a.dataset, tables, a.target, a.time, a.limit, a.nodes)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    write_raw(rows, RAW_DIR / f"{a.dataset}-{stamp}.json")
    md = report_markdown(a.dataset, rows, dict(target=a.target, time_budget=a.time, nodes=a.nodes,
                                               limit=a.limit), env, tables.seconds)
    print(md)
    if a.out:
        pathlib.Path(a.out).write_text(md + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
