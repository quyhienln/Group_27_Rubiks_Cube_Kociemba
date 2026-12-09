"""docs/08 section 1 (move correctness), docs/04 reference examples 1-2, parse errors (section 6)."""
import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube.state import SOLVED, CubeState

# docs/04 "Reference move definitions", typed from the document.
TABLE = {
    "U": ("3 0 1 2 4 5 6 7", "0 0 0 0 0 0 0 0", "3 0 1 2 4 5 6 7 8 9 10 11", "0 " * 12),
    "R": ("4 1 2 0 7 5 6 3", "2 0 0 1 1 0 0 2", "8 1 2 3 11 5 6 7 4 9 10 0", "0 " * 12),
    "F": ("1 5 2 3 0 4 6 7", "1 2 0 0 2 1 0 0", "0 9 2 3 4 8 6 7 1 5 10 11", "0 1 0 0 0 1 0 0 1 1 0 0"),
    "D": ("0 1 2 3 5 6 7 4", "0 0 0 0 0 0 0 0", "0 1 2 3 5 6 7 4 8 9 10 11", "0 " * 12),
    "L": ("0 2 6 3 4 1 5 7", "0 1 2 0 0 2 1 0", "0 1 10 3 4 5 9 7 8 2 6 11", "0 " * 12),
    "B": ("0 1 3 7 4 5 2 6", "0 0 1 2 0 0 2 1", "0 1 2 11 4 5 6 10 8 9 3 7", "0 0 0 1 0 0 0 1 0 0 1 1"),
}


def nums(s):
    return tuple(int(x) for x in s.split())


def order(state):
    k, s = 1, state
    while not s.is_solved():
        s, k = s * state, k + 1
    return k


@pytest.mark.parametrize("face", list(TABLE))
def test_basic_move_on_solved_matches_docs04_table(face):
    expected = CubeState(*(nums(x) for x in TABLE[face]))
    assert mv.apply_move(SOLVED, mv.parse(face)[0]) == expected


def test_move_names_follow_docs02_index_order():
    assert mv.MOVE_NAMES[:3] == ["U", "U2", "U'"]
    assert mv.MOVE_NAMES[16] == "B2" and len(mv.MOVE_NAMES) == 18
    assert [mv.parse(n)[0] for n in mv.MOVE_NAMES] == list(range(18))


@pytest.mark.parametrize("m", range(18))
def test_move_times_inverse_is_identity(m):
    assert (mv.MOVES[m] * mv.MOVES[mv.inverse_move(m)]).is_solved()


@pytest.mark.parametrize("face", range(6))
def test_powers(face):
    q, h, p = (mv.MOVES[3 * face + k] for k in range(3))
    assert order(q) == 4 and order(h) == 2 and order(p) == 4
    assert q * q == h and q * q * q == p


@pytest.mark.parametrize("a, b", [("U", "D"), ("R", "L"), ("F", "B")])
def test_opposite_faces_commute(a, b):
    assert mv.apply_sequence(SOLVED, f"{a} {b}") == mv.apply_sequence(SOLVED, f"{b} {a}")


def test_r_u_does_not_commute():
    assert mv.apply_sequence(SOLVED, "R U") != mv.apply_sequence(SOLVED, "U R")


def test_reference_orders():
    assert order(mv.apply_sequence(SOLVED, "R U R' U'")) == 6
    assert order(mv.apply_sequence(SOLVED, "R U")) == 105


def test_apply_sequence_accepts_indices_and_is_left_to_right():
    assert mv.apply_sequence(SOLVED, [3, 0]) == mv.MOVES[3] * mv.MOVES[0]


def test_parse_whitespace_and_empty():
    assert mv.parse("  R   U'\tF2 \n") == [3, 2, 7]
    assert mv.parse("") == []
    assert mv.parse("   ") == []


def test_format_is_canonical():
    assert mv.format_moves([3, 2, 7]) == "R U' F2"
    assert mv.format_moves([]) == ""


@pytest.mark.parametrize("bad, token, index", [
    ("R X", "X", 1), ("r", "r", 0), ("R U M", "M", 2), ("U3", "U3", 0), ("R2'", "R2'", 0),
])
def test_parse_rejects_unknown_tokens_with_position(bad, token, index):
    with pytest.raises(mv.MoveParseError) as info:
        mv.parse(bad)
    assert info.value.token == token and info.value.index == index
    assert token in str(info.value)


def test_invert_sequence():
    assert mv.format_moves(mv.invert(mv.parse("R U F2"))) == "F2 U' R'"


@pytest.mark.parametrize("text, expected", [
    ("R R2", "R'"), ("R R'", ""), ("R2 R2", ""), ("R' R'", "R2"), ("R R R R", ""),
    ("R L R'", "L"), ("L R2 L'", "R2"), ("D U", "U D"), ("U D U'", "D"),
    ("U R R' U", "U2"), ("F R F'", "F R F'"), ("R U R' U'", "R U R' U'"), ("", ""),
])
def test_simplify_known_cases(text, expected):
    assert mv.format_moves(mv.simplify(mv.parse(text))) == expected


@given(st.lists(st.integers(0, 17), max_size=40))
def test_simplify_preserves_the_state_and_is_canonical(seq):
    out = mv.simplify(seq)
    assert mv.apply_sequence(SOLVED, out) == mv.apply_sequence(SOLVED, seq)
    assert len(out) <= len(seq) and mv.simplify(out) == out  # never longer, idempotent
    for a, b in zip(out, out[1:]):  # no same-face repeat, opposite faces only in U-D, R-L, F-B order
        assert a // 3 != b // 3 and not (a // 3 - b // 3 == 3)


def test_random_moves_deterministic_and_no_same_face_repeat():
    a = mv.random_moves(seed=7, n=40)
    assert a == mv.random_moves(seed=7, n=40) and a != mv.random_moves(seed=8, n=40)
    assert len(a) == 40 and all(x // 3 != y // 3 for x, y in zip(a, a[1:]))


def test_random_state_deterministic_and_legal():
    s = mv.random_state(seed=3)
    assert s == mv.random_state(seed=3) and s != mv.random_state(seed=4)
    s.validate()
