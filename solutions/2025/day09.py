"""Advent of Code 2025 - Day 9"""

from itertools import combinations, product

from sympy import Point2D, Polygon, Segment, Segment2D

from utils import blocks, grid, ints
from utils.vectors import Vec2  # noqa: F401  (handy helpers, delete what you don't need)


def calc_rect(v1: Vec2, v2: Vec2) -> int:
    v3 = v1 - v2
    return (abs(v3.x) + 1) * (abs(v3.y) + 1)


def get_rect(v1: Vec2, v2: Vec2):
    a, b, c, d = (v1.x, v1.y), (v1.x, v2.y), (v2.x, v2.y), (v2.x, v1.y)
    return Polygon((a, b), (b, c), (c, d), (d, a))




# def sides_are_in_poligon(v1: Vec2, v2: Vec2, p: Polygon) -> bool:
#     a, b, c, d = (v1.x, v1.y), (v1.x, v2.y), (v2.x, v2.y), (v2.x, v1.y)
#     return (
#         p.encloses(Segment2D(a, b))
#         and p.encloses(Segment2D(b, c))
#         and p.encloses(Segment2D(c, d))
#         and p.encloses(Segment2D(d, a))
#     )

def get_center(p: Polygon) -> Point2D:
    for pp in p:
        


def part1(lines: list[str]):
    vectors = list(map(Vec2.parse, lines))
    combos = list(combinations(vectors, 2))
    maxD = max(calc_rect(v1, v2) for v1, v2 in combos)
    return maxD


def part2(lines: list[str]):
    vectors = list(map(Vec2.parse, lines))
    p = Polygon(*[(v.x, v.y) for v in vectors])
    assert isinstance(p, Polygon)
    combos = list(combinations(vectors, 2))
    rects = list(map(get_rect, *combos))
    rects_filtered = [r for r in rects if has_no_vertex_inside(r, vectors) and p.encloses_point(get_center(r))]

