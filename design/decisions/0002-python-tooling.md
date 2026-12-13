# ADR-0002: Python version and tooling

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

ADR-0001 deferred the Python version, manifest, and test runner to the start of M1 (open
decision D6, design/12). design/08 proposed `pytest` and `hypothesis` provisionally.

## Decision

1. **Python ≥ 3.11.** Developed and tested on CPython 3.15.0 (Windows 11).
2. **Manifest:** a single `pyproject.toml` (setuptools backend, `src/` layout). The three
   packages `cube`, `search`, `kociemba` are importable after `pip install -e .`, and the
   console script `kociemba` points to `kociemba.__main__:main`.
3. **Runtime dependencies: none.** Everything under `src/` uses the standard library only
   (design/07 dependency rules 1–3).
4. **Development dependencies:** `pytest` (runner) and `hypothesis` (property tests), installed
   into a local `.venv` (ignored by Git) through the optional extra `dev`.
5. **Test markers:** `slow` marks tests that build Kociemba tables or run many full solves. The
   default `pytest` run skips them; `pytest -m slow` runs them. Hypothesis prints the failing
   example and seed on failure.
6. No formatter, linter, or type checker is mandated yet; they can be added by a later ADR.

## Consequences

- Positive: zero runtime dependencies; the solver runs anywhere CPython 3.11+ runs.
- Negative: no type checking enforced; pure-Python speed limits (D1) remain.

## Alternatives considered

| Alternative | Why not chosen |
|---|---|
| stdlib `unittest` only | Zero installs, but weaker property testing; the team chose pytest + hypothesis. |
| Poetry / uv lockfiles | Unnecessary for two dev-only dependencies. |
