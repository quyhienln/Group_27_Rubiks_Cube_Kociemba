// UI controller. Talks to the solver only through serve.py's JSON API (ADR-0005).
import {
  FACES, NORMALS, SLOTS, SOLVED, applyMove, applySequence, cssTurn, invertToken, parse,
} from "./cube.mjs";

const $ = (id) => document.getElementById(id);
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

const state = {
  start: SOLVED,       // the cube the solution starts from
  moves: [],           // solution tokens
  phase1: 0,           // number of phase 1 moves in `moves`
  cursor: 0,           // moves already applied
  playing: false,
  busy: false,         // a turn animation is running
  view: { x: -28, y: -36 },
  paint: "U",
};

const current = () => state.moves.slice(0, state.cursor).reduce(applyMove, state.start);

// --- 3D cube -------------------------------------------------------------------------------

const FACE_ROT = { U: "rotateX(90deg)", D: "rotateX(-90deg)", R: "rotateY(90deg)",
  L: "rotateY(-90deg)", F: "", B: "rotateY(180deg)" };
const stickers = [];

function cubieSize() {
  return parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--s"));
}

function baseTransform(i) {
  const { face, pos, normal } = SLOTS[i];
  const s = cubieSize();
  const c = pos.map((p, k) => (p + normal[k] / 2) * s);
  return `translate3d(${c[0]}px, ${-c[1]}px, ${c[2]}px) ${FACE_ROT[face]}`;
}

function buildScene() {
  const scene = $("scene");
  for (const face of FACES) {  // plastic core, seen through the gap while a layer turns
    const core = document.createElement("div");
    core.className = "core";
    core.dataset.face = face;
    scene.append(core);
  }
  SLOTS.forEach((_, i) => {
    const el = document.createElement("div");
    el.className = "sticker";
    scene.append(el);
    stickers.push(el);
  });
  layout();
}

function layout() {
  const w = $("viewport").clientWidth;
  document.documentElement.style.setProperty("--s", `${Math.max(34, Math.min(72, w / 7.2))}px`);
  const s = cubieSize();
  document.querySelectorAll(".core").forEach((el) => {
    const n = NORMALS[el.dataset.face];
    const d = 1.5 * s - 1;
    el.style.transform = `translate3d(${n[0] * d}px, ${-n[1] * d}px, ${n[2] * d}px) ${FACE_ROT[el.dataset.face]}`;
  });
  stickers.forEach((el, i) => { el.style.transform = baseTransform(i); });
  orient();
}

function orient() {
  $("scene").style.transform = `rotateX(${state.view.x}deg) rotateY(${state.view.y}deg)`;
}

function paint(facelets) {
  stickers.forEach((el, i) => { el.dataset.c = facelets[i]; });
}

function duration() {
  return reducedMotion.matches ? 0 : 1000 / Number($("speed").value);
}

// Animate one turn, then recolor. Resolves when the sticker colors show the new state.
function turn(token, before) {
  const after = applyMove(before, token);
  const ms = duration() * 0.85;
  if (ms === 0) { paint(after); return Promise.resolve(); }
  const { axis, degrees, inLayer } = cssTurn(token);
  const layer = stickers.filter((_, i) => inLayer(i));
  const ax = axis.join(", ");
  layer.forEach((el) => {
    el.style.transition = "none";
    el.style.transform = `rotate3d(${ax}, 0deg) ${baseTransform(stickers.indexOf(el))}`;
  });
  void $("scene").offsetWidth;  // commit the start frame before transitioning
  return new Promise((resolve) => {
    layer.forEach((el) => {
      el.style.transition = `transform ${ms}ms cubic-bezier(.45,.05,.3,1)`;
      el.style.transform = `rotate3d(${ax}, ${degrees}deg) ${baseTransform(stickers.indexOf(el))}`;
    });
    setTimeout(() => {
      layer.forEach((el) => {
        el.style.transition = "none";
        el.style.transform = baseTransform(stickers.indexOf(el));
      });
      paint(after);
      resolve();
    }, ms + 20);
  });
}

// --- playback ------------------------------------------------------------------------------

async function step(dir) {
  if (state.busy) return;
  if (dir > 0 && state.cursor >= state.moves.length) return;
  if (dir < 0 && state.cursor <= 0) return;
  state.busy = true;
  const before = current();
  const token = dir > 0 ? state.moves[state.cursor] : invertToken(state.moves[state.cursor - 1]);
  state.cursor += dir;
  renderTape();
  await turn(token, before);
  state.busy = false;
}

