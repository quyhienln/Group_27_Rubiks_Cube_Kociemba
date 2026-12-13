# ADR-0001: Documentation-only bootstrap with a Python-first modular layout

- **Status:** Accepted
- **Date:** 2026-11-17

## Context

The project will build a 3×3×3 Rubik's Cube solver up to Kociemba's Two-Phase Algorithm, as an
algorithm-engineering and classical-AI research effort with up to four contributors. Cube
solvers fail silently when conventions (indexing, orientation, composition order, metric) are
ambiguous, and parallel contributors diverge without agreed interfaces. The repository must
therefore let a newcomer start correctly from the documentation alone.

## Decision

1. **Documentation-first bootstrap (M0):** the first commit contains only Markdown documentation,
   empty-directory placeholders (`.gitkeep`), and minimal Git/GitHub configuration.
2. **No application code during M0:** no source files, executable tests, placeholder functions, or
   generated data.
3. **No dependency installation or deployment during M0:** no package manifests, lockfiles,
   environments, CI workflows, containers, or cloud resources.
4. **Python-first development:** the solver and search code will be written in Python.
5. **Modular source layout:** `src/cube`, `src/search`, `src/kociemba`, with one-way dependencies
   and contracts defined in design/07; tests, benchmarks, experiments, and visualization in
   separate top-level directories.
6. **GitHub version control:** a private GitHub repository with `main` as the default branch;
   after M0, all work goes through feature branches and pull requests.

## Rationale

- Writing conventions and contracts before code is far cheaper than discovering convention
  mismatches inside move tables or pruning tables.
- Python keeps the algorithms readable and easy to test, which matters most while correctness is
  being established; performance can be addressed later with evidence.
- A small, layered module structure is enough for this problem; heavier architecture would add
  cost without benefit.
- Keeping M0 free of code avoids placeholder code that looks finished but is not, and avoids
  committing to tooling before M1 decides it.

## Consequences

- Positive: shared, binding conventions; clear milestone order; reviewers can check code against
  written contracts.
- Negative: no runnable artifact after M0; tooling choices (Python version, test runner, manifest)
  are deferred to an ADR at the start of M1.
- Pure Python may be too slow for some experiments; this is accepted and tracked as open
  decision D1 (design/12).

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| Start coding immediately with a quick prototype | Risks baking in unexamined conventions; prototypes tend to become the product. |
| C++ first | Faster, but slows learning and verification; kept as a targeted option for profiled hot paths. |
| Fork or wrap an existing solver | Defeats the project's purpose of building from first principles; the main reference implementation is GPL-3.0, which constrains licensing. |
| Scaffold full tooling (manifests, CI, linters) now | Premature; choices are better made with the first real code in M1. |

## Provisional (not decided by this ADR)

- C++ for performance-critical paths (decision D1, design/12).
- JavaScript / Three.js for optional visualization (decision D4, design/12).
- License and public release (decision D5, design/12).

## Follow-up actions

- M1 start: ADR-0002 on Python version and tooling (test runner, manifest format, formatter).
- Before M3: re-verify design/05 against kociemba.org (items marked [verify]).
- Before any public release: decide the license (D5).
