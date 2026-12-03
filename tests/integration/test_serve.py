"""visualization/serve.py (ADR-0005): input validation, subprocess boundary, static files."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from cube import moves as mv
from cube.facelets import to_facelets
from cube.state import SOLVED
from visualization import serve


@pytest.mark.parametrize("payload, expected", [
    ({"moves": "R U R' U'"}, ["solve", "R U R' U'"]),
    ({"moves": ""}, ["solve", ""]),
    ({"facelets": to_facelets(SOLVED)}, ["solve", "--facelets", to_facelets(SOLVED)]),
    ({"moves": "R", "target": 20, "time": 2.5}, ["solve", "R", "--target", "20", "--time", "2.5"]),
])
def test_valid_requests_become_argument_lists(payload, expected):
    assert serve.solve_args(payload) == expected + ["--json"]


@pytest.mark.parametrize("payload", [
    {},                                         # neither input
    {"moves": "R", "facelets": "U" * 54},       # both inputs
    {"moves": "R; rm -rf /"},                   # characters outside move notation
    {"moves": "--facelets x"},                  # option injection
    {"moves": "R " * 300},                      # too long
    {"facelets": "U" * 53},                     # wrong length
    {"facelets": "U" * 53 + "!"},               # bad character
    {"moves": "R", "target": 99},               # out of range
    {"moves": "R", "time": 0},                  # out of range
    {"moves": "R", "time": "5; ls"},            # wrong type
    {"moves": 5},                               # wrong type
])
def test_invalid_requests_are_rejected(payload):
    with pytest.raises(serve.BadRequest):
        serve.solve_args(payload)


@pytest.fixture(scope="module")
def server():
    httpd = serve.make_server(port=0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def post(url, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_server_binds_to_loopback_only(server):
    assert server.startswith("http://127.0.0.1:")


def test_solve_endpoint_returns_a_replay_verified_report(server):
    status, report = post(server + "/api/solve", {"moves": "R U F2 D'", "target": 22, "time": 2})
    assert status == 200
    start = mv.apply_sequence(SOLVED, "R U F2 D'")
    assert mv.apply_sequence(start, report["text"]).is_solved()


def test_illegal_cube_returns_400_with_the_constraint_code(server):
    bad = list(to_facelets(SOLVED))
    bad[8], bad[9], bad[20] = bad[20], bad[8], bad[9]
    status, body = post(server + "/api/solve", {"facelets": "".join(bad)})
    assert status == 400 and "V3" in body["error"]


def test_malformed_request_returns_400(server):
    status, body = post(server + "/api/solve", {"moves": "R; ls"})
    assert status == 400 and body["error"]


def test_scramble_endpoint(server):
    with urllib.request.urlopen(server + "/api/scramble?seed=4&length=10", timeout=60) as r:
        body = json.loads(r.read())
    assert len(mv.parse(body["moves"])) == 10
    with urllib.request.urlopen(server + "/api/scramble?seed=4&random_state=1", timeout=60) as r:
        body = json.loads(r.read())
    assert len(body["facelets"]) == 54


def test_static_files_and_no_path_traversal(server):
    with urllib.request.urlopen(server + "/", timeout=10) as r:
        assert r.status == 200 and b"<html" in r.read().lower()
    with urllib.request.urlopen(server + "/cube.mjs", timeout=10) as r:
        assert "javascript" in r.headers["Content-Type"]
    for path in ("/../serve.py", "/%2e%2e/serve.py", "/tests/../../serve.py"):
        with pytest.raises(urllib.error.HTTPError) as info:
            urllib.request.urlopen(server + path, timeout=10)
        assert info.value.code == 404
