# 00: Project Charter

## Problem statement

Given any legal scrambled state of a standard 3×3×3 Rubik's Cube, produce a sequence of face
turns that returns it to the solved state. The sequence should be short, the computation
should be fast, and every output must be provably correct by replay.

The reachable state space has 43,252,003,274,489,856,000 (≈ 4.3 × 10¹⁹) elements
([design/03](03-mathematical-foundations.md)). Exhaustive search is impossible; the problem
requires structure (group theory), compact encodings (coordinates), and informed search
(admissible heuristics with IDA\*).

## Motivation

- **Engineering:** the cube is an ideal test bed for correctness-critical algorithm code.
  Small convention errors (a wrong orientation increment, a mismatched cubie index) silently
  produce wrong answers, so the project forces disciplined specification and testing.
- **Educational:** it connects abstract algebra (permutation groups, subgroups, cosets) with
  concrete software artifacts (move tables, pruning tables).

## Research motivation

Kociemba's Two-Phase Algorithm is a classic example of **problem decomposition through a
subgroup chain** plus **pattern-database heuristics**. The project will study, with controlled
experiments:

- how heuristic strength (table design) affects node expansions and runtime;
- how the number of Phase 1 candidates examined trades runtime for solution length;
- how move ordering and redundant-move pruning affect the effective branching factor;
- the memory/time trade-off of table sizes.

The emphasis is on **understanding and implementing classical AI search**, not on training a
machine-learning model. No neural networks or learned heuristics are in scope.

## Target audience

- The contributing team (four technical contributors; see [design/11](11-team-workflow.md)).
- Reviewers or instructors assessing algorithmic understanding.
- Future engineers continuing the work from the documentation alone.

## Expected deliverables

1. A validated cubie-level cube model with move semantics (M1).
2. Educational search implementations: BFS, IDDFS, A\*, IDA\* (M2).
3. A Kociemba Phase 1 solver with coordinates, move tables, and pruning tables (M3).
4. A Phase 2 solver and an integrated Two-Phase solver (M4).
5. Optimization work and experiment reports (M5).
6. A deterministic verification suite and benchmark report (M6).
7. Optionally, a 3D visualization that plays back solutions, plus a final report (M7).

## Long-term goals

- A solver that, for uniformly random legal states, returns replay-verified solutions within a
  documented time budget. Concrete length and time targets are set provisionally in
  [design/01](01-scope-and-success-criteria.md) and confirmed only by measurement.
- A body of reproducible experiments that explain *why* the solver performs as it does.

## Non-goals

- Optimal (God's-number-level) solving for every state as a primary deliverable. An optimal
  solver may be explored as an experiment only.
- Cubes other than 3×3×3, including big cubes and other puzzles.
- Machine learning, reinforcement learning, or learned heuristics.
- Physical robots, camera-based state recognition, or speedcubing human methods (CFOP etc.).
- A hosted service, web backend, database, or deployment infrastructure.

## Scope boundaries

- Input: a cube state (cubie-level, later also facelet strings). Output: a move sequence in
  the notation of [design/02](02-glossary-and-notation.md).
- The solver is a library with no dependency on any user interface.
- Visualization is optional and consumes solver output only.

## Assumptions and constraints

- Python is the primary implementation language; C++ only for profiled hot paths
  ([ADR-0001](decisions/0001-documentation-only-bootstrap.md)).
- Development and benchmarking run on ordinary personal computers. Table memory must fit
  comfortably in a few hundred megabytes at most; the exact budget is an open decision.
- Precomputed tables are regenerated from code, not committed.
- The repository stays private until licensing is decided.
