# ADR-0004: Coordinate ranking formulas and table cache

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

design/05 requires the slice ranking (M3) and Phase 2 permutation rankings (M4) to be written down
before code, with every goal value equal to 0 (project decision). Tables must regenerate
deterministically, be cached outside Git, and be checked by checksum (design/05 §5, design/08, E5).

## Decision

### Rankings (all solved values are 0)

| Coordinate | Formula | Range |
|---|---|---|
| twist | `Σ_{i=0..6} co[i] · 3^(6−i)` (base-3 number, co[0] most significant); co[7] implied | 0..2186 |
| flip | `Σ_{i=0..10} eo[i] · 2^(10−i)`; eo[11] implied | 0..2047 |
| slice | Let `c_0 < c_1 < c_2 < c_3` be the values `11 − p` for the four positions p that hold a UD-slice edge (cubie 8..11). `slice = Σ_k C(c_k, k+1)` (combinatorial number system). Solved: positions 8..11 → {0,1,2,3} → 0. | 0..494 |
| corners | Lehmer rank of `cp`: `Σ_i d_i · (7−i)!`, `d_i = #{j > i : cp[j] < cp[i]}` | 0..40319 |
| ud_edges | Lehmer rank of `ep[0..7]` (defined only when those are cubies 0..7, i.e. in G1) | 0..40319 |
| slice_sorted | Lehmer rank of `ep[8..11] − 8` (defined only in G1) | 0..23 |

Parity of a Lehmer-ranked permutation is `Σ d_i mod 2`.

Decoding returns a representative state: other fields solved; for `slice`, the slice edges are
placed in increasing cubie order on the chosen positions and the remaining edges 0..7 in
increasing order on the others. Encoding ignores everything the coordinate does not describe.

### Table cache

- Location `data/generated/` (already ignored by `.gitignore`), one file per table, raw bytes.
- `src/kociemba/checksums.json` records the SHA-256 of every table, taken from a full
  regeneration. Loading verifies the checksum; a missing or mismatching file is rebuilt and
  re-verified, and a regenerated table that does not match the recorded checksum is an error.

## Consequences

- Our rankings differ from Kociemba's reference implementation; cross-checks with it compare
  states and solution validity, not raw coordinate values.
- Changing any formula invalidates the recorded checksums; that is intended.