function jump(to) {
  if (state.busy) return;
  state.cursor = Math.max(0, Math.min(state.moves.length, to));
  paint(current());
  renderTape();
}

async function play() {
  if (state.playing) { state.playing = false; renderTape(); return; }
  if (state.cursor >= state.moves.length) jump(0);
  state.playing = true;
  renderTape();
  while (state.playing && state.cursor < state.moves.length) {
    await step(1);
    await new Promise((r) => setTimeout(r, duration() * 0.15));
  }
  state.playing = false;
  renderTape();
}

function renderTape() {
  const tape = $("tape");
  tape.replaceChildren();
  state.moves.forEach((m, i) => {
    if (i === state.phase1 && i > 0) {
      const brk = document.createElement("li");
      brk.className = "phase-break";
      brk.textContent = "phase 2";
      tape.append(brk);
    }
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = m;
    b.dataset.c = m[0];
    b.className = i < state.cursor ? "done" : i === state.cursor ? "next" : "";
    b.setAttribute("aria-label", `Move ${i + 1}: ${m}. Jump to the cube before this move.`);
    if (i === state.cursor) b.setAttribute("aria-current", "step");
    b.addEventListener("click", () => jump(i));
    li.append(b);
    tape.append(li);
  });
  const n = state.moves.length;
  $("counter").textContent = n ? `move ${state.cursor} of ${n}` : "no solution yet";
  $("play").textContent = state.playing ? "Pause" : state.cursor >= n && n ? "Replay" : "Play";
  for (const id of ["to-start", "step-back"]) $(id).disabled = !n || state.cursor === 0;
  for (const id of ["to-end", "step-fwd", "play"]) $(id).disabled = !n || (id !== "play" && state.cursor >= n);
}

function setCube(facelets) {
  state.playing = false;
  state.start = facelets;
  state.moves = [];
  state.phase1 = 0;
  state.cursor = 0;
  $("report").hidden = true;
  paint(facelets);
  renderTape();
}

// --- solver API ----------------------------------------------------------------------------

function status(text) { $("status").textContent = text; }

async function api(path, options) {
  let res;
  try {
    res = await fetch(path, options);
  } catch {
    throw new Error("The solver is not reachable. Start it with: python visualization/serve.py");
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.error || `The solver answered ${res.status}.`);
  return body;
}

async function solve() {
  const facelets = current();
  $("solve").disabled = true;
  status("Solving…");
  try {
    const r = await api("/api/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ facelets, target: Number($("target").value), time: Number($("time").value) }),
    });
    const check = applySequence(facelets, r.text);  // replay in the browser model too
    if (check !== SOLVED) throw new Error("The returned moves do not solve this cube. Please report this.");
    state.start = facelets;
    state.moves = parse(r.text);
    state.phase1 = r.phase1_length;
    state.cursor = 0;
    showReport(r);
    renderTape();
    status(r.length ? `Solved in ${r.length} moves. Press Play to watch it.` : "This cube is already solved.");
  } catch (e) {
    status(e.message);
  } finally {
    $("solve").disabled = false;
  }
}

const STOP_TEXT = { target: "target length reached", time: "time budget used",
  nodes: "node budget used", exhausted: "search finished" };

function showReport(r) {
  $("r-length").textContent = `${r.length} moves`;
  $("r-split").textContent = `${r.phase1_length} + ${r.phase2_length}`;
  $("r-candidates").textContent = r.candidates.toLocaleString();
  $("r-nodes").textContent = (r.nodes_phase1 + r.nodes_phase2).toLocaleString();
  $("r-stop").textContent = STOP_TEXT[r.stop_reason] ?? r.stop_reason;
  $("r-optimal").textContent = r.proven_optimal ? "yes, proven" : "not proven";
  $("r-time").textContent = `${r.solve_seconds.toFixed(2)} s`;
  $("report").hidden = false;
}

// --- facelet editor ------------------------------------------------------------------------

const NET_ORIGIN = { U: [3, 0], L: [0, 3], F: [3, 3], R: [6, 3], B: [9, 3], D: [3, 6] };
let net = SOLVED.split("");

