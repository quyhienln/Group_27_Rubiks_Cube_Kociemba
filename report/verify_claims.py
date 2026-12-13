"""Check the algebraic claims of the report against the project's cube model.

Run from the repository root:  python report/verify_claims.py
The group orders need SymPy (pip install sympy); everything else uses the standard library.
"""
import sys
from math import comb, factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "sourcecode" / "src")]

from cube.facelets import CORNER_NAMES, EDGE_NAMES  # noqa: E402
from cube.moves import MOVES, apply_sequence  # noqa: E402
from cube.state import SOLVED  # noqa: E402
from kociemba.coordinates import slice_coord  # noqa: E402


def changes(seq):
    """Slots whose piece or orientation differs from solved: slot -> (piece now there, twist/flip)."""
    s = apply_sequence(SOLVED, seq)
    out = {}
    for i in range(8):
        if s.cp[i] != i or s.co[i]:
            out[CORNER_NAMES[i]] = (CORNER_NAMES[s.cp[i]], s.co[i])
    for i in range(12):
        if s.ep[i] != i or s.eo[i]:
            out[EDGE_NAMES[i]] = (EDGE_NAMES[s.ep[i]], s.eo[i])
    return out


# Section 5, proof of the reachability theorem: the building blocks.
assert changes("R' F R' B2 R F' R' B2 R2") == {
    "URF": ("UBR", 0), "ULB": ("URF", 0), "UBR": ("ULB", 0)}
assert changes("R U' R U R U R U' R' U' R2") == {
    "UR": ("UF", 0), "UF": ("UL", 0), "UL": ("UR", 0)}
assert changes("R' D' R D R' D' R D") == {
    "URF": ("URF", 2), "DFR": ("DFR", 2), "DBL": ("DBL", 1), "DRB": ("DRB", 1),
    "DR": ("DB", 0), "DB": ("FR", 0), "FR": ("DR", 0)}
assert changes("R' D' R D R' D' R D U D' R' D R D' R' D R U'") == {
    "URF": ("URF", 2), "UBR": ("UBR", 1)}
assert changes("R' L F R' L D R' L B2 R L' D R L' F R L' U2") == {
    "UF": ("UF", 1), "UB": ("UB", 1)}

# Section 5, example of single moves: F2 R2 = (UR DR)(UF DF)(FR FL BR)(URF DLF DRB)(UFL UBR DFR).
# "slot <- piece" pairs: the piece listed came from the previous slot of its cycle.
assert changes("F2 R2") == {
    "URF": ("DRB", 0), "DLF": ("URF", 0), "DRB": ("DLF", 0),
    "UFL": ("DFR", 0), "UBR": ("UFL", 0), "DFR": ("UBR", 0),
    "UR": ("DR", 0), "DR": ("UR", 0), "UF": ("DF", 0), "DF": ("UF", 0),
    "FR": ("BR", 0), "FL": ("FR", 0), "BR": ("FL", 0)}

# Section 4, effect of face turns: R twists its corners, F and B flip edges, R/L/U/D flip none.
assert changes("R")["URF"][1] == 2 and changes("R")["UBR"][1] == 1
assert all(o == 1 for slot, (_, o) in changes("F").items() if slot in EDGE_NAMES)
assert all(o == 0 for m in "URDL" for slot, (_, o) in changes(m).items() if slot in EDGE_NAMES)

# Section 6: the slice coordinate is 0 exactly when the middle-layer edges are home.
assert slice_coord(SOLVED) == 0

# Counting results.
G0 = factorial(8) * factorial(12) * 3**7 * 2**10
G1 = factorial(8) ** 2 * factorial(4) // 2
assert G0 == 43_252_003_274_489_856_000 and G1 == 19_508_428_800
assert G0 // G1 == 3**7 * 2**11 * comb(12, 4) == 2_217_093_120
move_bytes = 2 * (2187 * 18 + 2048 * 18 + 495 * 18 + 2 * 40320 * 10 + 24 * 10)
prune_bytes = 2187 * 495 + 2048 * 495 + 2 * 40320 * 24
assert move_bytes + prune_bytes == 5_815_245
print("move sequences, coordinates and counts: OK")


def stickers(state):
    """The state as a permutation of 24 corner stickers and 24 edge stickers."""
    img = [0] * 48
    for i in range(8):
        for n in range(3):
            img[3 * state.cp[i] + n] = 3 * i + (n + state.co[i]) % 3
    for i in range(12):
        for n in range(2):
            img[24 + 2 * state.ep[i] + n] = 24 + 2 * i + (n + state.eo[i]) % 2
    return img


try:
    from sympy.combinatorics import Permutation, PermutationGroup
except ImportError:
    print("SymPy not installed: group orders skipped")
else:
    quarter_turns = [MOVES[3 * f] for f in range(6)]          # U R F D L B
    g1_gens = [MOVES[m] for m in (0, 9, 4, 7, 13, 16)]          # U D R2 F2 L2 B2
    order0 = PermutationGroup([Permutation(stickers(m)) for m in quarter_turns]).order()
    order1 = PermutationGroup([Permutation(stickers(m)) for m in g1_gens]).order()
    assert (order0, order1) == (G0, G1), (order0, order1)
    print(f"|G0| = {order0:,}  |G1| = {order1:,} (Schreier-Sims): OK")
