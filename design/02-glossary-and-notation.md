# 02: Glossary and Notation

**Binding document.** Changes require an ADR and owner review ([CONTRIBUTING.md](CONTRIBUTING.md#mathematical-correctness)).

## Faces and orientation of the whole cube

The cube is held in a fixed reference orientation. Centers never move under face turns, so
they define the faces:

| Letter | Face | Reference color (convention only) |
|---|---|---|
| U | Up | White |
| R | Right | Red |
| F | Front | Green |
| D | Down | Yellow |
| L | Left | Orange |
| B | Back | Blue |

The canonical face order used everywhere in code and data is **U, R, F, D, L, B**. Colors are
only labels for facelet input and display; the solver works with faces, not colors.

## Moves (Singmaster notation)

| Token | Meaning |
|---|---|
| `X` | Quarter turn of face X, 90° **clockwise as seen when looking directly at face X** |
| `X'` | Quarter turn of face X, 90° counter-clockwise (the "prime" or inverse move) |
| `X2` | Half turn of face X, 180°. Direction does not matter; `X2` is its own inverse. |

where X ∈ {U, R, F, D, L, B}. This gives the **18 basic moves**.

Not supported until an ADR adds them: slice moves (M, E, S), wide moves (Rw, r), whole-cube
rotations (x, y, z), and the token `X2'` (input may later be accepted as an alias of `X2`,
but output never uses it).

### Move indices

For tables and arrays, move *m* has index `3 * face + (power - 1)`, with face index from the
order U=0, R=1, F=2, D=3, L=4, B=5 and power 1 = `X`, 2 = `X2`, 3 = `X'`.

| Face | X | X2 | X' |
|---|---|---|---|
| U | 0 | 1 | 2 |
| R | 3 | 4 | 5 |
| F | 6 | 7 | 8 |
| D | 9 | 10 | 11 |
| L | 12 | 13 | 14 |
| B | 15 | 16 | 17 |

## Move sequences

- **Text form:** tokens separated by single spaces, for example `R U R' U' F2`. The parser
  accepts any run of whitespace between tokens and leading/trailing whitespace; it rejects
  any token not in the table above with an error naming the token and its position.
  Lowercase letters are rejected (they conventionally mean wide moves).
- **Internal form:** a list of move indices.
- **Interpretation:** moves are applied left to right. `R U` means "turn R, then turn U".
- **Empty sequence:** the empty string is a valid sequence of length 0 (identity).
- **Output form:** canonical tokens joined by single spaces; no trailing whitespace.

### Inverse sequence

The inverse of `m1 m2 … mk` is `mk⁻¹ … m2⁻¹ m1⁻¹`: reverse the order and invert each move
(`X` ↔ `X'`, `X2` unchanged). Example: the inverse of `R U F2` is `F2 U' R'`.

### Scramble

A move sequence applied to the solved cube to produce a test state. A **random-move scramble**
(n uniformly random moves, usually with immediate same-face repeats excluded) is *not* the same
as a **random-state scramble** (a state drawn uniformly from all legal states). See
[design/09](09-benchmark-and-experiments.md).

## Metrics

| Metric | Counts | Status |
|---|---|---|
| **HTM** (Half-Turn Metric, also called face-turn metric, FTM) | Every `X`, `X'`, `X2` counts as **1** move | **Default** for all solution lengths, search depths, and reports |
| **QTM** (Quarter-Turn Metric) | `X`, `X'` count 1; `X2` counts **2** | Reported only when explicitly labelled "QTM" |
| STM, ETM, others | Slice/execution metrics | Out of scope |

Any length reported without a metric label is HTM. Heuristics, pruning tables, and depth bounds
are all defined in HTM unless a document says otherwise.

## Representation terms

| Term | Definition |
|---|---|
| **Cubie** | One of the 26 visible physical pieces. Centers (6) are fixed; the solver tracks 8 **corner** cubies and 12 **edge** cubies. |
| **Facelet** | One of the 54 colored stickers (9 per face). |
| **Cubie representation** | State as permutation + orientation of corners and edges (`cp, co, ep, eo`). The canonical internal form. |
| **Facelet representation** | State as 54 colors. Used for input/output and display only. |
| **Corner permutation (cp)** | `cp[i]` = which corner cubie currently sits in corner position *i*. |
| **Edge permutation (ep)** | `ep[i]` = which edge cubie currently sits in edge position *i*. |
| **Corner orientation (co)** | Twist of the corner in position *i*: 0, 1 (clockwise), or 2 (counter-clockwise). |
| **Edge orientation (eo)** | Flip of the edge in position *i*: 0 (good) or 1 (flipped). |
| **Parity** | Whether a permutation is even or odd (number of transpositions mod 2). |

Exact definitions and index tables are in [design/04](04-cube-model-and-validity.md).

## Search terms

| Term | Definition |
|---|---|
| **State space** | Graph whose nodes are cube states and whose edges are moves. |
| **Branching factor** | Number of successors per node: 18 in HTM before redundancy pruning. |
| **Heuristic h(s)** | Estimate of the remaining distance from s to the goal. |
| **Admissible** | h(s) never exceeds the true remaining distance. Required for optimality of A\*/IDA\*. |
| **Consistent (monotone)** | h(s) ≤ 1 + h(s') for every move s → s'. Implies admissibility. |
| **Pattern database / pruning table** | Precomputed table of exact distances in an abstracted (projected) space, used as an admissible heuristic. |
| **IDA\*** | Iterative-Deepening A\*: depth-first search bounded by f = g + h, with the bound raised each iteration. |
| **Coordinate** | An integer that encodes one aspect of a state (e.g. all corner orientations) in a dense range 0..N-1. |
| **Move table** | Table `T[coord][move] -> coord` giving the coordinate after a move. |

## Group-theory terms

| Term | Definition |
|---|---|
| **Cube group G** | All states reachable from solved, with composition of move sequences as the operation. |
| **Subgroup** | A subset of G closed under composition and inverses, e.g. G1. |
| **G1** | `<U, D, R2, L2, F2, B2>`: the states reachable from solved using only these moves. |
| **Coset** | A set of the form G1·g. Phase 1 of Kociemba's algorithm finds a path from the scrambled state into G1. |
