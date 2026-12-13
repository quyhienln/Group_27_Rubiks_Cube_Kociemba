# X1: How do blind and informed searches scale with depth?

- Date / author role / commit SHA: 2026-12-03 / Contributor D (search) role / `747d8ba` plus uncommitted M2 work (working tree **not clean**)
- Status: complete (one run; see limitations)

## Hypothesis

Taken from [design/06](../../../design/06-search-and-heuristics.md), written on 2026-11-17 before any code
existed (no separate pre-run note was written for this experiment; that is a process gap):

1. All five algorithms return the same optimal length on every shallow scramble (BFS is the
   oracle; IDA\*/A\* are optimal with admissible heuristics).
2. Blind searches (BFS, IDDFS) expand exponentially more nodes as depth grows; informed searches
   (A\*, IDA\*) with admissible heuristics expand far fewer, and the gap widens with depth.

## Method

- Dataset: `shallow-dN` version 1 ([benchmarks/datasets/](../../benchmarks/datasets/)), the first
  20 scrambles of each depth N = 1..6 (random-move scrambles, no same-face repeats, fixed seeds in
  the file headers). These are random-move scrambles, **not** random states (design/09).
- Algorithms (all in `src/search/ida_star.py`, run on full cube states):
  BFS; IDDFS; A\* with `h_pdb`; IDA\* with `h_misplaced`; IDA\* with `h_pdb`.
  - `h_misplaced` = max(⌈misplaced corners / 4⌉, ⌈misplaced edges / 4⌉), admissible and consistent
    (tested in `tests/unit/test_problem.py`).
  - `h_pdb` = max(`h_misplaced`, corner-twist pattern database, edge-flip pattern database);
    each database is an exact BFS distance table of its projection (2,187 and 2,048 entries), so it
    is admissible; the maximum of admissible heuristics is admissible (design/06).
- IDDFS and IDA\* use the same-face + opposite-order pruning rule; BFS and A\* use none (graph
  search with a visited set).
- Node budget: 100,000 expanded nodes per solve. "Solved" counts solves finishing inside it.
- Every found solution was replayed on its scramble; any failure would abort the run (none did).
- Command: `python -m experiments.search_experiments` (raw JSON in `experiments/tmp/`, not committed).
- Seeds: dataset seeds are recorded in the dataset file headers (base seed 20261203).

## Controls

Same scrambles for every algorithm; same machine and process; pruning rule fixed for the two
iterative-deepening algorithms.

## Environment

- cpu: Intel Core i7-14700HX; cores: 28; ram: 15.7 GB
- os: Windows-11-10.0.26300; python: CPython 3.15.0
- git: `747d8ba0ffe83522fee8f3af91f88b4b92391890`, working tree not clean

## Results

"Median/Max nodes" are expanded nodes. Median nodes and median ms are over solved items only.

