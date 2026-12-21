"""Start the playback UI from a plain checkout: no venv, no pip install.

    python launch.py [--no-browser] [--port N]

Windows users can double-click launch.bat instead.
"""
import os
import pathlib
import subprocess
import sys

SOURCE = pathlib.Path(__file__).resolve().parent / "sourcecode"


def main():
    if sys.version_info < (3, 11):
        sys.exit(f"Python 3.11 or newer is needed; this is {sys.version.split()[0]}.")
    # The solver runs in child processes, so they need the path too.
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SOURCE / "src"), os.environ.get("PYTHONPATH")]))
    print("Preparing solver tables (the first run takes about 40 s)...", flush=True)
    # Built here, not by the server, whose solver requests time out after 60 s.
    subprocess.run([sys.executable, "-m", "kociemba", "build-tables"], check=True)

    sys.path.insert(0, str(SOURCE / "visualization"))
    import serve

    args = sys.argv[1:]
    browser = [] if "--no-browser" in args else ["--open"]
    # Port 0 picks a free port, so a busy 8000 never matters; a --port given by the user wins.
    serve.main(["--port", "0", *browser, *(a for a in args if a != "--no-browser")])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
