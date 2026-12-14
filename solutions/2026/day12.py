"""Advent of Code 2026 - Day 12"""

from collections.abc import Callable
from itertools import combinations
import networkx as nx

from utils import blocks, grid, in_bounds, ints, neighbours
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

UP, RIGHT, DOWN, LEFT = Vec2(-1, 0), Vec2(0, 1), Vec2(1, 0), Vec2(0, -1)

DIR_NAMES = {
    Vec2(-1, 0): "UP",
    Vec2(0, 1): "RIGHT",
    Vec2(1, 0): "DOWN",
    Vec2(0, -1): "LEFT",
}

DIRS4_V = {UP, RIGHT, DOWN, LEFT}

conns = [frozenset(c) for c in combinations([UP, RIGHT, DOWN, LEFT], 2)]

data: dict[str, tuple[list[list[str]], list[list[str]], nx.Graph]] = {}
paths: dict[str, dict[frozenset[Vec2], int]] = {}
# meta_graphs: dict[str, nx.Graph] = {}
# meta_paths: dict[str, dict[frozenset[Vec2], int]] = {}
# shortest_path_through_meta: dict[str, tuple[int, list]] = {}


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

def get_side_middle(d: Vec2) -> Vec2:
    n = len(data["T"][0])
    di, dj = d
    line_idx = 0 if di == -1 else (n - 1 if di == 1 else (n // 2))
    col_idx = 0 if dj == -1 else (n - 1 if dj == 1 else (n // 2))

    return Vec2(line_idx, col_idx)

def process_grid(name: str) -> dict[frozenset[Vec2], int]:
    _, grid, g = data[name]
    ret: dict[frozenset[Vec2], int] = {}

    for d1, d2 in conns:

        p1, p2 = get_side_middle(d1), get_side_middle(d2)
        char1, char2 = grid[p1.x][p1.y], grid[p2.x][p2.y]
        assert char1 == char2 == "."
        pl = -1
        try:
            pl = int(nx.shortest_path_length(g, p1, p2))
        except nx.NetworkXNoPath as e:
            pass
        ret[frozenset({d1, d2})] = pl

    return ret


def handle_exp_meta_graph(g: nx.Graph) -> dict[frozenset[Vec2], int]:
    # g = meta_graphs[name]
    ret: dict[frozenset[Vec2], int] = {}
    for d1, d2 in combinations(DIRS4_V, 2):
        p1, p2 = get_side_middle(d1), get_side_middle(d2)
        n1, n2 = (p1, d1), (p2, d2)
        pl = -1
        try:
            pl = int(nx.dijkstra_path_length(g, n1, n2))
        except nx.NetworkXNoPath:
            pass
        ret[frozenset({d1, d2})] = pl

    return ret



def construct_graph(name: str, current_paths: dict[str, dict[frozenset[Vec2], int]]) -> nx.Graph:
    codes = data[name][0]
    g = nx.Graph()



    for i, l in enumerate(codes):
        for j, c in enumerate(l):
            v = Vec2(i, j)
            # add connectinos to all of its neighbors
            for d in DIRS4_V:
                neigh = v + d
                if not in_bounds(codes, neigh.x, neigh.y):
                    continue
                n1 = (v, d)
                n2 = (neigh, -d)
                g.add_edge(n1, n2, weight = 1)

            # add in-grid connections between 4 sides
            for d1, d2 in combinations(DIRS4_V, 2):
                pl = current_paths[c][frozenset({d1, d2})]
                if pl != -1:
                    n1 = (v, d1)
                    n2 = (v, d2)
                    g.add_edge(n1, n2, weight=pl)
    
    
    # add one collector node to connect to all entry points in all side

    # for d in DIRS4_V:
    #     end_idx = len(codes) - 1
    #     for i in range(len(codes)):    
    #         if d == LEFT:
    #             n = (Vec2(i, 0), LEFT)
    #         elif d == RIGHT:
    #             n = (Vec2(i, end_idx), RIGHT)
    #         elif d == UP:
    #             n = (Vec2(0, i), UP)
    #         else:
    #             n = (Vec2(end_idx, i), DOWN)
    #         g.add_edge(d, n, weight = 1)


    return g


def expand_paths(current_paths: dict[str, dict[frozenset[Vec2], int]]) -> dict[str, dict[frozenset[Vec2], int]]:
    return {n: handle_exp_meta_graph(construct_graph(n, current_paths)) for n in current_paths}

def print_paths(p: dict[str, dict[frozenset[Vec2], int]], only_name = None, only_dir = None):
    for n, ps in p.items():
        if only_name and n != only_name:
            continue
        print(f"graph {n}")
        print(f"---------")
        for ds, pl in ps.items():
            if only_dir and ds != only_dir:
                continue
            d1, d2 = list(ds)
            print(f"  {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {pl}")
        print("") 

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

    paths.update({n: process_grid(n) for n in data})


    # print(len(paths))
    # horizontals = set()
    # for n, ps in paths.items():
    #     if ps[frozenset({LEFT, RIGHT})] > 0:
    #         # print(n)
    #         horizontals.add(n)
    # # print(horizontals)
    # for n in data:
    #     codes, grid, graph = data[n]
    #     for l in grid:
    #         if all(c in horizontals for c in l):
    #             print(f"graph {n} has a full horizontal line!")
    #             break

    init_dim = len(data["T"][0])
    final_dim = init_dim**(8+2)
    print(f"initial_dim: {init_dim}")
    print(f"expansions: {8} final dim: {final_dim}")

    # for n, ps in paths.items():
    #     print(f"graph {n}")
    #     print(f"---------")
    #     for ds, pl in ps.items():
    #         d1, d2 = list(ds)
    #         print(f"  {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {pl}")
    #     print("")

    print("path lengths in the original mazes: ")
    print_paths(paths, "T", frozenset({LEFT, RIGHT}))

    for i in range(9):
        paths.update(expand_paths(paths))
        print(f"recursive expansion {i+1}")
        print_paths(paths, "T", frozenset({LEFT, RIGHT}))

    # print_paths(paths)

    # meta_graphs.update({name: construct_graph_from_codes(name) for name in data})




    # for n, ps in paths.items():
    #     print(f"graph {n}")
    #     print(f"---------")
    #     for ds, pl in ps.items():
    #         d1, d2 = list(ds)
    #         print(f"  {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {pl}")
    #     print("")



    # for name in data:
    #     if name is not "T":
    #         continue
    #     print(f"graph {name}")
    #     print(f"---------")

    #     meta_paths = handle_exp_meta_graph(name)
    #     real_paths = paths[name]
    #     for d1, d2 in combinations(DIRS4_V, 2):
    #         l, p = meta_paths[frozenset({d1, d2})]
    #         # if l != -1:
    #             # print(f"  meta: {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {l} from {p[1][0]} to {p[-2][0]}")
            
    #         print(f"  meta: {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {l}")
            
    #         rl = real_paths[frozenset({d1, d2})]
    #         print(f"  real: {DIR_NAMES[d1]:<6} <--> {DIR_NAMES[d2]:<6}  === {rl}")
    #     print("")
    #     print("")



    # tried these:
    # 33499870932324 (too low i think...)
    # 33428338933820 too low
    # 1031984278225721 too low still!!!
    # 1033088430771304 let's see what happens -- YAY


    raise NotImplementedError


def part2(lines: list[str]):
    raise NotImplementedError
