"""Advent of Code 2026 - Day 9"""

import re

from networkx import neighbors

from utils import DIRS4, blocks, grid, in_bounds, ints, neighbours
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

UP, RIGHT, DOWN, LEFT = Vec2(-1, 0), Vec2(0, 1), Vec2(1, 0), Vec2(0, -1)

connections: dict[str, set[Vec2]] = {
    "L": {UP, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {LEFT, DOWN},
    "J": {UP, LEFT},
    "-": {LEFT, RIGHT},
    "|": {UP, DOWN},
}

scores: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def find_conn(vecs: list[Vec2], i: int, j: int) -> str:
    # vecs_mod = [vv - Vec2(i, j) for vv in vecs]
    for k, v in connections.items():
        if all(vv in v for vv in vecs):
            return k
    raise ArithmeticError
    return ""

filled = set(["#", "L", "7", "F", "J", "|", "-"])
scoreable = set(["L", "7", "F", "J", "|", "-"])

def is_filled(s: str) -> bool:
    return s in filled
    return re.match(r"[#LF7J\|\-]", s) is not None


def has_score(s: str) -> bool:
    return s in scoreable
    return re.match(r"[LF7J\|\-]", s) is not None



def get_char(lines: list[list[str]], i: int, j: int) -> str:
    return lines[i][j]


def neighs_that_can_connect_to(lines: list[list[str]], i: int, j: int):
    # neighs_inside = list(neighbours(lines, i, j, DIRS4))
    shortlist = []
    certains = []

    for di, dj in DIRS4:
        v = Vec2(di, dj)
        neigh = Vec2(i + di, j + dj)

        if not in_bounds(lines, neigh.x, neigh.y):
            continue

        neigh_char = lines[neigh.x][neigh.y]
        if neigh_char == ".":
            shortlist.append(v)
            continue

        if neigh_char == "#":
            continue

        if is_filled(neigh_char) and -v in connections[neigh_char]:
            shortlist.append(v)
            certains.append(v)

    return certains if len(certains) == 2 else shortlist


def calc_score(ll: list[list[str]]) -> int:
    ret = 0
    print_grid(ll)
    for i, l in enumerate(ll):
        for j, c in enumerate(l):
            if has_score(c):
                base = (1 + j * 1000 + i) 
                ret += scores[c] * base

    return ret


def iterate(ll: list[list[str]]):

    for i, l in enumerate(ll):
        for j, c in enumerate(l):
            if is_filled(c):
                continue
            if i == 0 and j == 1:
                pass
            neighs = list(neighs_that_can_connect_to(ll, i, j))
            if len(neighs) == 2:
                ll[i][j] = find_conn(neighs, i, j)
                # print(i, j)
                return True

    return False


def print_grid(grid: list[list[str]]):
    [print("".join(l)) for l in grid]


def part1(lines: list[str]):
    assert not is_filled(".")
    assert is_filled("#")
    assert is_filled("-")
    assert is_filled("|")
    assert not is_filled("x")
    # print(neighs_that_can_connect_to(lines, 2, 1))

    ll = [list(s) for s in lines]

    while iterate(ll):
        # i, j = p
        # print (i, j)
        # breakpoint()
        # print_grid(ll)
        # print_grid (ll)
        # breakpoint()
        pass

    # print_grid(ll)

    return calc_score(ll)

    # tried 130863008
    raise NotImplementedError


def part2(lines: list[str]):
    raise NotImplementedError
