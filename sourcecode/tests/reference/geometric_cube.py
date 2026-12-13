"""Independent reference model for tests only (ADR-0003). It never imports src/.

Stickers are integer 3D vectors: x points to R, y to U, z to F. A sticker is (position, normal)
with position components in {-1, 0, 1}. A clockwise quarter turn of a face (seen from outside)
is a -90 degree rotation about that face's outward normal n: v' = n(n.v) - n x v.
"""

FACES = "URFDLB"
NORMALS = {"U": (0, 1, 0), "R": (1, 0, 0), "F": (0, 0, 1),
           "D": (0, -1, 0), "L": (-1, 0, 0), "B": (0, 0, -1)}


def _slot(face, r, c):
    """3D position of facelet (row r, col c) of a face in the design/04 net (ADR-0003)."""
    return {
        "U": (c - 1, 1, r - 1),
        "R": (1, 1 - r, 1 - c),
        "F": (c - 1, 1 - r, 1),
        "D": (c - 1, -1, 1 - r),
        "L": (-1, 1 - r, c - 1),
        "B": (1 - c, 1 - r, -1),
    }[face]


SLOTS = [(_slot(f, k // 3, k % 3), NORMALS[f]) for f in FACES for k in range(9)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _rot(n, v):
    cross = (n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0])
    d = _dot(n, v)
    return tuple(n[i] * d - cross[i] for i in range(3))


class GeometricCube:
    def __init__(self):
        self.stickers = {slot: FACES[i // 9] for i, slot in enumerate(SLOTS)}

    def turn(self, face, quarter_turns=1):
        n = NORMALS[face]
        for _ in range(quarter_turns):
            self.stickers = {
                ((_rot(n, p), _rot(n, nv)) if _dot(p, n) == 1 else (p, nv)): col
                for (p, nv), col in self.stickers.items()
            }

    def apply(self, text):
        for tok in text.split():
            self.turn(tok[0], {"": 1, "2": 2, "'": 3}[tok[1:]])
        return self

    def facelets(self):
        return "".join(self.stickers[s] for s in SLOTS)
