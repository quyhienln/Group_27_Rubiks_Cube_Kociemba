# 10: Roadmap and Milestones

Milestones are sequential unless stated otherwise. A milestone is complete only when every exit
criterion is met and the evidence is recorded in [PROJECT_STATUS.md](PROJECT_STATUS.md).
Current state: M0 complete (2026-11-17); M1 is the next approved milestone.

```text
M0 ──▶ M1 ──▶ M2 ──▶ M3 ──▶ M4 ──▶ M5 ──▶ M6 ──▶ M7
              (M2 may start once M1's move and validation contracts are merged)
                                   (M6 suite grows from M1 onward; the milestone formalizes it)
                                                  (M7 UI work may start after M4, in parallel)
```

---

## M0: Repository Bootstrap

- **Objective:** a documented, private repository from which any engineer can start M1.
- **Prerequisites:** none.
- **Work packages:** directory structure; root documents; technical documents 00–13; ADR-0001;
  Git configuration; GitHub templates; local Git; private GitHub repository; push.
- **Deliverables:** this repository at its bootstrap commit.
- **Exit criteria:** all planned files exist and are substantive; no implementation code,
  manifests, or CI; private remote exists; local and remote `main` point to the same commit;
  working tree clean.
- **Required verification:** filesystem listing; scope check; `git ls-remote` vs `git rev-parse HEAD`;
  `gh repo view` shows PRIVATE.
- **Primary risks:** inaccurate algorithm facts in the documents (mitigated by the re-check gate in
  design/05 before M3).

## M1: Cube Mathematical Model

- **Objective:** a canonical, validated cubie-level cube model with exact move semantics.
- **Prerequisites:** M0 complete; design/02 and design/04 reviewed.
- **Work packages:** Python project setup (manifest, test runner; decision recorded in an ADR);
  `state.py`, `moves.py`, `validation.py`; notation parser/formatter; inverse sequences; seeded
  random-move and random-state scramble generation; reference-example tests (design/04).
- **Deliverables:** `src/cube/` modules; unit, property, and negative tests.
- **Exit criteria:** criteria C1–C4 ([design/01](01-scope-and-success-criteria.md)); all tests in
  sections 1, 2, and 6 of [design/08](08-testing-and-verification-strategy.md) pass; conventions
  pinned by reference examples.
- **Required verification:** test runner output in the PR; review by the cube-model owner.
- **Primary risks:** wrong move or orientation conventions; parity bugs (design/12, R1–R2).

## M2: Foundational Search

- **Objective:** generic search algorithms and baseline heuristics, measured on shallow scrambles.
- **Prerequisites:** M1 move and validation contracts merged.
- **Work packages:** BFS, IDDFS, A\*, IDA\* in `src/search`; move-sequence pruning; simple
  admissible heuristics; pattern-database builder; `shallow-dN` datasets; experiments X1, X2.
- **Deliverables:** `src/search/` modules; tests; X1/X2 reports.
- **Exit criteria:** A1–A2; IDA\* and BFS agree on optimal lengths for shallow scrambles;
  admissibility and consistency tests pass; replay verification on every output.
- **Required verification:** tests in design/08 sections 4–5 relevant to generic search; measured reports.
- **Primary risks:** non-admissible heuristics; underestimating search cost on deeper scrambles.

## M3: Kociemba Phase 1

- **Objective:** a correct Phase 1 search into G1.
- **Prerequisites:** M2 complete; **design/05 re-checked against the primary references** (all [verify]
  items confirmed or corrected); slice ranking formula written into design/05.
- **Work packages:** twist, flip, slice coordinates; move tables; twist×slice and flip×slice
  pruning tables; table caching with checksums; Phase 1 candidate enumeration.
- **Deliverables:** `coordinates.py` (Phase 1 part), `move_tables.py`, `pruning_tables.py`,
  `phase1.py`; tests.
- **Exit criteria:** A3, C6 (Phase 1 part); exhaustive encode/decode tests; move-table
  consistency; Phase 1 outputs verified to reach G1 on real cube states; deterministic tables.
- **Required verification:** design/08 section 3 and Phase 1 parts of sections 4–5; review by
  Phase 1 owner and one other contributor.
- **Primary risks:** coordinate encoding mismatches; incorrect pruning tables.

## M4: Kociemba Phase 2 and Integrated Solver

- **Objective:** a complete Two-Phase solver returning replay-verified solutions.
- **Prerequisites:** M3 complete; Phase 2 ranking formulas written into design/05.
- **Work packages:** corners, ud_edges, slice_sorted coordinates; Phase 2 move and pruning
  tables; Phase 2 search; candidate loop with target length and time budget; solver report;
  `random-state` and `random-move-25` datasets; first measurements to set provisional targets.
- **Deliverables:** `phase2.py`, `solver.py`, Phase 2 parts of other modules; integration tests;
  first benchmark summary.
- **Exit criteria:** A4–A5, C5–C6; 100% replay success on `random-state`; parity relation tested;
  provisional targets P2–P3 in design/01 updated from measurement.
- **Required verification:** full design/08 suite; benchmark run following design/09.
- **Primary risks:** parity errors in Phase 2; memory; slow pure-Python search.

## M5: Optimization and Research

- **Objective:** understand and improve performance through controlled experiments.
- **Prerequisites:** M4 complete with a baseline benchmark.
- **Work packages:** experiments X3–X7; candidate optimizations (table packing, symmetry
  reduction, move ordering, optional C++ hot paths subject to an ADR).
- **Deliverables:** experiment reports; merged optimizations each with before/after evidence.
- **Exit criteria:** each adopted optimization shows a measured improvement and no correctness
  regression; each experiment has a complete report.
- **Required verification:** design/09 protocol; full test suite after each change.
- **Primary risks:** performance regressions; non-reproducible measurements; complexity creep.

## M6: Verification and Benchmarking

- **Objective:** a large deterministic verification suite and a final benchmark report.
- **Prerequisites:** M5 optimizations merged (or explicitly deferred).
- **Work packages:** scale up regression and property tests; reference-implementation
  comparisons; full benchmark runs with environment metadata; final targets in design/01.
- **Deliverables:** benchmark report in `benchmarks/results/` and `experiments/reports/`.
- **Exit criteria:** all success criteria in design/01 either met with evidence or explicitly
  recorded as not met with explanation.
- **Required verification:** independent re-run of the benchmark by a second contributor.
- **Primary risks:** unclear metrics; benchmark conditions differing between runs.

## M7: Visualization and Final Presentation

- **Objective:** optional interactive 3D playback and the final project report.
- **Prerequisites:** M4 for UI work; M6 for the final report. UI scope decided (design/12).
- **Work packages:** `visualization/` front end (JavaScript/Three.js, provisional) consuming move
  text; final documentation and presentation.
- **Deliverables:** optional UI; final report.
- **Exit criteria:** UI plays back solver output correctly for the regression set; solver has no
  dependency on UI; final report cites only measured results.
- **Required verification:** playback of known sequences matches cube-model states; review.
- **Primary risks:** UI scope creep displacing algorithm work.
