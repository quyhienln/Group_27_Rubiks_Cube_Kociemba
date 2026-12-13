"""Facelet conversion and F1-F4 (design/04, design/08 section 6)."""
import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube.facelets import from_facelets, to_facelets
from cube.state import SOLVED, CubeState
from cube.validation import InvalidCubeError

SOLVED_STR = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"


def code_of(s):
    with pytest.raises(InvalidCubeError) as info:
        from_facelets(s)
    return info.value.code


def swap(s, i, j):
    t = list(s)
    t[i], t[j] = t[j], t[i]
    return "".join(t)


def test_solved_round_trip():
    assert to_facelets(SOLVED) == SOLVED_STR
    assert from_facelets(SOLVED_STR) == SOLVED


@given(st.integers(0, 2**32))
def test_random_state_round_trip(seed):
    s = mv.random_state(seed)
    assert from_facelets(to_facelets(s)) == s


def test_superflip_round_trip():
    sf = CubeState(tuple(range(8)), (0,) * 8, tuple(range(12)), (1,) * 12)
    assert from_facelets(to_facelets(sf)) == sf


def test_arbitrary_colors_mapped_by_centers():
    colored = SOLVED_STR.translate(str.maketrans("URFDLB", "WRGYOB"))
    assert from_facelets(colored) == SOLVED


def test_whitespace_is_not_tolerated_inside_string():
    assert code_of(SOLVED_STR[:-1]) == "F1"


def test_wrong_color_counts_is_f1():
    assert code_of("R" + SOLVED_STR[1:]) == "F1"


def test_duplicate_center_colors_is_f2():
    s = list(SOLVED_STR)
    s[4], s[9] = "R", "U"
    assert code_of("".join(s)) == "F2"


def test_mirrored_corner_is_f3():
    assert code_of(swap(SOLVED_STR, 9, 20)) == "F3"


def test_impossible_edge_is_f3():
    assert code_of(swap(SOLVED_STR, 7, 19)) == "V4"
    s = list(SOLVED_STR)
    s[10], s[21] = "F", "R"
    assert code_of("".join(s)) == "F3"


def test_twisted_corner_is_v3():
    s = list(SOLVED_STR)
    s[8], s[9], s[20] = SOLVED_STR[20], SOLVED_STR[8], SOLVED_STR[9]
    assert code_of("".join(s)) == "V3"


def test_swapped_corners_is_v5():
    sw = CubeState((1, 0, 2, 3, 4, 5, 6, 7), (0,) * 8, tuple(range(12)), (0,) * 12)
    assert code_of(to_facelets(sw)) == "V5"
