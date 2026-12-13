"""Benchmark runner (design/09): statistics, replay verification, summary output."""
import json

import pytest

from benchmarks import run_benchmark as rb


def test_summary_statistics():
    s = rb.summarize([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    assert s["n"] == 10 and s["median"] == 5.5 and s["mean"] == 5.5
    assert s["min"] == 1 and s["max"] == 10
    assert s["p90"] == 9.1 and s["p99"] == pytest.approx(9.91)
    assert s["sd"] == pytest.approx(3.0277, abs=1e-4)


def test_summary_of_one_value_has_zero_spread():
    s = rb.summarize([4.0])
    assert s["sd"] == 0 and s["median"] == s["p90"] == s["p99"] == 4.0


def test_run_records_replay_verified_rows(tables):
    rows = rb.run("reference", tables, target=None, time_budget=0.5, limit=3)
    assert len(rows) == 3
    for r in rows:
        assert r["replay_ok"] is True and r["length"] == len(r["solution"].split())
        assert r["solve_ms"] >= 0 and r["stop_reason"] in ("target", "time", "nodes", "exhausted")


def test_run_aborts_on_a_failed_replay(tables, monkeypatch):
    monkeypatch.setattr(rb, "_replays", lambda state, text: False)
    with pytest.raises(rb.BenchmarkInvalid):
        rb.run("reference", tables, target=None, time_budget=0.1, limit=1)


def test_moves_datasets_are_supported(tables):
    rows = rb.run("shallow-d3", tables, target=None, time_budget=0.1, limit=2)
    assert all(r["replay_ok"] and r["length"] <= 3 for r in rows)


def test_markdown_report_contains_metadata_and_stats(tables, tmp_path):
    rows = rb.run("reference", tables, target=None, time_budget=0.1, limit=2)
    md = rb.report_markdown("reference", rows, dict(target=None, time_budget=0.1),
                            {"cpu": "x", "git_sha": "abc"}, table_seconds=1.0)
    assert "cpu: x" in md and "git_sha: abc" in md and "Solution length" in md
    assert "Replay success: 2/2" in md
    rb.write_raw(rows, tmp_path / "raw.json")
    assert json.loads((tmp_path / "raw.json").read_text())[0]["id"] == rows[0]["id"]
