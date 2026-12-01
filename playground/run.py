"""Playground runner: executes playground/scratch.py (or any file you name) in a fresh process.

    python3 playground/run.py                 # run scratch.py once
    python3 playground/run.py -w              # watch: re-run automatically every time you save
    python3 playground/run.py other.py        # run a different file the same way
    python3 playground/run.py --timeout 5     # stop runaway code after 5 seconds (default 20)

How it behaves:
  * Isolated: every run happens in a brand-new Python process, so nothing leaks between runs and
    a crash or infinite loop in your code cannot take the runner down.
  * REPL-style output: a bare expression on its own line is echoed as "[line N] value", just like
    in the interactive interpreter. print() works as usual.
  * Errors show only YOUR frames in the traceback, not this runner's.
  * The project root is importable, so `from utils import ints` works in the scratch file.

Standard library only. This file does not import anything from the rest of the project.
"""
import argparse
import ast
import pprint
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_FILE = HERE / "scratch.py"
ECHO_NAME = "__echo__"


def echo(value, line: int):
    """Called for every top-level bare expression; shows the value unless it is None."""
    if value is not None:
        print(f"[line {line}] {pprint.pformat(value, width=100, compact=True, sort_dicts=False)}")
    return value


def instrument(tree: ast.Module) -> ast.Module:
    """Wrap each top-level expression statement in an echo() call (the module docstring is skipped)."""
    body = []
    for index, node in enumerate(tree.body):
        is_docstring = (
            index == 0
            and isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        )
        if isinstance(node, ast.Expr) and not is_docstring:
            call = ast.Call(
                func=ast.Name(id=ECHO_NAME, ctx=ast.Load()),
                args=[node.value, ast.Constant(value=node.lineno)],
                keywords=[],
            )
            node = ast.copy_location(ast.Expr(value=call), node)
        body.append(node)
    tree.body = body
    return ast.fix_missing_locations(tree)


def run_child(path: Path) -> int:
    """Runs inside the fresh subprocess: compile, execute, report."""
    sys.path.insert(0, str(ROOT))  # so `from utils import ...` works
    try:
        tree = ast.parse(path.read_text(), filename=str(path))
    except SyntaxError as error:
        traceback.print_exception(type(error), error, None)
        return 1

    code = compile(instrument(tree), str(path), "exec")
    namespace = {"__name__": "__main__", "__file__": str(path), ECHO_NAME: echo}
    started = time.perf_counter()
    try:
        exec(code, namespace)
    except Exception as error:
        # Skip the first traceback entry: it is this runner's exec() line, not your code.
        tb = error.__traceback__.tb_next if error.__traceback__ else None
        traceback.print_exception(type(error), error, tb)
        return 1
    print(f"-- ok ({time.perf_counter() - started:.3f}s)")
    return 0


def run_once(path: Path, timeout: float) -> int:
    """Launch the child process and wait for it."""
    print(f"=== {path.name} ===", flush=True)
    command = [sys.executable, "-u", "-P", str(Path(__file__).resolve()), "--child", str(path)]
    # -u: unbuffered output (keeps print output and tracebacks in order)
    # -P: do not put this folder on sys.path (so a scratch file named json.py cannot shadow the stdlib)
    try:
        return subprocess.run(command, cwd=ROOT, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        print(f"-- stopped: still running after {timeout:g}s (change it with --timeout)")
        return 1


def watch(path: Path, timeout: float) -> None:
    """Re-run whenever the file's modification time changes. Ctrl+C to stop."""
    print(f"Watching {path} - edit and save to re-run, Ctrl+C to stop.")
    last = None
    try:
        while True:
            try:
                stamp = path.stat().st_mtime_ns
            except FileNotFoundError:
                stamp = None
            if stamp is not None and stamp != last:
                if last is not None and sys.stdout.isatty():
                    print("\033[2J\033[H", end="")  # clear the screen between runs
                run_once(path, timeout)
                print("(waiting for changes...)", flush=True)
            last = stamp
            time.sleep(0.3)
    except KeyboardInterrupt:
        print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a scratch file in an isolated process")
    parser.add_argument("file", nargs="?", type=Path, default=DEFAULT_FILE, help="default: playground/scratch.py")
    parser.add_argument("-w", "--watch", action="store_true", help="re-run on every save")
    parser.add_argument("--timeout", type=float, default=20, help="seconds before a run is stopped (default 20)")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)  # internal: the subprocess mode
    args = parser.parse_args()

    path = args.file.resolve()
    if not path.is_file():
        print(f"Error: {path} does not exist.", file=sys.stderr)
        return 1
    if args.child:
        return run_child(path)
    if args.watch:
        watch(path, args.timeout)
        return 0
    return run_once(path, args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())
