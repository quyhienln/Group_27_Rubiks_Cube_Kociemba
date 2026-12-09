"""Builds or loads every move and pruning table. `python -m kociemba.tables [--record]`."""
import json
import sys
import time
from dataclasses import dataclass

from kociemba import coordinates as co
from kociemba import move_tables as mt
from kociemba import pruning_tables as pt

# name -> (encode, decode, size, move list)
_MOVE_SPECS = {
    "twist": (co.twist, co.twist_state, co.N_TWIST, list(range(18))),
    "flip": (co.flip, co.flip_state, co.N_FLIP, list(range(18))),
    "slice": (co.slice_coord, co.slice_state, co.N_SLICE, list(range(18))),
    "corners": (co.corners, co.corners_state, co.N_CORNERS, mt.PHASE2_MOVES),
    "ud_edges": (co.ud_edges, co.ud_edges_state, co.N_UD_EDGES, mt.PHASE2_MOVES),
    "slice_sorted": (co.slice_sorted, co.slice_sorted_state, co.N_SLICE_SORTED, mt.PHASE2_MOVES),
}


@dataclass(frozen=True)
class Tables:
    move: dict          # name -> array('H'), flat [coord * n_moves + column]
    prune: dict         # name -> bytearray of distances
    seconds: float      # wall time spent building or loading (reported apart from solve time)


def load_tables(directory=None, recorded=None, record=False):
    t0 = time.perf_counter()
    recorded = mt.load_recorded() if recorded is None else recorded
    move = {}
    for name, (enc, dec, n, moves) in _MOVE_SPECS.items():
        move[name] = mt.cached(f"move_{name}", lambda e=enc, d=dec, n=n, m=moves: mt.build_move_table(e, d, n, m),
                               directory, recorded, record)
    prune = {name: mt.cached(f"prune_{name}", lambda name=name: pt.build_prune(name, move),
                             directory, recorded, record) for name in pt.SPECS}
    return Tables(move, prune, time.perf_counter() - t0)


def main(argv):
    record = "--record" in argv
    recorded = {} if record else None
    tables = load_tables(recorded=recorded, record=record)
    if record:
        ordered = {k: recorded[k] for k in mt.TABLE_NAMES}
        mt.CHECKSUM_FILE.write_text(json.dumps(ordered, indent=2) + "\n", encoding="utf-8")
        print(f"recorded {len(ordered)} checksums in {mt.CHECKSUM_FILE}")
    print(f"tables ready in {tables.seconds:.1f} s ({mt.table_dir()})")


if __name__ == "__main__":
    main(sys.argv[1:])
