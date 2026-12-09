"""docs/08 section 3: coordinate encode/decode (docs/05 + ADR-0004 rankings)."""
import itertools

import pytest
from hypothesis import given
from hypothesis import strategies as st

from cube import moves as mv
from cube.state import SOLVED
from cube.validation import permutation_parity
from kociemba import coordinates as co

COORDS = {
    "twist": (co.twist, co.twist_state, 2187),
    "flip": (co.flip, co.flip_state, 2048),
    "slice": (co.slice_coord, co.slice_state, 495),
    "corners": (co.corners, co.corners_state, 40320),
    "ud_edges": (co.ud_edges, co.ud_edges_state, 40320),
    "slice_sorted": (co.slice_sorted, co.slice_sorted_state, 24),
}


@pytest.mark.parametrize("name", COORDS)
def test_round_trip_exhaustive(name):
    enc, dec, n = COORDS[name]
    assert [enc(dec(x)) for x in range(n)] == list(range(n))


@pytest.mark.parametrize("name", COORDS)
def test_solved_is_zero(name):
    assert COORDS[name][0](SOLVED) == 0


def test_sizes():
    assert (co.N_TWIST, co.N_FLIP, co.N_SLICE) == (2187, 2048, 495)
    assert (co.N_CORNERS, co.N_UD_EDGES, co.N_SLICE_SORTED) == (40320, 40320, 24)


def test_hand_computed_values():
    r = mv.apply_sequence(SOLVED, "R")
    assert co.twist(r) == 2 * 729 + 27 + 9
    assert co.slice_coord(r) == 1 + 1 + 35 + 330
    assert co.flip(mv.apply_sequence(SOLVED, "F")) == 512 + 32 + 4 + 2
    assert co.corners(mv.apply_sequence(SOLVED, "U")) == 3 * 5040


@given(st.integers(0, 2**32))
def test_random_states_in_range(seed):
    s = mv.random_state(seed)
    assert 0 <= co.twist(s) < 2187 and 0 <= co.flip(s) < 2048 and 0 <= co.slice_coord(s) < 495


def test_slice_ignores_order_of_slice_edges():
    s = mv.apply_sequence(SOLVED, "R2 L2")  # swaps slice edges among slice positions
    assert co.slice_coord(s) == 0 and co.slice_sorted(s) != 0


@given(st.permutations(range(8)))
def test_lehmer_parity_matches_permutation_parity(p):
    assert co.lehmer_parity(co.lehmer_rank(p), 8) == permutation_parity(p)


def test_lehmer_rank_orders_permutations_lexicographically():
    perms = list(itertools.permutations(range(4)))
    assert [co.lehmer_rank(p) for p in perms] == list(range(24))


def test_phase2_coordinates_refuse_non_g1_states():
    s = mv.apply_sequence(SOLVED, "R")
    for fn in (co.corners, co.ud_edges, co.slice_sorted):
        with pytest.raises(co.NotInG1Error):
            fn(s)


@given(st.lists(st.sampled_from(mv.parse("U U2 U' D D2 D' R2 L2 F2 B2")), max_size=30))
def test_g1_generators_stay_in_g1(seq):
    s = mv.apply_sequence(SOLVED, seq)
    assert co.in_g1(s)
    assert co.twist(s) == co.flip(s) == co.slice_coord(s) == 0
    co.corners(s), co.ud_edges(s), co.slice_sorted(s)  # must not raise


def test_in_g1_false_after_quarter_turn_of_r():
    assert not co.in_g1(mv.apply_sequence(SOLVED, "R"))
