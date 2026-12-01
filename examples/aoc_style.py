"""How a real solutions/dayNN.py looks, and a tour of the utils helpers."""
from collections import Counter

from aoc import parsing
from utils import DIRS4, DIRS8, blocks, find_all, grid, in_bounds, ints, neighbours
from examples import run_demos, show

# The AoC 2024 day 1 example (the same one used in tests/test_parsing.py).
SAMPLE = ["3   4", "4   3", "2   5", "1   3", "3   9", "3   3"]


# A solution module defines part1(lines) and part2(lines). `python3 -m aoc` imports the module,
# looks the functions up by name, and passes the input as a list of lines.
def part1(lines: list[str]):
    left, right = zip(*(ints(line) for line in lines))  # transpose the rows into two columns
    return sum(abs(a - b) for a, b in zip(sorted(left), sorted(right)))


def part2(lines: list[str]):
    left, right = zip(*(ints(line) for line in lines))
    counts = Counter(right)  # missing keys count as 0, so no special case is needed
    return sum(n * counts[n] for n in left)


def demo_a_complete_solution():
    """part1 and part2 on the sample input, with the expected answers"""
    assert part1(SAMPLE) == 11
    assert part2(SAMPLE) == 31
    show("part1(SAMPLE)", part1(SAMPLE))
    show("part2(SAMPLE)", part2(SAMPLE))


def demo_how_the_cli_finds_your_functions():
    """importlib + getattr: what aoc/cli.py load_part does"""
    import importlib
    import sys

    module = importlib.import_module("examples.aoc_style")  # this very file, as if it were solutions.day01
    func = getattr(module, f"part{1}")  # getattr looks an attribute up by a string name
    assert func(SAMPLE) == 11
    assert "examples.aoc_style" in sys.modules  # imported modules are cached here (hence importlib.reload)

    # run_part() in the CLI treats NotImplementedError as "not implemented yet":
    def part3(lines: list[str]):
        raise NotImplementedError

    try:
        part3([])
    except NotImplementedError:
        show("part3", "not implemented yet")


def demo_utils_ints_and_blocks():
    """ints() pulls numbers out of text; blocks() splits on blank lines"""
    assert ints("x=3, y=-4") == [3, -4]
    assert ints("move 12 from 3 to 9") == [12, 3, 9]
    assert ints("no numbers") == []
    assert blocks(["1", "2", "", "3", "", "4", "5"]) == [["1", "2"], ["3"], ["4", "5"]]

    puzzle = ["seeds: 79 14", "", "map one:", "50 98 2"]  # typical "sections" input
    header, rest = blocks(puzzle)
    assert ints(header[0]) == [79, 14] and rest[0] == "map one:"


def demo_utils_grids():
    """grid, in_bounds, neighbours, find_all, DIRS4 / DIRS8"""
    g = grid(["ab", "cd"])
    assert g == [["a", "b"], ["c", "d"]]  # strings become mutable lists of characters
    g[0][0] = "X"  # ...so you can modify cells
    assert g[0][0] == "X"

    assert in_bounds(g, 1, 1) and not in_bounds(g, 2, 0) and not in_bounds(g, -1, 0)
    assert list(neighbours(g, 0, 0)) == [(0, 1), (1, 0)]  # DIRS4 order: up, right, down, left (as row, col)
    assert list(neighbours(g, 0, 0, DIRS8)) == [(0, 1), (1, 0), (1, 1)]
    assert DIRS4[0] == (-1, 0)  # "up" means row - 1
    assert find_all(g, "d") == [(1, 1)]
    assert find_all(grid(["#.#", ".#."]), "#") == [(0, 0), (0, 2), (1, 1)]

    # Neighbours without the helper: explicit loop over the direction offsets.
    r, c = 1, 1
    manual = [(r + dr, c + dc) for dr, dc in DIRS4 if in_bounds(g, r + dr, c + dc)]
    assert manual == [(0, 1), (1, 0)]


def demo_parsing_helpers():
    """aoc.parsing turns puzzle HTML into example input and answer (pure functions)"""
    page = (
        '<main><article class="day-desc"><p>Example:</p>'
        "<pre><code>3   4\n4   3\n</code></pre>"
        "<p>The total distance is <code><em>11</em></code>.</p></article></main>"
    )
    articles = parsing.articles(page)
    assert len(articles) == 1  # one <article> per revealed part
    assert parsing.example_input(articles[0]) == "3   4\n4   3"
    assert parsing.example_answer(articles[0]) == "11"

    status, message, wait = parsing.parse_submit_response(
        "<main><p>You gave an answer too recently. You have 4m 12s left to wait.</p></main>")
    assert (status, wait) == ("rate_limited", 252)
    assert "too recently" in message


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
