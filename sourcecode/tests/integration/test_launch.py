"""launch.py (repository root): start the playback UI from a plain checkout."""
import json
import os
import pathlib
import subprocess
import sys
import urllib.request

from visualization import serve

LAUNCHER = pathlib.Path(__file__).resolve().parents[3] / "launch.py"


def test_open_flag_opens_the_browser_at_the_served_address(monkeypatch):
    opened = []
    monkeypatch.setattr("webbrowser.open", opened.append)
    monkeypatch.setattr(serve.ThreadingHTTPServer, "serve_forever", lambda self: None)
    serve.main(["--port", "0", "--open"])
    assert len(opened) == 1 and opened[0].startswith("http://127.0.0.1:")


def test_launcher_solves_without_an_installed_package_from_any_folder(tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    p = subprocess.Popen([sys.executable, "-u", str(LAUNCHER), "--no-browser"], cwd=tmp_path, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        output = []
        for line in p.stdout:
            output.append(line)
            if line.startswith("Open "):
                break
        assert output and output[-1].startswith("Open "), "".join(output)
        req = urllib.request.Request(output[-1].split()[1] + "api/solve", json.dumps({"moves": "R U"}).encode())
        with urllib.request.urlopen(req, timeout=60) as r:
            assert json.loads(r.read())["length"] == 2
    finally:
        p.kill()
        p.wait()
