// Playback controller: no input is dropped while a turn animates, and the shown cube always ends
// at the cursor. Run: node --test visualization/frontend/tests/*.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";

import { SOLVED, applySequence } from "../cube.mjs";
import { createPlayer } from "../player.mjs";

// A fake animation that finishes only when the test says so.
function harness() {
  const calls = [];
  const shown = [];
  const player = createPlayer({
    animate: (token, before, backlog) => new Promise((done) => calls.push({ token, before, backlog, done })),
    show: (facelets) => shown.push(facelets),
  });
  const finishAll = async () => {
    for (let i = 0; i < 100; i++) {
      await new Promise((r) => setImmediate(r));
      const open = calls.filter((c) => !c.finished);
      if (!open.length) return;
      open.forEach((c) => { c.finished = true; c.done(); });
    }
  };
  return { player, calls, shown, finishAll };
}

const SCRAMBLE = "R U F'";
const SOLUTION = ["F", "U'", "R'"];
const start = applySequence(SOLVED, SCRAMBLE);

test("steps clicked during an animation are queued, not dropped", async () => {
  const { player, calls, shown, finishAll } = harness();
  player.load(start, SOLUTION);
  player.step(1); player.step(1); player.step(1);
  await finishAll();
  assert.deepEqual(calls.map((c) => c.token), SOLUTION);
  assert.equal(player.cursor, 3);
  assert.equal(shown.at(-1), SOLVED);
});

test("queued turns know how many more are waiting, so they can run faster", async () => {
  const { player, calls, finishAll } = harness();
  player.load(start, SOLUTION);
  player.step(1); player.step(1); player.step(1);
  await finishAll();
  assert.deepEqual(calls.map((c) => c.backlog), [2, 1, 0]);
});

test("steps past either end are ignored", async () => {
  const { player, calls, finishAll } = harness();
  player.load(start, SOLUTION);
  player.step(-1);
  for (let i = 0; i < 5; i++) player.step(1);
  await finishAll();
  assert.equal(calls.length, 3);
  assert.equal(player.cursor, 3);
});

test("stepping back animates the inverse move from the current cube", async () => {
  const { player, calls, shown, finishAll } = harness();
  player.load(start, SOLUTION);
  player.jump(2);
  player.step(-1);
  await finishAll();
  assert.equal(calls[0].token, "U");
  assert.equal(calls[0].before, applySequence(start, "F U'"));
  assert.equal(shown.at(-1), applySequence(start, "F"));
});

test("a jump during playback stops playback and lands on the target", async () => {
  const { player, calls, shown, finishAll } = harness();
  player.load(start, SOLUTION);
  const playing = player.play();
  assert.equal(player.playing, true);
  player.jump(0);
  assert.equal(player.playing, false);
  await finishAll();
  await playing;
  assert.equal(player.cursor, 0);
  assert.equal(shown.at(-1), start);
  assert.ok(calls.length <= 1);
});

test("play runs to the end, and play at the end replays from the start", async () => {
  const { player, calls, shown, finishAll } = harness();
  player.load(start, SOLUTION);
  let done = player.play();
  await finishAll(); await done;
  assert.equal(player.cursor, 3);
  assert.equal(player.playing, false);
  done = player.play();
  await finishAll(); await done;
  assert.equal(calls.length, 6);
  assert.equal(shown.at(-1), SOLVED);
});

test("loading a new cube discards queued steps", async () => {
  const { player, calls, shown, finishAll } = harness();
  player.load(start, SOLUTION);
  player.step(1); player.step(1); player.step(1);
  const other = applySequence(SOLVED, "D2 L");
  player.load(other, ["L'", "D2"]);
  await finishAll();
  assert.ok(calls.length <= 1);
  assert.equal(player.cursor, 0);
  assert.equal(shown.at(-1), other);
});

test("a manual step during playback pauses playback after that step", async () => {
  const { player, finishAll } = harness();
  player.load(start, SOLUTION);
  const playing = player.play();
  player.step(1);
  assert.equal(player.playing, false);
  await finishAll(); await playing;
  assert.equal(player.cursor, 2);
});
