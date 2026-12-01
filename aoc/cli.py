import argparse
import importlib.util
import sys
import time
from datetime import date
from pathlib import Path

from .client import ROOT, AocError, Puzzle


TEMPLATE = '''"""Advent of Code {year} - Day {day}"""
from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)


def part1(lines: list[str]):
    raise NotImplementedError


def part2(lines: list[str]):
    raise NotImplementedError
'''


def default_year() -> int:
    return date.today().year


def default_day(year: int) -> int:
    today = date.today()
    if today.year == year and today.month == 12 and today.day <= 25:
        return today.day
    raise SystemExit("Not an AoC day today - pass the day explicitly with --day.")


def solution_path(year: int, day: int) -> Path:
    return ROOT / "solutions" / str(year) / f"day{day:02d}.py"


def load_part(year: int, day: int, part: int):
    path = solution_path(year, day)
    if not path.exists():
        raise AocError(f"{path} does not exist. Run: python -m aoc new --year {year} --day {day}")
    # Loaded by file path: a year directory (e.g. "2025") is not a valid package name.
    spec = importlib.util.spec_from_file_location(f"solutions_{year}_day{day:02d}", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT))
    spec.loader.exec_module(module)
    return getattr(module, f"part{part}")


def run_part(year: int, day: int, part: int, lines: list[str]) -> str | None:
    """Run a solution; None if it is not implemented yet."""
    func = load_part(year, day, part)
    start = time.perf_counter()
    try:
        result = func(lines)
    except NotImplementedError:
        return None
    elapsed = time.perf_counter() - start
    print(f"  ({elapsed:.3f}s)")
    return str(result)


def test_part(puzzle: Puzzle, part: int) -> bool | None:
    """True/False for pass/fail, None if it could not be checked."""
    example = puzzle.example(part)
    expected = puzzle.example_answer(part)
    if example is None or expected is None:
        print(f"Part {part} example: no example input/answer available, skipping.")
        return None
    actual = run_part(puzzle.year, puzzle.day, part, example)
    if actual is None:
        print(f"Part {part} example: not implemented yet.")
        return None
    if actual == expected:
        print(f"Part {part} example: PASSED ({actual})")
        return True
    print(f"Part {part} example: FAILED - expected {expected}, got {actual}")
    return False


def cmd_new(args) -> None:
    puzzle = Puzzle(args.year, args.day)
    path = solution_path(args.year, args.day)
    if path.exists():
        print(f"{path.relative_to(ROOT)} already exists, leaving it alone.")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(TEMPLATE.format(year=args.year, day=args.day))
        print(f"Created {path.relative_to(ROOT)}")
    puzzle.input()
    example = puzzle.example(1)
    answer = puzzle.example_answer(1)
    print("Part 1 example input:")
    print("\n".join("  " + line for line in (example or ["<none found>"])))
    print(f"Part 1 example answer: {answer if answer is not None else '<unknown>'}")
    print(f"Files are in {puzzle.dir.relative_to(ROOT)}")


def cmd_test(args) -> int:
    puzzle = Puzzle(args.year, args.day)
    results = [test_part(puzzle, p) for p in ([args.part] if args.part else [1, 2])]
    return 1 if False in results else 0


def cmd_run(args) -> None:
    puzzle = Puzzle(args.year, args.day)
    lines = puzzle.input()
    for part in [args.part] if args.part else [1, 2]:
        result = run_part(args.year, args.day, part, lines)
        print(f"Part {part}: {result if result is not None else 'not implemented yet'}")


def cmd_submit(args) -> int:
    puzzle = Puzzle(args.year, args.day)
    part = args.part
    if puzzle.solved(part):
        print(f"Part {part} is already solved.")
        return 0

    if not args.force and test_part(puzzle, part) is False:
        print("Example failed, not submitting (use --force to submit anyway).")
        return 1

    answer = run_part(args.year, args.day, part, puzzle.input())
    if answer is None:
        print(f"Part {part} is not implemented yet.")
        return 1
    print(f"Part {part} answer: {answer}")

    puzzle.check_can_submit(part, answer)
    status, message = puzzle.submit(part, answer)
    print(f"[{status}] {message}")
    return 0 if status == "correct" else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m aoc", description="Advent of Code helper")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name, func, help_, part=None):
        p = sub.add_parser(name, help=help_)
        p.add_argument("-d", "--day", type=int, help="day of the month (default: today)")
        p.add_argument("-y", "--year", type=int, default=default_year(), help="year (default: current year)")
        if part == "required":
            p.add_argument("part", type=int, choices=[1, 2])
        elif part == "optional":
            p.add_argument("part", type=int, choices=[1, 2], nargs="?", help="default: both")
        p.set_defaults(func=func)
        return p

    add("new", cmd_new, "create solutions/YYYY/dayNN.py and fetch input + example")
    add("test", cmd_test, "run a solution against the example", part="optional")
    add("run", cmd_run, "run a solution against your real input", part="optional")
    add("submit", cmd_submit, "run the example, then your input, and submit the answer", part="required") \
        .add_argument("--force", action="store_true", help="submit even if the example fails")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.day is None:
            args.day = default_day(args.year)
        return args.func(args) or 0
    except AocError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
