"""Deterministic benchmark datasets (design/09). Regenerate with: python -m benchmarks.datasets

Each file: '# key: value' header lines, then one '<id>\t<input>' line per item. Inputs are move
text (format: moves) or 54-character facelet strings (format: facelets)."""
import pathlib

from cube import moves as mv
from cube.facelets import to_facelets
from cube.state import SOLVED, CubeState

VERSION = 1
BASE_SEED = 20261203
DATASET_DIR = pathlib.Path(__file__).resolve().parent / "datasets"

REFERENCE = {
    "solved": SOLVED,
    "superflip": CubeState(tuple(range(8)), (0,) * 8, tuple(range(12)), (1,) * 12),
    "checkerboard": mv.apply_sequence(SOLVED, "U2 D2 F2 B2 L2 R2"),
    "six-spot": mv.apply_sequence(SOLVED, "U D' R L' F B' U D'"),
    "t-perm": mv.apply_sequence(SOLVED, "R U R' U' R' F R2 U' R' U' R U R' F'"),
}


def _write(out_dir, name, kind, fmt, seed, rows):
    header = dict(dataset=name, kind=kind, format=fmt, generator="benchmarks/datasets.py",
                  seed=seed, version=VERSION, count=len(rows))
    lines = [f"# {k}: {v}" for k, v in header.items()] + [f"{i}\t{x}" for i, x in rows]
    (pathlib.Path(out_dir) / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8",
                                                       newline="\n")


def generate_all(out_dir=DATASET_DIR):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for n in range(1, 9):
        seed = BASE_SEED + 1000 * n
        rows = [(f"d{n}-{i:03d}", mv.format_moves(mv.random_moves(seed + i, n))) for i in range(100)]
        _write(out_dir, f"shallow-d{n}", "random-move", "moves", seed, rows)
    seed = BASE_SEED + 25_000
    rows = [(f"m25-{i:03d}", mv.format_moves(mv.random_moves(seed + i, 25))) for i in range(100)]
    _write(out_dir, "random-move-25", "random-move", "moves", seed, rows)
    seed = BASE_SEED + 500_000
    rows = [(f"rs-{i:04d}", to_facelets(mv.random_state(seed + i))) for i in range(1000)]
    _write(out_dir, "random-state", "random-state", "facelets", seed, rows)
    _write(out_dir, "reference", "reference", "facelets", "none",
           [(k, to_facelets(s)) for k, s in REFERENCE.items()])


def read_header(path):
    out = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("# "):
            break
        k, v = line[2:].split(": ", 1)
        out[k] = v
    return out


def load(name, directory=DATASET_DIR):
    """List of (id, input) pairs."""
    text = (pathlib.Path(directory) / f"{name}.txt").read_text(encoding="utf-8")
    return [tuple(l.split("\t", 1)) for l in text.splitlines() if l and not l.startswith("#")]


if __name__ == "__main__":
    generate_all()
    print(f"wrote datasets to {DATASET_DIR}")
