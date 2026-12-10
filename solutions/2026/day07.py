"""Advent of Code 2026 - Day 7"""

from collections import defaultdict
from itertools import combinations

import z3

from utils import blocks, grid, ints
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

conns: dict[str, list[str]] = defaultdict(list)


def add_conn(s1, s2):
    conns[s1].append(s2)
    conns[s2].append(s1)


def add_conn2(s1, s2, s3):
    conns[s1].append(s2)
    conns[s1].append(s3)

    conns[s2].append(s1)
    conns[s2].append(s3)

    conns[s3].append(s1)
    conns[s3].append(s2)


def parse(l: str):
    dat = l.split()
    # if dat[2] == "at":
    # add_conn(dat[0], dat[3])

    if dat[3] == "from":
        add_conn(dat[0], dat[4])

    elif dat[2] == "between":
        target = dat[0]
        ref1 = dat[3]
        ref2 = dat[5]

        add_conn2(target, ref1, ref2)


def get_nodes(l: str) -> list[str]:
    dat = l.split()
    if dat[2] == "at":
        return [dat[0]]

    if dat[3] == "from":
        return [dat[0], dat[4]]

    elif dat[2] == "between":
        target = dat[0]
        ref1 = dat[3]
        ref2 = dat[5]
        return [target, ref1, ref2]

    return []


def process_line(l: str, s: z3.Solver, idx: int):
    dat = l.split()

    if dat[2] == "at":
        x = z3.Real(dat[0])
        c = int(dat[3].split(",")[idx])
        print(f"{dat[0]}=={dat[3].split(",")[idx]}")
        s.add(x == c)

    if dat[3] == "from":

        x, y = z3.Reals(f"{dat[0]} {dat[4]}")
        c = int(dat[2].split(",")[idx])
        s.add(x == y + c)
        print(f"{dat[0]}=={dat[4]} + {c}")

    elif dat[2] == "between":
        target = dat[0]
        ref1 = dat[3]
        ref2 = dat[5]
        x, y, z = z3.Reals(f"{target} {ref1} {ref2}")
        print(f"2{target}=={ref1}+{ref2}")

        s.add(x + x == y + z)

        # return [target, ref1, ref2]


def dfs(visited: set[str], s: str):
    if s in visited:
        return
    visited.add(s)

    for neigh in conns[s]:
        dfs(visited, neigh)


def part1(lines: list[str]):

    raise NotImplementedError


def part2(lines: list[str]):

    [parse(l) for l in lines]
    # [print(l) for l in conns.keys()]

    print(f"connections: {len(conns)}")

    visited: set[str] = set()
    dfs(visited, "X")

    print(f"visited nodes: {len(visited)}")

    filtered_lines = [l for l in lines if any(s in visited for s in get_nodes(l))]

    print(f"filtered lines: {len(filtered_lines)}")

    s = z3.Solver()

    x = z3.Real("X")

    [process_line(l, s, 1) for l in filtered_lines]
    print(s.check())
    print(s.model()[x])
