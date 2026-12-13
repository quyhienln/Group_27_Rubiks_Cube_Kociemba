# M6 final benchmark: integrated Two-Phase solver, three repetitions

- Date: 2026-12-03. Commit `63f9fb7` (M7), working tree **clean** (`git_clean: True` in every run).
- Command, run 3 times, alternating datasets (design/09 step 5):
  `python -m benchmarks.run_benchmark <dataset> --target 22 --time 5`
- Datasets (version 1, base seed 20261203): `random-state`, all 1,000 uniformly random legal
  states; `random-move-25`, all 100 scrambles of 25 random moves.
- Raw per-input rows: `benchmarks/results/raw/` (ignored; not committed).

## Environment

Intel Core i7-14700HX, 28 cores, 15.7 GB, Windows 11 (10.0.26300), CPython 3.15.0, single
process. Table load from the on-disk cache took 0.01 to 0.11 s per run and is excluded from the
solve times. During run 3, a short read of the result files took place on the same machine.
Nothing else was deliberately run.

## Correctness

- Replay success: **1000/1000** on `random-state` and **100/100** on `random-move-25`, in all
  three runs (6,600 solves in total, no exception).
- Lengths, candidate counts and node counts are identical across runs, except for inputs where
  the time budget bound (see below). The solver is deterministic, so only timing varies.

## `random-state` (1,000 states)

Solution-length histogram (runs 1 and 3): {17: 1, 18: 4, 19: 10, 20: 61, 21: 202, 22: 721, 23: 1};
run 2 has one more 23 and one fewer 22. Mean length 21.63 in every run.

| Run | Stop reasons | Median ms | Mean ms | sd ms | p90 ms | p99 ms | Max ms |
|---|---|---|---|---|---|---|---|
| 1 | target 999, time 1 | 187.8 | 352.9 | 498.6 | 836.5 | 2684.5 | 5010.2 |
| 2 | target 998, time 2 | 194.8 | 356.8 | 505.0 | 876.2 | 2237.3 | 5006.2 |
| 3 | target 999, time 1 | 151.1 | 313.3 | 436.5 | 807.8 | 1900.1 | 5015.0 |
| Spread across runs | | 151.1 to 194.8 | 313.3 to 356.8 | | 807.8 to 876.2 | 1900.1 to 2684.5 | |

Node counts (identical in runs 1 and 3): Phase 1 median 2,138, Phase 2 median 41,062; Phase 1
candidates median 4, p99 159.

**Inputs that missed the 22-move target:** `rs-0747` stopped on the 5 s budget with a valid
23-move solution in all three runs. `rs-0186` did so in run 2 only; in runs 1 and 3 it reached 22
just before the budget, so it sits on the time boundary.

## `random-move-25` (100 scrambles)

Every run: stop reason target 100/100; histogram {18: 1, 19: 2, 20: 8, 21: 23, 22: 66}; mean
length 21.51; Phase 2 median 47,830 nodes.

| Run | Median ms | Mean ms | sd ms | p90 ms | p99 ms | Max ms |
|---|---|---|---|---|---|---|
| 1 | 131.9 | 261.8 | 453.6 | 606.6 | 1040.1 | 4139.3 |
| 2 | 127.1 | 224.1 | 315.4 | 487.5 | 1129.5 | 2489.2 |
| 3 | 253.8 | 438.0 | 513.0 | 1045.9 | 1752.4 | 3267.5 |

Run 3 was about twice as slow as runs 1 and 2, with identical node counts. The cause was not
identified. Likely candidates are other activity on the machine or CPU frequency scaling. Read
`random-move-25` times as having a factor-of-2 uncertainty on this machine.

## Comparison with the M4 baseline

The M4 baseline (single run, first 100 states, before the M5 Phase 2 specialization) had median
393.9 ms and p99 3,284 ms. Here the 1,000-state median is 151 to 195 ms. This is consistent with the
2.72x Phase 2 speedup measured in M5. The two runs differ in corpus size and commit, so this is
not a controlled comparison.

## Limitations and threats to validity

- One machine and one Python version; no second contributor re-ran it.
- Run-to-run timing variation is up to 2x (see `random-move-25` run 3); medians are more stable
  than tails.
- No optimal lengths are known for these states, so solution quality is reported only against
  the 22-move target.

## Conclusion

- P1 (all benchmark states solved and replay-verified): met.
- P2 (default target 22 within 5 s): reached on 998 to 999 of 1,000 random states. One state
  (`rs-0747`) needs more than 5 s and gets a valid 23-move answer.
- P3 budget, set from this measurement: median solve time at most 250 ms and p99 at most 3 s
  for random states at target 22. All three runs meet it.
