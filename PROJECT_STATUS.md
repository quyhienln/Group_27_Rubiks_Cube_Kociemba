# Project Status

**Last updated:** 2026-12-03
**Current phase:** M0: Repository Bootstrap
**M0 status:** Complete
**Implementation status:** Not started. No solver code exists.

## Milestones

| Milestone | Status |
|---|---|
| M0 Repository Bootstrap | Complete |
| M1 Cube Mathematical Model | Complete (2026-12-03): 123 tests pass, incl. geometric cross-check |
| M2 Foundational Search | Complete (2026-12-03): BFS, IDDFS, A*, IDA*, datasets, X1 and X2 reports |
| M3 Kociemba Phase 1 | Complete (2026-12-03): coordinates, move and pruning tables (incl. Phase 2 tables), Phase 1 search |
| M4 Kociemba Phase 2 and integrated solver | Complete (2026-12-03): Phase 2, solver, CLI, benchmark runner; 100/100 random states replay-verified |
| M5 Optimization and Research | Complete (2026-12-03): specialized Phase 2 (2.72x median, identical results), X5 time-budget study, D1 and D7 decided |
| M6 Verification and Benchmarking | Not started |
| M7 Visualization and Final Presentation | Complete (2026-12-03): local 3D playback UI and server; not yet checked in a real browser (see Known limitations) |

## Completed tasks (M0)

- Directory structure for source, tests, benchmarks, experiments, visualization, and data, with
  `.gitkeep` placeholders in empty directories.
- Root documents: README, CONTRIBUTING, PROJECT_STATUS.
- Technical documents 00–13 and ADR-0001.
- `.gitignore`, `.gitattributes`, and GitHub PR and issue templates.
- Private GitHub repository <https://github.com/quyhienln/rubiks-cube-kociemba>, default branch
  `main`; the bootstrap is the root commit of `main`.

## Pending work (M0)

None.

## Verified facts

Only repository structure and documentation can be verified at this stage.

- The directory structure matches the layout described in the README.
- The repository contains no Python, C++, JavaScript, or TypeScript source, no executable
  tests, no package manifests, no lockfiles, and no CI workflows.
- The remote `main` matches the local `main`, and the repository is private.

## Known limitations

- No algorithm has been implemented or tested. Nothing in this repository solves a cube.
- The primary Kociemba pages (kociemba.org) could not be reached on 2026-11-17 (connection
  refused). The cubie conventions, coordinate sizes, and search structure were instead
  cross-checked by reading Kociemba's reference implementation on GitHub. Items marked
  [verify] in [docs/05](docs/05-kociemba-two-phase.md) (notably the Phase 1 ≤ 12 and
  Phase 2 ≤ 18 move bounds) **must be checked against the primary pages before M3 starts**.
- All performance targets are provisional; no measurements exist.

## Open decisions

See [docs/12-risks-and-open-questions.md](docs/12-risks-and-open-questions.md). In summary:
Python-only or targeted C++; table design and memory budget; initial benchmark corpus; UI
scope; licensing and public release policy.

## Next approved milestone

**M1: Implement the canonical Rubik's Cube 3×3 state representation, legal move
operations, and state-validity verification.** Not started; begin with ADR-0002 (tooling).
