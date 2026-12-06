"""Advent of Code 2026 - Day 6"""

from itertools import combinations, product

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)
import networkx as nx
import z3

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


def part1(lines: list[str]):
    g = parse(lines)
    while len(g.nodes()) != 1:
        nodes_on_edge = find_edge_ids(g)
        for edge_node in nodes_on_edge:
            g.remove_node(edge_node)
    print(g.nodes())
    return list(g.nodes())[0]
    raise NotImplementedError


def part2(lines: list[str]):
    g = parse(lines)
    dists = dict()

    imps = "123"
    target = "2026"

    for n in imps:
        print(n)
        dists[f"d{n}"] = d = nx.shortest_path_length(g, n, target)

    for a, b in combinations(
        [
            "1",
            "2",
            "3",
        ],
        2,
    ):
        d = nx.shortest_path_length(g, a, b)
        dists[f"d{a}{b}"] = d

    x1 = 47
    y1 = 30

    x2 = 29
    y2 = 59

    x3 = 56
    y3 = 35

    # x1 = 11
    # y1 = 20
    # x2 = 10
    # y2 = 22
    # x3 = 12
    # y3 = 20

    dists["d12c"] = abs(x1 - x2) + abs(y1 - y2)
    dists["d23c"] = abs(x2 - x3) + abs(y2 - y3)
    dists["d13c"] = abs(x1 - x3) + abs(y1 - y3)

    print(dists)

    s = z3.Solver()
    # x, y, dx1, dy1, dx2, dy2, dx3, dy3 = z3.Ints("x, y, dx1 dy1 dx2 dy2 dx3 dy3")
    x, y = z3.Ints("x y")



    s.add(z3.Sum(z3.Abs(x - x1), z3.Abs(y - y1)) == dists["d1"])
    s.add(z3.Sum(z3.Abs(x - x2), z3.Abs(y - y2)) == dists["d2"])
    s.add(z3.Sum(z3.Abs(x - x3), z3.Abs(y - y3)) == dists["d3"])
    print(s.check())
    print(m := s.model())

    # s.add(zabs(x-x1) + zabs(y-y1) == dists[])

    # for c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 in product(
    #     range(-1, 2, 2), repeat=12
    # ):
    #     # print(c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12)
    #     dx1, dy1, dx2, dy2, dx3, dy3 = z3.Ints("dx1 dy1 dx2 dy2 dx3 dy3")

    #     s = z3.Solver()
    #     s.add(dx1 + dy1 == dists["d1"])
    #     s.add(dx2 + dy2 == dists["d2"])
    #     s.add(dx3 + dy3 == dists["d3"])
    #     # s.add(dx1 >= 0)
    #     # s.add(dy1 >= 0)
    #     # s.add(dx2 >= 0)
    #     # s.add(dy2 >= 0)
    #     # s.add(dx3 >= 0)
    #     # s.add(dy3 >= 0)
    #     s.add(c1 * dx1 + c2 * dx2 + c3 * dy1 + c4 * dy2 == dists["d12"])
    #     s.add(c5 * dx2 + c6 * dx3 + c7 * dy2 + c8 * dy3 == dists["d23"])
    #     s.add(c9 * dx1 + c10 * dx3 + c11 * dy1 + c12 * dy3 == dists["d13"])
    #     # print(s.check())
    #     if s.check() == z3.sat:
    #         m = s.model()
    #         for b1, b2, b3, b4, b5, b6 in product(
    #             range(-1, 2, 2), repeat=6
    #         ):
    #             x1s = b1*m[dx1].as_long() + x1
    #             y1s = b2*m[dy1].as_long() + y1
    #             x2s = b3*m[dx2].as_long() + x2
    #             y2s = b4*m[dy2].as_long() + y2
    #             x3s = b5*m[dx3].as_long() + x3
    #             y3s = b6*m[dy3].as_long() + y3
    #             # print(m[dx1], m[dy1], m[dx2], m[dy2], m[dx3], m[dy3])
    #             # print(x1s, x2s, x3s, y1s, y2s, y3s)

    #             # print (m[dx1].as_long(), m[dx1].as_long())
    #             if (
    #                 x1s == x2s == x3s and y1s == y2s == y3s
    #             ):
    #                 print (x1s, y1s, x2s, y2s, x3s, y3s)
    #                 print (m)

    # s.add(x >= 0)
    # s.add(y >= 0)
    # s.add(dx1 == x1 + x)
    # s.add(dy1 == y1 + y)
    # s.add(dx2 == x2 + x)
    # s.add(dy2 == y2 + y)
    # s.add(dx3 == x3 + x)
    # s.add(dy3 == y3 + y)
    # # s.add(dx1 + dy1 == dists["d1"])
    # # s.add(dx2 + dy2 == dists["d2"])
    # # s.add(dx3 + dy3 == dists["d3"])

    # print(s.check())
    # while s.check() == z3.sat:
    #     m = s.model()
    #     print(m[x], m[y])
    #     # print (s.model())
    # tried 38 77
    # tried 47,68
    # tried 29,50
    raise NotImplementedError
