"""Advent of Code 2025 - Day 9"""

from itertools import combinations, product

from shapely import Polygon, box


from utils import blocks, grid, ints
from utils.vectors import Vec2  # noqa: F401  (handy helpers, delete what you don't need)


def calc_rect(v1: Vec2, v2: Vec2) -> int:
    v3 = v1 - v2
    return (abs(v3.x) + 1) * (abs(v3.y) + 1)

def create_rect(v1: Vec2, v2: Vec2) -> Polygon:
    return box(min(v1.x, v2.x), min(v1.y, v2.y), max(v1.x, v2.x), max(v1.y, v2.y)) 


def part1(lines: list[str]):
    vectors = list(map(Vec2.parse, lines))
    combos = list(combinations(vectors, 2))
    maxD = max(calc_rect(v1, v2) for v1, v2 in combos)
    return maxD


def part2(lines: list[str]):
    vectors = list(map(Vec2.parse, lines))
    p = Polygon([(v.x, v.y) for v in vectors])
    return max(
        calc_rect(v1, v2)
        for v1, v2 in combinations(vectors, 2)
        if p.covers(create_rect(v1, v2))
    )
