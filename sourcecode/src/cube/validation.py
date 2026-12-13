"""Validity checks V1-V5 and F1-F3 from design/04. Pure: never repairs a state."""

MESSAGES = {
    "V1": "duplicate or missing cubie",
    "V2": "malformed state",
    "V3": "twisted corner",
    "V4": "flipped edge",
    "V5": "permutation parity mismatch",
    "F1": "wrong facelet count or color counts",
    "F2": "center colors are not six distinct colors",
    "F3": "sticker combination does not form a valid cubie set",
}


class InvalidCubeError(ValueError):
    """Raised when a state or facelet string violates a design/04 constraint; `.code` names it."""

    def __init__(self, code, detail=""):
        self.code = code
        super().__init__(f"{code}: {MESSAGES[code]}" + (f" ({detail})" if detail else ""))


def permutation_parity(perm):
    """0 for an even permutation, 1 for odd (counts inversions; O(n^2), n <= 12)."""
    n = len(perm)
    return sum(perm[i] > perm[j] for i in range(n) for j in range(i + 1, n)) % 2


def validate(cp, co, ep, eo):
    """Raise InvalidCubeError naming the first violated constraint, else return None."""
    if len(cp) != 8 or len(co) != 8 or len(ep) != 12 or len(eo) != 12:
        raise InvalidCubeError("V2", "array lengths must be 8, 8, 12, 12")
    if any(o not in (0, 1, 2) for o in co) or any(o not in (0, 1) for o in eo):
        raise InvalidCubeError("V2", "orientation out of range")
    if sorted(cp) != list(range(8)) or sorted(ep) != list(range(12)):
        raise InvalidCubeError("V1")
    if sum(co) % 3:
        raise InvalidCubeError("V3")
    if sum(eo) % 2:
        raise InvalidCubeError("V4")
    if permutation_parity(cp) != permutation_parity(ep):
        raise InvalidCubeError("V5")
