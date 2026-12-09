"""Move tables T[coord][move] -> coord, plus the checksummed on-disk cache (docs/05, ADR-0004).

Layout: a table is flat, entry `coord * n_moves + move_column`. Phase 1 tables use the 18 moves
(column = move index); Phase 2 tables use the 10 G1 moves (column = position in PHASE2_MOVES).
"""
import hashlib
import json
import os
import pathlib
import sys
from array import array

from cube.moves import MOVES

CHECKSUM_FILE = pathlib.Path(__file__).with_name("checksums.json")

# U U2 U' R2 F2 D D2 D' L2 B2 by move index (docs/02): the moves that keep a state inside G1.
PHASE2_MOVES = [0, 1, 2, 4, 7, 9, 10, 11, 13, 16]

# Every cached table (move tables and pruning tables); checksums.json holds one SHA-256 each.
TABLE_NAMES = [
    "move_twist", "move_flip", "move_slice", "move_corners", "move_ud_edges", "move_slice_sorted",
    "prune_twist_slice", "prune_flip_slice", "prune_corners_slice_sorted", "prune_ud_edges_slice_sorted",
]


class ChecksumError(RuntimeError):
    """A regenerated table does not match its recorded checksum (a bug, not a stale cache)."""


def table_dir():
    """data/generated/ of the source checkout (ignored by Git); KOCIEMBA_TABLE_DIR overrides."""
    env = os.environ.get("KOCIEMBA_TABLE_DIR")
    return pathlib.Path(env) if env else pathlib.Path(__file__).resolve().parents[2] / "data" / "generated"


def build_move_table(enc, dec, n, moves):
    """T[c * len(moves) + k] = enc(dec(c) * move k), as unsigned 16-bit integers."""
    table = array("H")
    for c in range(n):
        s = dec(c)
        for m in moves:
            table.append(enc(s * MOVES[m]))
    return table


def _encode(table):
    if isinstance(table, array):
        if sys.byteorder == "big":
            table = array("H", table)
            table.byteswap()
        return table.tobytes()
    return bytes(table)


def _decode(name, data):
    if name.startswith("move_"):
        table = array("H")
        table.frombytes(data)
        if sys.byteorder == "big":
            table.byteswap()
        return table
    return bytearray(data)


def load_recorded():
    return json.loads(CHECKSUM_FILE.read_text(encoding="utf-8"))


def cached(name, build, directory=None, recorded=None, record=False):
    """Return the table `name`: from disk if its SHA-256 matches the recorded checksum, otherwise
    rebuilt with `build()`, verified against the recorded checksum, and written to disk.
    With record=True the fresh checksum is stored into `recorded` instead of being compared."""
    directory = pathlib.Path(directory) if directory is not None else table_dir()
    recorded = load_recorded() if recorded is None else recorded
    path = directory / f"{name}.bin"
    expected = recorded.get(name)
    if not record and expected is not None and path.exists():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == expected:
            return _decode(name, data)
    table = build()
    data = _encode(table)
    digest = hashlib.sha256(data).hexdigest()
    if record:
        recorded[name] = digest
    elif expected is None:
        raise ChecksumError(f"no recorded checksum for {name}; run python -m kociemba.tables --record")
    elif digest != expected:
        raise ChecksumError(f"{name}: regenerated checksum {digest} != recorded {expected}")
    directory.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)
    return table
