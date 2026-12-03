# Project Status

**Last updated:** 2026-12-03
**Current phase:** All milestones M0 to M7 complete on branch `feat/complete-solver` (not merged
into `main`, not pushed).
**Implementation status:** Working pure-Python Two-Phase solver, CLI, benchmark harness and local
playback UI. Every solution is replay-verified before it is returned.

## Milestones

| Milestone | Status | Commit |
|---|---|---|
| M0 Repository Bootstrap | Complete (2026-11-17) | `d8b43db` (on `main`) |
| M1 Cube Mathematical Model | Complete: cubie model, 18 moves, validity V1 to V5 and F1 to F4, facelets, geometric cross-check | `747d8ba` |
| M2 Foundational Search | Complete: BFS, IDDFS, A\*, IDA\*, datasets, X1 and X2 reports | `373164f` |
| M3 Kociemba Phase 1 | Complete: coordinates, move and pruning tables with checksums, Phase 1 search | `1cb59ae` |
| M4 Phase 2 and integrated solver | Complete: Phase 2, solver, CLI, benchmark runner, M4 baseline | `1801fe6` |
| M5 Optimization and Research | Complete: specialized Phase 2 (2.72x median, identical results), X5 time-budget study, D1 and D7 decided | `a118054` |
| M6 Verification and Benchmarking | Complete: regression corpus, final benchmark (3 runs), docs/01 targets assessed | `b694a31` and the final commit |
| M7 Visualization and Final Presentation | Complete, with one open check: the UI has not been opened in a real browser (see Known limitations) | `63f9fb7` |

## Verified facts

Each fact below was checked by running something on 2026-12-03, on an Intel Core i7-14700HX,
Windows 11, CPython 3.15.0, Node 24.

- Tests: 411 fast tests pass (`pytest`) and 233 slow tests pass (`pytest -m slow`): table build
  and checksums, Phase 1 and 2 integration, and 230 regression solves. The 5 JS tests of the UI
  move engine pass (`node --test visualization/frontend/tests/*.test.mjs`).
- The move table and facelet maps of docs/04 agree with an independent 3D sticker model
  (`tests/reference/geometric_cube.py`) for all 18 moves and random sequences.
- Mutation checks: deliberately broken versions of key lines in the cube model, tables, Phase 1,
  Phase 2 and solver were caught by the tests. One Phase 2 mutant (goal test before bound test)
  is equivalent and is documented as such.
- All ten tables regenerate byte-identically to the SHA-256 checksums in
  `src/kociemba/checksums.json`. Building them takes 36.1 s (single measurement); they occupy
  5.6 MB on disk.
- Final benchmark ([report](benchmarks/results/2026-12-03-final-benchmark.md), commit `63f9fb7`,
  clean tree, 3 runs): 1000/1000 random states and 100/100 25-move scrambles solved and
  replay-verified in every run. Random states at target 22 / 5 s: median 151 to 195 ms, p99 1.9
  to 2.7 s, mean length 21.63 HTM; 998 to 999 of 1,000 reached the target.
- docs/01 status: correctness, completeness and quality criteria are covered by the test
  suite; P1 met, P2 met for 99.8% or more of random states, P3 met (budget set in M6), P4 met
  (single measurement).

## Known limitations

- **The UI was never opened in a real browser.** Its move engine is tested against fixtures
  produced by the Python model, and the server's HTTP API is tested, but the rendering,
  animation and controls have only been syntax-checked. Chrome was not reachable from the
  session that built it. Open `python visualization/serve.py` and check it before relying on it.
- One random state (`rs-0747`) misses the 22-move target within 5 s and gets a valid 23-move
  answer; another (`rs-0186`) sits on the time boundary.
- No second contributor has re-run the benchmark or the experiments. All timings come from one
  machine; run-to-run variation of up to 2x was observed.
- Phase 1 still uses the generic search from `src/search`; only Phase 2 was specialized.
- Experiments X3 (symmetry tables), X4 (move ordering), X6 (table packing) and X7 (target cap)
  were not done.
- Solutions are short, not proven optimal: `proven_optimal` is only true when the candidate loop
  runs to exhaustion, which X5 never saw within 10 s on a random state.
- docs/05 still carries one `[verify]` marker: the primary kociemba.org pages could not be
  reached; the bounds were cross-checked against the reference implementation and by the tests.
- Licensing is undecided (D5); the repository stays private.

## Open decisions

D5 (public release and licensing). All other decisions in
[docs/12](docs/12-risks-and-open-questions.md) are recorded as decided.

## Next steps

1. Open the UI in a browser and fix whatever the visual check finds.
2. Review `feat/complete-solver` and decide whether to merge it into `main` and push.
3. Optional research: X4 move ordering, specialized Phase 1, X3 symmetry-reduced tables.
