# 07: Architecture and Module Contracts

Each module below exists in `src/` or `visualization/` as named. Each entry is its contract:
purpose, inputs, outputs, invariants, and dependencies. Function bodies are deliberately absent;
read the source for them.

## Layering

```text
  src/kociemba ──imports──▶ src/search   (generic; imports nothing from src/)
       │
       └──────imports─────▶ src/cube     (imports nothing from src/)

  visualization/ ◀── move text only (no imports in either direction)
```

Dependency rules:

1. `src/cube` depends on the standard library only.
2. `src/search` depends on the standard library only. It is generic and knows nothing about cubes.
3. `src/kociemba` may import `src/cube` and `src/search`.
4. Nothing in `src/` imports from `visualization/`, `benchmarks/`, `experiments/`, or `tests/`.
5. `tests/`, `benchmarks/`, and `experiments/` may import from `src/`.

No microservices, plugin frameworks, dependency-injection containers, or abstract base classes
with one implementation. Plain modules and functions; small value types where useful.

## Directory responsibilities

| Directory | Responsibility |
|---|---|
| `src/cube/` | Cube states, move semantics, composition and inverse, legality checks, parsing/formatting of moves, scrambles. Coordinate-independent. |
| `src/search/` | Generic BFS, IDDFS, A\*, IDA\*; heuristic composition helpers; search statistics. |
| `src/kociemba/` | Coordinate encodings, move tables, pruning tables, Phase 1, Phase 2, solver orchestration. |
| `tests/unit/` | Example-based tests per module. |
| `tests/property/` | Property-based tests of invariants (random states and sequences). |
| `tests/integration/` | End-to-end solver tests with replay verification. |
| `tests/regression/` | Fixed states that once failed or are reference cases. |
| `tests/reference/` | Independent models that cross-check the cube model (`geometric_cube.py`, design/04 example 4). |
| `benchmarks/datasets/` | Versioned, deterministic benchmark inputs (small, human-curated, committed). |
| `benchmarks/results/` | Summarized results that a report cites (raw output is not committed). |
| `experiments/reports/` | Hypothesis-driven experiment reports. |
| `visualization/` | Optional 3D playback (M7). |
| `data/` | Small reference data (e.g. reference states from external sources). Generated tables are not stored here in Git. |

## Module contracts

### `src/cube/state.py`

- **Purpose:** the immutable cube state value (`cp, co, ep, eo`) as defined in
  [design/04](04-cube-model-and-validity.md); composition, inverse, equality, hashing, solved state.
- **Inputs:** four integer sequences.
- **Outputs:** state values.
- **Invariants:** composition follows the design/04 formulas exactly; `a * a⁻¹ = identity`;
  states are never mutated after construction.
- **Depends on:** `validation.py` (for checked construction).

### `src/cube/moves.py`

- **Purpose:** the 18 move states, move indices (design/02), applying moves and sequences,
  parsing and formatting notation, inverting sequences, scramble generation.
- **Inputs:** state, move index or text sequence, seed for scrambles.
- **Outputs:** new state; list of move indices; canonical text.
- **Invariants:** the six basic move definitions match the design/04 table; `X2 = X*X`,
  `X' = X*X*X`; legal input ⇒ legal output; parsing rejects unknown tokens with position;
  scrambles are deterministic for a given seed.
- **Depends on:** `state.py`.

### `src/cube/validation.py`

- **Purpose:** check V1–V5 (and later F1–F4) from design/04.
- **Inputs:** raw arrays or a state (later, facelet strings).
- **Outputs:** success, or an exception whose type/code identifies the violated constraint.
- **Invariants:** pure; never "repairs" a state; every constraint independently testable.
- **Depends on:** nothing in `src/` beyond simple shared constants.

### `src/cube/facelets.py`

