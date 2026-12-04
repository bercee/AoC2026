"""Advent of Code 2025 - Day 11"""

from functools import cache

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


def parse(lines: list[str]) -> dict[str, list[str]]:
    graph = dict()

    for l in lines:
        dat_level1 = l.split(":")
        source = dat_level1[0]
        dat_level2 = dat_level1[1].strip().split()
        graph[source] = dat_level2

    graph["out"] = []

    return graph


def backtrack(
    g: dict[str, list[str]],
    current: str,
    visited: set[str],
    path: list[str],
    result: list[list[str]],
):
    if current == "out":
        result.append(path.copy())
        print(path)

    for neighbor in g[current]:
        if neighbor not in visited:
            visited.add(neighbor)
            path.append(neighbor)

            backtrack(g, neighbor, visited, path, result)

            path.pop()
            visited.remove(neighbor)


def part1(lines: list[str]):
    graph = parse(lines)

    result = []

    backtrack(graph, "you", set(), [], result)

    return len(result)


def part2(lines: list[str]):
    graph = parse(lines)

    result = []

    # backtrack(graph, 'svr', set(), [], result)

    @cache
    def count(node, out):
        return 1 if node == out else sum(count(n, out) for n in graph[node])

    # print (count('svr', 'fft'))

    return count("svr", "fft") * count("fft", "dac") * count("dac", "out") + count(
        "svr", "dac"
    ) * count("dac", "fft") * count("dac", "out")

    # return len([p for p in result if 'dac' in p and 'fft' in p])
