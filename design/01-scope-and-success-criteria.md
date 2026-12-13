# 01: Scope and Success Criteria

Each criterion has an ID so tests, PRs, and reports can refer to it. "Provisional" means the
value is a planning target, to be confirmed or revised by measurement. Status as of 2026-12-03.

## Correctness

| ID | Criterion | Milestone |
|---|---|---|
| C1 | Every constructed or parsed state is checked against all invariants in [design/04](04-cube-model-and-validity.md); illegal states are rejected with a specific error naming the violated invariant. | M1 |
| C2 | All 18 moves match the reference move definitions in design/04 exactly (cp, co, ep, eo). | M1 |
| C3 | For every move m: m followed by m⁻¹ is the identity; quarter turns have order 4; half turns have order 2. | M1 |
| C4 | Solved-state detection is exact: true for the identity state only. | M1 |
| C5 | Every solution returned by any solver, when replayed on its input state, yields the solved state. Zero exceptions are tolerated. | M2–M6 |
| C6 | Phase 1 output states belong to G1; Phase 2 output contains only G1 moves. | M3–M4 |

## Algorithm completeness

| ID | Criterion | Milestone |
|---|---|---|
| A1 | BFS and iterative deepening DFS implemented and verified on shallow scrambles. | M2 |
| A2 | Generic IDA\* with pluggable admissible heuristic; finds optimal solutions on shallow scrambles (cross-checked against BFS). | M2 |
| A3 | Phase 1: coordinates, move tables, pruning tables, IDA\* search to G1. | M3 |
| A4 | Phase 2: coordinates, move tables, pruning tables, IDA\* search to solved state within G1. | M4 |
| A5 | Integrated Two-Phase solver that examines multiple Phase 1 candidates and returns the shortest combined solution found within its limits. | M4 |

## Engineering quality

| ID | Criterion | Milestone |
|---|---|---|
| E1 | Unit, property-based, integration, and regression tests as specified in [design/08](08-testing-and-verification-strategy.md); all pass on `main`. | M1 onward |
| E2 | Module contracts in [design/07](07-architecture-and-module-contracts.md) match the code. | M1 onward |
| E3 | Experiments reproducible from a documented command, seed, and dataset version. | M5–M6 |
| E4 | Invalid input yields clear exceptions, never wrong solutions or silent failure. | M1 onward |
| E5 | Tables regenerate deterministically; a checksum of each table is recorded and checked. | M3–M4 |

## Research quality

| ID | Criterion | Milestone |
|---|---|---|
| R1 | Every experiment states a hypothesis before it is run. | M5 |
| R2 | Comparisons change one factor at a time against a documented baseline. | M5 |
| R3 | Results report distributions (median, percentiles, spread), not single runs. | M5–M6 |
| R4 | Each report states limitations and threats to validity. | M5–M6 |

## Provisional performance targets

These are targets, not results. They apply to the integrated solver on uniformly random legal
states ([design/09](09-benchmark-and-experiments.md)), measured in HTM, excluding table
generation time.

| ID | Target | Status |
|---|---|---|
| P1 | 100% of benchmark states solved and replay-verified. Measured: 1000/1000 `random-state` and 100/100 `random-move-25` in each of 3 runs ([final benchmark](../sourcecode/benchmarks/results/2026-12-03-final-benchmark.md)). | Met |
| P2 | A documented, configurable cap on solution length; the solver keeps searching Phase 1 candidates until the cap is met or a time limit expires. Implemented (`--target`, `--time`, `--nodes`). Provisional default: target 22 HTM, 5 s; the M4 baseline reached 22 on 100/100 random states ([benchmarks/results/2026-12-03-m4-baseline.md](../sourcecode/benchmarks/results/2026-12-03-m4-baseline.md)). Confirmed by X5 (mean length 22.83 for the first solution, 21.07 after 1 s, 20.57 after 10 s; [report](../sourcecode/experiments/reports/2026-12-03-X5-time-budget.md)). Final benchmark ([final benchmark](../sourcecode/benchmarks/results/2026-12-03-final-benchmark.md)): target reached on 998 to 999 of 1,000 random states; `rs-0747` needs more than 5 s and gets a valid 23-move answer. | Met for 99.8% or more of random states, not all |
| P3 | Median solve time per state within a set budget. Budget (set in M6 from the final benchmark): at target 22, median at most 250 ms and p99 at most 3 s on random states, on the reference machine. Measured over 3 runs of 1,000 states: median 151.1 to 194.8 ms, p99 1,900 to 2,685 ms ([final benchmark](../sourcecode/benchmarks/results/2026-12-03-final-benchmark.md)). | Met (one machine) |
| P4 | Table generation completes in a documented time on reference hardware; tables fit the memory budget decided in [design/12](12-risks-and-open-questions.md). Measured: all ten tables built in 36.1 s once (i7-14700HX, CPython 3.15.0); 5.6 MB on disk (D2 baseline). Single measurement. | Met (single measurement) |

Targets become firm only through an update to this document backed by an experiment report.
