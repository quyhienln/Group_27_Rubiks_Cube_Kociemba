# 06: Search and Heuristics

The project builds search capability step by step. Each algorithm is implemented in
`src/search` as a generic routine over an abstract problem (states, successor function, goal
test, optional heuristic), then applied to the cube.

## Problem formulation

- **State:** cube state (design/04) or, inside Kociemba phases, a coordinate tuple (design/05).
- **Actions:** 18 HTM moves (Phase 2: 10 moves). Unit cost each (HTM, design/02).
- **Goal test:** solved state, or membership in G1 for Phase 1.
- **Branching factor b:** 18 at the root; 15 after excluding same-face repeats; about 13.35 on
  average when opposite-face moves are also ordered (design/03).
- **Solution depth d:** at most 20 in HTM for any state (God's number,
  [design/13](13-references.md)); a typical random state has an optimal distance in the high
  teens. Depth is what makes blind search infeasible.

## Progression

| Step | Algorithm | Complete? | Optimal? | Time | Space | Role in project |
|---|---|---|---|---|---|---|
| 1 | **BFS** | Yes (finite b) | Yes, unit costs | O(b^d) | O(b^d), every frontier node stored | Educational; ground truth for shallow states; builds pruning tables over coordinate spaces |
| 2 | **DFS** (depth-limited) | No (unless limit ≥ d) | No | O(b^l) | O(l) | Educational |
| 3 | **IDDFS** (iterative deepening) | Yes | Yes, unit costs | O(b^d) | O(d) | Educational; shows that re-expansion cost is modest when b is large |
| 4 | **A\*** | Yes | Yes, with admissible h (consistent h for graph search without reopening) | Depends on h; still exponential | O(nodes generated), open/closed sets | Educational; demonstrates memory limit |
| 5 | **IDA\*** | Yes | Yes, with admissible h | Depends on h | O(d) | **Final solver engine** (both Kociemba phases) |
| 6 | **Kociemba Two-Phase** | Yes (finds a valid solution) | Not in general (design/05) | Fast in practice | Tables + O(d) | **Final solver** |

### Why naive BFS fails on the full cube

At depth 10 there are already on the order of 10¹¹ distinct move sequences (≈ 13.35¹⁰ after
redundancy pruning), and arbitrary states need up to 20 moves. Storing even a fraction of the
frontier at depth 10–12 exceeds any ordinary machine's memory, and the full state space has
4.3 × 10¹⁹ states. BFS is used only (a) on shallow scrambles (depth ≲ 6) as a correctness
oracle, and (b) on small coordinate spaces (≤ about 10⁸ entries) to build pruning tables,
where it is exact and cheap.

### Why IDA\*

IDA\* needs memory proportional only to the depth, explores nodes in depth-first order (cache
friendly, no hash sets), and is optimal with an admissible heuristic. Its weakness, re-expanding
nodes in each iteration and revisiting transpositions, is acceptable here because b is large
(the last iteration dominates) and the heuristic from pruning tables is strong.

## State revisitation

The cube graph has many cycles and transpositions (`U D` = `D U`). Tree search such as IDDFS
and IDA\* can revisit the same state through different paths. Mitigations, in order of cost:

1. **Move-sequence pruning (required):** never turn the same face twice in a row; for opposite
   faces (U/D, R/L, F/B) allow them only in a fixed order (e.g. U before D). This removes
   all length-2 redundancies at zero memory cost.
2. **Transposition tables (optional, M5 experiment):** remember visited states with their
   remaining-bound; trades memory for fewer expansions.

## Move ordering

IDA\* explores all moves at each node; ordering matters only for (a) how quickly the first
solution is found in the final iteration and (b) cache behaviour. Default order is the move
index order of design/02. Alternative orderings (e.g. by heuristic value of the child) are an M5
experiment.

## Heuristics

### Admissibility

h is **admissible** if h(s) ≤ h\*(s), the true distance to the goal. With an admissible h, A\*
and IDA\* return optimal solutions (for that search's move set and goal).

### Consistency

h is **consistent** if h(s) ≤ 1 + h(s') for every move s → s', and h(goal) = 0. Consistency
implies admissibility. Distances computed by BFS in a projected (abstracted) space are
consistent, because a move in the full space is also a move in the projection.

### Pattern databases / pruning tables

A pattern database maps each value of a projection of the state (e.g. corner twist × slice
position) to the exact distance from the goal in the projected space. Properties:

- exact distance in the projection ≤ distance in the full space ⇒ admissible;
- the **max** of several pattern databases is still admissible;
- the **sum** is admissible only if the databases count disjoint sets of moves (additive
  pattern databases); for the cube, where every move affects many pieces, use **max**.

### Baseline heuristics for M2 (educational)

Before Kociemba coordinates exist, M2 will use simple admissible heuristics on full states,
for example a corner-only pattern database over (cp, co) restricted to a feasible size, or
counts of misplaced pieces divided by the maximum number a single move can fix (a quarter turn
moves 4 corners and 4 edges, so ⌈misplaced corners / 4⌉ is admissible). Their weakness is part
of the lesson: measured node counts show why stronger tables are needed.

## Memory / performance trade-offs

| Choice | More memory gives | Cost |
|---|---|---|
| Larger pruning tables (more coordinates combined) | Higher h, far fewer expansions | Table build time and RAM |
| Packed entries (4 or 2 bits) | Fit larger tables | Slightly more CPU per lookup |
| Symmetry reduction | Same heuristic in a fraction of the memory | Implementation complexity |
| Transposition table | Fewer duplicate expansions | RAM, hashing overhead |

These are measured, not assumed, in M5 ([design/09](09-benchmark-and-experiments.md)).

## Which algorithms are for what

- **Educational only (M2):** BFS on full states, DFS, IDDFS, A\* on full states, simple
  heuristics. They are kept, tested, and benchmarked on shallow scrambles for comparison.
- **Production (M3+):** BFS for table generation over coordinate spaces; IDA\* with pruning
  tables inside Phase 1 and Phase 2; the Two-Phase candidate loop (design/05).
