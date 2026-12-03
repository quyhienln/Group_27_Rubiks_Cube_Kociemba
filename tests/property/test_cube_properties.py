"""docs/08 sections 1-2: invariants over random move sequences (hypothesis)."""
from hypothesis import given, settings
from hypothesis import strategies as st

from cube import moves as mv
from cube.state import SOLVED
from cube.validation import permutation_parity

seqs = st.lists(st.integers(0, 17), max_size=40)


def state_of(seq):
    return mv.apply_sequence(SOLVED, seq)


@given(seqs)
def test_sequence_then_inverse_is_identity(seq):
    assert mv.apply_sequence(state_of(seq), mv.invert(seq)).is_solved()


@given(seqs)
def test_random_sequences_produce_legal_states(seq):
    state_of(seq).validate()  # raises on V1-V5


@given(seqs, st.integers(0, 17))
def test_every_move_preserves_invariants(seq, m):
    s = mv.apply_move(state_of(seq), m)
    assert sum(s.co) % 3 == 0 and sum(s.eo) % 2 == 0
    assert permutation_parity(s.cp) == permutation_parity(s.ep)


@given(seqs, st.integers(0, 5))
def test_quarter_turn_flips_both_parities(seq, face):
    s = state_of(seq)
    t = mv.apply_move(s, 3 * face)
    assert permutation_parity(t.cp) != permutation_parity(s.cp)
    assert permutation_parity(t.ep) != permutation_parity(s.ep)


@given(seqs, seqs, seqs)
@settings(max_examples=50)
def test_composition_is_associative(a, b, c):
    x, y, z = state_of(a), state_of(b), state_of(c)
    assert (x * y) * z == x * (y * z)


@given(seqs)
def test_state_times_inverse_is_identity(seq):
    s = state_of(seq)
    assert (s * s.inverse()).is_solved() and (s.inverse() * s).is_solved()
    assert s.inverse() == state_of(mv.invert(seq))


@given(seqs, seqs)
def test_inverse_of_product(a, b):
    x, y = state_of(a), state_of(b)
    assert (x * y).inverse() == y.inverse() * x.inverse()


@given(seqs)
def test_is_solved_iff_identity(seq):
    s = state_of(seq)
    assert s.is_solved() == (s.cp == tuple(range(8)) and s.ep == tuple(range(12))
                             and not any(s.co) and not any(s.eo))


@given(st.lists(st.integers(0, 17), min_size=1, max_size=30))
def test_parse_format_round_trip(seq):
    text = mv.format_moves(seq)
    assert mv.parse(text) == seq and mv.format_moves(mv.parse(text)) == text


@given(st.integers(0, 2**32))
@settings(max_examples=50)
def test_random_state_always_legal(seed):
    mv.random_state(seed).validate()
