# X5: How does the time budget trade time for solution length?

- Date / author role / commit SHA: 2026-12-03 / Contributor D role / `1801fe6` plus the M5 specialized Phase 2 (working tree not clean)
- Status: complete

## Hypothesis

design/05 §5 (written 2026-11-17): the length obtained depends strongly on the time allowed, as in
Kociemba's published results. Expected: lengths fall quickly over the first second and flatten
afterwards; with no target the search will not finish (prove optimality) within 10 s for any
random state.

## Method

- Dataset: `random-state` v1, first 30 items (`rs-0000`..`rs-0029`), uniformly random states.
- For each state and each budget in {0, 0.25, 1, 4, 10} s: `solve(state, time_budget=b)` with
  **no target**, so only the budget (or exhaustion) stops the search. A budget of 0 returns the
  first solution found. Every solution was replay-verified (the run aborts otherwise).
- Command: `python -m experiments.x5_budget`; raw rows in `experiments/tmp/x5_raw.json` (not committed).

## Controls

Same tables, solver code and machine for every budget; only the budget changes. The solver is
deterministic, so a longer budget continues the same search further.

## Environment

Intel Core i7-14700HX, 28 cores, 15.7 GB, Windows 11 (10.0.26300), CPython 3.15.0. During the
run only brief, light work happened on the machine (file edits and two sub-second test
collections).

## Results

| Budget (s) | n | Median length | Mean | Min | Max | Length histogram (HTM) | Median seconds | Proven optimal |
|---|---|---|---|---|---|---|---|---|
| 0 (first solution) | 30 | 23 | 22.83 | 18 | 25 | {18: 1, 20: 1, 21: 3, 22: 5, 23: 9, 24: 8, 25: 3} | 0.07 | 0 |
| 0.25 | 30 | 22 | 22.10 | 18 | 25 | {18: 1, 20: 2, 21: 7, 22: 8, 23: 7, 24: 4, 25: 1} | 0.25 | 0 |
| 1 | 30 | 21 | 21.07 | 18 | 24 | {18: 1, 19: 3, 20: 4, 21: 11, 22: 9, 24: 2} | 1.00 | 0 |
| 4 | 30 | 21 | 20.67 | 18 | 22 | {18: 1, 19: 3, 20: 5, 21: 17, 22: 4} | 4.00 | 0 |
| 10 | 30 | 21 | 20.57 | 18 | 22 | {18: 1, 19: 4, 20: 4, 21: 19, 22: 2} | 10.00 | 0 |

## Limitations and threats to validity

- 30 states, one machine, one run per budget (the design/09 three-run repetition was not done; the
  length at a given budget depends on machine speed, so results transfer to other machines only
  roughly).
- "Median seconds" equals the budget because no run finished early: no state was proven optimal
  within 10 s.
- Lengths are not compared with optimal lengths, which this project does not compute for random
  states.

## Conclusion

The hypothesis held. The mean length fell from 22.83 (first solution) to 21.07 after 1 s and then
only to 20.57 after 10 s: most of the gain comes in the first second. At 4 s every one of the 30
states was at 22 moves or fewer. Decision D7 (design/12): keep the CLI defaults **target 22, time
5 s**, which the M4 baseline met on 100/100 states. Users who want shorter solutions should raise
`--time`; the data shows diminishing returns past a few seconds.
