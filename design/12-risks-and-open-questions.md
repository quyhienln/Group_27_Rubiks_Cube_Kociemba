# 12: Risks and Open Questions

## Risk register

Likelihood and impact: L (low), M (medium), H (high).

| ID | Risk | Likelihood | Impact | Mitigation | Detection |
|---|---|---|---|---|---|
| R1 | **Incorrect move conventions** (wrong direction, wrong cubie cycle, wrong composition order) | M | H | Binding table in design/04; reference examples; ADR for any change | Move unit tests, order tests, independent reference states |
| R2 | **Invalid orientation or parity calculations** | M | H | Formulas fixed in design/04; property tests on every move | Invariant property tests; negative tests |
| R3 | **Heuristics that overestimate** (loses optimality inside phases, may miss short solutions) | M | H | Only BFS-derived projected distances; max (not sum) combination | Admissibility and consistency tests (design/08 §4) |
| R4 | **Incorrect pruning tables** (bugs in BFS fill, wrong goal, wrong move set for Phase 2) | M | H | Deterministic generation; checksums; exhaustive goal/entry checks | Table tests; IDA\* vs BFS cross-checks |
| R5 | **Coordinate encoding mismatches** between modules or contributors | M | H | Single `coordinates.py`; formulas written in design/05 before code | Exhaustive encode/decode and move-table consistency tests |
| R6 | **Excessive table memory** | M | M | Start with the small baseline tables of design/05; measure before adopting larger ones | Peak memory metric in benchmarks |
| R7 | **Performance regressions** | M | M | Benchmarks before/after for performance-relevant PRs | Benchmark comparison in PR template |
| R8 | **Non-reproducible benchmark conditions** | M | M | design/09 protocol: seeds, metadata, warm-up, repeated runs | Second contributor re-runs key results |
| R9 | **Unclear solution metrics** (mixing HTM/QTM, random-move vs random-state) | L | M | HTM default; labels required; dataset kind stated in every report | Review checklist |
| R10 | **Divergent implementations across contributors** | M | M | Contracts in design/07; owners; shared tests | Integration tests; review |
| R11 | **Primary references not yet re-verified** (kociemba.org unreachable during M0; conventions cross-checked only against the reference implementation's source) | M | M | Re-check gate before M3 (design/05 [verify] items) | M3 prerequisite checklist |
| R13 | **License contamination** from the GPL-3.0 reference implementation | L | H | Read and compare only; never copy code (design/05 §5) | Review |
| R12 | **Pure-Python speed insufficient** for interactive solving | M | M | Profile first; table packing; targeted C++ only via ADR | Benchmarks in M4/M5 |

## Open decisions

None of these is resolved. Each needs a recorded decision (ADR or status update) at the
milestone indicated.

| ID | Question | Options | Decide by |
|---|---|---|---|
| D1 | **Python only, or targeted C++ optimization?** | **Decided 2026-12-03:** pure Python for now. A specialized Phase 2 search gave a measured 2.72× median speedup ([M5 report](../sourcecode/experiments/reports/2026-12-03-M5-phase2-specialization.md)); C++ would need an ADR and before/after evidence | After M4 baseline measurements (M5) |
| D2 | **Exact table design and memory budget** | **Decided 2026-12-03 (baseline):** projected tables, one byte per pruning entry, no symmetry reduction; ten tables, 5.6 MB on disk, built in 36.1 s. Symmetry-reduced Phase 1 table and packing (X3, X6) deferred | M3 (baseline), M5 (upgrades) |
| D3 | **Initial benchmark corpus** | **Decided 2026-12-03:** `random-state` 1,000 states and `shallow-d1..8` 100 each, base seed 20261203 (`benchmarks/datasets.py`, version 1); runs may use a documented prefix (e.g. first 100); no external corpus yet | Start of M4 |
| D4 | **UI scope** | **Decided 2026-12-03:** interactive local playback UI plus a stdlib server that calls the CLI by subprocess ([ADR-0005](decisions/0005-visualization-scope.md)) | Before M7 |
| D5 | **Public release and licensing** | Stay private; publish with a chosen open-source license; publish documentation only | Before any public release |
| D6 | **Python version and tooling** (manifest format, test runner, formatter, type checker) | **Decided 2026-12-03:** [ADR-0002](decisions/0002-python-tooling.md) | Start of M1 (ADR) |
| D7 | **Default target length and time budget** for the solver | **Decided 2026-12-03:** target 22, time 5 s ([X5 report](../sourcecode/experiments/reports/2026-12-03-X5-time-budget.md)) | After M4 measurements |
| D8 | **Facelet input** priority (M1 vs later) | **Decided 2026-12-03:** in M1, [ADR-0003](decisions/0003-facelet-convention.md) | During M1 |

## Questions to re-check against primary sources (before M3)

- Exact Phase 1 and Phase 2 maximum depths as reported by Kociemba (design/05 [verify]).
- The pruning-table combinations Kociemba used originally and in later implementations.
- Kociemba's exact coordinate ranking conventions (if we choose to match them for cross-checking).
