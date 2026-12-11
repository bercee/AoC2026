"""Advent of Code 2026 - Day 9"""

from collections import defaultdict, deque
from itertools import combinations, product
import re

from networkx import neighbors
import networkx as nx

from utils import DIRS4, blocks, in_bounds, ints, neighbours
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

UP, RIGHT, DOWN, LEFT = Vec2(-1, 0), Vec2(0, 1), Vec2(1, 0), Vec2(0, -1)

DIRS4_V = {UP, RIGHT, DOWN, LEFT}

g = nx.Graph()
grid: list[list[str]]
sequences: list[list[Vec2]] = []
caves: list[list[Vec2]] = []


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


def is_filled(s: str) -> bool:
    return s == "#" or s in scoreable


def has_score(s: str) -> bool:
    return s in scoreable


def get_char(i: int, j: int) -> str:
    return grid[i][j]


def calc_score(grid: list[list[str]]) -> int:
    ret = 0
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

    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            if c == "#":
                assert Vec2(i, j) not in g.nodes()
            else:
                assert Vec2(i, j) in g.nodes()


def fill_caves():
    visited: set[Vec2] = set()

    def fill(stack: list[Vec2]) -> list[Vec2]:
        ret: list[Vec2] = []
        while stack:
            n = stack.pop()
            if n in visited:
                continue
            visited.add(n)
            ret.append(n)
            stack.extend(
                nn
                for nn in g.neighbors(n)
                if nn not in visited and get_char(*nn) == "."
            )
        return ret

    for node in g.nodes():
        if node not in visited and get_char(*node) == ".":
            caves.append(fill([node]))


def contract_sequences():
    visited: set[Vec2] = set()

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
        sequences.append(list(seq))

    for sequence in sequences:
        # if len(sequences) <= 2:
        #     continue
        for n in sequence[1:-1]:
            g.remove_node(n)

        g.add_edge(sequence[0], sequence[-1])


# def reconstruct_grid(path: list[Vec2]):
#     for i in range(len(path)):
#         v = path[i]
#         if get_char(*v) == ".":
#             v1 = path[i - 1] - v
#             v2 = path[(i + 1) % len(path)] - v
#             for key, val in connections.items():
#                 if {v1, v2} == val:
#                     grid[v.x][v.y] = key


def find_possibilities_for(v: Vec2, grid: list[list[str]]) -> set[str]:

    def fits(s: str) -> bool:
        for d in DIRS4_V:
            n = v + d
            wants = d in connections[s]
            if not in_bounds(grid, n.x, n.y) or grid[n.x][n.y] == "#":
                if wants:
                    return False
                continue
            c = grid[n.x][n.y]
            if c == ".":
                continue
            if wants != (-d in connections[c]):
                return False
        return True

    return {s for s in connections if fits(s)}


def find_possibilities(cave: list[Vec2], grid: list[list[str]]) -> dict[Vec2, set[str]]:
    return {v: find_possibilities_for(v, grid) for v in cave}

def find_cave_tilings(cave: list[Vec2]) -> list[dict[Vec2, str]]:
    res: list[dict[Vec2, str]] = []
    grid_copy = [l.copy() for l in grid]
    assignment: dict[Vec2, str] = {}

    def backtrack(poss: dict[Vec2, set[str]]):
        if not poss:
            grid_copy2 = [l.copy() for l in grid_copy]
            burn_in_tiling_to(assignment, grid_copy2)
            if not has_short_loop(grid_copy2, set(assignment.keys()), None):
                res.append(dict(assignment))
            return

        v = min(poss, key=lambda p: len(poss[p])) 
        rest = {u: o for u, o in poss.items() if u != v}

        for s in poss[v]:
            grid_copy[v.x][v.y] = s
            assignment[v] = s

            new_poss = dict(rest)
            ok = True
            for d in DIRS4_V:
                n = v + d
                if n in new_poss:
                    new_poss[n] = find_possibilities_for(n, grid_copy)
                    if not new_poss[n]:
                        ok = False
                        break

            if ok:
                backtrack(new_poss)

            grid_copy[v.x][v.y] = "."
            del assignment[v]

    initial = find_possibilities(cave, grid_copy)
    if all(initial.values()): # every vec2 has at least 1 possible value
        backtrack(initial)
    return res



def trace_loop(grid: list[list[str]], start: Vec2) -> list[Vec2] | None:
    path: list[Vec2] = []
    prev: Vec2 | None = None
    cur = start

    while True:
        path.append(cur)
        c = grid[cur.x][cur.y]
        if c not in connections:
            return None

        nxt = None
        for d in connections[c]:
            n = cur + d
            if n == prev:
                continue
            if (
                in_bounds(grid, n.x, n.y)
                and grid[n.x][n.y] in connections
                and -d in connections[grid[n.x][n.y]]
            ):
                nxt = n
            break  

        if nxt is None:
            return None
        if nxt == start:
            return path
        prev, cur = cur, nxt


def has_full_loop(grid: list[list[str]]) -> bool:
    cells = [
        Vec2(i, j) for i, row in enumerate(grid) for j, c in enumerate(row) if c != "#"
    ]
    path = trace_loop(grid, cells[0])
    return path is not None and len(path) == len(cells)

def has_short_loop(grid: list[list[str]], vecs: set[Vec2], total: int | None) -> bool:
    total = sum(c != "#" for row in grid for c in row)

    seen: set[Vec2] = set()
    for start in vecs:
        if start in seen:
            continue
        path = trace_loop(grid, start)
        if path is None:
            continue
        if len(path) < total:
            return True
        seen.update(path)
    return False


def burn_in_tiling_to(t: dict[Vec2, str], grid: list[list[str]]):
    for v, s in t.items():
        grid[v.x][v.y] = s

from math import prod

def find_good_tiling_combo(tilings: list[list[dict[Vec2, str]]]):
    order = sorted(tilings, key=len)          
    total_cells = sum(c != "#" for row in grid for c in row)
    work = [l.copy() for l in grid]           
    visited = 0


    def dfs(i: int) -> bool:
        nonlocal visited
        if i == len(order):
            return has_full_loop(work)

        for t in order[i]:
            visited += 1
            if visited % 10 == 0:
                print(f"visited {visited} nodes, depth {i}/{len(order)}")

            burn_in_tiling_to(t, work)
            if not has_short_loop(work, set(t), total_cells) and dfs(i + 1):
                return True

            for v in t:                       
                work[v.x][v.y] = "."
        return False

    return work if dfs(0) else None




def part2(lines: list[str]):
    global grid
    grid = [list(s) for s in lines]

    fill_graph()

    print(f"graph nodes originally: {len(g.nodes())}, edges: {len(g.edges())}")

    fill_caves()
    contract_sequences()

    print(f"caves: {len(caves)}")
    # [print(f"  cave {idx}: {len(cave)}") for idx, cave in enumerate(caves)]

    print(f"graph nodes after contract: {len(g.nodes())}, edges: {len(g.edges())}")

    print(f"number of sequences: {len(sequences)}")
    print(
        f"total number of nodes eliminated at contraction: {sum(len(s) - 2 for s in sequences if len(s) > 2)}"
    )

    tilings = [find_cave_tilings(c) for c in caves]
    print(f"num of unique tilings: {sum(1 for t in tilings if len(t) == 1)}")
    [burn_in_tiling_to(t[0], grid) for t in tilings if len(t) == 1]

    variable_tilings = [t for t in tilings if len(t) > 1]

    good_grid = find_good_tiling_combo(variable_tilings)



    assert good_grid is not None

    return calc_score(good_grid)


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
