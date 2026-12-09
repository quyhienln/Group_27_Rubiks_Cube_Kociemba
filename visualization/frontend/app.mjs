// UI controller. Talks to the solver only through serve.py's JSON API (ADR-0005).
import {
  FACES, NORMALS, SLOTS, SOLVED, applySequence, cssTurn, parse,
} from "./cube.mjs";
import { createPlayer } from "./player.mjs";

const $ = (id) => document.getElementById(id);
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

const state = {
  phase1: 0,           // number of phase 1 moves in the solution
  solveTicket: 0,      // bumped whenever the cube changes, so a late solve answer is dropped
  view: { x: -28, y: -36 },
  paint: "U",
};

const player = createPlayer({ animate: turn, show: paint, render: renderTape });
const current = () => player.facelets();

// --- 3D cube -------------------------------------------------------------------------------

const FACE_ROT = { U: "rotateX(90deg)", D: "rotateX(-90deg)", R: "rotateY(90deg)",
  L: "rotateY(-90deg)", F: "", B: "rotateY(180deg)" };
const stickers = [];
let base = [];  // each sticker's resting transform, recomputed by layout()

function cubieSize() {
  return parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--s"));
}

function baseTransform(i, s) {
  const { face, pos, normal } = SLOTS[i];
  const c = pos.map((p, k) => (p + normal[k] / 2) * s);
  return `translate3d(${c[0]}px, ${-c[1]}px, ${c[2]}px) ${FACE_ROT[face]}`;
}

function rest() {  // put every sticker back in place, cancelling any turn in progress
  stickers.forEach((el, i) => { el.style.transition = "none"; el.style.transform = base[i]; });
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
  base = SLOTS.map((_, i) => baseTransform(i, s));
  rest();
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

// Animate one turn of the stickers showing `before`; the player then shows the new colors.
// A backlog of queued turns (fast clicking) plays quickly so the cube catches up.
const CATCH_UP_MS = 110;
function turn(token, before, backlog) {
  const d = backlog > 0 ? Math.min(duration(), CATCH_UP_MS) : duration();
  if (d === 0) return Promise.resolve();
  const ms = d * 0.85;
  const { axis, degrees, inLayer } = cssTurn(token);
  const layer = [];
  stickers.forEach((el, i) => { if (inLayer(i)) layer.push([el, base[i]]); });
  const ax = axis.join(", ");
  paint(before);
  for (const [el, b] of layer) { el.style.transition = "none"; el.style.transform = `rotate3d(${ax}, 0deg) ${b}`; }
  void $("scene").offsetWidth;  // commit the start frame before transitioning
  for (const [el, b] of layer) {
    el.style.transition = `transform ${ms}ms cubic-bezier(.45,.05,.3,1)`;
    el.style.transform = `rotate3d(${ax}, ${degrees}deg) ${b}`;
  }
  return new Promise((resolve) => setTimeout(() => {
    for (const [el, b] of layer) { el.style.transition = "none"; el.style.transform = b; }
    resolve();
  }, d));  // the last 15% is a pause between turns
}

// --- playback ------------------------------------------------------------------------------

function renderTape() {
  const tape = $("tape");
  const moves = player.moves;
  const cursor = player.cursor;
  tape.replaceChildren();
  moves.forEach((m, i) => {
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
    b.className = i < cursor ? "done" : i === cursor ? "next" : "";
    b.setAttribute("aria-label", `Move ${i + 1}: ${m}. Jump to the cube before this move.`);
    if (i === cursor) b.setAttribute("aria-current", "step");
    b.addEventListener("click", () => player.jump(i));
    li.append(b);
    tape.append(li);
  });
  const n = moves.length;
  $("counter").textContent = n ? `move ${cursor} of ${n}` : "no solution yet";
  $("play").textContent = player.playing ? "Pause" : cursor >= n && n ? "Replay" : "Play";
  for (const id of ["to-start", "step-back"]) $(id).disabled = !n || cursor === 0;
  for (const id of ["to-end", "step-fwd", "play"]) $(id).disabled = !n || (id !== "play" && cursor >= n);
}

function setCube(facelets) {
  state.solveTicket++;
  state.phase1 = 0;
  $("report").hidden = true;
  rest();
  player.load(facelets, []);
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
  const ticket = ++state.solveTicket;
  $("solve").disabled = true;
  const t0 = performance.now();
  status("Solving…");
  const clock = setInterval(() => {
    if (ticket === state.solveTicket) status(`Solving… ${((performance.now() - t0) / 1000).toFixed(1)} s`);
  }, 100);
  try {
    const r = await api("/api/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ facelets, target: Number($("target").value), time: Number($("time").value) }),
    });
    if (ticket !== state.solveTicket) return;  // the cube changed while the solver worked
    const check = applySequence(facelets, r.text);  // replay in the browser model too
    if (check !== SOLVED) throw new Error("The returned moves do not solve this cube. Please report this.");
    state.phase1 = r.phase1_length;
    rest();
    player.load(facelets, parse(r.text));
    showReport(r);
    status(r.length ? `Solved in ${r.length} moves. Press Play or Space to watch it.` : "This cube is already solved.");
  } catch (e) {
    if (ticket === state.solveTicket) status(e.message);
  } finally {
    clearInterval(clock);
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
  $("play").addEventListener("click", () => player.play());
  $("step-fwd").addEventListener("click", () => player.step(1));
  $("step-back").addEventListener("click", () => player.step(-1));
  $("to-start").addEventListener("click", () => player.jump(0));
  $("to-end").addEventListener("click", () => player.jump(player.moves.length));
  $("speed").addEventListener("input", (e) => {
    e.target.setAttribute("aria-valuetext", `${e.target.value} moves per second`);
    $("speed-out").textContent = `${e.target.value}/s`;
  });

  // playback keys, except where the key already means something (text fields, the 3D view)
  addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.target.closest?.("input, textarea, summary, #viewport")) return;
    if (e.key === " " && e.target.tagName === "BUTTON") return;  // Space presses the button
    const act = {
      " ": () => player.play(), ArrowRight: () => player.step(1), ArrowLeft: () => player.step(-1),
      Home: () => player.jump(0), End: () => player.jump(player.moves.length),
    }[e.key];
    if (act && player.moves.length) { e.preventDefault(); act(); }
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
  vp.addEventListener("pointercancel", () => { drag = null; });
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
