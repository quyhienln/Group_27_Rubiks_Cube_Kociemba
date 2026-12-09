"""Command line: `kociemba solve | scramble | build-tables | worker` (also `python -m kociemba`).

Exit codes: 0 success, 2 invalid input (illegal cube, bad move token, bad arguments).
"""
import argparse
import json
import secrets
import sys

from cube.facelets import from_facelets, to_facelets
from cube.moves import MoveParseError, apply_sequence, format_moves, parse, random_moves, random_state
from cube.state import SOLVED
from cube.validation import InvalidCubeError

# Provisional defaults (docs/01 P2, docs/12 D7): to be set from experiment X5 in M5.
DEFAULT_TARGET = 22
DEFAULT_TIME = 5.0


def _build_parser():
    p = argparse.ArgumentParser(prog="kociemba", description="Kociemba Two-Phase Rubik's Cube solver")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("solve", help="solve a cube given as a scramble or a facelet string")
    s.add_argument("moves", nargs="?", default=None, help='scramble applied to a solved cube, e.g. "R U R\' U\'"')
    s.add_argument("--facelets", help="54 characters, faces U R F D L B (docs/04)")
    s.add_argument("--target", type=int, default=DEFAULT_TARGET, help="stop once a solution this short is found")
    s.add_argument("--time", type=float, default=DEFAULT_TIME, help="seconds, applied after the first solution")
    s.add_argument("--nodes", type=int, default=None, help="node budget, applied after the first solution")
    s.add_argument("--exhaustive", action="store_true",
                   help="no target and no limits: run to exhaustion (optimal, can be very slow)")
    s.add_argument("--json", action="store_true", help="print the full report as JSON")

    c = sub.add_parser("scramble", help="print a seeded scramble")
    c.add_argument("--seed", type=int, default=None,
                   help="reproduce a scramble (default: a fresh random seed, printed to stderr)")
    c.add_argument("--length", type=int, default=25, help="number of random moves")
    c.add_argument("--random-state", action="store_true",
                   help="uniformly random legal state, printed as facelets (not a move sequence)")
    c.add_argument("--facelets", action="store_true", help="print the scramble's facelet string")

    sub.add_parser("build-tables", help="build or verify the cached tables")
    sub.add_parser("worker", help="answer JSON argument lists on stdin, one per line (used by the UI server)")
    return p


def _cmd_worker():
    """Keep the tables loaded and run main() once per stdin line, a JSON list of CLI arguments.

    Each answer is one stdout line: {"code": exit code, "stdout": ..., "stderr": ...}. This saves
    the process start and table load on every UI request; the arguments and output are exactly
    those of the CLI (ADR-0005).
    """
    import contextlib
    import io

    from kociemba.solver import get_tables

    get_tables()
    reply = sys.stdout
    for line in sys.stdin:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                argv = json.loads(line)
                code = main(argv) if isinstance(argv, list) else 2  # main(None) would read sys.argv
            except Exception as e:  # noqa: BLE001 - a bad request must not kill the worker
                print(f"error: {e}", file=sys.stderr)
                code = 1
        reply.write(json.dumps({"code": code, "stdout": out.getvalue(), "stderr": err.getvalue()}) + "\n")
        reply.flush()
    return 0


def _cmd_solve(args, parser):
    from kociemba.solver import solve

    if (args.moves is None) == (args.facelets is None):
        parser.error("give either MOVES or --facelets, not both and not neither")
    state = from_facelets(args.facelets.strip()) if args.facelets is not None \
        else apply_sequence(SOLVED, parse(args.moves))
    if args.exhaustive:
        r = solve(state)
    else:
        r = solve(state, target_length=args.target, time_budget=args.time, node_budget=args.nodes)
    if args.json:
        print(json.dumps(r.as_dict(), indent=2))
        return 0
    print(f"solution: {r.text} ({r.length} moves, HTM)")
    print(f"phase 1: {r.phase1_length} moves, phase 2: {r.phase2_length} moves")
    optimal = "proven" if r.proven_optimal else "not proven"
    print(f"candidates: {r.candidates}; stopped: {r.stop_reason}; optimal: {optimal}")
    print(f"tables: {r.table_seconds:.2f} s; solve: {r.solve_seconds:.3f} s")
    return 0


def _cmd_scramble(args):
    seed = args.seed
    if seed is None:
        seed = secrets.randbelow(2**32)
        print(f"seed: {seed}", file=sys.stderr)
    if args.random_state:
        print(to_facelets(random_state(seed)))
        return 0
    moves = random_moves(seed, args.length)
    print(to_facelets(apply_sequence(SOLVED, moves)) if args.facelets else format_moves(moves))
    return 0


def _cmd_build_tables():
    from kociemba.move_tables import table_dir
    from kociemba.tables import load_tables

    print(f"tables ready in {load_tables().seconds:.1f} s ({table_dir()})")
    return 0


def main(argv=None):
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
        if args.command == "solve":
            return _cmd_solve(args, parser)
        if args.command == "scramble":
            return _cmd_scramble(args)
        if args.command == "worker":
            return _cmd_worker()
        return _cmd_build_tables()
    except SystemExit as e:  # argparse errors and --help
        return e.code if isinstance(e.code, int) else 2
    except (InvalidCubeError, MoveParseError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
