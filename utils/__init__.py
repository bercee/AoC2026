"""Small helpers that come up again and again in Advent of Code puzzles."""
import re
from collections.abc import Iterator

DIRS4 = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left as (row, col)
DIRS8 = DIRS4 + [(-1, 1), (1, 1), (1, -1), (-1, -1)]


def ints(text: str) -> list[int]:
    """All integers in a string, including negatives: 'x=3, y=-4' -> [3, -4]."""
    return [int(n) for n in re.findall(r"-?\d+", text)]


def blocks(lines: list[str]) -> list[list[str]]:
    """Split lines on blank lines."""
    out: list[list[str]] = [[]]
    for line in lines:
        if line == "":
            out.append([])
        else:
            out[-1].append(line)
    return [b for b in out if b]


def grid(lines: list[str]) -> list[list[str]]:
    return [list(line) for line in lines]


def in_bounds(g: list, r: int, c: int) -> bool:
    return 0 <= r < len(g) and 0 <= c < len(g[r])


def neighbours(g: list, r: int, c: int, dirs=DIRS4) -> Iterator[tuple[int, int]]:
    for dr, dc in dirs:
        if in_bounds(g, r + dr, c + dc):
            yield r + dr, c + dc


def find_all(g: list[list[str]], char: str) -> list[tuple[int, int]]:
    return [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == char]
