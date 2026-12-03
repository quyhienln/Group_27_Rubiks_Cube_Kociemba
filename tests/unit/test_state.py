"""CubeState value semantics and the docs/04 composition / inverse formulas."""
import dataclasses

import pytest

from cube.state import SOLVED, CubeState
from cube.validation import InvalidCubeError

# docs/04 table rows for U and R, typed in by hand (not derived from code).
U = CubeState((3, 0, 1, 2, 4, 5, 6, 7), (0,) * 8, (3, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11), (0,) * 12)
R = CubeState(
    (4, 1, 2, 0, 7, 5, 6, 3),
    (2, 0, 0, 1, 1, 0, 0, 2),
    (8, 1, 2, 3, 11, 5, 6, 7, 4, 9, 10, 0),
    (0,) * 12,
)


def test_solved_is_identity_arrays():
    assert SOLVED.cp == tuple(range(8)) and SOLVED.ep == tuple(range(12))
    assert SOLVED.co == (0,) * 8 and SOLVED.eo == (0,) * 12


def test_is_solved_only_for_identity():
    assert SOLVED.is_solved()
    assert not U.is_solved()
    assert not CubeState(tuple(range(8)), (0,) * 8, tuple(range(12)), (1, 1) + (0,) * 10).is_solved()


def test_identity_is_neutral():
    assert SOLVED * R == R and R * SOLVED == R


def test_composition_formula_r_then_u():
    # (a*b).cp[i] = a.cp[b.cp[i]]; (a*b).co[i] = (a.co[b.cp[i]] + b.co[i]) mod 3
    ru = R * U
    assert ru.cp == tuple(R.cp[U.cp[i]] for i in range(8))
    assert ru.co == tuple((R.co[U.cp[i]] + U.co[i]) % 3 for i in range(8))
    assert ru.ep == tuple(R.ep[U.ep[i]] for i in range(12))
    assert ru.cp == (0, 4, 1, 2, 7, 5, 6, 3)
    assert ru.co == (1, 2, 0, 0, 1, 0, 0, 2)


def test_inverse_cancels_on_both_sides():
    s = R * U * R * R * U
    assert (s * s.inverse()).is_solved()
    assert (s.inverse() * s).is_solved()


def test_inverse_of_product_reverses_order():
    assert (R * U).inverse() == U.inverse() * R.inverse()


def test_states_are_immutable_and_hashable():
    with pytest.raises(dataclasses.FrozenInstanceError):
        SOLVED.cp = (0,)
    assert len({SOLVED, R * U, R * U}) == 2


def test_from_arrays_validates():
    with pytest.raises(InvalidCubeError) as info:
        CubeState.from_arrays([1, 0, 2, 3, 4, 5, 6, 7], [0] * 8, list(range(12)), [0] * 12)
    assert info.value.code == "V5"


def test_from_arrays_accepts_lists_and_returns_tuples():
    s = CubeState.from_arrays(list(R.cp), list(R.co), list(R.ep), list(R.eo))
    assert s == R and isinstance(s.cp, tuple)
