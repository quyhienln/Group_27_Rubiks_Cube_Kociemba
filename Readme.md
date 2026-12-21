# Rubik's Cube Solver using Kociemba Algorithm

> **Current status: milestones M1 to M7 implemented (2026-12-03).** A working, tested Two-Phase
> solver in pure Python with a command line, benchmarks, experiment reports, and a local 3D
> playback UI. See [PROJECT_STATUS.md](design/PROJECT_STATUS.md) for what is verified and what is not.

## Launch the app

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer. Nothing else is needed.
2. Download or clone this repository.
3. Start the launcher:
   - **Windows:** double-click `launch.bat`.
   - **macOS / Linux:** run `python3 launch.py` in this folder.

The 3D cube opens in your browser. The first launch builds the solver tables (about 40 s); later
launches start in a few seconds. Keep the terminal window open while you use the app, and press
Ctrl+C in it to stop.

In the app, scramble, solve, and watch the solution. Keys: Space play or pause, ← → step,
Home / End jump.

| Problem | Fix |
|---|---|
| The browser did not open | Open the `http://127.0.0.1:…` address printed in the terminal |
| `Python 3.11 or newer is needed`, or `python` is not found | Install a newer Python (on Windows, keep the "py launcher" option ticked) |
| You want a fixed address | `python launch.py --port 8000` |

## Developer setup

Requires Python 3.11+ (developed on 3.15). The solver has no runtime dependencies. All
commands below run from the `sourcecode/` folder.

```text
cd sourcecode
python -m venv .venv
.venv\Scripts\activate            (Windows)   or   source .venv/bin/activate
pip install -e ".[dev]"            installs the package, pytest and hypothesis

kociemba build-tables              builds ~6 MB of tables into data/generated/ (about 40 s, once)
kociemba solve "R U R' U' F2 D L'"
kociemba solve --facelets UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB --json
kociemba scramble                  a new random 25-move scramble each run (seed printed to stderr)
kociemba scramble --seed 7 --random-state
kociemba solve "R U F" --exhaustive  runs to exhaustion and proves optimality (slow for deep cubes)
```

`solve` options: `--target N` (stop at N moves, default 22), `--time S` (seconds after the
first solution, default 5), `--nodes N`, `--json`. Every printed solution has been replayed on
the input and checked solved. Exit code 2 means invalid input; the message names the violated
constraint (V1–V5, F1–F3, design/04) or the bad move token.

**Playback UI without the launcher:** with the package installed, `python visualization/serve.py`,
then open <http://127.0.0.1:8000/>. The server keeps one solver process with the tables loaded,
so requests answer in milliseconds plus the solve itself.

**Tests:**

```text
pytest                                   fast tiers (about 1 minute)
pytest -m slow                           table regeneration, parity, large regression corpus
node --test visualization/frontend/tests/*.test.mjs   browser cube model and playback
```

**Benchmarks and experiments:** `python -m benchmarks.run_benchmark random-state --limit 100
--target 22 --time 5`; reports are in [experiments/reports/](sourcecode/experiments/reports/) and
[benchmarks/results/](sourcecode/benchmarks/results/).

## What this project is

A research-oriented implementation of a 3×3×3 Rubik's Cube solver, built from first
principles. The work progresses from a mathematically precise model of the cube, through
classical state-space search (BFS, iterative deepening, A\*, IDA\*), to Herbert Kociemba's
**Two-Phase Algorithm**, followed by verification, benchmarking, and optional 3D visualization.

## Why it exists

The cube is a compact, well-defined, enormous search problem, about 4.3 × 10¹⁹ reachable
states, which makes the strengths and limits of classical AI search very concrete. The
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
| Path cost | Number of moves (HTM by default; see [glossary](design/02-glossary-and-notation.md)) |
| Heuristic | A lower bound on remaining moves, read from a precomputed pruning table |
| Algorithm | IDA\*: memory-light, optimal with an admissible heuristic |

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
[design/05-kociemba-two-phase.md](design/05-kociemba-two-phase.md).

## Primary technical objectives

1. A canonical, validated cubie-level cube model with exact move semantics.
2. Educational implementations of foundational search algorithms with measured behaviour.
3. A correct IDA\* engine with admissible heuristics.
4. A complete Two-Phase solver whose every output is replay-verified.
5. Reproducible benchmarks and controlled experiments.
6. Optionally, an interactive 3D view that plays back solver output.

