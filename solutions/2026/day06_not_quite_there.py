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

from utils.vectors import Vec2

g = nx.Graph()


def zabs(i):
    return z3.If(i >= 0, i, -i)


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

def layers(lines: list[str]) -> dict[str, list[str]]:
    res = dict()
    g = parse(lines)
    count = 1
    while len(g.nodes()) >= 1:
        nodes_on_edge = find_edge_ids(g)
        res[str(count)] = nodes_on_edge
        for edge_node in nodes_on_edge:
            g.remove_node(edge_node)
        count += 1

    return res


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

def check_manhattan_against_coords(g: nx.Graph, coords: list[tuple[int, int]]) -> bool:
    for n1, n2 in combinations(input_node_names, 2):
        v1 = Vec2(*coords[int(n1)-1])
        v2 = Vec2(*coords[int(n2)-1])
        if nx.shortest_path_length(g, n1, n2) != v1.manhattan(v2):
            return False
    return True


def check_res(res: tuple[int, int], g: nx.Graph, coords: list[tuple[int, int]], target: str):
    v = Vec2(*res)
    for i in range(len(coords)):
        n = str(i+1)
        xi, yi = coords[i]
        vi = Vec2(xi, yi)
        if nx.shortest_path_length(g, n, target) != v.manhattan(vi):
            return False
        print(f"check passed for {v} and {vi} at {i}: dist = {v.manhattan(vi)}")
    return True



def solve3(g: nx.Graph, coords: list[tuple[int, int]], target: str):
    s = z3.Solver()
    dx1, dx2, dx3, dy1, dy2, dy3 = z3.Ints("dx1 dx2 dx3 dy1 dy2 dy3")
    vars = (dx1, dx2, dx3, dy1, dy2, dy3)

    for x in vars:
        s.add(x > 0)


    dxs = (dx1, dx2, dx3)
    dys = (dy1, dy2, dy3)

    shortest_paths_to_target = [nx.shortest_path_length(g, n, target) for n in "123"]

    for i in range(3):
        d = shortest_paths_to_target[i]
        xi, yi = coords[i]
        dxi = dxs[i]
        dyi = dys[i]
        s.add(dxi + dyi == d)


    while s.check() == z3.sat:
        m = s.model()
        print (m)




def solve2(g: nx.Graph, coords: list[tuple[int, int]], target: str): 
    if not check_manhattan_against_coords(g, coords):
        print ("somthing off")
        raise ArithmeticError

    s = z3.Solver()
    x, y = z3.Ints("x y")




    for i in range(len(coords)):
        n = str(i+1)
        xi, yi = coords[i]
        d = nx.shortest_path_length(g, n, target)   
        s.add(z3.Sum(z3.Abs(x - xi), z3.Abs(y - yi)) == d)   


    ress = {}
    
    # while s.check() == z3.sat:
    #     m = s.model()
    #     print(m)
    #     r: tuple[int, int] = (m[x].as_long(), m[y].as_long())
    #     ress.update([r])

    # print ("-------------------")
    # print (ress)

    # return

    
    res = tuple[int, int]
    if (s.check() == z3.sat):
        m = s.model()
        res = (m[x].as_long(), m[y].as_long())
        if check_res(res, g, coords, target):
            return res
        else:
            print ("oops")

    return "not found"

# def build_up_coord_system(g: nx.Graph, start: str, v1: Vec2, v2: Vec2):
#     vstart = Vec2(0,0)
#     coords = dict()
#     coords[start] = vstart
#     visited = {start}

#     front_v1 = {start}
#     front_v2 = {start}

#     next_v1 = {n for n in g.nodes() if }


def get_points_in_dist(p: tuple[int, int], dist: int) -> list[Vec2]:
    x, y = p
    points = []
    for offset in range(dist):
        invOffset = dist - offset 
        points.append((x + offset, y + invOffset))
        points.append((x + invOffset, y - offset))
        points.append((x - offset, y - invOffset))
        points.append((x - invOffset, y + offset))
    return points

def find_common_manhattan(points: list[tuple[int, int]], dists: list[int]):
    sets = [set(get_points_in_dist(p, r)) for p, r in zip(points, dists)]
    return reduce(lambda s1, s2: s1 & s2, sets)


def solve2(g, points, target):
    dists = [nx.shortest_path_length(g, target, n) for n in "123"]
    print(dists)
    common = find_common_manhattan(points, dists)
    print(common)

def part2(lines: list[str]):
    g = parse(lines)

    # ls = layers(lines)
    # print(ls)

    # for l in range(len(ls)):
    #     print(f"{l}: {len(ls[str(l+1)])}")
    #     # print (ls[str(l+1)])


    corners = len([n for n in g.nodes() if len(list(g.neighbors(n))) == 2])
    edges = len([n for n in g.nodes() if len(list(g.neighbors(n))) == 3])
    insides = len([n for n in g.nodes() if len(list(g.neighbors(n))) == 4])
    total = len(g.nodes)

    # dists = dict()

    # count = 1
    # for n1, n2 in combinations(g.nodes(), 2):
    #     print (count / 1412880 * 100)
    #     count += 1
    #     dists[n1+n2] = nx.shortest_path_length(g, n1, n2)
    #     dists[n2+n1] = dists[n1+n2]

    # print (dists)




    # print(corners, edges, insides, total)
    # print(f"corners: {corners}, edges: {edges}, insides: {insides}, total: {total}")
    # return 

    coords_prod = [
        (47,30),
        (29,59),
        (56,35)
    ]

    coords_test = [
        (11,20),
        (10,22),
        (12,20)
    ]

    target_prod = "2026"
    target_test = "7"

    # solve2(g, coords_test, target_test)
    solve2(g, coords_prod, target_prod)


    # res = solve2(g, coords_test, target_test)
    # res = solve3(g, coords_prod, target_prod)

    # return f"{res[0]},{res[1]}"


    # tried 38 77
    # tried 47,68
    # tried 29,50