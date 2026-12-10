"""Advent of Code 2026 - Day 9"""

from collections import defaultdict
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
                [g.add_edge(v, Vec2(x, y)) for x, y in neighbours(grid, i, j) if get_char(x, y) == "."]
            elif has_score(c):
                [g.add_edge(v, v + Vec2(x, y)) for x, y in connections[get_char(i, j)]]

    assert Vec2(0,0) in g.nodes()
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
            stack.extend(nn for nn in g.neighbors(n) if nn not in visited and get_char(*nn) == ".")
        return ret




    for node in g.nodes():
        if node not in visited and get_char(*node) == ".":
            caves.append(fill([node]))


def get_cave_inner_conns(cave: list[Vec2]) -> list[tuple[Vec2, Vec2]]:
    visited: set[Vec2] = set()
    parent = cave[0]
    ret: list[tuple[Vec2, Vec2]] = []
    def backtrack(p):
        if p in visited:
            return
        visited.add(p)
        for n in [nn for nn in g.neighbors(p) if nn in cave and nn not in visited]:
            ret.append((p, n))
            backtrack(n)

    backtrack(parent)

    return ret

def find_valid_cave_solutions(cave: list[Vec2]) -> list[list[tuple[Vec2, Vec2]]]:

    edges = get_cave_inner_conns(cave)

    def is_removable(copy: nx.Graph, n1: Vec2, n2: Vec2) -> bool:
        return copy.has_edge(n1, n2) and len(list(copy.neighbors(n1))) > 2 and len(list(copy.neighbors(n2))) > 2

    def has_removable(copy: nx.Graph): 
        return any(is_removable(copy, *e) for e in edges)

    def solution_is_complete(copy: nx.Graph):
        return all(len(list(copy.neighbors(n))) == 2 for n in cave)

    def check_sanity(copy: nx.Graph):
        return all(len(list(copy.neighbors(n))) >= 2 for n in cave)
    
    def has_no_loop_so_its_good(copy: nx.Graph) -> bool:
        visited: set[Vec2] = set()

        for start in cave:
            if start in visited:
                continue
            visited.add(start)
            for first in list(copy.neighbors(start)):
                prev, cur = start, first
                while copy.degree(cur) <= 2:          
                    if cur in visited:
                        return False                  
                    visited.add(cur)
                    nxt = [x for x in copy.neighbors(cur) if x != prev]
                    if not nxt:                       
                        break
                    prev, cur = cur, nxt[0]
        return True


    copy = g.copy()
    solutions: list[list[tuple[Vec2, Vec2]]] = []
    removed: list[tuple[Vec2, Vec2]] = []

    # edges touching each node
    inc: dict[Vec2, list[tuple[Vec2, Vec2]]] = defaultdict(list)
    for e in edges:
        inc[e[0]].append(e)
        inc[e[1]].append(e)

    # inventory of edges that can still be removed
    removable: set[tuple[Vec2, Vec2]] = {e for e in edges if is_removable(copy, *e)}

    def backtrack():
        if not removable:
            # if solution_is_complete(copy) and has_no_loop_so_its_good(copy):
            if solution_is_complete(copy):
                solutions.append(removed.copy())
            return

        e = next(iter(removable))
        u, v = e

        # branch 1: keep e (decided, so never reconsidered on this path)
        removable.discard(e)
        backtrack()

        # branch 2: remove e
        copy.remove_edge(u, v)
        removed.append(e)
        dropped = [x for n in (u, v) if copy.degree(n) == 2
                    for x in inc[n] if x in removable]
        removable.difference_update(dropped)   # their endpoint just hit degree 2
        backtrack()

        # undo
        removable.update(dropped)
        removed.pop()
        copy.add_edge(u, v)
        removable.add(e)

    backtrack()
    return solutions



# def find_valid_cave_solutions(cave: list[Vec2]) -> list[list[tuple[Vec2, Vec2]]]:

#     edges = get_cave_inner_conns(cave)

#     def is_removable(copy: nx.Graph, n1: Vec2, n2: Vec2) -> bool:
#         return copy.has_edge(n1, n2) and len(list(copy.neighbors(n1))) > 2 and len(list(copy.neighbors(n2))) > 2

#     def has_removable(copy: nx.Graph): 
#         return any(is_removable(copy, *e) for e in edges)

#     def solution_is_complete(copy: nx.Graph):
#         return all(len(list(copy.neighbors(n))) == 2 for n in cave)

#     def check_sanity(copy: nx.Graph):
#         return all(len(list(copy.neighbors(n))) >= 2 for n in cave)

#     def has_no_loop_so_its_good(copy: nx.Graph) -> bool:
#         visited: set[Vec2] = set()

#         for start in cave:
#             if start in visited:
#                 continue
#             visited.add(start)
#             for first in list(copy.neighbors(start)):
#                 prev, cur = start, first
#                 while copy.degree(cur) <= 2:          
#                     if cur in visited:
#                         return False                  
#                     visited.add(cur)
#                     nxt = [x for x in copy.neighbors(cur) if x != prev]
#                     if not nxt:                       
#                         break
#                     prev, cur = cur, nxt[0]
#         return True

#     copy = g.copy()
#     solutions: list[list[tuple[Vec2, Vec2]]] = []
#     removed: list[tuple[Vec2, Vec2]] = []

#     def backtrack(i: int):
#         if not has_removable(copy) and solution_is_complete(copy) and not has_no_loop_so_its_good(copy):
#             solutions.append(removed.copy())   
#             return
#         if i == len(edges):
#             return
#         u, v = edges[i]

#         backtrack(i + 1)                        

#         if is_removable(copy, u, v):           
#             copy.remove_edge(u, v)
#             if check_sanity(copy):
#                 removed.append((u, v))
#                 backtrack(i + 1)
#                 removed.pop()
#             copy.add_edge(u, v)       

#     backtrack(0)

#     return solutions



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

    fill_caves()

    print(f"caves: {len(caves)}")
    [print(len(cave)) for cave in caves]

    for n in range(len(caves)):
        print (n/len(caves)*100)
        cave = caves[n]
        print(f"cave size:{len(cave)}")
        print(cave)
        sols = find_valid_cave_solutions(cave)
        print(f"{len(sols)} valid solutions for cave{n}")
        print(sols)

    valid_cave_solutions = [find_valid_cave_solutions(cave) for cave in caves]
    
    



    # for n in g.edges():
        # print(n)



    raise NotImplementedError