## Technology stack

| Area | Choice | Status |
|---|---|---|
| Solver and search | Python, standard library only | Implemented ([ADR-0001](design/decisions/0001-documentation-only-bootstrap.md), [ADR-0002](design/decisions/0002-python-tooling.md)) |
| Tests | pytest + hypothesis (dev only), node:test for the browser model | Implemented |
| Hot paths | C++ | Not used: a specialized pure-Python Phase 2 search gave a measured 2.7× instead (M5) |
| Visualization | Plain HTML/CSS/ES modules, CSS 3D, no build, no CDN | Implemented ([ADR-0005](design/decisions/0005-visualization-scope.md)) |

## Repository structure

```text
Readme.md                 This file
launch.py, launch.bat     Start the playback UI (see Launch the app)
design/                   Technical documentation (numbered reading order)
  decisions/              Architecture Decision Records (ADR-0001 to ADR-0005)
  CONTRIBUTING.md         Contribution process and engineering rules
  PROJECT_STATUS.md       Progress record
presentation/             Final presentation deck (.pptx)
report/                   Project report (LaTeX source, PDF) and verify_claims.py
sourcecode/
  pyproject.toml          Package and test configuration
  src/cube/               cube state, moves, validation, facelets, search-problem glue
  src/search/             generic BFS, IDDFS, A*, IDA*, pattern-database builder
  src/kociemba/           coordinates, move and pruning tables, Phase 1/2, solver, CLI
  tests/                  unit, property, integration, regression, reference (geometric model)
  benchmarks/             datasets (committed), generator, runner, summarized results
  experiments/            experiment harnesses; reports/ holds X1, X2, X5, M5 reports
  visualization/          serve.py (local server) and frontend/ (3D playback UI)
  data/generated/         table cache, ignored by Git, rebuilt and checksum-verified on demand
```

## Roadmap

| Milestone | Title | Status |
|---|---|---|
| M0 | Repository Bootstrap | Complete |
| M1 | Cube Mathematical Model | Complete |
| M2 | Foundational Search | Complete |
| M3 | Kociemba Phase 1 | Complete |
| M4 | Kociemba Phase 2 and integrated solver | Complete |
| M5 | Optimization and Research | Complete (see PROJECT_STATUS for deferred items) |
| M6 | Verification and Benchmarking | Complete (single-machine; independent re-run pending) |
| M7 | Visualization and Final Presentation (optional UI) | Complete (checked in headless Edge) |

Full milestone definitions and exit criteria:
[design/10-roadmap-and-milestones.md](design/10-roadmap-and-milestones.md).

## Documentation map

| Document | Purpose |
|---|---|
| [00 Project charter](design/00-project-charter.md) | Problem, motivation, goals, non-goals |
| [01 Scope and success criteria](design/01-scope-and-success-criteria.md) | What "done" means |
| [02 Glossary and notation](design/02-glossary-and-notation.md) | Move notation, metrics, terms |
| [03 Mathematical foundations](design/03-mathematical-foundations.md) | Cube group, invariants |
| [04 Cube model and validity](design/04-cube-model-and-validity.md) | Canonical representation and conventions |
| [05 Kociemba Two-Phase](design/05-kociemba-two-phase.md) | The algorithm in detail |
| [06 Search and heuristics](design/06-search-and-heuristics.md) | BFS to IDA\*, admissibility |
| [07 Architecture and module contracts](design/07-architecture-and-module-contracts.md) | Module boundaries |
| [08 Testing and verification](design/08-testing-and-verification-strategy.md) | How correctness will be proven |
| [09 Benchmarks and experiments](design/09-benchmark-and-experiments.md) | Measurement protocol |
| [10 Roadmap and milestones](design/10-roadmap-and-milestones.md) | M0–M7 |
| [11 Team workflow](design/11-team-workflow.md) | Four-contributor collaboration model |
| [12 Risks and open questions](design/12-risks-and-open-questions.md) | Risk register, open decisions |
| [13 References](design/13-references.md) | Primary and educational sources |
| [14 Change impact](design/14-change-impact.md) | What else a change touches, and which tests catch it |

