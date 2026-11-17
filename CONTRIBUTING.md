# Contributing

This project values correctness evidence over speed. Please read this whole file before opening
a pull request.

## Before you start

1. Read [PROJECT_STATUS.md](PROJECT_STATUS.md) and identify the active milestone in
   [docs/10-roadmap-and-milestones.md](docs/10-roadmap-and-milestones.md). Work on that milestone
   unless the team agrees otherwise.
2. Read the documents relevant to the code you will touch, at least docs/02 and docs/04 for
   anything involving cube state.
3. Do not assume something works because a file or function exists. Check for tests.

## Document hierarchy

If two documents disagree, the higher one wins and the conflict should be reported in an issue:

1. **Binding conventions:** [docs/02](docs/02-glossary-and-notation.md) (notation, metric),
   [docs/04](docs/04-cube-model-and-validity.md) (representation, indexing, orientation),
   [docs/05](docs/05-kociemba-two-phase.md) (coordinates, phase definitions).
2. Accepted ADRs in [docs/decisions/](docs/decisions/).
3. This file.
4. [docs/07](docs/07-architecture-and-module-contracts.md) (module contracts) and
   [docs/08](docs/08-testing-and-verification-strategy.md) (verification requirements).
5. [docs/10](docs/10-roadmap-and-milestones.md) (milestone order and exit criteria).
6. [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Workflow

1. **Pick a task** from the active milestone. Open an issue using the research-task or
   bug-report template if none exists.
2. **Branch from `main`:** `git switch -c feat/<short-topic>` (also `fix/`, `docs/`, `test/`,
   `perf/`, `exp/`).
3. **Write tests first** (see below).
4. **Commit small and focused** using Conventional Commits: `feat:`, `fix:`, `test:`, `docs:`,
   `refactor:`, `perf:`, `chore:`, `exp:`. Imperative mood, subject at most 72 characters. Each
   commit should leave the tests passing.
5. **Open a pull request** to `main` and fill in every section of the template.
6. **Review.** At least one other contributor reviews every PR. Algorithm-changing PRs (search,
   heuristics, coordinates, tables, cube model) need a reviewer who owns or understands the
   affected module (see [docs/11](docs/11-team-workflow.md)).
7. **Merge** only when the review is approved and the test evidence is in the PR.

The initial bootstrap was committed directly on `main`. All later work uses branches and PRs.

## Code organization

- Solver code lives under `src/` in three packages with one-way dependencies: `src/kociemba`
  may import `src/search` and `src/cube`; `src/search` and `src/cube` import nothing from `src/`.
- `src/search` is generic and knows nothing about cubes.
- The solver never imports from `visualization/`. The visualization consumes move strings only.
- Tests mirror the source layout under `tests/`.
- Before writing a module, check its contract in docs/07. If the contract is missing or wrong,
  update docs/07 first, in the same PR, and explain why.
- Prefer the simplest design that satisfies the contract. New top-level packages, frameworks,
  or dependencies need a justification in the PR, and an ADR if they affect the architecture.

## Mathematical correctness

- **The cube conventions are fixed.** Move definitions, cubie indexing, orientation conventions,
  composition order, coordinate definitions, and the move metric are defined by docs/02, docs/04,
  and docs/05. Changing any of them requires an ADR, review by the module owner, and an update of
  every affected document and test.
- Every invariant in docs/04 must be enforced by validation code and covered by tests.
- Heuristics used for optimality claims must be admissible, argued in the documentation and
  checked by tests (docs/08).
- Keep *valid*, *short*, and *optimal* solutions clearly distinct in code, comments, and reports.

## Tests

- Development is test-driven: write a failing test, watch it fail for the right reason, then
  write the minimal code that makes it pass.
- Every source change needs tests that would fail if the change were wrong.
- **Never weaken, delete, skip, or loosen a correctness assertion to make a test pass.** If a
  test looks wrong, raise it in the PR and get agreement first.
- Every solver output used in a test or benchmark is replay-verified: apply the moves to the
  input state and confirm the solved state is reached.

## What every PR must show

- **Correctness evidence:** the test command and its output.
- **Performance evidence** when the change can affect runtime or memory: before/after numbers
  measured with the protocol in [docs/09](docs/09-benchmark-and-experiments.md), on the same
  machine, with environment metadata. Never estimate or fill in numbers that were not measured.
- **Documentation updates** for any contract, convention, or status change, including
  PROJECT_STATUS.md when a milestone task completes.

## Rules that are easy to break

- **Architectural choices need an ADR.** Copy the structure of
  [ADR-0001](docs/decisions/0001-documentation-only-bootstrap.md), number it sequentially, and
  link it from the PR.
- **No generated data in Git.** Move tables, pruning tables, and raw benchmark output are
  regenerated from code. Small, curated reference datasets are allowed in `benchmarks/datasets/`
  or `data/` when documented.
- **No secrets.** No tokens, credentials, `.env` files, or personal data.
- **Keep algorithm and presentation separate.** Changes under `src/` and under `visualization/`
  go in separate PRs.
- **One concern per PR.** Do not mix refactoring, algorithm changes, and formatting of unrelated code.
- **Repository safety.** No force-pushes to shared branches, no history rewrites of `main`, no
  CI, deployment, containers, or cloud services without an approved ADR. The repository is
  private; visibility and licensing are team decisions (docs/12, D5).

## Definition of done

- [ ] The code satisfies its contract in docs/07.
- [ ] Tests were written first, observed failing, and now pass; the output is in the PR.
- [ ] Relevant invariants and negative cases are tested.
- [ ] Solver outputs are replay-verified.
- [ ] No correctness assertion was weakened.
- [ ] Documentation and PROJECT_STATUS.md are updated.
- [ ] No generated data, secrets, or unrelated files are committed.

## Experiments

Research experiments are reported in `experiments/reports/` using the template in
[docs/09](docs/09-benchmark-and-experiments.md), with hypothesis, method, controls, results,
limitations, and conclusion. Negative and inconclusive results are welcome; unmeasured numbers
are not.
