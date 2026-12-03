"""docs/04 reference example 4: the cubie model agrees with an independent geometric model."""
import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube.facelets import to_facelets
from cube.state import SOLVED
from tests.reference.geometric_cube import GeometricCube

SOLVED_STR = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"


def test_geometric_model_sanity_u_turn_moves_front_row_to_left():
    g = GeometricCube().apply("U").facelets()
    assert g[36:39] == "FFF"  # L1..L3 now show the F color
    assert g[18:21] == "RRR"  # F1..F3 now show the R color
    assert g[0:9] == "U" * 9


def test_geometric_model_quarter_turn_has_order_four():
    assert GeometricCube().apply("R R R R").facelets() == SOLVED_STR


@pytest.mark.parametrize("name", mv.MOVE_NAMES)
def test_each_move_matches_geometry(name):
    assert to_facelets(mv.apply_sequence(SOLVED, name)) == GeometricCube().apply(name).facelets()


@given(st.lists(st.integers(0, 17), max_size=30))
def test_random_sequences_match_geometry(seq):
    text = mv.format_moves(seq)
    assert to_facelets(mv.apply_sequence(SOLVED, seq)) == GeometricCube().apply(text).facelets()


@pytest.mark.parametrize("scramble", [
    "R U R' U'",
    "F2 D' L B2 U R' F L2 D2 B'",
    "U F' D2 R B' L2 U2 F R' D L' B U' R2 F2 D B2 L",
])
def test_fixed_scrambles_match_geometry(scramble):
    assert to_facelets(mv.apply_sequence(SOLVED, scramble)) == GeometricCube().apply(scramble).facelets()
