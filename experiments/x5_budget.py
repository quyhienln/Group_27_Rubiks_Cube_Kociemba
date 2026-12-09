"""Experiment X5: how the time budget trades time for solution length (docs/09).
Run: python -m experiments.x5_budget  (raw JSON goes to experiments/tmp/, ignored by Git)"""
import json
import pathlib
import statistics

from benchmarks import datasets
from benchmarks.environment import as_markdown, collect
from cube.facelets import from_facelets
from cube.moves import apply_sequence

BUDGETS = [0.0, 0.25, 1.0, 4.0, 10.0]


def run(tables, budgets=BUDGETS, limit=30):
    from kociemba.solver import solve

    rows = []
    for item_id, f in datasets.load("random-state")[:limit]:
        state = from_facelets(f)
        for b in budgets:  # no target: only the budget stops the search
            r = solve(state, tables, time_budget=b)
            ok = apply_sequence(state, r.text).is_solved()
            if not ok:
                raise AssertionError(f"replay failed: {item_id} {r.text}")
            rows.append(dict(id=item_id, budget=b, length=r.length, seconds=r.solve_seconds,
                             candidates=r.candidates, stop_reason=r.stop_reason,
                             proven_optimal=r.proven_optimal, replay_ok=ok))
    return rows


def table(rows):
    out = ["| Budget (s) | n | Median length | Mean length | Min | Max | Length histogram | "
           "Median seconds | Proven optimal |", "|---|---|---|---|---|---|---|---|---|"]
    for b in sorted({r["budget"] for r in rows}):
        rs = [r for r in rows if r["budget"] == b]
        ls = [r["length"] for r in rs]
        hist = {k: ls.count(k) for k in sorted(set(ls))}
        out.append(f"| {b} | {len(rs)} | {statistics.median(ls)} | {statistics.fmean(ls):.2f} | "
                   f"{min(ls)} | {max(ls)} | {hist} | "
                   f"{statistics.median(r['seconds'] for r in rs):.2f} | "
                   f"{sum(r['proven_optimal'] for r in rs)} |")
    return "\n".join(out)


def main():
    from kociemba.tables import load_tables

    env = collect()
    rows = run(load_tables())
    tmp = pathlib.Path(__file__).resolve().parent / "tmp"
    tmp.mkdir(exist_ok=True)
    (tmp / "x5_raw.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("## Environment\n" + as_markdown(env) + "\n\n## X5\n" + table(rows))


if __name__ == "__main__":
    main()
