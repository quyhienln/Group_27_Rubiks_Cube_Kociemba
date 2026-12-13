# 04: Cube Model and Validity

**Binding document.** Changes require an ADR and owner review ([CONTRIBUTING.md](CONTRIBUTING.md#mathematical-correctness)).

This document fixes the canonical internal representation, its indexing and orientation
conventions, the composition rule, the reference move definitions, the validity constraints,
and the planned interface of `src/cube`. It follows the cubie-level conventions used by
Herbert Kociemba ([design/13](13-references.md)), so that his published coordinate definitions
apply without translation.

> **Validation gate.** During M0 (2026-11-17) the conventions below were (a) checked for internal
> consistency with a throwaway script (each basic move is a permutation of order 4, preserves the
> twist/flip/parity invariants; the G1 generators preserve orientation and slice membership;
> `R U R' U'` has order 6 and `R U` order 105), and (b) compared by reading against the source of
> Kociemba's reference implementation (`cubie.py`, `enums.py` in
> [RubiksCube-TwophaseSolver](https://github.com/hkociemba/RubiksCube-TwophaseSolver)): the
> corner/edge/move orderings, the six move definitions, and the composition formulas match.
> No project code exists, so nothing has been *tested*. M1 must turn these checks into tests
> against reference states (see "Reference examples" below) before other code depends on them.
> If a discrepancy is found, stop and raise an ADR; do not patch around it.

## Canonical representation

A cube state is four fixed-length integer arrays:

| Field | Length | Values | Meaning |
|---|---|---|---|
| `cp` | 8 | permutation of 0..7 | `cp[i]` = the corner cubie that occupies corner position *i* |
| `co` | 8 | 0, 1, 2 | orientation of the corner cubie in position *i* |
| `ep` | 12 | permutation of 0..11 | `ep[i]` = the edge cubie that occupies edge position *i* |
| `eo` | 12 | 0, 1 | orientation of the edge cubie in position *i* |

This is the **"replaced-by"** convention: arrays are indexed by *position* and hold the
*cubie* found there. The solved state is `cp = ep = identity`, `co = eo = all zeros`.

States are treated as immutable values. Applying a move returns a new state.

## Indexing

Cubies and positions share names; cubie *k* "belongs" in position *k*.

**Corners** (index: name):
`0 URF, 1 UFL, 2 ULB, 3 UBR, 4 DFR, 5 DLF, 6 DBL, 7 DRB`

**Edges** (index: name):
`0 UR, 1 UF, 2 UL, 3 UB, 4 DR, 5 DF, 6 DL, 7 DB, 8 FR, 9 FL, 10 BL, 11 BR`

Edges 8–11 are the **UD-slice edges** (the middle layer between U and D). Edges 0–7 are the
**U/D-layer edges**.

## Orientation conventions

**Corner orientation.** Every corner has exactly one U or D sticker. The facelets of each corner
position are listed **clockwise** starting from its U/D facelet (e.g. URF: U, R, F; DFR: D, F, R).
`co[i]` is the index (0, 1, or 2) in that list of the facelet that shows the cubie's U/D color.
So `co = 0` means the U/D sticker is on the U or D face; `co = 1` means it is one step clockwise
from there; `co = 2` means two steps (equivalently one step counter-clockwise).

**Edge orientation.** Each edge position has a reference facelet: the U or D facelet for
U/D-layer positions, and the F or B facelet for slice positions (FR, FL, BL, BR). Each edge cubie
has a reference sticker defined the same way from its home position. `eo[i] = 0` if the cubie's
reference sticker lies on the position's reference facelet, otherwise 1.

Consequences of these conventions (verified for consistency in M0):

- U and D turns change no orientations.
- R, L, F, B quarter turns change corner orientations.
- Only F and B quarter turns change edge orientations (each flips 4 edges).
- All half turns preserve every orientation.

## Composition

States compose as group elements. `a * b` means **"apply a, then apply b"**:

```text
(a*b).cp[i] = a.cp[ b.cp[i] ]
(a*b).co[i] = ( a.co[ b.cp[i] ] + b.co[i] ) mod 3
(a*b).ep[i] = a.ep[ b.ep[i] ]
(a*b).eo[i] = ( a.eo[ b.ep[i] ] + b.eo[i] ) mod 2
```

Applying move *m* to state *s* is `s * M`, where *M* is the move's state below. The inverse of
*a* satisfies `a * a⁻¹ = a⁻¹ * a = identity`:

```text
inv.cp[a.cp[i]] = i         inv.co[a.cp[i]] = (-a.co[i]) mod 3
inv.ep[a.ep[i]] = i         inv.eo[a.ep[i]] = a.eo[i]
```

## Reference move definitions

The six clockwise quarter turns, as states. Arrays are in position order (corners URF..DRB,
edges UR..BR). `X2 = X*X`, `X' = X*X*X`.

| Move | cp | co | ep | eo |
|---|---|---|---|---|
| U | 3 0 1 2 4 5 6 7 | 0 0 0 0 0 0 0 0 | 3 0 1 2 4 5 6 7 8 9 10 11 | all 0 |
| R | 4 1 2 0 7 5 6 3 | 2 0 0 1 1 0 0 2 | 8 1 2 3 11 5 6 7 4 9 10 0 | all 0 |
| F | 1 5 2 3 0 4 6 7 | 1 2 0 0 2 1 0 0 | 0 9 2 3 4 8 6 7 1 5 10 11 | 0 1 0 0 0 1 0 0 1 1 0 0 |
| D | 0 1 2 3 5 6 7 4 | 0 0 0 0 0 0 0 0 | 0 1 2 3 5 6 7 4 8 9 10 11 | all 0 |
| L | 0 2 6 3 4 1 5 7 | 0 1 2 0 0 2 1 0 | 0 1 10 3 4 5 9 7 8 2 6 11 | all 0 |
| B | 0 1 3 7 4 5 2 6 | 0 0 1 2 0 0 2 1 | 0 1 2 11 4 5 6 10 8 9 3 7 | 0 0 0 1 0 0 0 1 0 0 1 1 |

Example reading: after U, position URF (0) holds cubie UBR (3), because a clockwise U turn
carries the back-right top corner to the front-right.

## Validity constraints

A state is **legal** (reachable from solved) if and only if all of these hold:

| ID | Constraint | Error if violated |
|---|---|---|
| V1 | `cp` is a permutation of 0..7 and `ep` a permutation of 0..11 (every cubie occurs exactly once). | duplicate or missing cubie |
| V2 | Every `co[i]` ∈ {0,1,2} and every `eo[i]` ∈ {0,1}; array lengths are 8 and 12. | malformed state |
| V3 | Σ co ≡ 0 (mod 3). | twisted corner |
| V4 | Σ eo ≡ 0 (mod 2). | flipped edge |
| V5 | parity(cp) = parity(ep). | permutation parity mismatch |

For facelet input (future), additional checks precede conversion:

| ID | Constraint |
|---|---|
| F1 | Exactly 54 facelets; exactly 9 of each of the 6 colors. |
| F2 | The 6 centers carry 6 distinct colors; these define the color-to-face mapping. |
| F3 | Every corner and edge triple/pair of stickers forms an existing cubie under that mapping, each cubie exactly once. |
| F4 | The resulting cubie state satisfies V1–V5. |

Validation must report *which* constraint failed. Solvers must refuse illegal states rather
than search for a nonexistent solution.

## Planned interface boundaries (`src/cube`)

Contracts only; no code exists. Names are provisional and fixed in
[design/07](07-architecture-and-module-contracts.md).

| Operation | Input | Output | Guarantees |
|---|---|---|---|
| Construct state | `cp, co, ep, eo` | state | Validates V1–V5 unless explicitly constructing for internal use from already-legal data |
| Solved state | none | identity state | |
| Validate | state | ok, or error naming V1–V5 | Pure, no side effects |
| Apply move | state, move index 0..17 | new state | Result is legal if input is legal |
| Apply sequence | state, list of moves or text | new state | Left-to-right application |
| Is solved | state | bool | True only for identity |
| Parse / format moves | text ↔ move indices | | Per [design/02](02-glossary-and-notation.md); rejects unknown tokens |
| Inverse sequence | moves | moves | Reversed order, each move inverted |
| Scramble | seed, length *or* "random state" | moves or state | Deterministic for a given seed |
| Facelet ↔ cubie | 54-char string ↔ state | | Checks F1–F4 |

**Facelet string format:** 54 characters, faces in order U, R, F, D, L, B, nine
facelets per face, each character one of `URFDLB` (the face whose center has that color). The
solved cube is `UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB`.

### Facelet numbering ([ADR-0003](decisions/0003-facelet-convention.md))

Each face is read row by row in the standard unfolded net below. U is seen from above with B at
the top; D is seen from below with F at the top; R, F, L, B are seen from outside with U at the
top. Facelet *Xk* is character `9 * face_index(X) + (k - 1)` of the string (U=0, R=1, F=2, D=3,
L=4, B=5), so U1 is character 0 and B9 is character 53.

```text
             +----------+
             | U1 U2 U3 |
             | U4 U5 U6 |
             | U7 U8 U9 |
  +----------+----------+----------+----------+
  | L1 L2 L3 | F1 F2 F3 | R1 R2 R3 | B1 B2 B3 |
  | L4 L5 L6 | F4 F5 F6 | R4 R5 R6 | B4 B5 B6 |
  | L7 L8 L9 | F7 F8 F9 | R7 R8 R9 | B7 B8 B9 |
  +----------+----------+----------+----------+
             | D1 D2 D3 |
             | D4 D5 D6 |
             | D7 D8 D9 |
             +----------+
```

**Corner facelets**, in orientation order (U/D facelet first, then clockwise):

| Corner | Facelets |
|---|---|
| 0 URF | U9 R1 F3 |
| 1 UFL | U7 F1 L3 |
| 2 ULB | U1 L1 B3 |
| 3 UBR | U3 B1 R3 |
| 4 DFR | D3 F9 R7 |
| 5 DLF | D1 L9 F7 |
| 6 DBL | D7 B9 L7 |
| 7 DRB | D9 R9 B7 |

**Edge facelets**, reference facelet first (U/D for layer edges, F/B for slice edges):

| Edge | Facelets | Edge | Facelets | Edge | Facelets |
|---|---|---|---|---|---|
| 0 UR | U6 R2 | 4 DR | D6 R8 | 8 FR | F6 R4 |
| 1 UF | U8 F2 | 5 DF | D2 F8 | 9 FL | F4 L6 |
| 2 UL | U4 L2 | 6 DL | D4 L8 | 10 BL | B6 L4 |
| 3 UB | U2 B2 | 7 DB | D8 B8 | 11 BR | B4 R6 |

**Conversion.** For corner position *i* holding cubie `cp[i]` with orientation `co[i]`, facelet
`(n + co[i]) mod 3` of position *i* shows sticker *n* of the cubie's home list, i.e. the color
of face letter *n* of the cubie's name. Edges are analogous with `eo` mod 2. Reading a facelet
string back finds, for each position, the cubie whose color set matches (F3) and the
orientation as the index of the U/D color (corners) or reference color (edges).

## Reference examples (required before M1 completes)

M1 must include tests that pin the conventions to examples that do not come from our own code:

1. Each basic move applied to solved equals the table above.
2. `R U R' U'` has order 6; `R U` has order 105; `U D` = `D U`; `R U` ≠ `U R`.
3. The "superflip" (all 12 edges flipped, everything else solved) is legal; a single flipped
   edge is illegal (V4); a single twisted corner is illegal (V3); a single swapped pair of
   corners is illegal (V5).
4. At least three scrambled states cross-checked against an independent source (for example
   the facelet strings produced by Kociemba's published solver for the same scramble), once
   facelet conversion exists.
