"""Comprehensions and generator expressions."""
import re
import sys

from examples import run_demos, show


def demo_list_comprehensions():
    """[expression for item in iterable if condition]"""
    squares = [n * n for n in range(10) if n % 2 == 0]
    assert squares == [0, 4, 16, 36, 64]

    # The same thing as an explicit loop, to see the correspondence:
    loop_version = []
    for n in range(10):
        if n % 2 == 0:
            loop_version.append(n * n)
    assert loop_version == squares

    xs = [-2, 3, -1, 5]
    assert [x for x in xs if x > 0] == [3, 5]  # `if` AFTER the loop FILTERS (drops items)
    assert [x if x > 0 else 0 for x in xs] == [0, 3, 0, 5]  # if/else BEFORE the loop TRANSFORMS every item
    assert [w.upper() for w in "a b c".split()] == ["A", "B", "C"]
    assert [int(n) for n in "1 2 3".split()] == [1, 2, 3]  # parse a line of numbers
    assert list(map(int, "1 2 3".split())) == [1, 2, 3]  # equivalent
    show("squares of evens", squares)


def demo_set_and_dict_comprehensions():
    """{x for ...} and {k: v for ...}"""
    assert {n % 3 for n in range(10)} == {0, 1, 2}  # set
    words = ["pear", "fig", "banana"]
    assert {w: len(w) for w in words} == {"pear": 4, "fig": 3, "banana": 6}  # dict
    d = {"a": 1, "b": 2}
    assert {v: k for k, v in d.items()} == {1: "a", 2: "b"}  # invert a dict
    assert {k: v * 10 for k, v in d.items() if v > 1} == {"b": 20}  # filter + transform
    assert dict(zip("abc", range(3))) == {"a": 0, "b": 1, "c": 2}
    assert {(r, c): "." for r in range(2) for c in range(2)} == {
        (0, 0): ".", (0, 1): ".", (1, 0): ".", (1, 1): "."}  # sparse grid keyed by coordinates

    # There is no "tuple comprehension": parentheses make a generator expression instead.
    assert tuple(n for n in range(3)) == (0, 1, 2)


def demo_nested_loops():
    """Several `for` clauses read in the same order as nested for statements"""
    pairs = [(r, c) for r in range(2) for c in range(3)]  # outer loop first
    assert pairs == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]

    matrix = [[1, 2, 3], [4, 5, 6]]
    assert [x for row in matrix for x in row] == [1, 2, 3, 4, 5, 6]  # flatten
    assert [[x * 2 for x in row] for row in matrix] == [[2, 4, 6], [8, 10, 12]]  # a comprehension INSIDE one
    assert [[row[c] for row in matrix] for c in range(3)] == [[1, 4], [2, 5], [3, 6]]  # transpose by hand

    grid = ["#.#", "..#"]
    assert [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"] == [
        (0, 0), (0, 2), (1, 2)]  # exactly what utils.find_all does

    board = [["." for _ in range(3)] for _ in range(2)]  # build a 2D grid: one NEW row per iteration
    board[0][0] = "#"
    assert board[1][0] == "."  # rows are independent (compare the trap in basics.py)


def demo_generator_expressions():
    """Lazy comprehensions with parentheses; feeding sum/any/all/max"""
    assert sum(x * x for x in range(1_000_000)) == 333332833333500000  # no giant list is ever built
    assert any(c == "#" for c in "..#.")  # stops at the first True
    assert all(n > 0 for n in [1, 2, 3])
    assert max(len(w) for w in ["a", "abc", "ab"]) == 3  # one argument: no extra parentheses needed
    assert min((abs(n), n) for n in [-3, 2, -1]) == (1, -1)  # tuples compare element by element
    assert sum(1 for c in "banana" if c == "a") == 3  # counting matches
    assert next((n for n in [1, 4, 9, 16] if n > 5), None) == 9  # first match, or a default

    gen = (n for n in range(3))
    assert list(gen) == [0, 1, 2]
    assert list(gen) == []  # a generator is exhausted after one pass

    big_list = [n for n in range(100_000)]
    big_gen = (n for n in range(100_000))
    assert sys.getsizeof(big_list) > sys.getsizeof(big_gen)  # the generator is tiny whatever its length


def demo_walrus_and_scope():
    """:= inside comprehensions; the loop variable does not leak"""
    values = [1, 2, 3, 4]
    expensive = lambda n: n * n  # noqa: E731  (stand-in for a costly call)
    assert [y for x in values if (y := expensive(x)) > 4] == [9, 16]  # compute once, filter AND keep it

    squares = [i * i for i in range(3)]
    assert "i" not in locals()  # unlike a plain `for` loop, i is not visible out here
    assert squares == [0, 1, 4]


def demo_aoc_style_uses():
    """Typical Advent of Code one-liners"""
    assert [int(n) for n in re.findall(r"-?\d+", "x=3, y=-4")] == [3, -4]  # what utils.ints does

    calibration = ["1abc2", "pqr3stu8vwx", "a1b2c3d4e5f", "treb7uchet"]  # AoC 2023 day 1
    total = 0
    for line in calibration:
        digits = [c for c in line if c.isdigit()]
        total += int(digits[0] + digits[-1])
    assert total == 142

    grid = ["#..", ".#.", "..#"]
    assert sum(row.count("#") for row in grid) == 3
    assert sum(ch == "#" for row in grid for ch in row) == 3  # booleans count as 0/1
    diagonal = [grid[i][i] for i in range(3)]
    assert diagonal == ["#", "#", "#"]
    lines = ["1 2", "3 4"]
    assert [[int(n) for n in line.split()] for line in lines] == [[1, 2], [3, 4]]  # a grid of numbers


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
