# M5-P1: Specialized Phase 2 search instead of the generic IDA\*

- Date / author role / commit SHA: 2026-12-03 / Contributor C (Phase 2) role / `1801fe6` plus the change under test (working tree not clean)
- Status: complete; optimization adopted

## Hypothesis

Profiling 5 random states with a 1 s budget (cProfile, 5.2 s total) put 2.6 s of self time in the
generic generator-based `_dfs` of `src/search/ida_star.py`, called mostly from Phase 2. A
specialized Phase 2 search (plain recursion, no generators, flat table lookups, precomputed
allowed-move lists) doing the *same* search in the *same* order should return identical results
and be at least 2 times faster on the full solver.

## Method

- Variant A ("generic"): `src/kociemba/phase2.py` at `1801fe6` (generic IDA\* with a successor
  generator and a pruning hook). Variant B ("specialized"): the new `phase2.py`.
- Workload: `random-state` v1 items `rs-0100` to `rs-0129` (30 uniformly random states, disjoint
  from the items 0 to 99 used by the M4 baseline), full solver with target 22 and **no time
  budget**, so both variants perform exactly the same search.
- Equality check: for every input, solution text, candidates, Phase 1 nodes and Phase 2 nodes
  were asserted identical across variants and runs.
- Protocol: 3 runs per variant in alternating order (A B A B A B), same process, tables loaded
  once beforehand, no other heavy process running, per-input times with `time.perf_counter`.
- Script: a throwaway A/B script (not committed; it monkeypatches `kociemba.solver.phase2_solve`
  with the old module). Correctness evidence for adoption is the committed test
  `tests/integration/test_phase2_equivalence.py`, which keeps the generic implementation as an
  oracle and compares solutions *and node counts* on 60 random G1 states with random bounds and on
  real Phase 2 starts.

## Controls

Same machine, tables, inputs, solver loop, target; only Phase 2's implementation differs.

## Environment

Intel Core i7-14700HX, 28 cores, 15.7 GB RAM, Windows 11 (10.0.26300), CPython 3.15.0.

## Results

| Variant | Run 1 total (ms) | Run 2 | Run 3 | Per-run median per input (ms) |
|---|---|---|---|---|
| generic | 28,617 | 26,571 | 26,580 | 453.1, 360.0, 352.0 |
| specialized | 12,834 | 10,712 | 9,085 | 167.9, 140.8, 120.2 |

Per-input speedup (generic time / specialized time, each the median of its 3 runs), over the 30
inputs: median **2.72**, p10 2.03, min 1.36, max 3.65. Search results were identical for all 30
inputs in all 6 runs.

## Limitations and threats to validity

- 30 inputs, one machine, one Python version. The specialized variant got faster across its
  three runs (12.8 s, 10.7 s, 9.1 s), so there is a warm-up or frequency effect of up to about
  30% between runs; the speedup is well outside that spread but its exact value is uncertain.
- The workload exercises the target-22 regime. Phase 1 still uses the generic search.
- "Equivalent" is established by tests on sampled inputs, not by proof. The surviving mutant
  "check the goal before the bound" is equivalent: pruning tables are consistent and 0 only at
  the goal, so a goal node always satisfies f = g ≤ bound.

## Conclusion

The hypothesis held (median 2.72 times, every input at least 1.36 times faster, identical
results). The specialized Phase 2 search is adopted. design/07 now records that `phase2.py` no
longer depends on `src/search/ida_star.py`.
