# X2: How much does redundant-move pruning reduce the effective branching factor?

- Date / author role / commit SHA: 2026-12-03 / Contributor D (search) role / `747d8ba` plus uncommitted M2 work (working tree **not clean**)
- Status: complete

## Hypothesis

From [design/06](../../../design/06-search-and-heuristics.md) and [design/03](../../../design/03-mathematical-foundations.md),
written before any code existed (no separate pre-run note for this run): the branching factor is
18 with no pruning, 15 once same-face repeats are excluded, and about 13.35 on average once
opposite-face moves are also put in a fixed order.

## Method

Depth-limited enumeration of all move sequences from the solved cube using `iddfs` with a goal
test that never succeeds, so the search visits every sequence the pruning rule allows. The number
of sequences of each length N_k is recovered from the per-iteration expansion counts (each
iteration b expands every surviving sequence of length at most b, so N_k is a difference of
consecutive counts). Rules (`src/cube/problem.py`, `PRUNE_RULES`): `none`, `same-face`,
`same-face+opposite-order` (opposite faces allowed only in the order U-D, R-L, F-B).
Depths: 4 for `none`, 5 for the other two. Command: `python -m experiments.search_experiments`.
No randomness is involved.

## Controls

Same code path and move set; only the pruning predicate differs.

## Environment

As [X1](2026-12-03-X1-algorithms-vs-depth.md): i7-14700HX, 28 cores, 15.7 GB, Windows 11, CPython
3.15.0, commit `747d8ba` with a dirty working tree.

## Results

| Rule | N_0 .. N_d | Ratios N_k / N_(k-1) |
|---|---|---|
| none | 1, 18, 324, 5,832, 104,976 | 18.000, 18.000, 18.000, 18.000 |
| same-face | 1, 18, 270, 4,050, 60,750, 911,250 | 18.000, 15.000, 15.000, 15.000, 15.000 |
| same-face + opposite-order | 1, 18, 243, 3,240, 43,254, 577,368 | 18.000, 13.500, 13.333, 13.350, 13.348 |

Checks against closed forms: 18^k for `none`; 18 · 15^(k-1) for `same-face`. At depth 5 the
opposite-order rule keeps 577,368 of the 911,250 same-face sequences (63.4%) and 30.6% of the
unpruned 18^5 = 1,889,568 sequences (a 3.27-fold reduction).

## Limitations and threats to validity

- Counts are exact and deterministic, so noise does not apply. The ratios are only measured to
  depth 5; the asymptotic factor is not claimed beyond the data (the last two ratios, 13.350 and
  13.348, are consistent with the "about 13.35" of design/03).
- This counts distinct *sequences* surviving a local rule; it does not count distinct cube states
  (different sequences can reach the same state), so it is not the true state-space growth.
- Wall-clock time of the enumeration (14.9 s, 116.1 s, 95.3 s) was taken with other processes
  running and is not reported as a result.

## Conclusion

The hypothesis held: 18, 15 and about 13.35. Same-face pruning removes the factor 18/15 = 1.2 per
level and the opposite-order rule a further factor of about 1.12 (15 / 13.35). At depth 5 the
fully pruned tree is 3.27 times smaller than the unpruned one (1,889,568 / 577,368) and 1.58 times
smaller than the same-face tree (911,250 / 577,368). The rule is adopted as the default for IDDFS
and IDA\* (and in both Kociemba phases).
