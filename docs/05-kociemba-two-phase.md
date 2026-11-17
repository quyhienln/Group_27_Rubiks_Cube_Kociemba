# 05: Kociemba's Two-Phase Algorithm

**Binding document** for coordinate and phase definitions. Changes require an ADR and owner
review ([CONTRIBUTING.md](../CONTRIBUTING.md#mathematical-correctness)).

> **Source status.** This description follows Herbert Kociemba's published explanation of the
> algorithm ([docs/13](13-references.md)). The kociemba.org pages could not be reached on
> 2026-11-17 (connection refused). What *was* checked on that date:
> group and coordinate sizes (arithmetic), and, by reading the source of Kociemba's reference
> implementation on GitHub, the coordinate sizes (`defs.py`), the solved slice coordinate being 0,
> the Phase 2 move set, the symmetry-reduced Phase 1 pruning table, and the Phase 1 search loop
> (`solver.py`). **Before M3 begins, a contributor must re-read the kociemba.org pages and
> confirm or correct every item marked [verify].** Items marked *(project decision)* are our choices,
> not facts about the algorithm.

## 1. Idea

Solving directly in the full cube group G (≈ 4.3 × 10¹⁹ states, [docs/03](03-mathematical-foundations.md))
needs heuristics too weak to be useful. The Two-Phase Algorithm splits the problem through the
subgroup

```text
G1 = <U, D, R2, L2, F2, B2>
```

- **Phase 1:** from the scrambled state, reach *any* state in G1, using all 18 moves.
- **Phase 2:** from that G1 state, reach the solved state, using only moves that stay in G1.

Each phase searches a space small enough to be described by a few integer **coordinates**,
with precomputed **move tables** (fast transitions) and **pruning tables** (admissible
heuristics) driving IDA\* ([docs/06](06-search-and-heuristics.md)).

## 2. Phase 1

### Goal

A state is in G1 exactly when all three hold:

1. All corner orientations are 0 (corners not twisted).
2. All edge orientations are 0 (edges not flipped).
3. The four UD-slice edges (FR, FL, BL, BR) are somewhere in the four UD-slice positions
   (their order within the slice does not matter).

### Moves

All 18 moves: U, U2, U', R, R2, R', F, F2, F', D, D2, D', L, L2, L', B, B2, B'.

### Coordinates

| Coordinate | Encodes | Range | Size |
|---|---|---|---|
| **twist** | Orientations of corners 0..6 as a base-3 number (corner 7 is implied by Σ co ≡ 0 mod 3) | 0 .. 2,186 | 3⁷ = **2,187** |
| **flip** | Orientations of edges 0..10 as a base-2 number (edge 11 is implied by Σ eo ≡ 0 mod 2) | 0 .. 2,047 | 2¹¹ = **2,048** |
| **slice** | Which 4 of the 12 edge positions hold the UD-slice edges (a combination, order ignored) | 0 .. 494 | C(12,4) = **495** |

The full Phase 1 space has 2,187 · 2,048 · 495 = **2,217,093,120** states, which equals the
number of cosets of G1 in G. Phase 1 is solved when twist = 0, flip = 0, and slice = the value
for "slice edges in slice positions". *(Project decision: the slice ranking will be defined so
that this goal value is 0; the exact ranking formula is written into this document during M3,
before code.)*

### Move tables

For each coordinate *c* and move *m*, `move_table_c[c][m]` is the coordinate after applying *m*.
Tables are built once by decoding each coordinate value to a representative cubie state, applying
the move with the `src/cube` rules, and re-encoding. Sizes: twist 2,187 × 18, flip 2,048 × 18,
slice 495 × 18 entries. Search then never touches full cube states.

### Pruning tables (heuristic)

A pruning table stores, for every value of a *projection* of the state, the exact number of
moves needed to solve that projection. Because solving the full Phase 1 problem also solves
each projection, the stored value is a **lower bound**, so the heuristic is admissible.

Baseline design (*project decision*, following the classic approach [verify]):

| Table | Entries | Heuristic contribution |
|---|---|---|
| twist × slice | 2,187 · 495 = 1,082,565 | exact distance to (twist = 0, slice = goal) |
| flip × slice | 2,048 · 495 = 1,013,760 | exact distance to (flip = 0, slice = goal) |

h₁(state) = max(twist×slice distance, flip×slice distance). The maximum of admissible
heuristics is admissible. Tables are filled by breadth-first search backwards from the goal over
the coordinate space using the move tables.

Stronger alternative to evaluate in M5: a single table over the full flip × slice × twist space,
made affordable by reducing it with the cube's symmetries. Kociemba's Python implementation does
this: flip × slice is reduced under the 16 symmetries of D4h to 64,430 equivalence classes, and
the table stores distances modulo 3 for 64,430 × 2,187 entries (`defs.py`, `solver.py`). Its
memory cost and benefit for *our* implementation must be measured, not assumed.

### Search

IDA\* over (twist, flip, slice) with bound *d₁* = h₁(start), h₁ + 1, ... A Phase 1 solution is a
sequence of length exactly *d₁* ending in G1.

Kociemba reports that every state can be brought into G1 in at most **12** moves (HTM) [verify].

## 3. Phase 2

### Starting point

A state in G1: orientations solved, slice edges in the slice.

### Moves

Only the 10 moves that keep a state in G1:

```text
U, U2, U', D, D2, D', R2, L2, F2, B2
```

Quarter turns of R, L, F, B are excluded because they twist corners, flip edges (F, B), or move
slice edges out of the slice (docs/04).

### Coordinates

| Coordinate | Encodes | Size |
|---|---|---|
| **corners** | Corner permutation | 8! = **40,320** |
| **ud_edges** | Permutation of the 8 U/D-layer edges (UR..DB) among the 8 U/D-layer positions | 8! = **40,320** |
| **slice_sorted** | Permutation of the 4 UD-slice edges among the 4 slice positions | 4! = **24** |

Goal: all three coordinates at their solved value. *(Project decision: solved = 0; permutation
ranking formula written into this document during M4, before code.)*

These coordinates are only meaningful inside G1. Phase 2 coordinates are therefore computed from
the **actual cube state** reached by applying the Phase 1 moves to the input state, not derived
from Phase 1 coordinates.

### Parity

In the cube group, corner parity equals edge parity (docs/03). Inside G1 the slice edges never
leave the slice, so the 12-edge permutation splits into a U/D-layer part and a slice part, and
its parity is parity(ud_edges) ⊕ parity(slice_sorted). Hence

parity(corners) = parity(ud_edges) ⊕ parity(slice_sorted),

and only half of the 40,320 · 40,320 · 24 coordinate combinations are reachable:

|G1| = 8! · 8! · 4! / 2 = **19,508,428,800**.

Consequences: pruning-table BFS will reach only the parity-consistent half of any table that
combines corners with both edge coordinates; unreachable entries must stay "unknown" and must
never be read for a valid state. Tests must check that every Phase 2 start state satisfies the
parity relation.

### Pruning tables

Baseline design (*project decision* [verify]):

| Table | Entries |
|---|---|
| corners × slice_sorted | 40,320 · 24 = 967,680 |
| ud_edges × slice_sorted | 40,320 · 24 = 967,680 |

h₂ = max of the two. Admissible for the same projection argument as Phase 1. Distances are
measured using the 10 Phase 2 moves only.

### Search

IDA\* with the 10 moves. Kociemba reports that every G1 state can be solved within G1 in at most
**18** moves (HTM) [verify]. Note that this bound concerns Phase 2 moves only; an optimal *global*
solution for a G1 state may leave G1 and be shorter.

## 4. Combining the phases

A complete solution is `phase1_moves + phase2_moves`, with length *d₁ + d₂*. Taking the first
Phase 1 solution and appending the first Phase 2 solution gives a **valid** solution of at most
12 + 18 = 30 moves [verify], but usually not a short one: a short Phase 1 solution may land on a G1
state that is far from solved.

### Why multiple Phase 1 candidates matter

The production-quality algorithm treats Phase 1 as a **generator of candidates**:

1. Run Phase 1 IDA\* at depth *d₁* and enumerate *every* Phase 1 solution of that length, not
   just the first; then continue with *d₁ + 1*, *d₁ + 2*, ...
2. For each candidate, run Phase 2 with an upper bound of `best_length - d₁ - 1`, where
   `best_length` is the shortest complete solution found so far. Phase 2 searches that cannot
   beat the current best are cut off immediately.
3. Record any improved solution; stop when the solution is at most a target length, when a time
   or node budget is exhausted, or when *d₁* reaches `best_length` (see below).

A longer Phase 1 solution often reaches a G1 state with a much shorter Phase 2 solution, so the
best total usually comes from a non-minimal Phase 1 candidate.

**Redundancy rule:** skip Phase 1 candidates whose last move is one of the Phase 2 moves (U, U2,
U', D, D2, D', R2, L2, F2, B2). If the last move keeps the state in G1, the state before it was
already in G1, so the shorter prefix was already a candidate and its Phase 2 search covers this
case.

### Valid, short, and optimal

| Term | Meaning | Guaranteed by |
|---|---|---|
| **Valid** | Replaying the moves solves the cube. | Any completed Phase 1 + Phase 2 search (and enforced by replay tests) |
| **Short** | Length at or below a chosen target, or the best found within a budget. | The candidate loop above, *if* it reaches the target before its limits |
| **Optimal** | No shorter solution exists for this state. | Only if the candidate loop is run until *d₁* reaches the best length found (see below), or by a separate optimal solver |

**The Two-Phase Algorithm does not in general guarantee optimal solutions.** In typical use it
is stopped early and returns a short, valid solution. Run to exhaustion it is optimal, by this
argument: take any optimal solution S of length L, and let *p* be its longest prefix after which
S uses only Phase 2 moves. The state after *p* is in G1 (the rest of S stays in G1 and ends
solved), the last move of *p* is not a Phase 2 move, so *p* is a Phase 1 candidate of length
≤ L, and Phase 2 search finds a completion of length ≤ L − |p|. Exhaustive search is, however,
far slower than an optimal solver designed for that purpose, and is not a project target.

Solution-length and runtime expectations for our implementation will be established only by
measurement in M4–M6 ([docs/09](09-benchmark-and-experiments.md)); no figures are claimed here.

## 5. Engineering notes (*project decisions*, provisional)

- Tables are generated at first use or by an explicit build step, cached on disk outside Git,
  and verified by checksum (docs/08).
- Phase 2 pruning tables use 1 byte per entry initially; packing (e.g. 4 bits or 2 bits per
  entry with distance mod 3) is an M5 optimization.
- Search inside both phases avoids same-face repeats and enforces an order on commuting
  opposite-face moves (docs/06).
- The solver accepts a target length and a time budget, and reports which limit ended the search.
  Kociemba's published results for his implementation show that the length obtained depends
  strongly on the time allowed per cube; we expect the same trade-off and will measure it
  (experiment X5).
- Kociemba's Python implementation also caps the Phase 2 search depth well below 18 inside the
  candidate loop (it prefers more Phase 1 candidates over long Phase 2 searches). Whether to do
  the same is an M5 experiment, not a baseline requirement.
- Kociemba's reference implementation is licensed **GPL-3.0**. It may be read and used for
  cross-checking results, but **no code may be copied into this repository** unless the licensing
  decision (docs/12, D5) explicitly allows it.
- Symmetry reduction, multi-threading, and searching from the inverse state in parallel are M5
  research options, not M3/M4 requirements.
