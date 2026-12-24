import os
import pathlib
import subprocess
import sys

SOURCE = pathlib.Path(__file__).resolve().parent / "sourcecode"


def main():
    if sys.version_info < (3, 11):
        sys.exit(f"Python 3.11 or newer is needed; this is {sys.version.split()[0]}.")
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SOURCE / "src"), os.environ.get("PYTHONPATH")]))
    print("Preparing solver tables (the first run takes about 40 s)...", flush=True)
    subprocess.run([sys.executable, "-m", "kociemba", "build-tables"], check=True)

    sys.path.insert(0, str(SOURCE / "visualization"))
    import serve

    args = sys.argv[1:]
    browser = [] if "--no-browser" in args else ["--open"]
    serve.main(["--port", "0", *browser, *(a for a in args if a != "--no-browser")])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
