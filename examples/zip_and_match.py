"""zip and structural pattern matching (match / case, Python 3.10+)."""
from dataclasses import dataclass
from enum import Enum
from itertools import zip_longest

from examples import run_demos, show


# ---------------------------------------------------------------------------------------- zip


def demo_zip_basics():
    """zip walks several iterables in parallel"""
    names = ["Ada", "Bob", "Cy"]
    ages = [36, 41, 29]
    assert list(zip(names, ages)) == [("Ada", 36), ("Bob", 41), ("Cy", 29)]
    for name, age in zip(names, ages):  # unpack each tuple right in the loop header
        assert isinstance(name, str) and isinstance(age, int)

    assert list(zip([1, 2, 3], "ab")) == [(1, "a"), (2, "b")]  # stops at the SHORTEST input
    try:
        list(zip([1, 2, 3], "ab", strict=True))  # strict=True (3.10+) raises on length mismatch
    except ValueError as e:
        show("zip(strict=True) with unequal lengths", str(e))
    assert list(zip_longest([1, 2, 3], "ab", fillvalue="?")) == [(1, "a"), (2, "b"), (3, "?")]
    assert list(zip([1, 2], "ab", [True, False])) == [(1, "a", True), (2, "b", False)]  # any number of inputs

    z = zip([1], [2])  # zip is lazy: it returns an iterator, not a list
    assert not isinstance(z, list) and list(z) == [(1, 2)] and list(z) == []  # and it is single-use


def demo_zip_recipes():
    """Common zip idioms: dict, pairs, dot product, transpose"""
    assert dict(zip(["a", "b"], [1, 2])) == {"a": 1, "b": 2}  # build a dict from two lists

    xs = [1, 2, 4, 7]
    assert list(zip(xs, xs[1:])) == [(1, 2), (2, 4), (4, 7)]  # adjacent pairs (or itertools.pairwise)
    assert [b - a for a, b in zip(xs, xs[1:])] == [1, 2, 3]  # differences
    assert sum(a * b for a, b in zip([1, 2, 3], [4, 5, 6])) == 32  # dot product
    assert all(a <= b for a, b in zip(xs, xs[1:]))  # "is it sorted?"

    matrix = [[1, 2, 3], [4, 5, 6]]
    assert list(zip(*matrix)) == [(1, 4), (2, 5), (3, 6)]  # transpose: * spreads the rows as arguments
    assert [list(col) for col in zip(*matrix)] == [[1, 4], [2, 5], [3, 6]]  # rows as lists
    assert [list(r) for r in zip(*matrix[::-1])] == [[4, 1], [5, 2], [6, 3]]  # rotate 90 degrees clockwise

    letters, numbers = zip(*[("a", 1), ("b", 2)])  # "unzip"
    assert letters == ("a", "b") and numbers == (1, 2)


# ----------------------------------------------------------------------------------- match


def demo_match_literals():
    """Literal patterns, | (or), wildcard"""

    def run(command: str) -> str:
        match command:
            case "start":
                return "starting"
            case "stop" | "quit":  # | means "or"
                return "stopping"
            case _:  # wildcard: the default branch
                return "unknown"

    assert [run(c) for c in ("start", "quit", "dance")] == ["starting", "stopping", "unknown"]
    # No fall-through and no `break` needed: only the first matching case runs.

    def describe(value) -> str:
        match value:
            case None:
                return "nothing"
            case True:
                return "yes"
            case 0:
                return "zero"
            case _:
                return "other"

    assert [describe(v) for v in (None, True, 0, 5)] == ["nothing", "yes", "zero", "other"]


def demo_match_sequences():
    """Sequence patterns: the AoC command-parsing use case"""

    def parse(line: str):
        match line.split():
            case ["move", n, "from", src, "to", dst]:  # 6 items, with fixed words in 1, 3 and 5
                return ("move", int(n), int(src), int(dst))  # captured values are still strings
            case ["quit"]:
                return ("quit",)
            case [cmd, *rest]:  # one or more items; the star collects the rest
                return ("other", cmd, rest)
            case []:
                return ("empty",)

    assert parse("move 3 from 1 to 2") == ("move", 3, 1, 2)
    assert parse("quit") == ("quit",)
    assert parse("jump high now") == ("other", "jump", ["high", "now"])
    assert parse("") == ("empty",)

    x = y = 0
    for line in ["forward 5", "down 3", "up 1"]:  # AoC 2021 day 2 in a few lines
        match line.split():
            case ["forward", n]:
                x += int(n)
            case ["down", n]:
                y += int(n)
            case ["up", n]:
                y -= int(n)
    assert (x, y) == (5, 2)

    match "ab":  # strings are NOT treated as sequences
        case [_, _]:
            raise AssertionError("never reached")
        case _:
            pass

    match (1, (2, 3)):  # patterns nest
        case (a, (b, c)):
            assert (a, b, c) == (1, 2, 3)


def demo_match_mappings_and_classes():
    """Mapping patterns and class patterns"""

    def handle(event: dict):
        match event:
            case {"type": "click", "pos": (x, y)}:  # dict must have these keys; extra keys are fine
                return f"click at {x},{y}"
            case {"type": "key", **rest}:  # **rest collects the remaining keys
                return f"key with {sorted(rest)}"
            case _:
                return "ignored"

    assert handle({"type": "click", "pos": (3, 4), "extra": 1}) == "click at 3,4"
    assert handle({"type": "key", "code": 13, "shift": True}) == "key with ['code', 'shift']"
    assert handle({"type": "wheel"}) == "ignored"

    @dataclass
    class Point:
        x: int
        y: int

    def where(p: Point) -> str:
        match p:
            case Point(x=0, y=0):  # keyword form
                return "origin"
            case Point(0, y):  # positional form works for dataclasses
                return f"on the y axis at {y}"
            case Point(x=px, y=py) if px == py:  # guard: an extra condition with `if`
                return "on the diagonal"
            case Point():
                return "somewhere else"

    assert [where(Point(0, 0)), where(Point(0, 5)), where(Point(2, 2)), where(Point(1, 2))] == [
        "origin", "on the y axis at 5", "on the diagonal", "somewhere else"]


def demo_match_guards_as_and_constants():
    """Guards, `as`, type patterns, matching constants with dotted names"""

    def sign(n) -> str:
        match n:
            case int(x) if x < 0:  # int(x) checks the type and binds x
                return "negative int"
            case int():
                return "non-negative int"
            case float():
                return "float"
            case str() | bytes():
                return "text"
            case _:
                return "other"

    assert [sign(-1), sign(4), sign(2.5), sign("s"), sign([])] == [
        "negative int", "non-negative int", "float", "text", "other"]

    def direction(cmd):
        match cmd:
            case [("up" | "down") as heading, amount]:  # `as` names the part that matched
                return heading, int(amount)

    assert direction(["down", "7"]) == ("down", 7)

    class Dir(Enum):
        UP = "up"
        DOWN = "down"

    def flip(d: Dir) -> Dir:
        match d:
            case Dir.UP:  # dotted names are compared by value
                return Dir.DOWN
            case Dir.DOWN:
                return Dir.UP

    assert flip(Dir.UP) is Dir.DOWN

    # THE GOTCHA: a bare name always CAPTURES, it does not compare.
    #     UP = "up"
    #     match d:
    #         case UP: ...   # matches anything and rebinds UP! (a SyntaxError if more cases follow)
    # To compare against a constant, use a dotted name (Dir.UP) or a literal ("up").


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
