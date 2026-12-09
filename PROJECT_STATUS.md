# Project Status

**Last updated:** 2026-12-03
**Current phase:** MVP complete: milestones M0 to M7 on branch `feat/complete-solver` (not merged
into `main`, not pushed), plus a UI performance and usability pass.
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
| M6 Verification and Benchmarking | Complete: regression corpus, final benchmark (3 runs), docs/01 targets assessed | `b694a31`, `87af12c` |
| M7 Visualization and Final Presentation | Complete: playback UI checked end to end in headless Edge; worker process, queued playback, keyboard shortcuts | `63f9fb7` and later |

## Verified facts

Each fact below was checked by running something on 2026-12-03, on an Intel Core i7-14700HX,
Windows 11, CPython 3.15.0, Node 24, Microsoft Edge 158 (headless).

- Tests: 414 fast tests pass (`pytest`) and 233 slow tests pass (`pytest -m slow`): table build
  and checksums, Phase 1 and 2 integration, and 230 regression solves. 13 JS tests pass
  (`node --test visualization/frontend/tests/*.test.mjs`): the UI move engine against Python
  fixtures, and the playback controller.
- The move table and facelet maps of docs/04 agree with an independent 3D sticker model
  (`tests/reference/geometric_cube.py`) for all 18 moves and random sequences.
- The docs/05 bounds (Phase 1 at most 12 moves, Phase 2 at most 18, first solution at most 30)
  were confirmed against kociemba.org during M3 (docs/05, "Re-check gate").
- Mutation checks: deliberately broken versions of key lines in the cube model, tables, Phase 1,
  Phase 2, solver, UI server worker and playback controller were caught by the tests. One
  Phase 2 mutant (goal test before bound test) is equivalent and is documented as such.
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
- UI, driven in headless Edge over the DevTools protocol (scripts kept outside the repository):
  scramble, solve, play to the solved cube, drag to orbit, keyboard shortcuts, and a late solve
  answer being discarded after the cube changed all worked, with no page errors; no horizontal
  scroll at 390 px wide. Playback had no frame over 34 ms at 4 or 8 moves per second (worst 12 ms).
  Server overhead per request fell from about 127 ms to 1.3 ms (median of 7) with the worker
  process; 10 quick step clicks now give 10 turns (previously 1).

- 2026-12-09: `kociemba scramble` without `--seed` draws a fresh random seed and prints it to
  stderr (it used to repeat seed 0). After the change: 416 fast tests (`pytest`) and 13 JS tests
  pass; the slow tier was not re-run (no solver code changed).

## Known limitations

- The UI was checked in headless Edge (Chromium), not visually by a person, and not in Firefox
  or Safari.
- One random state (`rs-0747`) misses the 22-move target within 5 s and gets a valid 23-move
  answer; another (`rs-0186`) sits on the time boundary.
- No second contributor has re-run the benchmark or the experiments. All timings come from one
  machine; run-to-run variation of up to 2x was observed.
- Phase 1 still uses the generic search from `src/search`; only Phase 2 was specialized.
- Experiments X3 (symmetry tables), X4 (move ordering), X6 (table packing) and X7 (target cap)
  were not done.
- Solutions are short, not proven optimal: `proven_optimal` is only true when the candidate loop
  runs to exhaustion, which X5 never saw within 10 s on a random state.
- The UI server handles one solve at a time (a local, single-user tool).
- Licensing is undecided (D5); the repository stays private.

## Open decisions

D5 (public release and licensing). All other decisions in
[docs/12](docs/12-risks-and-open-questions.md) are recorded as decided.

## Next steps

1. Review `feat/complete-solver` and decide whether to merge it into `main` and push.
2. Decide D5 (licensing) if the project is to be published.
3. Optional research: X4 move ordering, specialized Phase 1, X3 symmetry-reduced tables.
