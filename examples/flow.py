"""Flow control: if, for, while, exceptions, with."""
import tempfile
from pathlib import Path

from examples import run_demos, show


def demo_conditionals():
    """if / elif / else, ternary, walrus"""

    def sign(n: int) -> str:
        if n > 0:
            return "positive"
        elif n == 0:
            return "zero"
        else:
            return "negative"

    assert [sign(n) for n in (5, 0, -2)] == ["positive", "zero", "negative"]

    label = "even" if 4 % 2 == 0 else "odd"  # the ternary operator: value-if-true if cond else value-if-false
    assert label == "even"

    assert "b" in ("a", "b", "c")  # `in` replaces long chains of ==/or

    data = [1, 2, 3]
    if (count := len(data)) > 2:  # walrus: assign AND test in one expression
        assert count == 3


def demo_for_loops():
    """for over values, range, enumerate, reversed, for/else"""
    assert [i for i in range(3)] == [0, 1, 2]
    assert list(range(2, 10, 3)) == [2, 5, 8]
    assert list(range(5, 0, -1)) == [5, 4, 3, 2, 1]

    letters = ["a", "b", "c"]
    for index, letter in enumerate(letters, start=1):  # index AND value; no manual counter
        assert letters[index - 1] == letter
    assert list(enumerate("ab", start=1)) == [(1, "a"), (2, "b")]
    assert list(reversed(letters)) == ["c", "b", "a"]

    scores = {"ann": 3, "bob": 5}
    for name, score in scores.items():  # iterate keys and values together
        assert scores[name] == score

    # for/else: the else block runs only if the loop did NOT hit `break`.
    def first_negative(nums: list[int]):
        for n in nums:
            if n < 0:
                found = n
                break
        else:
            found = None
        return found

    assert first_negative([3, -1, -5]) == -1
    assert first_negative([3, 4]) is None

    evens = []
    for n in range(10):
        if n % 2:
            continue  # skip to the next iteration
        evens.append(n)
    assert evens == [0, 2, 4, 6, 8]

    # Leaving two loops at once: put them in a function and return.
    def find_pair(grid: list[list[int]], target: int):
        for r, row in enumerate(grid):
            for c, value in enumerate(row):
                if value == target:
                    return r, c
        return None

    assert find_pair([[1, 2], [3, 4]], 3) == (1, 0)


def demo_while_loops():
    """while, while True + break, while with a queue"""
    n, steps = 27, 0  # the Collatz sequence
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    assert steps == 111

    total = 0
    while True:  # loop until some condition inside says stop
        total += 7
        if total > 20:
            break
    assert total == 21

    queue = [1, 2, 3]
    seen = []
    while queue:  # a non-empty list is truthy
        seen.append(queue.pop())
    assert seen == [3, 2, 1]


class NegativeNumberError(ValueError):
    """A custom exception: subclass an existing one."""


def demo_exceptions():
    """try / except / else / finally, raise, custom exceptions"""
    log: list[str] = []

    def parse(text: str):
        try:
            value = int(text)
        except ValueError:
            log.append("except")
            return None
        else:  # runs only when the try block raised nothing
            log.append("else")
            return value
        finally:  # always runs, even when returning
            log.append("finally")

    assert parse("12") == 12 and parse("x") is None
    assert log == ["else", "finally", "except", "finally"]

    try:
        {}["missing"]
    except (KeyError, IndexError) as e:  # catch several types at once
        show("caught", repr(e))

    def checked_sqrt(n: float) -> float:
        if n < 0:
            raise NegativeNumberError(f"cannot take sqrt of {n}")
        return n**0.5

    try:
        checked_sqrt(-1)
    except ValueError as e:  # the subclass is caught by its parent class
        assert isinstance(e, NegativeNumberError)

    try:
        try:
            int("x")
        except ValueError as e:
            raise RuntimeError("could not read the config") from e  # chain, keeping the cause
    except RuntimeError as e:
        assert isinstance(e.__cause__, ValueError)

    # The classic mistake from solutions/day01.py: raising a string.
    try:
        raise "123"  # type: ignore
    except TypeError as e:
        show("raise of a string gives", str(e))

    # NotImplementedError is what the solution template uses for "not done yet".
    try:
        raise NotImplementedError
    except NotImplementedError:
        pass

    # assert is for "this can never happen" checks while developing.
    try:
        assert 1 + 1 == 3, "math is broken"
    except AssertionError as e:
        assert str(e) == "math is broken"


def demo_with_statement():
    """with: automatic cleanup (like Java's try-with-resources)"""
    with tempfile.TemporaryDirectory() as tmp:  # the directory is deleted when the block ends
        path = Path(tmp) / "note.txt"  # pathlib: / joins paths
        path.write_text("a\nb\n")
        with open(path) as f:  # file is closed automatically, even if an exception happens
            lines = f.read().splitlines()
        assert lines == ["a", "b"]
        assert f.closed
        # The pattern used by aoc/client.py to turn a file into the list of lines:
        assert path.read_text().rstrip("\n").split("\n") == ["a", "b"]
        assert path.exists() and path.suffix == ".txt" and path.name == "note.txt"


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
