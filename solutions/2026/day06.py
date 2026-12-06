"""Advent of Code 2026 - Day 6"""

from functools import reduce
from itertools import combinations, product

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)
import networkx as nx
import z3

from utils.vectors import DIRS4, Vec2

g = nx.Graph()


def parse(lines: list[str]) -> nx.Graph:
    g = nx.Graph()
    for l in lines:
        dat = l.split("-")
        k = dat[0]
        ts = {l for l in dat[1].split(",")}
        for t in ts:
            g.add_edge(k, t)
    return g


def find_edge_ids(g: nx.Graph):
    return {i for i in g.nodes() if len(list(g.neighbors(i))) < 4}


def part1(lines: list[str]):
    g = parse(lines)
    while len(g.nodes()) != 1:
        nodes_on_edge = find_edge_ids(g)
        for edge_node in nodes_on_edge:
            g.remove_node(edge_node)
    print(g.nodes())
    return list(g.nodes())[0]
    raise NotImplementedError


input_node_names = "123"

ref_prod = [
    (47,30),
    (29,59),
    (56,35)
]

ref_test = [
    (11,20),
    (10,22),
    (12,20)
]



def neighbors(n: str) -> set[str]:
    return set(g.neighbors(n))


def get_one_corner(g: nx.Graph):
    corners = [c for c in g.nodes() if len(neighbors(c)) == 2]
    assert len(corners) == 4
    return corners[0]


def get_next_lines(
    front1: list[str], front2: list[str], visited: set[str]
) -> tuple[list[str], list[str], str]:
    next1 = [
        neigh for node in front1 for neigh in neighbors(node) if neigh not in visited
    ]
    next2 = [
        neigh for node in front2 for neigh in neighbors(node) if neigh not in visited
    ]

    ends = set(next1) & set(next2)
    assert len(ends) == 2
    single_common_news = [n for n in get_common_neighbors(ends) if n not in visited]
    assert len(single_common_news) == 1
    new_corner = single_common_news[0]

    if len(next1) == 2:
        to_removes = list(ends)
        next1.remove(to_removes[0])
        next2.remove(to_removes[1])
    else:
        purge_next_line(next1)
        purge_next_line(next2)

    next1.append(new_corner)
    next2.append(new_corner)

    return next1, next2, new_corner


def get_common_neighbors(ns: set[str]) -> set[str]:
    neighs = [neighbors(n) for n in ns]
    return reduce(lambda s1, s2: s1 & s2, neighs)


def purge_next_line(next: list[str]):
    outlier = [n for n in next if all(nn not in next for nn in neighbors(n))]
    assert len(outlier) == 1
    next.remove(outlier[0])


def build_next(
    front1: list[str], front2: list[str], visited: set[str], coords: dict[str, Vec2], v1: Vec2, v2: Vec2
):
    next1, next2, corner = get_next_lines(front1, front2, visited)

    # print(next1, next2)
    for i in range(len(front1)):
        coords[next1[i]] = coords[front1[i]] + v1
        coords[next2[i]] = coords[front2[i]] + v2

    coords[corner] = coords[next1[-2]] + v2
    return next1, next2


def build_up(start: str, v1: Vec2, v2: Vec2, total: int) -> dict[str, Vec2]:
    coords: dict[str, Vec2] = {start: Vec2(0, 0)}
    front1: list[str] = [start]
    front2: list[str] = [start]
    visited: set[str] = {start}

    while len(visited) < total:
        front1, front2 = build_next(front1, front2, visited, coords, v1, v2)
        visited.update(front1)
        visited.update(front2)
        # print(coords)

    # print(f"final coords sum: {len(coords)}")

    return coords
    
def translate_and_check(coords: dict[str, Vec2], ref: list[tuple[int, int]]) -> bool:
    vt = Vec2(*ref[0]) - coords[input_node_names[0]]
    for k, v in coords.copy().items():
        coords[k] = v + vt

    # check
    # print([coords[input_node_names[i]] for i in range(len(ref))])
    # print([Vec2(*ref[i]) for i in range(len(ref))])

    return all(coords[input_node_names[i]] == Vec2(*ref[i]) for i in range(len(ref)))
    



def part2(lines: list[str]):
    global g
    g = parse(lines)

    # ref, target = ref_test, "7"
    ref, target = ref_prod, "2026"

    start = get_one_corner(g)
    for v1, v2 in product(DIRS4, repeat=2):
        # print(v1, v2)
        coords = build_up(start, v1, v2, len(g.nodes()))
        good = translate_and_check(coords, ref)
        if good:
            v = coords[target]
            return f"{v.x},{v.y}"
            break
        # print(coords["2026"])




    # tried 38 77
    # tried 47,68
    # tried 29,50
