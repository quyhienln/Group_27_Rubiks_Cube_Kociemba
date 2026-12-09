export const FACES = "URFDLB";
export const NORMALS = {
  U: [0, 1, 0], R: [1, 0, 0], F: [0, 0, 1], D: [0, -1, 0], L: [-1, 0, 0], B: [0, 0, -1],
};
export const SOLVED = [...FACES].map((f) => f.repeat(9)).join("");

function slotPos(face, r, c) {
  return {
    U: [c - 1, 1, r - 1],
    R: [1, 1 - r, 1 - c],
    F: [c - 1, 1 - r, 1],
    D: [c - 1, -1, 1 - r],
    L: [-1, 1 - r, c - 1],
    B: [1 - c, 1 - r, -1],
  }[face];
}

export const SLOTS = [...FACES].flatMap((face) =>
  Array.from({ length: 9 }, (_, k) => ({
    face, pos: slotPos(face, Math.floor(k / 3), k % 3), normal: NORMALS[face],
  })),
);

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
function rot(n, v) {
  const d = dot(n, v);
  const cross = [n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0]];
  return [0, 1, 2].map((i) => n[i] * d - cross[i]);
}
const slotKey = (p, n) => `${p}|${n}`;
const SLOT_INDEX = new Map(SLOTS.map((s, i) => [slotKey(s.pos, s.normal), i]));

const PERM = Object.fromEntries([...FACES].map((face) => {
  const n = NORMALS[face];
  return [face, SLOTS.map(({ pos, normal }, i) =>
    dot(pos, n) === 1 ? SLOT_INDEX.get(slotKey(rot(n, pos), rot(n, normal))) : i)];
}));

const TOKEN = /^[URFDLB](2|')?$/;
const QUARTERS = { "": 1, "2": 2, "'": 3 };

export function parse(text) {
  const tokens = text.trim() ? text.trim().split(/\s+/) : [];
  tokens.forEach((t, i) => {
    if (!TOKEN.test(t)) throw new Error(`unknown move token '${t}' at position ${i}`);
  });
  return tokens;
}

export function applyMove(facelets, token) {
  let s = [...facelets];
  for (let q = 0; q < QUARTERS[token.slice(1)]; q++) {
    const next = [...s];
    PERM[token[0]].forEach((to, from) => { next[to] = s[from]; });
    s = next;
  }
  return s.join("");
}

export function applySequence(facelets, text) {
  return parse(text).reduce(applyMove, facelets);
}

export function invertToken(t) {
  return t.endsWith("'") ? t[0] : t.endsWith("2") ? t : `${t}'`;
}

export function invert(text) {
  return parse(text).reverse().map(invertToken).join(" ");
}

export const isSolved = (f) => [0, 1, 2, 3, 4, 5].every((k) => /^(.)\1{8}$/.test(f.slice(9 * k, 9 * k + 9)));

export function cssTurn(token) {
  const n = NORMALS[token[0]];
  const q = QUARTERS[token.slice(1)];
  return {
    axis: [n[0], -n[1], n[2]],
    degrees: q === 3 ? -90 : 90 * q,
    inLayer: (i) => dot(SLOTS[i].pos, n) === 1,
  };
}
