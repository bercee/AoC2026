"""Advent of Code 2025 - Day 8"""

from itertools import combinations

import networkx as nx



from utils import blocks, grid, ints
from utils.vectors import Vec3  # noqa: F401  (handy helpers, delete what you don't need)



def parse_vectors(lines: list[str]) -> list[Vec3]:
    return [Vec3.parse(l) for l in lines]


def get_dists(vectors: list[Vec3]) -> dict[tuple[int, int], float]:
    l = len(vectors)
    res_dict = dict()
    for i, j in combinations(range(l), 2):
        dist = vectors[i].sq_dist(vectors[j])
        
    for i in range(l):
        for j in range(i + 1, l):
            dist = vectors[i].sq_dist(vectors[j])
            res_dict[(i, j)] = dist;


    res_sorted = {k: v for k, v in sorted(res_dict.items(), key=lambda item: item[1])}        
    return res_sorted



def part1(lines: list[str]):
    CONNECTIONS = 1000
    LARGEST_SUBGRAPHS = 3
    
    l = len(lines)
    dists = get_dists(parse_vectors(lines))

    g = nx.Graph()
    pairs = list(dists.keys())
    g.add_nodes_from(range(0, l))

    for i, j in pairs[:CONNECTIONS]:
        g.add_edge(i, j)

    sub_graphs = nx.connected_components(g)
    sub_graphs_sorted = sorted(sub_graphs, key=len, reverse=True)

    res = 1
    for gg in sub_graphs_sorted[0:LARGEST_SUBGRAPHS]:
        res *= len(gg)

    return res



def part2(lines: list[str]):

    l = len(lines)
    vectors = parse_vectors(lines)
    dists = get_dists(vectors)

    g = nx.Graph()
    pairs = list(dists.keys())
    g.add_nodes_from(range(0, l))

    

    for i, j in pairs:
        g.add_edge(i, j)
        sub_graphs = list(nx.connected_components(g))
        if len(sub_graphs) == 1:
            return vectors[i].x * vectors[j].x