function buildEditor() {
  for (const f of FACES) {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.c = f;
    b.setAttribute("role", "radio");
    b.setAttribute("aria-label", `Paint with the ${f} center color`);
    b.addEventListener("click", () => { state.paint = f; renderPalette(); });
    $("palette").append(b);
  }
  renderPalette();
  SLOTS.forEach(({ face }, i) => {
    const k = i % 9;
    const [c0, r0] = NET_ORIGIN[face];
    const b = document.createElement("button");
    b.type = "button";
    b.style.gridColumn = `${c0 + (k % 3) + 1}`;
    b.style.gridRow = `${r0 + Math.floor(k / 3) + 1}`;
    b.setAttribute("aria-label", `${face}${k + 1}`);
    if (k === 4) { b.classList.add("center"); b.disabled = true; } else {
      b.addEventListener("click", () => { net[i] = state.paint; renderNet(); });
    }
    $("net").append(b);
  });
  renderNet();
}

function renderPalette() {
  [...$("palette").children].forEach((b) => b.setAttribute("aria-checked", String(b.dataset.c === state.paint)));
}

function renderNet() {
  [...$("net").children].forEach((b, i) => { b.dataset.c = net[i]; });
}

// --- wiring --------------------------------------------------------------------------------

function wire() {
  $("scramble-form").addEventListener("submit", (e) => {
    e.preventDefault();
    $("scramble-error").textContent = "";
    try {
      setCube(applySequence(SOLVED, $("scramble-input").value));
      status("Scramble applied.");
    } catch (err) {
      $("scramble-error").textContent = `${err.message}. Use U R F D L B with an optional 2 or '.`;
    }
  });
  $("random-moves").addEventListener("click", async () => {
    try {
      const { moves } = await api(`/api/scramble?seed=${Date.now() % 1e9}&length=25`);
      $("scramble-input").value = moves;
      setCube(applySequence(SOLVED, moves));
      status("Random 25-move scramble applied.");
    } catch (e) { status(e.message); }
  });
  $("random-state").addEventListener("click", async () => {
    try {
      const { facelets } = await api(`/api/scramble?seed=${Date.now() % 1e9}&random_state=1`);
      $("scramble-input").value = "";
      setCube(facelets);
      status("Uniformly random cube loaded.");
    } catch (e) { status(e.message); }
  });
  $("reset").addEventListener("click", () => { $("scramble-input").value = ""; setCube(SOLVED); status(""); });
  $("solve").addEventListener("click", solve);
  $("play").addEventListener("click", play);
  $("step-fwd").addEventListener("click", () => step(1));
  $("step-back").addEventListener("click", () => step(-1));
  $("to-start").addEventListener("click", () => jump(0));
  $("to-end").addEventListener("click", () => jump(state.moves.length));
  $("speed").addEventListener("input", (e) => {
    e.target.setAttribute("aria-valuetext", `${e.target.value} moves per second`);
  });
  $("load-net").addEventListener("click", () => {
    const counts = FACES.split("").map((f) => net.filter((c) => c === f).length);
    if (counts.some((c) => c !== 9)) {
      $("net-error").textContent = `Each color must appear 9 times; now ${FACES.split("").map((f, i) => `${f} ${counts[i]}`).join(", ")}.`;
      return;
    }
    $("net-error").textContent = "";
    setCube(net.join(""));
    status("Cube loaded from the net. The solver checks that it is a legal cube when you solve it.");
  });
  $("copy-net").addEventListener("click", () => { net = current().split(""); renderNet(); });

  // orbit the view
  const vp = $("viewport");
  let drag = null;
  vp.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, v: { ...state.view } }; vp.setPointerCapture(e.pointerId); });
  vp.addEventListener("pointermove", (e) => {
    if (!drag) return;
    state.view.y = drag.v.y + (e.clientX - drag.x) * 0.5;
    state.view.x = Math.max(-80, Math.min(80, drag.v.x - (e.clientY - drag.y) * 0.5));
    orient();
  });
  vp.addEventListener("pointerup", () => { drag = null; });
  vp.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: [0, -10], ArrowRight: [0, 10], ArrowUp: [10, 0], ArrowDown: [-10, 0] }[e.key];
    if (!d) return;
    e.preventDefault();
    state.view.x = Math.max(-80, Math.min(80, state.view.x + d[0]));
    state.view.y += d[1];
    orient();
  });
  addEventListener("resize", layout);
}

buildScene();
buildEditor();
wire();
setCube(SOLVED);
