# 09: Benchmarks and Experiments

**No measurements exist.** This document defines how they will be produced. Any number in a
future report must come from a run that follows this protocol.

## Datasets

All datasets are deterministic, versioned, and small enough to commit as text in
`benchmarks/datasets/` (one input per line plus a header with generator, seed, and version).

| Dataset | Generation | Purpose |
|---|---|---|
| `shallow-dN` | Random-move scrambles of exactly N moves (N = 1..8), no same-face repeats, fixed seed | Compare BFS / IDDFS / A\* / IDA\* where all are feasible; optimal length known |
| `random-move-25` | Random-move scrambles of 25 moves, fixed seed | Conventional "scrambled" inputs |
| `random-state` | **Uniformly random legal states**: draw cp, ep uniformly from S₈, S₁₂ with matching parity, co, eo uniformly subject to the sum constraints, fixed seed | Main solver benchmark; unbiased |
| `reference` | Hand-picked known positions (e.g. superflip) | Edge cases |
| `regression` | States that once failed | Never-again checks |

**Random-move vs random-state.** A random-move scramble of length n is not uniformly
distributed over the cube group: short scrambles are biased toward states near solved, and even
long ones are not exactly uniform. Results on the two kinds must never be mixed or compared as if
they were the same distribution. The main solver headline uses `random-state`.

Initial corpus sizes are an open decision ([design/12](12-risks-and-open-questions.md)); the
proposed starting point is 1,000 states for `random-state` and 100 per depth for `shallow-dN`.

## Metrics

| Metric | Definition | Unit |
|---|---|---|
| Solve time | Wall-clock time from validated input to returned solution, tables already loaded | ms |
| Initialization time | Table generation or loading time, reported **separately** from solve time | s |
| Nodes expanded | Nodes whose successors were generated, per phase | count |
| Maximum search depth | Final IDA\* bound reached (per phase) | moves |
| Solution length | HTM by default; QTM only when labelled | moves |
| Phase split | Phase 1 length, Phase 2 length | moves |
| Candidates examined | Phase 1 solutions passed to Phase 2 | count |
| Peak memory | Peak resident memory of the process, and size of tables | MB |
| Precomputation time | Time to generate each table from scratch | s |
| Success rate | Fraction of inputs solved (and replay-verified) within the limits | % |

## Measurement protocol

1. **Environment metadata** recorded with every run: CPU model, core count, RAM, OS and version,
   language runtime and version, library versions, Git commit SHA, whether the working tree was
   clean, power/performance mode if known.
2. **Seeds** fixed and recorded for any randomness.
3. **Warm-up:** load tables and solve a fixed warm-up set (excluded from results) before timing.
4. **Isolation:** no other heavy processes; same machine and settings for compared variants.
5. **Trials:** each configuration runs over the whole dataset; timing-sensitive comparisons repeat
   the full run at least 3 times (in alternating order between variants) and report the spread
   between runs.
6. **Timing:** a monotonic high-resolution clock; per-input times recorded, not only totals.
7. **Correctness inside benchmarks:** every solution is replay-verified; any failure invalidates
   the run.
8. **Statistics:** report median, mean, standard deviation, minimum, maximum, and the 90th and
   99th percentiles; for comparisons, report the distribution of per-input differences.
9. **Raw output** is kept locally (ignored by Git); the summarized table and metadata go into
   `benchmarks/results/` or the experiment report.

## Planned experiments

| ID | Question | Independent variable | Held constant |
|---|---|---|---|
| X1 | How do blind and informed searches scale with depth? | Algorithm (BFS, IDDFS, A\*, IDA\*) on `shallow-dN` | Move pruning, machine |
| X2 | How much does redundant-move pruning reduce the effective branching factor? | Pruning rules (none / same-face / + opposite-face order) | Algorithm, dataset |
| X3 | How strong are the Phase 1 heuristics? | Pruning table design (twist×slice and flip×slice max vs. symmetry-reduced full table) | Phase 2, dataset |
| X4 | Does move ordering matter? | Ordering strategy | Tables, dataset |
| X5 | How does the candidate budget trade time for length? | Number of Phase 1 candidates / time budget | Tables, dataset |
| X6 | Memory vs runtime | Table packing (8/4/2 bits), table combinations | Algorithm |
| X7 | Effect of the target length on solve time | Target length cap | Everything else |

## Experiment report template

Each report is a Markdown file in `experiments/reports/`, named `YYYY-MM-DD-<id>-<topic>.md`:

```markdown
# <ID>: <title>

- Date / author role / commit SHA:
- Status: planned | running | complete | abandoned

## Hypothesis
What we expect and why, stated before running.

## Method
Dataset (name, version, size), configuration, command used, seeds.

## Controls
What was held constant; baseline used.

## Environment
Hardware and software metadata (see protocol).

## Results
Tables/plots of measured values with the statistics required above. No estimated numbers.

## Limitations and threats to validity
Sample size, noise, machine effects, dataset bias, implementation caveats.

## Conclusion
Whether the hypothesis held, and what changes as a result.
```
