"""The `kociemba` command line (design/07 CLI contract): solve, scramble, build-tables."""
import json
import subprocess
import sys

import pytest

from cube import moves as mv
from cube.facelets import from_facelets, to_facelets
from cube.state import SOLVED
from kociemba.__main__ import main

SCRAMBLE = "R U R' U' F2 D L' B2 U2"


def run(capsys, *argv):
    code = main(list(argv))
    out = capsys.readouterr()
    return code, out.out, out.err


def solution_line(out):
    line = next(l for l in out.splitlines() if l.startswith("solution:"))
    return line.split(":", 1)[1].split("(")[0].strip()


def test_solve_moves_prints_a_replayable_solution(capsys):
    code, out, _ = run(capsys, "solve", SCRAMBLE, "--target", "30", "--time", "2")
    assert code == 0
    sol = solution_line(out)
    assert mv.apply_sequence(mv.apply_sequence(SOLVED, SCRAMBLE), sol).is_solved()
    assert "HTM" in out and "phase 1" in out and "stopped" in out


def test_solve_json_is_machine_readable(capsys):
    code, out, _ = run(capsys, "solve", SCRAMBLE, "--json", "--time", "2", "--target", "30")
    report = json.loads(out)
    assert code == 0 and report["length"] == len(report["moves"]) == len(mv.parse(report["text"]))
    assert mv.apply_sequence(mv.apply_sequence(SOLVED, SCRAMBLE), report["text"]).is_solved()
    assert {"phase1_length", "phase2_length", "stop_reason", "proven_optimal", "table_seconds"} <= set(report)


def test_solve_facelets(capsys):
    state = mv.random_state(12)
    code, out, _ = run(capsys, "solve", "--facelets", to_facelets(state), "--json", "--target", "30", "--time", "2")
    assert code == 0 and mv.apply_sequence(state, json.loads(out)["text"]).is_solved()


def test_solving_the_solved_cube(capsys):
    code, out, _ = run(capsys, "solve", "", "--json")
    assert code == 0 and json.loads(out)["length"] == 0


def test_exhaustive_shallow_solve_is_marked_optimal(capsys):
    code, out, _ = run(capsys, "solve", "R U", "--json", "--exhaustive")
    report = json.loads(out)
    assert code == 0 and report["length"] == 2 and report["proven_optimal"] is True


@pytest.mark.parametrize("argv, needle", [
    (["solve", "R X"], "unknown move token 'X'"),
    (["solve", "R U r"], "position 2"),
    (["solve", "--facelets", "UUU"], "F1"),
    (["solve", "--facelets", "R" + "UUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"[1:]], "F1"),
])
def test_invalid_input_exits_2_with_a_clear_message(capsys, argv, needle):
    code, out, err = run(capsys, *argv)
    assert code == 2 and needle in err and out == ""


def test_illegal_state_is_reported_with_its_constraint_code(capsys):
    twisted = list(to_facelets(SOLVED))
    twisted[8], twisted[9], twisted[20] = twisted[20], twisted[8], twisted[9]
    code, _, err = run(capsys, "solve", "--facelets", "".join(twisted))
    assert code == 2 and "V3" in err


def test_solve_needs_exactly_one_input(capsys):
    code, _, err = run(capsys, "solve", "R", "--facelets", to_facelets(SOLVED))
    assert code == 2 and "either" in err


def test_scramble_is_deterministic_and_has_requested_length(capsys):
    _, a, _ = run(capsys, "scramble", "--seed", "5", "--length", "12")
    _, b, _ = run(capsys, "scramble", "--seed", "5", "--length", "12")
    _, c, _ = run(capsys, "scramble", "--seed", "6", "--length", "12")
    assert a == b != c and len(mv.parse(a.strip())) == 12


@pytest.mark.parametrize("extra", [[], ["--random-state"]])
def test_scramble_without_seed_is_random_and_reports_its_seed(capsys, extra):
    code, a, err = run(capsys, "scramble", *extra)
    _, b, _ = run(capsys, "scramble", *extra)
    assert code == 0 and a != b
    seed = err.strip().removeprefix("seed: ")
    _, again, _ = run(capsys, "scramble", "--seed", seed, *extra)
    assert again == a


def test_random_state_scramble_prints_legal_facelets(capsys):
    code, out, _ = run(capsys, "scramble", "--seed", "3", "--random-state")
    assert code == 0 and from_facelets(out.strip()) == mv.random_state(3)


def test_scramble_as_facelets(capsys):
    _, moves_out, _ = run(capsys, "scramble", "--seed", "9", "--length", "7")
    _, fl, _ = run(capsys, "scramble", "--seed", "9", "--length", "7", "--facelets")
    assert from_facelets(fl.strip()) == mv.apply_sequence(SOLVED, moves_out.strip())


def test_build_tables_reports_ready(capsys):
    code, out, _ = run(capsys, "build-tables")
    assert code == 0 and "tables ready" in out


def test_python_dash_m_entry_point_works():
    r = subprocess.run([sys.executable, "-m", "kociemba", "solve", "R", "--json"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and json.loads(r.stdout)["text"] == "R'"
