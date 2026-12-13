# ADR-0003: Facelet numbering and facelet input in M1

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

design/04 fixes the facelet string format (54 characters, faces U, R, F, D, L, B) but requires the
numbering *within* each face to be written down with a diagram before facelet code exists. Open
decision D8 asks whether facelet input belongs in M1. Facelet conversion also enables design/04
reference example 4 (cross-checking scrambled states against an independent source).

## Decision

1. **Facelet input and output are part of M1** (`src/cube/facelets.py`), with checks F1–F4.
2. **Numbering:** each face is read row by row, top-left to bottom-right, as it appears in the
   standard unfolded net (design/04 "Facelet numbering"). Facelet *k* (1..9) of face *X* is
   character `9 * face_index(X) + k - 1` of the string.
3. **Corner and edge facelet maps** (which facelets belong to which cubie position, listed in
   the orientation order of design/04) are written in design/04 and implemented exactly.
4. **Independent check:** a test-only geometric model (stickers as 3D integer vectors, face
   turns as 90° rotations) produces facelet strings without using the cubie model. Tests
   require both models to agree for all 18 moves and for random sequences. This pins move
   directions, the design/04 move table, and the facelet maps without copying external code.

## Consequences

- Facelet strings become the interchange format for the CLI and the visualization.
- design/04 is a binding document; this ADR is the record of that change.
