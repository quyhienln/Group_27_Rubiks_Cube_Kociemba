"""The 18 HTM moves (docs/02 indices), notation parsing/formatting, inverses, scrambles."""
import random

from cube.state import CubeState
from cube.validation import permutation_parity

FACES = "URFDLB"
MOVE_NAMES = [f + s for f in FACES for s in ("", "2", "'")]
_INDEX = {name: i for i, name in enumerate(MOVE_NAMES)}

# docs/04 reference move definitions (clockwise quarter turns), in face order U R F D L B.
_BASIC = [
    CubeState((3, 0, 1, 2, 4, 5, 6, 7), (0,) * 8, (3, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11), (0,) * 12),
    CubeState((4, 1, 2, 0, 7, 5, 6, 3), (2, 0, 0, 1, 1, 0, 0, 2),
              (8, 1, 2, 3, 11, 5, 6, 7, 4, 9, 10, 0), (0,) * 12),
    CubeState((1, 5, 2, 3, 0, 4, 6, 7), (1, 2, 0, 0, 2, 1, 0, 0),
              (0, 9, 2, 3, 4, 8, 6, 7, 1, 5, 10, 11), (0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0)),
    CubeState((0, 1, 2, 3, 5, 6, 7, 4), (0,) * 8, (0, 1, 2, 3, 5, 6, 7, 4, 8, 9, 10, 11), (0,) * 12),
    CubeState((0, 2, 6, 3, 4, 1, 5, 7), (0, 1, 2, 0, 0, 2, 1, 0),
              (0, 1, 10, 3, 4, 5, 9, 7, 8, 2, 6, 11), (0,) * 12),
    CubeState((0, 1, 3, 7, 4, 5, 2, 6), (0, 0, 1, 2, 0, 0, 2, 1),
              (0, 1, 2, 11, 4, 5, 6, 10, 8, 9, 3, 7), (0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1)),
]
MOVES = []
for _q in _BASIC:
    MOVES += [_q, _q * _q, _q * _q * _q]


class MoveParseError(ValueError):
    def __init__(self, token, index):
        self.token, self.index = token, index
        super().__init__(f"unknown move token {token!r} at position {index} (0-based token index)")


def inverse_move(m):
    return 3 * (m // 3) + 2 - m % 3


def apply_move(state, m):
    return state * MOVES[m]


def apply_sequence(state, seq):
    for m in parse(seq) if isinstance(seq, str) else seq:
        state = state * MOVES[m]
    return state


def parse(text):
    out = []
    for i, tok in enumerate(text.split()):
        if tok not in _INDEX:
            raise MoveParseError(tok, i)
        out.append(_INDEX[tok])
    return out


def format_moves(seq):
    return " ".join(MOVE_NAMES[m] for m in seq)


def invert(seq):
    return [inverse_move(m) for m in reversed(seq)]


def simplify(seq):
    """Merge and cancel moves on the same axis (U/D, R/L, F/B), which commute, until nothing
    changes. The result is state-equivalent, never longer, with no same-face repeat and opposite
    faces in U-before-D, R-before-L, F-before-B order."""
    seq = list(seq)
    while True:
        out, i = [], 0
        while i < len(seq):
            axis = (seq[i] // 3) % 3
            turns = [0] * 6  # quarter turns accumulated per face of this run
            while i < len(seq) and (seq[i] // 3) % 3 == axis:
                turns[seq[i] // 3] += seq[i] % 3 + 1
                i += 1
            for face in (axis, axis + 3):
                if turns[face] % 4:
                    out.append(3 * face + turns[face] % 4 - 1)
        if out == seq:
            return out
        seq = out


def random_moves(seed, n):
    """n uniformly random moves, excluding immediate same-face repeats."""
    rng, out = random.Random(seed), []
    while len(out) < n:
        m = rng.randrange(18)
        if not out or m // 3 != out[-1] // 3:
            out.append(m)
    return out


def random_state(seed):
    """A uniformly random legal state (docs/09 `random-state`)."""
    rng = random.Random(seed)
    cp, ep = list(range(8)), list(range(12))
    rng.shuffle(cp)
    rng.shuffle(ep)
    if permutation_parity(cp) != permutation_parity(ep):
        ep[10], ep[11] = ep[11], ep[10]  # bijection odd<->even keeps the draw uniform
    co = [rng.randrange(3) for _ in range(7)]
    eo = [rng.randrange(2) for _ in range(11)]
    co.append(-sum(co) % 3)
    eo.append(sum(eo) % 2)
    return CubeState.from_arrays(cp, co, ep, eo)
