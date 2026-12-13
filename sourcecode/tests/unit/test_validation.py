"""V1-V5 from design/04, each negative case raising its own code (design/08 section 6)."""
import pytest

from cube.validation import InvalidCubeError, permutation_parity, validate

ID8, ID12 = list(range(8)), list(range(12))
Z8, Z12 = [0] * 8, [0] * 12


def code_of(*arrays):
    with pytest.raises(InvalidCubeError) as info:
        validate(*arrays)
    return info.value.code


def test_solved_is_valid():
    validate(ID8, Z8, ID12, Z12)


def test_superflip_is_valid():
    validate(ID8, Z8, ID12, [1] * 12)


def test_duplicate_corner_is_v1():
    assert code_of([0, 0, 2, 3, 4, 5, 6, 7], Z8, ID12, Z12) == "V1"


def test_duplicate_edge_is_v1():
    assert code_of(ID8, Z8, [1] + ID12[1:11] + [1], Z12) == "V1"


def test_out_of_range_cubie_is_v1():
    assert code_of([8] + ID8[1:], Z8, ID12, Z12) == "V1"


@pytest.mark.parametrize(
    "arrays",
    [
        (ID8[:7], Z8, ID12, Z12),
        (ID8, Z8 + [0], ID12, Z12),
        (ID8, Z8, ID12 + [12], Z12),
        (ID8, Z8, ID12, Z12[:11]),
        (ID8, [3] + Z8[1:], ID12, Z12),
        (ID8, [-1, 1] + Z8[2:], ID12, Z12),
        (ID8, Z8, ID12, [2] + Z12[1:]),
    ],
)
def test_malformed_is_v2(arrays):
    assert code_of(*arrays) == "V2"


def test_single_twisted_corner_is_v3():
    assert code_of(ID8, [1] + Z8[1:], ID12, Z12) == "V3"


def test_single_flipped_edge_is_v4():
    assert code_of(ID8, Z8, ID12, [1] + Z12[1:]) == "V4"


def test_swapped_corner_pair_is_v5():
    assert code_of([1, 0] + ID8[2:], Z8, ID12, Z12) == "V5"


def test_swapped_corners_and_edges_together_is_valid():
    validate([1, 0] + ID8[2:], Z8, [1, 0] + ID12[2:], Z12)


def test_error_message_names_constraint():
    with pytest.raises(InvalidCubeError, match="twisted corner"):
        validate(ID8, [2] + Z8[1:], ID12, Z12)


@pytest.mark.parametrize(
    "perm, parity",
    [([0, 1, 2], 0), ([1, 0, 2], 1), ([1, 2, 0], 0), ([1, 2, 3, 0], 1), ([], 0)],
)
def test_permutation_parity(perm, parity):
    assert permutation_parity(perm) == parity
