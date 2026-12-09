// Run: node --test visualization/frontend/tests/
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import {
  SOLVED, SLOTS, applyMove, applySequence, cssTurn, invert, isSolved, parse,
} from "../cube.mjs";

const fixtures = JSON.parse(
  readFileSync(new URL("../../assets/fixtures.json", import.meta.url), "utf8"),
);

test("solved string follows docs/04", () => {
  assert.equal(SOLVED, "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB");
  assert.equal(SLOTS.length, 54);
});

test("every Python fixture is reproduced by the JS model", () => {
  assert.ok(fixtures.cases.length >= 30);
  for (const { moves, facelets } of fixtures.cases) {
    assert.equal(applySequence(SOLVED, moves), facelets, moves);
  }
});

test("parse rejects unknown tokens and accepts whitespace", () => {
  assert.deepEqual(parse("  R  U'\tF2 "), ["R", "U'", "F2"]);
  assert.deepEqual(parse(""), []);
  assert.throws(() => parse("R X"), /X/);
  assert.throws(() => parse("r"), /r/);
});

test("a sequence followed by its inverse is solved", () => {
  const seq = "R U F' L2 D B' U2 R'";
  assert.ok(isSolved(applySequence(applySequence(SOLVED, seq), invert(seq))));
  assert.equal(invert("R U F2"), "F2 U' R'");
});

// CSS rotate3d(x, y, z, a) matrix (CSS Transforms 2, same formula as the spec), in CSS axes
// (x right, y down, z toward the viewer). Model axes are x right, y up, z front.
function rotate3d([x, y, z], deg, v) {
  const n = Math.hypot(x, y, z);
  [x, y, z] = [x / n, y / n, z / n];
  const a = (deg * Math.PI) / 180;
  const s = Math.sin(a / 2) * Math.cos(a / 2);
  const sq = Math.sin(a / 2) ** 2;
  const m = [
    [1 - 2 * (y * y + z * z) * sq, 2 * (x * y * sq - z * s), 2 * (x * z * sq + y * s)],
    [2 * (x * y * sq + z * s), 1 - 2 * (x * x + z * z) * sq, 2 * (y * z * sq - x * s)],
    [2 * (x * z * sq - y * s), 2 * (y * z * sq + x * s), 1 - 2 * (x * x + y * y) * sq],
  ];
  // CSS matrices act on row vectors in the spec's notation; this is the column-vector form.
  return m.map((row) => Math.round(row[0] * v[0] + row[1] * v[1] + row[2] * v[2]));
}

const toCss = ([x, y, z]) => [x, -y, z];
const key = (p, n) => `${p}|${n}`;

test("the CSS layer animation moves each sticker to the slot the model moves its color to", () => {
  const index = new Map(SLOTS.map(({ pos, normal }, i) => [key(toCss(pos), toCss(normal)), i]));
  // Tag each sticker with a unique character so we can follow it through a move.
  const tags = Array.from({ length: 54 }, (_, i) => String.fromCharCode(0x100 + i)).join("");
  for (const token of ["U", "R", "F", "D", "L", "B", "U2", "R'"]) {
    const { axis, degrees, inLayer } = cssTurn(token);
    const after = applyMove(tags, token);
    SLOTS.forEach(({ pos, normal }, i) => {
      if (!inLayer(i)) return;
      const p = rotate3d(axis, degrees, toCss(pos));
      const n = rotate3d(axis, degrees, toCss(normal));
      const j = index.get(key(p, n));
      assert.equal(after[j], tags[i], `${token}: sticker ${i} should land in slot ${j}`);
    });
  }
});
