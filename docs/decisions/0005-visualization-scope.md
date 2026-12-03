# ADR-0005: Visualization scope and the solver boundary

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Open decision D4 (docs/12) asks for the UI scope. docs/07 requires that the visualization
consumes move text only, never imports the solver, and can be deleted without affecting `src/`.
ADR-0001 named JavaScript/Three.js as provisional.

## Decision

1. **Scope:** interactive playback and solving: a 3D cube rendered with CSS 3D transforms,
   animated layer turns, play / pause / step / speed controls, a scramble and a solve button,
   a facelet paint editor, and a panel showing the solver report.
2. **No dependencies:** plain HTML, CSS and ES modules; no Three.js, no build step, no CDN (the
   page works offline). Three.js is not needed for 27 cubies.
3. **Boundary:** `visualization/serve.py` (standard library `http.server`, bound to 127.0.0.1)
   serves the page and runs `python -m kociemba ... --json` **as a subprocess** with an argument
   list (no shell), validated input (move tokens or a 54-character facelet string), and a timeout.
   Nothing in `visualization/` imports `src/`; nothing in `src/` imports `visualization/`.
4. **Playback model:** the browser keeps its own facelet model (`cube.mjs`) derived from geometry,
   used only for rendering. It is tested with `node --test` against fixtures produced by the
   Python model, so the two cannot silently disagree.

## Consequences

- The UI cannot weaken solver correctness: it only displays replay-verified output.
- The local server is for one user on one machine; it is not a web service (AGENTS.md §11).