| Depth | Algorithm | Solved | Median nodes | Max nodes | Median ms | Max ms |
|---|---|---|---|---|---|---|
| 1 | BFS | 20/20 | 1 | 1 | 0.2 | 2.9 |
| 1 | IDDFS | 20/20 | 10.5 | 19 | 2.0 | 5.1 |
| 1 | A\*-pdb | 20/20 | 1 | 1 | 0.4 | 1.5 |
| 1 | IDA\*-misplaced | 20/20 | 1 | 1 | 0.1 | 0.3 |
| 1 | IDA\*-pdb | 20/20 | 1 | 1 | 0.2 | 0.8 |
| 2 | BFS | 20/20 | 19 | 19 | 2.8 | 18.8 |
| 2 | IDDFS | 20/20 | 156.5 | 271 | 28.3 | 58.5 |
| 2 | A\*-pdb | 20/20 | 2 | 3 | 0.9 | 2.1 |
| 2 | IDA\*-misplaced | 20/20 | 2 | 3 | 0.3 | 0.8 |
| 2 | IDA\*-pdb | 20/20 | 2 | 3 | 0.3 | 0.9 |
| 3 | BFS | 20/20 | 262 | 262 | 40.9 | 129.4 |
| 3 | IDDFS | 20/20 | 1374.5 | 3062 | 208.3 | 737.7 |
| 3 | A\*-pdb | 20/20 | 3 | 7 | 1.2 | 8.8 |
| 3 | IDA\*-misplaced | 20/20 | 4 | 7 | 0.5 | 2.5 |
| 3 | IDA\*-pdb | 20/20 | 3 | 5 | 0.4 | 2.4 |
| 4 | BFS | 20/20 | 3502 | 3502 | 607.1 | 1006.8 |
| 4 | IDDFS | 20/20 | 23183 | 49777 | 3441.4 | 6707.5 |
| 4 | A\*-pdb | 20/20 | 11.5 | 39 | 3.5 | 12.7 |
| 4 | IDA\*-misplaced | 20/20 | 29 | 51 | 5.4 | 8.9 |
| 4 | IDA\*-pdb | 20/20 | 8 | 24 | 1.7 | 5.8 |
| 5 | BFS | 20/20 | 46741 | 46741 | 8318.4 | 9405.0 |
| 5 | IDDFS | **4/20** | 17768.5 | 100000 | 2250.6 | 16824.6 |
| 5 | A\*-pdb | 20/20 | 65 | 479 | 18.3 | 137.9 |
| 5 | IDA\*-misplaced | 20/20 | 249 | 489 | 43.0 | 84.0 |
| 5 | IDA\*-pdb | 20/20 | 66 | 349 | 14.3 | 78.6 |
| 6 | BFS | **0/20** | - | 100000 | - | 25897.5 |
| 6 | IDDFS | **0/20** | - | 100000 | - | 19475.0 |
| 6 | A\*-pdb | 20/20 | 280.5 | 2349 | 74.3 | 649.4 |
| 6 | IDA\*-misplaced | 20/20 | 1793.5 | 4237 | 290.7 | 1227.7 |
| 6 | IDA\*-pdb | 20/20 | 125.5 | 924 | 24.1 | 226.5 |

Optimal-length agreement (hypothesis 1), over the algorithms that solved each item:

| Depth | Items where all solving algorithms returned the same length | Optimal-length histogram |
|---|---|---|
| 1 | 20/20 | {1: 20} |
| 2 | 20/20 | {2: 20} |
| 3 | 20/20 | {2: 2, 3: 18} |
| 4 | 20/20 | {3: 2, 4: 18} |
| 5 | 20/20 | {3: 1, 4: 2, 5: 17} |
| 6 | 20/20 | {6: 20} |

Note that some scrambles have optimal length below their scramble length (commuting or cancelling
moves), e.g. 18 of 20 depth-3 items are optimal at 3 but 2 are optimal at 2. At depth 5 the
agreement is among BFS, A\*, and both IDA\* variants plus the 4 IDDFS solves; at depth 6 it is among
A\* and the two IDA\* variants only, since BFS and IDDFS solved none.

## Limitations and threats to validity

- **Timing is not protocol-compliant.** Other CPU work (pytest and mutation-test runs) ran on the
  same machine during this run, the working tree was dirty, and the run was done **once**, not
  three times in alternating order as design/09 requires. The millisecond columns are indicative
  only and must not be used for performance claims. **Node counts are deterministic** and are the
  basis for every conclusion below.
- Only 20 scrambles per depth, depths 1 to 6, random-move scrambles (biased toward states near
  solved). Nothing here says how the algorithms behave on random states.
- The 100,000-node budget decides the "Solved" column. IDDFS and BFS failing at depths 5 and 6
  means "not within 100,000 expansions", not "impossible".
- Per-node cost is high because successors multiply full cube states (18 per node); coordinate
  based search (Kociemba phases) avoids that. Node counts are comparable across algorithms; ms are
  not a statement about the algorithms' intrinsic speed.
- Hypotheses came from design/06 rather than a separate pre-run note.

## Conclusion

Hypothesis 1 held on all 120 items (replay-verified). Hypothesis 2 held for node counts: the
blind searches' expansions grow by roughly an order of magnitude per added level (BFS: 19, 262,
3,502, 46,741 at depths 2 to 5; IDDFS: 156.5, 1,374.5, 23,183 at depths 2 to 4), while IDA\* with
`h_pdb` stays at median 2, 3, 8, 66, 125.5 for depths 2 to 6, and A\* with `h_pdb` at 2, 3, 11.5, 65,
280.5. IDA\* with `h_misplaced` is much weaker than with `h_pdb` (1,793.5 vs 125.5 median at depth
6) but still far better than blind search, which supports the need for stronger pruning tables in
M3. This experiment does not show which of IDA\* and A\* is better in general: A\* also stores
every generated state, a cost this report does not measure.
