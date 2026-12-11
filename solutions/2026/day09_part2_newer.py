"""Advent of Code 2026 - Day 9"""

from collections import defaultdict, deque
import re

from networkx import neighbors
import networkx as nx

from utils import DIRS4, blocks, grid, in_bounds, ints, neighbours
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

UP, RIGHT, DOWN, LEFT = Vec2(-1, 0), Vec2(0, 1), Vec2(1, 0), Vec2(0, -1)

g = nx.Graph()
grid: list[list[str]]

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

scoreable = {"L", "7", "F", "J", "|", "-"}

caves: list[list[Vec2]] = []


def is_filled(s: str) -> bool:
    return s == "#" or s in scoreable


def has_score(s: str) -> bool:
    return s in scoreable


def get_char(i: int, j: int) -> str:
    return grid[i][j]


def calc_score() -> int:
    ret = 0
    print_grid()
    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            if has_score(c):
                base = 1 + j * 1000 + i
                ret += scores[c] * base

    return ret


def print_grid():
    [print("".join(l)) for l in grid]


def part1(lines: list[str]):

    raise NotImplementedError


def fill_graph():
    # print_grid(grid)
    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            v = Vec2(i, j)
            if c == ".":
                [
                    g.add_edge(v, Vec2(x, y))
                    for x, y in neighbours(grid, i, j)
                    if get_char(x, y) == "."
                ]
            elif has_score(c):
                [g.add_edge(v, v + Vec2(x, y)) for x, y in connections[get_char(i, j)]]

    assert Vec2(0, 0) in g.nodes()
    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            if c == "#":
                assert Vec2(i, j) not in g.nodes()
            else:
                assert Vec2(i, j) in g.nodes()


# def get_full_sequence_of(n: Vec2) -> list[Vec2]:
#     starts = list(g.neighbors(n))
#     list1 = [n, starts[0]]

#     list2 = [n, starts[1]]
#     while len(nns:=list(g.neighbors(list1[-1]))) == 2:
#         list1.extend([n for n in nns if n not in list1])

#     while len(nns:=list(g.neighbors(list2[-1]))) == 2:
#         list2.extend([n for n in nns if n not in list2])

#     return [*list1[::-1], n, *list2]


# def get_sequences() -> list[list[Vec2]]:
#     visited: set[Vec2] = set()
#     result: list[list[Vec2]] = []

#     for n in g.nodes():
#         if n in visited: continue
#         sequence = get_full_sequence_of(n)
#         visited.update(sequence)
#         result.append(sequence)


#     return result


def get_sequences() -> list[list[Vec2]]:
    visited: set[Vec2] = set()
    result: list[list[Vec2]] = []

    for n in g.nodes():
        if n in visited or g.degree(n) != 2:
            continue
        visited.add(n)
        seq = deque([n])
        for side, push in zip(g.neighbors(n), (seq.append, seq.appendleft)):
            prev, cur = n, side
            while g.degree(cur) == 2 and cur not in visited:
                visited.add(cur)
                push(cur)
                prev, cur = cur, next(x for x in g.neighbors(cur) if x != prev)
        result.append(list(seq))
    return result


def part2(lines: list[str]):

    global grid
    assert not is_filled(".")
    assert is_filled("#")
    assert is_filled("-")
    assert is_filled("|")
    assert not is_filled("x")
    assert not has_score("#")

    grid = [list(s) for s in lines]

    fill_graph()
    print(f"graph nodes: {len(g.nodes())}, edges: {len(g.edges())}")
    total = sum(len(l) for l in grid)
    blocks = sum(1 if s == "#" else 0 for line in grid for s in line)

    print(f"total: {total}")
    print(f"blocks: {blocks}")
    print(f"remaining: {total-blocks}")

    sequences = get_sequences()
    for sequence in sequences:
        for n in sequence[1:-1]:
            g.remove_node(n)

        g.add_edge(sequence[0], sequence[-1])
    print(f"sequences: {len(sequences)}")
    print(f"all nodes in sequences: {sum(len(s) for s in sequences)}")

    print(f"graph nodes: {len(g.nodes())}, edges: {len(g.edges())}")

    print(hamilton(g))

    # for n in g.edges():
    # print(n)

    raise NotImplementedError


def hamilton(G: nx.Graph):
    F = [(G, [list(G.nodes())[0]])]
    n = G.number_of_nodes()
    while F:
        graph, path = F.pop()
        confs = []
        neighbors = (
            node for node in graph.neighbors(path[-1]) if node != path[-1]
        )  # exclude self loops
        for neighbor in neighbors:
            conf_p = path[:]
            conf_p.append(neighbor)
            conf_g = nx.Graph(graph)
            conf_g.remove_node(path[-1])
            confs.append((conf_g, conf_p))
            # print(len(conf_p))
        for g, p in confs:
            if len(p) == n:
                return p
            else:
                F.append((g, p))
    return None


# a new idea. 
# 1. use the result of part1 as input. 
# 2. contract squences
# 3. find caves: connected nodes with degree>=3
# 4. find possible tiling for each cave. 
# 4.1. find options for each position
# 4.2. backtrack along each option for each position. when a position is put update the options for the other positions
# 4.3 filter for cave tilings that result in a short loop for any of the cave points
# 5. backtrack all combinations for all cave tilings
# 5.1 optionally check for short loops 