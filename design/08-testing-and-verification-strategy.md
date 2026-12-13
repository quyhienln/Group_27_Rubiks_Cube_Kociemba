# 08: Testing and Verification Strategy

This document defines what is tested, how, and in which milestone. Every table below is implemented (2026-12-03); the file implementing each section is listed under "Where".
Development is test-driven ([CONTRIBUTING.md](CONTRIBUTING.md#tests)): every test below is written first,
observed failing, and then made to pass.

## Tooling (provisional)

- Test runner: `pytest` ([ADR-0002](decisions/0002-python-tooling.md)); `pytest -m slow` runs the slow tier. The browser cube model is tested with `node --test` (ADR-0005).
- Property-based testing: `hypothesis` or an equivalent seeded random generator.
- All randomness is seeded; seeds are printed on failure so failures reproduce.

## Test layers

| Layer | Location | Scope | Speed target |
|---|---|---|---|
| Unit | `tests/unit/` | Single function or module, fixed examples | Whole layer in seconds |
| Property | `tests/property/` | Invariants over many random states/sequences | Seconds to a minute (bounded example counts) |
| Integration | `tests/integration/` | Full solver on real inputs, replay-verified | Minutes; tables built once per session |
| Regression | `tests/regression/` | Fixed inputs with known expected behaviour | Fast |

Slow tests (table generation, large corpora) are marked so the default run stays fast, and are
run before every merge that touches `src/kociemba/`.

## 1. Move correctness (M1)

| Test | Kind |
|---|---|
| Each of the 6 basic moves applied to solved equals the design/04 table | Unit |
| `m * m⁻¹ = identity` for all 18 moves | Unit |
| Quarter turn ×4 = identity; half turn ×2 = identity; quarter turn ×2 = half turn | Unit |
| `U D = D U` (and for R/L, F/B); `R U ≠ U R` | Unit |
| Order of `R U R' U'` is 6; order of `R U` is 105 | Unit |
| Sequence followed by its inverse sequence = identity, for random sequences | Property |
| Parsing then formatting a canonical sequence returns the same text; invalid tokens are rejected with position | Unit + property |

## 2. Representation correctness (M1)

| Test | Kind |
|---|---|
| Random sequences from solved always produce states passing V1–V5 | Property |
| Σco mod 3, Σeo mod 2 are preserved by every move | Property |
| parity(cp) = parity(ep) after every move; each quarter turn flips both parities | Property |
| Composition is associative on random triples; `(ab)⁻¹ = b⁻¹a⁻¹` | Property |
| `is_solved` is true only for the identity | Unit + property |
| Scramble generation is deterministic per seed | Unit |

## 3. Coordinate correctness (M3, M4)

| Test | Kind |
|---|---|
| `encode(decode(x)) = x` for **every** x in each coordinate range (exhaustive; ranges are small) | Unit |
| Solved state encodes to the documented goal values | Unit |
| Coordinate ranges are exactly 2,187 / 2,048 / 495 / 40,320 / 40,320 / 24 | Unit |
| Move-table consistency: `T[encode(s)][m] = encode(s * m)` for random states s and all moves | Property |
| Move tables: applying a move then its inverse returns the original coordinate for every entry | Unit (exhaustive) |
| Phase 2 coordinates refuse non-G1 states | Unit |
| Table checksums match recorded values after regeneration | Integration |

## 4. Heuristic correctness (M2–M4)

| Test | Kind |
|---|---|
| Pruning table goal entries are 0; no reachable entry is left unmarked | Unit |
| **Admissibility:** for random states with known optimal distance (from BFS at shallow depth, or from IDA\* with a trivially admissible h), h ≤ true distance | Property |
| **Consistency:** for random states and all moves, `|h(s) − h(s·m)| ≤ 1` | Property |
| IDA\* and BFS agree on optimal length for random shallow scrambles (depth ≤ 6) | Integration |

## 5. Algorithm correctness (M2–M4)

| Test | Kind |
|---|---|
| Every Phase 1 output reaches G1 (twist = 0, flip = 0, slice edges in slice), verified on the real cube state, not only on coordinates | Integration |
| Phase 1 outputs do not end with a Phase 2 move (except the empty solution) | Property |
| Phase 2 output contains only the 10 Phase 2 moves | Property |
| Every Phase 2 start state satisfies the parity relation of design/05 | Property |
| **Replay:** for every solver output, `input * solution = solved` | Integration (every solve) |
| Solver rejects illegal input before searching | Unit |
| Solver report fields are consistent (length = Phase 1 + Phase 2 lengths, HTM) | Unit |

## 6. Negative tests (M1, later facelets)

Each must raise the specific error for its constraint (design/04):

| Input | Expected |
|---|---|
| Duplicate corner or edge cubie (V1) | duplicate/missing cubie error |
| Wrong array length or out-of-range orientation (V2) | malformed state error |
| Single twisted corner (Σco ≢ 0 mod 3) (V3) | twisted-corner error |
| Single flipped edge (Σeo ≢ 0 mod 2) (V4) | flipped-edge error |
| Two corners swapped, edges solved (V5) | parity error |
| Facelet string with wrong length, wrong color counts, duplicate center colors, or impossible sticker combinations (F1–F3) | specific facelet error |
| Unknown move token (`X`, `r`, `M`, `U3`) | parse error with position |

## 7. Regression tests

- **Deterministic scrambles:** a fixed file of seeded scrambles (in `benchmarks/datasets/` or
  `tests/regression/`) solved and replay-verified on every run.
- **Previously failed states:** every bug fix adds the failing input here, with a link to the
  issue.
- **Reference comparisons:** where an independent solver is available (e.g. Kociemba's published
  implementation, [design/13](13-references.md)), compare *validity* and *coordinate values* for the
  same input. Do not require identical solutions; solution choice legitimately differs.
- **Superflip** and other well-known positions as fixed cases once the solver exists.

## Evidence rules

- A PR reports the exact test command and its summary output.
- A test that passes on its first run was never shown to fail and must be checked (temporarily
  break the code or the expectation) before it is trusted.
- Never relax an assertion to make a test pass (CONTRIBUTING.md).
- Tests that passed on their first run were checked by **mutation**: the code was changed
  temporarily (for example a twist digit order reversed, an overestimating heuristic, a removed
  replay check, a reversed CSS rotation) and the test was required to fail. One mutant survived
  and was shown to be equivalent (Phase 2 goal-before-bound check; see the M5 report).

## Where

| Section | Files |
|---|---|
| 1, 2, 6 | `tests/unit/test_{validation,state,moves,facelets}.py`, `tests/property/test_cube_properties.py` |
| Independent reference (design/04 example 4) | `tests/reference/` (geometric sticker model) |
| 3 | `tests/unit/test_{coordinates,move_tables}.py` |
| 4 | `tests/unit/test_{pruning_tables,problem,heuristics}.py`, `tests/integration/test_search_on_cube.py` |
| 5 | `tests/integration/test_{phase1,phase2,phase2_equivalence,solver,cli}.py` |
| 7 | `tests/regression/test_regression_corpus.py` |
| Visualization | `tests/integration/test_{serve,ui_fixtures}.py`, `visualization/frontend/tests/` |