- **Purpose:** convert between cube states and 54-character facelet strings (design/04 "Facelet
  numbering", [ADR-0003](decisions/0003-facelet-convention.md)).
- **Inputs:** a state, or a facelet string in any six colors (centers define the faces).
- **Outputs:** a facelet string over `URFDLB`, or a validated state.
- **Invariants:** `from_facelets(to_facelets(s)) = s` for every legal s; F1-F3 are checked before
  conversion and V1-V5 after it (F4), each raising `InvalidCubeError` with its code.
- **Depends on:** `state.py`, `validation.py`.

### `src/cube/problem.py`

- **Purpose:** the cube as a search problem (design/06): successor moves, redundancy-pruning rules,
  and a baseline heuristic.
- **Inputs:** a cube state; for pruning, the previous move index (or none) and the candidate move
  index.
- **Outputs:** `successors(state)` yields `(move index, next state)` for all 18 moves;
  `PRUNE_RULES` maps a rule name to a predicate; `misplaced_heuristic(state)` returns an integer.
- **Invariants:** `misplaced_heuristic` is admissible and consistent (one move changes at most 4
  corners and 4 edges). `same-face+opposite-order` allows opposite faces only in the order U then
  D, R then L, F then B.
- **Depends on:** `cube/moves.py`. Imports nothing from `src/search`; search code receives these
  functions as arguments.

### `src/search/ida_star.py`

- **Purpose:** generic IDA\*; also home to small generic BFS/IDDFS/A\* implementations for M2
  unless they grow large enough to merit separate modules (decide in M2, record here).
- **Inputs:** start state; `successors(state) -> iterable of (move, next_state)`;
  `is_goal(state)`; admissible `h(state) -> int`; optional depth limit, node budget, and a
  hook to prune move pairs (e.g. same-face repeats), a wall-clock `deadline`, and a
  `should_stop()` hook (polled every 256 nodes, returns a reason string or None). The depth
  limit of an enumeration may be a callable that is re-read before each deepening, so a caller
  can shrink it as better solutions are found.
- **Outputs:** a move list (or none), plus statistics: nodes expanded per iteration, final
  bound, elapsed time, and the reason for stopping (found, exhausted, budget, time, or any
  reason returned by `should_stop`).
- **Invariants:** with admissible h and no budget cut-off, the returned path is optimal for the
  given move set and goal; returns every solution at a bound when asked to enumerate (needed by
  Phase 1); never mutates states.
- **Depends on:** standard library only.

### `src/search/heuristics.py`

- **Purpose:** generic heuristic helpers: max-combination of admissible heuristics, BFS-based
  pattern-database construction over an abstract finite space given a move function.
- **Inputs:** move function on integer-coded states, space size, goal values.
- **Outputs:** distance arrays; combined heuristic functions.
- **Invariants:** BFS tables contain exact projected distances; unreached entries are marked
  explicitly (never 0).
- **Depends on:** standard library only.

### `src/kociemba/coordinates.py`

- **Purpose:** encode/decode Phase 1 coordinates (twist, flip, slice) and Phase 2 coordinates
  (corners, ud_edges, slice_sorted) per [design/05](05-kociemba-two-phase.md).
- **Inputs:** cube state ↔ integer.
- **Outputs:** integer in the documented range; for decode, a representative state.
- **Invariants:** `encode(decode(x)) = x` for every x in range; solved state encodes to the
  documented goal values; ranges exactly 2,187 / 2,048 / 495 / 40,320 / 40,320 / 24; Phase 2
  coordinates are only computed for states in G1 (else error).
- **Depends on:** `src/cube`.

### `src/kociemba/move_tables.py`

- **Purpose:** build, save, load, and checksum `T[coord][move] -> coord` for each coordinate.
- **Inputs:** coordinate definitions, move set.
- **Outputs:** tables (in memory; on-disk cache outside Git).
- **Invariants:** `T[c][m] = encode(decode(c) * move m)` for all c, m; deterministic; checksum
  recorded and verified on load.
- **Depends on:** `coordinates.py`, `src/cube`.

### `src/kociemba/pruning_tables.py`

- **Purpose:** build, save, load, and checksum the Phase 1 and Phase 2 pruning tables (design/05).
- **Inputs:** move tables, goal values, move set.
- **Outputs:** distance tables and lookup functions.
- **Invariants:** exact BFS distances in the projected space (hence admissible and consistent);
  goal entries are 0; Phase 2 tables use only Phase 2 moves; unreachable entries marked.
- **Depends on:** `move_tables.py`, `src/search/heuristics.py`.

### `src/kociemba/tables.py`

- **Purpose:** build or load every move and pruning table through the checksummed cache
  ([ADR-0004](decisions/0004-coordinate-ranking-and-table-cache.md)); `python -m kociemba.tables
  --record` regenerates `checksums.json`.
- **Inputs:** optional cache directory (default `data/generated/`, ignored by Git; override with
  `KOCIEMBA_TABLE_DIR`).
- **Outputs:** a `Tables` value: move tables, pruning tables, and the seconds spent (reported
  separately from solve time).
- **Invariants:** a table read from disk matches its recorded SHA-256; a rebuilt table that does
  not match raises `ChecksumError`; regeneration is deterministic.
- **Depends on:** `coordinates.py`, `move_tables.py`, `pruning_tables.py`.

### `src/kociemba/phase1.py`

- **Purpose:** enumerate Phase 1 solutions (all solutions of each length in increasing order).
- **Inputs:** Phase 1 coordinates of the start state, tables, maximum depth.
- **Outputs:** a lazy stream of move lists, each taking the state into G1.
- **Invariants:** every yielded sequence ends in G1; its last move is not a Phase 2 move (except
  the empty sequence when the start is already in G1); no same-face repeats.
- **Depends on:** `src/search/ida_star.py`, tables.

### `src/kociemba/phase2.py`

- **Purpose:** solve a G1 state to solved using only Phase 2 moves, within a given length bound.
- **Inputs:** cube state in G1, tables, maximum length.
- **Outputs:** move list or none (if no solution within the bound).
- **Invariants:** uses only the 10 Phase 2 moves; optimal within G1 for the bound; rejects
  non-G1 input; returns exactly what the generic IDA\* returns on the same coordinate problem
  (tested in `tests/integration/test_phase2_equivalence.py`).
- **Depends on:** tables, `coordinates.py`. Since M5 it is a specialized IDA\* rather than a
  call into `src/search/ida_star.py`, measured 2.7 times faster on the full solver
  (experiments/reports/2026-12-03-M5-phase2-specialization.md).

### `src/kociemba/solver.py`

- **Purpose:** public entry point; validates input, runs the candidate loop (design/05 §4), returns
  the best solution.
- **Inputs:** a cube state (facelet strings and scramble text are converted by the CLI); optional
  target length, time budget, node budget. Limits bind only once a first valid solution exists,
  so a valid answer (at most 12 + 18 moves) is always returned. No target and no limits means
  "run to exhaustion".
- **Outputs:** `SolveResult`: moves, canonical text, length (HTM), Phase 1/Phase 2 split,
  candidates examined, nodes per phase, `stop_reason` (target, time, nodes, exhausted),
  `proven_optimal`, table load seconds, solve seconds.
- **Invariants:** rejects illegal states before searching; every returned solution is replayed
  on the input and confirmed solved before returning (a failed replay is a bug and raises
  `SolverError`); returned moves are simplified at the phase junction (no same-face repeats);
  `proven_optimal` is True only when the candidate loop ran to exhaustion (design/05 §4).
- **Depends on:** everything above. Never on `visualization/`.

### `src/kociemba/__main__.py` (command line)

- **Commands:** `kociemba solve MOVES | --facelets S [--target N] [--time S] [--nodes N]
  [--exhaustive] [--json]`; `kociemba scramble [--seed N] [--length N] [--random-state]
  [--facelets]`; `kociemba build-tables`; `kociemba worker`. Also runnable as `python -m kociemba`.
- **Outputs:** human-readable report or, with `--json`, the `SolveResult` fields as JSON (this
  is the interface the visualization uses). `scramble` without `--seed` draws a fresh random
  seed and prints `seed: N` to stderr, so stdout holds only the scramble and `--seed N`
  reproduces it.
- **`worker`:** loads the tables once, then reads one JSON list of CLI arguments per stdin line
  and writes one line `{"code", "stdout", "stderr"}` per request, running the same `main()`. A
  line that is not a list answers code 2. Used by `visualization/serve.py` (ADR-0005 amendment).
- **Invariants:** exit code 0 on success, 2 on invalid input; the error message names the
  violated constraint code (V1–V5, F1–F3) or the bad move token and its position.

## Data flow (integrated solver)

```text
input state --validate--> legal state
  --encode phase1 coords--> IDA* phase1 (stream of candidates)
      for each candidate: apply moves to the real state --> G1 state
         --encode phase2 coords--> IDA* phase2 (bounded by best - d1 - 1)
         --> improved solution? record
  --> best solution --replay check--> output text + report
```

## Interface for visualization (M7)

The visualization receives only: the scramble or initial facelet string, and the solution as
canonical move text. It re-implements nothing from the solver beyond rendering, and it may be
replaced or deleted without affecting `src/`.
