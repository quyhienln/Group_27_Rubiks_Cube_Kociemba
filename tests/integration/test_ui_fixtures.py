"""The browser model is tested (node --test) against fixtures from the Python cube model.
This test keeps the committed fixtures in sync. Regenerate: python tests/integration/test_ui_fixtures.py
"""
import json
import pathlib

from cube import moves as mv
from cube.facelets import to_facelets
from cube.state import SOLVED

FIXTURES = pathlib.Path(__file__).resolve().parents[2] / "visualization" / "assets" / "fixtures.json"


def generate():
    cases = [mv.format_moves([m]) for m in range(18)]
    cases += [mv.format_moves(mv.random_moves(7000 + i, 1 + i % 25)) for i in range(30)]
    cases += ["", "R U R' U'", "U2 D2 F2 B2 L2 R2"]
    return {"generator": "tests/integration/test_ui_fixtures.py",
            "cases": [{"moves": c, "facelets": to_facelets(mv.apply_sequence(SOLVED, c))} for c in cases]}


def test_committed_fixtures_match_the_python_model():
    assert FIXTURES.exists(), "run: python tests/integration/test_ui_fixtures.py"
    assert json.loads(FIXTURES.read_text(encoding="utf-8")) == generate()


if __name__ == "__main__":
    FIXTURES.parent.mkdir(parents=True, exist_ok=True)
    FIXTURES.write_text(json.dumps(generate(), indent=1) + "\n", encoding="utf-8")
    print(f"wrote {FIXTURES}")
