// Playback controller, DOM-free. Every action goes through one queue, so input given while a turn
// animates is carried out after it instead of being dropped; loading a new cube clears the queue.
//   animate(token, before, backlog): play one turn (backlog = turns still waiting after it)
//   show(facelets): display this cube; called whenever the cursor settles
//   render(): refresh the tape and buttons
import { applyMove, invertToken } from "./cube.mjs";

export function createPlayer({ animate, show, render = () => {} }) {
  let start = "";
  let moves = [];
  let cursor = 0;
  let playing = false;
  let generation = 0;
  let queue = Promise.resolve();
  let waiting = 0;

  const facelets = () => moves.slice(0, cursor).reduce(applyMove, start);

  function enqueue(action) {
    const g = generation;
    waiting++;
    queue = queue.then(async () => {
      waiting--;
      if (g === generation) await action();
    });
    return queue;
  }

  async function turn(dir) {
    if (dir > 0 ? cursor >= moves.length : cursor <= 0) return;
    const before = facelets();
    const token = dir > 0 ? moves[cursor] : invertToken(moves[cursor - 1]);
    cursor += dir;
    render();
    await animate(token, before, waiting);
    show(facelets());
  }

  function stop() {
    if (playing) { playing = false; render(); }
  }

  return {
    get cursor() { return cursor; },
    get playing() { return playing; },
    get moves() { return moves; },
    facelets,

    load(facelets0, moves0) {
      generation++;
      queue = Promise.resolve();
      waiting = 0;
      start = facelets0;
      moves = moves0;
      cursor = 0;
      playing = false;
      render();
      show(facelets0);
    },

    step(dir) {
      stop();
      return enqueue(() => turn(dir));
    },

    jump(to) {
      stop();
      return enqueue(() => {
        cursor = Math.max(0, Math.min(moves.length, to));
        render();
        show(facelets());
      });
    },

    async play() {
      if (playing) { stop(); return; }
      const g = generation;
      playing = true;
      if (cursor >= moves.length) await enqueue(() => { cursor = 0; show(facelets()); });
      render();
      while (playing && g === generation && cursor < moves.length) await enqueue(() => turn(1));
      if (g === generation) stop();
    },
  };
}
