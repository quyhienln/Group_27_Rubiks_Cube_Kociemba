# 11: Team Workflow

**This is an editable proposal**, not a fixed assignment. No real identities or GitHub
permissions are assigned here; the team fills those in once membership is confirmed.

## Principles

- Every contributor writes algorithm code and tests. Nobody is limited to presentation work.
- Each module has an **owner** who reviews changes to its contract; everyone may contribute to
  every module.
- Interfaces (design/07) are agreed before parallel implementation starts.

## Proposed roles

| Role | Primary ownership | Also contributes to |
|---|---|---|
| **Contributor A**: Cube model | `src/cube/` (state, moves, validation, notation), design/02 and design/04 | Facelet conversion; property tests used by everyone |
| **Contributor B**: Phase 1 | Phase 1 coordinates, move and pruning tables, `phase1.py`; Phase 1 sections of design/05 | Table infrastructure shared with Phase 2; experiment X3 |
| **Contributor C**: Phase 2 | Phase 2 coordinates and tables, `phase2.py`; Phase 2 sections of design/05 | Parity analysis; experiment X6 |
| **Contributor D**: Search, integration, benchmarking | `src/search/`, `solver.py`, benchmark datasets and protocol (design/06, design/09) | M2 educational algorithms; experiments X1, X2, X4, X5, X7 |

During M1 and M2, B, C, and D also implement parts of the cube model and generic search (for
example, D leads IDA\* while B and C build the pattern-database builder and its tests), so that
everyone understands the foundations before the phases split.

## Dependency management

```text
A: cube model (M1) ──▶ D: generic search (M2) ──▶ B: Phase 1 (M3) ──▶ C: Phase 2 (M4) ──▶ D: integration
                                         └──────── B and C share table infrastructure ───────┘
```

- C can start Phase 2 coordinate work during M3 against the agreed contracts, merging after M3.
- Shared pieces (coordinate ranking helpers, table caching) have one owner and are merged first.
- Blocked work is reported in the issue and at the weekly sync, not worked around silently.

## Interface ownership and change control

- Changing a contract in design/07, or a convention in design/02, design/04, or design/05, needs approval
  from the owner of that module **and** one other contributor, plus an ADR when a convention changes.
- A contract change and the code implementing it go in the same PR, documentation first.

## Reviews

- Every PR: at least one reviewer other than the author.
- Algorithm-changing PRs: reviewed by the module owner; heuristic and table changes also by a
  second contributor (two-person rule for anything that could break admissibility).
- Reviewers check the PR template sections, run the tests locally for algorithm changes, and
  look for weakened assertions.

## Integration

- Merge small PRs frequently to `main`; avoid long-lived branches.
- `main` must always pass the full non-slow test suite; slow tests run before merging changes to
  `src/kociemba/`.
- Integration tests (replay of full solutions) are shared: any contributor whose change breaks
  them fixes them before merging.

## Shared tests

- Property tests for cube invariants (design/08 §2) are shared infrastructure; every module's tests
  may use the same random-state generators.
- Regression cases are added by whoever fixes a bug, regardless of module.

## Cadence (suggested)

- Short weekly sync: milestone progress against design/10 exit criteria, blockers, contract changes.
- PROJECT_STATUS.md is updated whenever a milestone task completes.
