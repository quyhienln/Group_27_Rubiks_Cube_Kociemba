"""Local server for the playback UI (ADR-0005). Standard library only.

    python visualization/serve.py [--port 8000] [--open]

Serves visualization/frontend/ and two JSON endpoints that run solver CLI commands in one
long-lived subprocess (`python -m kociemba worker`, which keeps the tables loaded). It never
imports the solver: the boundary is CLI arguments, move text and facelet strings. Binds to 127.0.0.1 only; it is a local tool, not a web service.
"""
import argparse
import json
import mimetypes
import pathlib
import queue
import re
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FRONTEND = pathlib.Path(__file__).resolve().parent / "frontend"
MOVES_RE = re.compile(r"^[URFDLB2' \t]*$")
FACELETS_RE = re.compile(r"^[URFDLB]{54}$")
MAX_MOVES_CHARS = 400
SOLVE_TIMEOUT = 60
mimetypes.add_type("text/javascript", ".mjs")


class BadRequest(ValueError):
    pass


def _number(payload, key, lo, hi, kind):
    if key not in payload:
        return []
    v = payload[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi:
        raise BadRequest(f"{key} must be a number from {lo} to {hi}")
    if kind is int and v != int(v):
        raise BadRequest(f"{key} must be a whole number")
    return [f"--{key}", str(kind(v))]


def solve_args(payload):
    """Validate a /api/solve request body and turn it into CLI arguments (no shell involved)."""
    if not isinstance(payload, dict):
        raise BadRequest("the request body must be a JSON object")
    has_moves, has_facelets = "moves" in payload, "facelets" in payload
    if has_moves == has_facelets:
        raise BadRequest("send either moves or facelets")
    if has_moves:
        m = payload["moves"]
        if not isinstance(m, str) or len(m) > MAX_MOVES_CHARS or not MOVES_RE.match(m):
            raise BadRequest("moves must use U R F D L B with an optional 2 or ' (at most 400 characters)")
        args = ["solve", m]
    else:
        f = payload["facelets"]
        if not isinstance(f, str) or not FACELETS_RE.match(f):
            raise BadRequest("facelets must be 54 characters from U R F D L B")
        args = ["solve", "--facelets", f]
    return args + _number(payload, "target", 0, 30, int) + _number(payload, "time", 0.1, 30, float) + ["--json"]


class Worker:
    """One long-lived `python -m kociemba worker` process with the tables loaded.

    Requests are serialized (one solve at a time; it is a local tool). A request that runs past its
    timeout kills the process; the next request starts a fresh one.
    """

    def __init__(self):
        self._proc = None
        self._replies = None
        self._lock = threading.Lock()

    @property
    def pid(self):
        return self._proc.pid if self._proc else None

    def _start(self):
        self._proc = subprocess.Popen([sys.executable, "-m", "kociemba", "worker"], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, text=True)
        self._replies = queue.Queue()
        threading.Thread(target=self._read, args=(self._proc.stdout, self._replies), daemon=True).start()

    @staticmethod
    def _read(stream, replies):
        for line in stream:
            replies.put(line)
        replies.put(None)

    def close(self):
        if self._proc:
            self._proc.kill()
            self._proc.wait()
            self._proc = None

    def call(self, args, timeout=SOLVE_TIMEOUT):
        """Run one CLI command; returns (http_status, body) like run_cli."""
        with self._lock:
            if self._proc is None or self._proc.poll() is not None:
                self._start()
            try:
                self._proc.stdin.write(json.dumps(args) + "\n")
                self._proc.stdin.flush()
                line = self._replies.get(timeout=timeout)
            except queue.Empty:
                self.close()
                return 504, {"error": f"the solver did not answer within {timeout:g} s"}
            except OSError:
                line = None
            if line is None:
                self.close()
                return 500, {"error": "the solver process stopped unexpectedly"}
        r = json.loads(line)
        if r["code"] == 2:
            return 400, {"error": r["stderr"].strip().removeprefix("error: ") or "invalid input"}
        if r["code"] != 0:
            return 500, {"error": "the solver failed: " + r["stderr"].strip()[-500:]}
        return 200, r["stdout"]


WORKER = Worker()


def run_cli(args):
    """Run a solver CLI command in the shared worker; returns (http_status, json_body)."""
    return WORKER.call(args)


class Handler(BaseHTTPRequestHandler):
    server_version = "cube-bench"

    def _send(self, status, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/api/solve":
            return self._send(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length") or 0)
        if length > 10_000:
            return self._send(413, {"error": "request too large"})
        try:
            args = solve_args(json.loads(self.rfile.read(length) or b"null"))
        except (BadRequest, json.JSONDecodeError) as e:
            return self._send(400, {"error": str(e)})
        self._send(*run_cli(args))

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        if url.path == "/api/scramble":
            q = urllib.parse.parse_qs(url.query)
            try:
                seed = int(q.get("seed", ["0"])[0])
                length = int(q.get("length", ["25"])[0])
            except ValueError:
                return self._send(400, {"error": "seed and length must be whole numbers"})
            if not (0 <= seed < 2**32 and 0 <= length <= 100):
                return self._send(400, {"error": "seed or length out of range"})
            random_state = q.get("random_state", ["0"])[0] == "1"
            args = ["scramble", "--seed", str(seed)] + (["--random-state"] if random_state else ["--length", str(length)])
            status, out = run_cli(args)
            if status != 200:
                return self._send(status, out)
            return self._send(200, {"facelets" if random_state else "moves": out.strip()})
        return self._static(urllib.parse.unquote(url.path))

    def _static(self, path):
        target = (FRONTEND / ("index.html" if path in ("", "/") else path.lstrip("/"))).resolve()
        if FRONTEND not in target.parents or not target.is_file():
            return self._send(404, {"error": "not found"})
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self._send(200, target.read_bytes(), ctype)

    def log_message(self, fmt, *args):
        if args and str(args[1]).startswith(("4", "5")):
            super().log_message(fmt, *args)


def make_server(port=8000):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv=None):
    p = argparse.ArgumentParser(description="Serve the cube playback UI on 127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--open", action="store_true", help="open the UI in the default browser")
    args = p.parse_args(argv)
    httpd = make_server(args.port)
    WORKER.call(["scramble", "--length", "0"])
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"Open {url}  (Ctrl+C to stop)")
    if args.open:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        WORKER.close()


if __name__ == "__main__":
    main()
