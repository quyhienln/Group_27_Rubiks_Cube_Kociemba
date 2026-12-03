"""54-character facelet strings <-> cubie states (docs/04 "Facelet numbering", ADR-0003)."""
from collections import Counter

from cube.state import CubeState
from cube.validation import InvalidCubeError

FACES = "URFDLB"
CORNER_NAMES = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB"]
EDGE_NAMES = ["UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR"]


def _idx(name):  # "U9" -> 8
    return 9 * FACES.index(name[0]) + int(name[1]) - 1


CORNER_FACELETS = [[_idx(n) for n in row.split()] for row in (
    "U9 R1 F3", "U7 F1 L3", "U1 L1 B3", "U3 B1 R3", "D3 F9 R7", "D1 L9 F7", "D7 B9 L7", "D9 R9 B7")]
EDGE_FACELETS = [[_idx(n) for n in row.split()] for row in (
    "U6 R2", "U8 F2", "U4 L2", "U2 B2", "D6 R8", "D2 F8", "D4 L8", "D8 B8",
    "F6 R4", "F4 L6", "B6 L4", "B4 R6")]


def to_facelets(state):
    out = [FACES[i // 9] for i in range(54)]  # centers (and placeholders)
    for i, (c, o) in enumerate(zip(state.cp, state.co)):
        for n in range(3):
            out[CORNER_FACELETS[i][(n + o) % 3]] = CORNER_NAMES[c][n]
    for i, (e, o) in enumerate(zip(state.ep, state.eo)):
        for n in range(2):
            out[EDGE_FACELETS[i][(n + o) % 2]] = EDGE_NAMES[e][n]
    return "".join(out)


def from_facelets(text):
    """Parse a facelet string (any 6 colors; centers define the faces). Checks F1-F4."""
    if len(text) != 54 or sorted(Counter(text).values()) != [9] * 6:
        raise InvalidCubeError("F1")
    centers = [text[9 * f + 4] for f in range(6)]
    if len(set(centers)) != 6:
        raise InvalidCubeError("F2")
    s = text.translate(str.maketrans("".join(centers), FACES))

    cp, co = [], []
    for i, fl in enumerate(CORNER_FACELETS):
        cols = [s[j] for j in fl]
        ori = next((k for k in range(3) if cols[k] in "UD"), None)
        name = None if ori is None else "".join(cols[(ori + n) % 3] for n in range(3))
        if name not in CORNER_NAMES:
            raise InvalidCubeError("F3", f"corner position {CORNER_NAMES[i]}")
        cp.append(CORNER_NAMES.index(name))
        co.append(ori)
    ep, eo = [], []
    for i, fl in enumerate(EDGE_FACELETS):
        a, b = s[fl[0]], s[fl[1]]
        if a + b in EDGE_NAMES:
            ep.append(EDGE_NAMES.index(a + b))
            eo.append(0)
        elif b + a in EDGE_NAMES:
            ep.append(EDGE_NAMES.index(b + a))
            eo.append(1)
        else:
            raise InvalidCubeError("F3", f"edge position {EDGE_NAMES[i]}")
    if len(set(cp)) != 8 or len(set(ep)) != 12:
        raise InvalidCubeError("F3", "a cubie occurs more than once")
    return CubeState.from_arrays(cp, co, ep, eo)  # F4: V1-V5
