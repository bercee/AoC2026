"""Advent of Code 2026 - Day 12"""

from itertools import combinations
import networkx as nx

from utils import blocks, grid, ints, neighbours
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

UP, RIGHT, DOWN, LEFT = Vec2(-1, 0), Vec2(0, 1), Vec2(1, 0), Vec2(0, -1)

DIR_NAMES = {
    Vec2(-1, 0): "UP", 
    Vec2(0, 1): "RIGHT", 
    Vec2(1, 0): "DOWN", 
    Vec2(0, -1): "LEFT"
}

DIRS4_V = {UP, RIGHT, DOWN, LEFT}

conns = [frozenset(c) for c in combinations([UP, RIGHT, DOWN, LEFT], 2)]

data: dict[str, tuple[list[list[str]], list[list[str]], nx.Graph]] = {}
paths: dict[str, dict[frozenset[Vec2], int]] = {}

def create_graph(grid: list[list[str]]) -> nx.Graph:
    g = nx.Graph()

    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            if c == "#":
                continue
            if c == ".":
                g.add_node(Vec2(i, j))
            neighs = [n for n in neighbours(grid, i, j) if grid[n[0]][n[1]] == "."]
            for n in neighs:
                g.add_edge(Vec2(*n), Vec2(i, j))
    return g


def process_grid(name: str) -> dict[frozenset[Vec2], int]:
    _, grid, g = data[name]
    ret: dict[frozenset[Vec2], int] = {}
    n = len(grid)

    def get_side_middle(d: Vec2) -> Vec2:
        di, dj = d
        line_idx = 0 if di == -1 else (n - 1 if di == 1 else (n // 2))
        col_idx =  0 if dj == -1 else (n - 1 if dj == 1 else (n // 2))

        return Vec2(line_idx, col_idx)

    for d1, d2 in conns:

        p1, p2 = get_side_middle(d1), get_side_middle(d2)
        char1, char2 = grid[p1.x][p1.y], grid[p2.x][p2.y]
        assert char1 == char2 == '.'
        pl = -1
        try:
            pl = int(nx.shortest_path_length(g, p1, p2))
        except nx.NetworkXNoPath as e:
            pass
        ret[frozenset({d1, d2})] = pl

    return ret

def handle_meta_graph(name: str):
    codes = data[name][0]
    g = nx.Graph()
    for i, l in enumerate(codes):
        for j, c in enumerate(l):
            v = Vec2(i, j)
            neighs = neighbours(codes, i, j)

def construct_graph_from_codes(name: str) -> nx.Graph:
    g = nx.Graph()

    codes = data[name][0]

    return g

def part1(lines: list[str]):
    name = ""
    current_codes: list[list[str]] = []
    current_map: list[list[str]] = []


    for i in range(len(lines)):
        l = lines[i]
        if l.startswith("Room"):
            name = l[6]
        elif l.strip() == "":
            if name and current_codes and current_map:
                data[name] = (current_codes, current_map, create_graph(current_map))
                name = ""
                current_map = []
                current_codes = []
        else:
            if not current_codes or len(current_codes) < len(current_codes[0]):
                current_codes.append([s for s in l])
            elif not current_map or len(current_map) < len(current_map[0]):
                current_map.append([s for s in l])

    if name and current_codes and current_map:
        data[name] = (current_codes, current_map, create_graph(current_map))



    paths.update({n:process_grid(n) for n in data})
    # print(paths)

    for n, ps in paths.items():
        print(f"graph {n}")
        print(f"---------")
        for ds, pl in ps.items():
            d1, d2 = list(ds)
            print(f"  {DIR_NAMES[d1]:.4s} <--> {DIR_NAMES[d2]:.4s}  === {pl}")
        print("")

    print (len(paths))
    horizontals = set()
    for n, ps in paths.items():
        if ps[frozenset({LEFT, RIGHT})] > 0:
            # print(n)
            horizontals.add(n)
    print(horizontals)
    for n in data:
        codes, grid, graph = data[n]
        for l in grid:
            if all(c in horizontals for c in l):
                print(f"graph {n} has a full horizontal line!")
                break

    init_dim = len(data["T"][0])
    print(f"initial_dim: {init_dim}")
    print(f"expansions: {8} final dim: {init_dim**(8+2)}")

    # for i in range(11):
        # print(f"expansions: {i} final dim: {init_dim**(i+2)}")

    [print(n, paths[n][frozenset({LEFT, RIGHT})]) for n in horizontals]

    

    raise NotImplementedError


def part2(lines: list[str]):
    raise NotImplementedError
