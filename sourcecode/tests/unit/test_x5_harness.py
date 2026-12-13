"""Experiment X5 harness: solution length as a function of the time budget (design/09)."""
from experiments import x5_budget as x5


def test_rows_cover_every_budget_and_are_replay_verified(tables):
    rows = x5.run(tables, budgets=[0.0, 0.2], limit=2)
    assert [(r["budget"], r["id"]) for r in rows] == [
        (0.0, "rs-0000"), (0.2, "rs-0000"), (0.0, "rs-0001"), (0.2, "rs-0001")]
    assert all(r["replay_ok"] for r in rows)


def test_a_larger_budget_never_gives_a_longer_solution(tables):
    rows = x5.run(tables, budgets=[0.0, 0.3], limit=3)
    by_id = {}
    for r in rows:
        by_id.setdefault(r["id"], []).append(r["length"])
    assert all(short >= long_ for short, long_ in by_id.values())


def test_table_summarises_lengths_per_budget(tables):
    rows = x5.run(tables, budgets=[0.0], limit=2)
    md = x5.table(rows)
    assert "| 0.0 |" in md and "Median length" in md
