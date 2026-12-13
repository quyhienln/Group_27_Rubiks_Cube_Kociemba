"""Immutable cubie-level cube state (design/04): cp, co, ep, eo in the "replaced-by" convention."""
from dataclasses import dataclass

from cube.validation import validate


@dataclass(frozen=True, slots=True)
class CubeState:
    """`a * b` means apply a, then b. The plain constructor does not validate (internal use on
    already-legal data); public input goes through `from_arrays`."""

    cp: tuple
    co: tuple
    ep: tuple
    eo: tuple

    @classmethod
    def from_arrays(cls, cp, co, ep, eo):
        validate(cp, co, ep, eo)
        return cls(tuple(cp), tuple(co), tuple(ep), tuple(eo))

    def __mul__(self, b):
        acp, aco, aep, aeo = self.cp, self.co, self.ep, self.eo
        bcp, bep = b.cp, b.ep
        return CubeState(
            tuple(acp[j] for j in bcp),
            tuple((aco[bcp[i]] + b.co[i]) % 3 for i in range(8)),
            tuple(aep[j] for j in bep),
            tuple((aeo[bep[i]] + b.eo[i]) % 2 for i in range(12)),
        )

    def inverse(self):
        cp, co, ep, eo = [0] * 8, [0] * 8, [0] * 12, [0] * 12
        for i, c in enumerate(self.cp):
            cp[c] = i
            co[c] = -self.co[i] % 3
        for i, e in enumerate(self.ep):
            ep[e] = i
            eo[e] = self.eo[i]
        return CubeState(tuple(cp), tuple(co), tuple(ep), tuple(eo))

    def is_solved(self):
        return self == SOLVED

    def validate(self):
        validate(self.cp, self.co, self.ep, self.eo)


SOLVED = CubeState(tuple(range(8)), (0,) * 8, tuple(range(12)), (0,) * 12)
