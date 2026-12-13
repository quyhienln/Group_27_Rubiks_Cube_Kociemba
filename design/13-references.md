# 13: References

Only sources whose existence was confirmed are listed. Bibliographic details are limited to what
is certain; add full citations (pages, DOIs) only after checking the original.

**Access check (2026-11-17):** all URLs below returned HTTP 200 **except kociemba.org**,
which refused connections. The kociemba.org pages are listed
because they are the canonical primary description of the algorithm; they must be read before M3 (design/05 [verify]).

## Primary references: algorithm

| Reference | Relevance |
|---|---|
| Herbert Kociemba, *The Two-Phase-Algorithm*: <https://www.kociemba.org/twophase.htm> | The author's overview of the algorithm: subgroup G1, the two phases, and continuing the search over Phase 1 solutions to obtain shorter totals. Basis for design/05. |
| Herbert Kociemba, *The Mathematics behind the Two-Phase-Algorithm*: <https://www.kociemba.org/math/twophase.htm> | Coordinate-level description: cubie representation, coordinates, move tables, pruning tables, symmetry reduction. Basis for design/04 and design/05 conventions. |
| Herbert Kociemba, *RubiksCube-TwophaseSolver* (Python implementation): <https://github.com/hkociemba/RubiksCube-TwophaseSolver> | Author's reference implementation. Used during M0 to cross-check the cubie conventions (`cubie.py`, `enums.py`), coordinate sizes (`defs.py`), and search loop (`solver.py`). Licensed **GPL-3.0**: read and compare, do not copy (design/05 §5). Suitable as an independent oracle for regression comparisons (design/08). |
| *God's Number is 20*: <https://www.cube20.org/> | Project site of Rokicki, Kociemba, Davidson, and Dethridge reporting that every position can be solved in at most 20 moves in the half-turn metric (2010). Source for the HTM diameter in design/03. |
| *God's Number is 26 in the Quarter-Turn Metric*: <https://www.cube20.org/qtm/> | Report (Rokicki and Davidson, 2014) of the QTM diameter of 26. Source for design/03. |

## Primary references: tooling

| Reference | Relevance |
|---|---|
| Git documentation: <https://git-scm.com/doc> | Official reference for the Git commands and conventions in CONTRIBUTING.md. |
| GitHub CLI manual: <https://cli.github.com/manual/> | Official reference for `gh`, used to create and inspect the repository. |
| `gh repo create`: <https://cli.github.com/manual/gh_repo_create> | Exact command used for the bootstrap (create from an existing local repository, private, push). |
| GitHub Docs, *Using templates to encourage useful issues and pull requests*: <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests> | Format of the templates in `.github/`. |

## Optional educational resources

These are well-known works relevant to the search material in design/06. Consult the originals for
exact citation details before quoting them in a report.

| Resource | Relevance |
|---|---|
| Stuart Russell and Peter Norvig, *Artificial Intelligence: A Modern Approach* (textbook) | Standard treatment of BFS, IDDFS, A\*, IDA\*, admissibility and consistency. |
| Richard E. Korf, "Depth-first iterative-deepening: an optimal admissible tree search", *Artificial Intelligence* (1985) | Original analysis of IDDFS and IDA\*. |
| Richard E. Korf, "Finding Optimal Solutions to Rubik's Cube Using Pattern Databases", AAAI (1997) | Pattern-database heuristics with IDA\* for optimal cube solving; useful contrast to the Two-Phase approach. |
| Tomas Rokicki, Herbert Kociemba, Morley Davidson, John Dethridge, "The Diameter of the Rubik's Cube Group Is Twenty" (journal version of the cube20.org result) | Background on cosets of G1 in large-scale cube computation. |
