# Rubik's Cube Solver using Kociemba Algorithm

> **Current status: Documentation and architecture bootstrap complete; implementation not started.**
>
> There is no solver, no executable code, and no user interface in this repository yet.
> See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the authoritative progress record.

## What this project is

A research-oriented implementation of a 3×3×3 Rubik's Cube solver, built from first
principles. The work progresses from a mathematically precise model of the cube, through
classical state-space search (BFS, iterative deepening, A\*, IDA\*), to Herbert Kociemba's
**Two-Phase Algorithm**, followed by verification, benchmarking, and optional 3D visualization.

## Why it exists

The cube is a compact, well-defined, enormous search problem — about 4.3 × 10¹⁹ reachable
states — that makes the strengths and limits of classical AI search very concrete. The
project exists to:

- build a solver whose correctness can be argued and tested, not just observed;
- demonstrate admissible heuristics, pattern databases (pruning tables), and IDA\* on a
  real problem;
- practise algorithm engineering: coordinate encodings, precomputed tables, memory/time
  trade-offs, and reproducible measurement.

## Rubik solving as classical AI

| Search concept | Rubik's Cube instance |
|---|---|
| State | An arrangement of the 8 corner and 12 edge cubies (permutation + orientation) |
| Actions | The 18 face turns in the Half-Turn Metric (U, U', U2, … B2) |
| Goal test | The state equals the solved state |
| Path cost | Number of moves (HTM by default; see [glossary](docs/02-glossary-and-notation.md)) |
| Heuristic | A lower bound on remaining moves, read from a precomputed pruning table |
| Algorithm | IDA\* — memory-light, optimal with an admissible heuristic |

No machine learning is involved. The "intelligence" is search guided by provably admissible
heuristics.

## What Kociemba's algorithm does

The Two-Phase Algorithm splits the problem using the subgroup
`G1 = <U, D, R2, L2, F2, B2>`:

1. **Phase 1** searches with all 18 moves until the cube is in G1 (all corner and edge
   orientations correct, the four middle-slice edges inside the middle slice).
2. **Phase 2** solves the cube using only the 10 moves that keep it inside G1.

Each phase is an IDA\* search over small *coordinates* with precomputed move tables and
pruning tables. By continuing to search over many Phase 1 solutions, the algorithm finds
short (though not necessarily optimal) solutions quickly. Details:
[docs/05-kociemba-two-phase.md](docs/05-kociemba-two-phase.md).

## Primary technical objectives

1. A canonical, validated cubie-level cube model with exact move semantics.
2. Educational implementations of foundational search algorithms with measured behaviour.
3. A correct IDA\* engine with admissible heuristics.
4. A complete Two-Phase solver whose every output is replay-verified.
5. Reproducible benchmarks and controlled experiments.
6. Optionally, an interactive 3D view that plays back solver output.

## Planned technology stack (provisional)

| Area | Choice | Status |
|---|---|---|
| Solver and search | Python | Planned primary language ([ADR-0001](docs/decisions/0001-documentation-only-bootstrap.md)) |
| Hot paths | C++ | Optional; only if profiling justifies it |
| Visualization | JavaScript / Three.js | Optional; M7 only |

No dependencies are installed and no package manifests exist yet.

## Repository structure

```text
README.md             This file
CONTRIBUTING.md       Contribution process and engineering rules (read first)
PROJECT_STATUS.md     Authoritative progress record
docs/                 Technical documentation (numbered reading order)
  decisions/          Architecture Decision Records (ADRs)
src/cube/             (future) cube state, moves, validation
src/search/           (future) generic search algorithms and heuristics
src/kociemba/         (future) coordinates, tables, Phase 1/2, solver
tests/                (future) unit, property, integration, regression tests
benchmarks/           (future) deterministic datasets and measured results
experiments/reports/  (future) research experiment reports
visualization/        (future, optional) 3D playback front end
data/                 (future) small, versioned reference data
```

## Roadmap

| Milestone | Title | Status |
|---|---|---|
| M0 | Repository Bootstrap | Complete |
| M1 | Cube Mathematical Model | Next |
| M2 | Foundational Search | Not started |
| M3 | Kociemba Phase 1 | Not started |
| M4 | Kociemba Phase 2 and integrated solver | Not started |
| M5 | Optimization and Research | Not started |
| M6 | Verification and Benchmarking | Not started |
| M7 | Visualization and Final Presentation (optional UI) | Not started |

Full milestone definitions and exit criteria:
[docs/10-roadmap-and-milestones.md](docs/10-roadmap-and-milestones.md).

## Documentation map

| Document | Purpose |
|---|---|
| [00 Project charter](docs/00-project-charter.md) | Problem, motivation, goals, non-goals |
| [01 Scope and success criteria](docs/01-scope-and-success-criteria.md) | What "done" means |
| [02 Glossary and notation](docs/02-glossary-and-notation.md) | Move notation, metrics, terms |
| [03 Mathematical foundations](docs/03-mathematical-foundations.md) | Cube group, invariants |
| [04 Cube model and validity](docs/04-cube-model-and-validity.md) | Canonical representation and conventions |
| [05 Kociemba Two-Phase](docs/05-kociemba-two-phase.md) | The algorithm in detail |
| [06 Search and heuristics](docs/06-search-and-heuristics.md) | BFS to IDA\*, admissibility |
| [07 Architecture and module contracts](docs/07-architecture-and-module-contracts.md) | Module boundaries |
| [08 Testing and verification](docs/08-testing-and-verification-strategy.md) | How correctness will be proven |
| [09 Benchmarks and experiments](docs/09-benchmark-and-experiments.md) | Measurement protocol |
| [10 Roadmap and milestones](docs/10-roadmap-and-milestones.md) | M0–M7 |
| [11 Team workflow](docs/11-team-workflow.md) | Four-contributor collaboration model |
| [12 Risks and open questions](docs/12-risks-and-open-questions.md) | Risk register, open decisions |
| [13 References](docs/13-references.md) | Primary and educational sources |

## How to begin contributing

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Read [PROJECT_STATUS.md](PROJECT_STATUS.md).
3. Read docs 02–04 before writing any cube code; the conventions there are binding.
4. Start M1 on a feature branch as described in the roadmap.

## License

No license has been chosen. The repository is private. Licensing is an open decision that
must be settled before any public release (see
[docs/12-risks-and-open-questions.md](docs/12-risks-and-open-questions.md)).
