"""Advent of Code 2026 - Day 2"""
from itertools import cycle, repeat
from typing import Counter

from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)

s = "roygbv"
start = "r"


# ORIGINAL SOLUTION

# def calc(l: str):
#     count = s.find(l[0])
#     for i, j in zip(l[1:], l):
#         d = s.find(i) - s.find(j)
#         dd = d if d > 0 else d + 6
#         count += dd

#     return count

# def part1(lines: list[str]):
#     l = lines[0]
#     c = s.find(l[0])
#     for i, j in zip(l[1:], l):
#         # print (i, j)
#         # print (s.find(i), s.find(j))
#         # print(" ")
#         d = s.find(i) - s.find(j)
#         dd = d if d > 0 else d + 6
#         print (j, i, dd)
#         c += dd

#     return c


# def part2(lines: list[str]):
#     c = Counter()
#     c.update(lines[0])
#     # roygbv
#     # print("".join(repeat("r", c["r"])).join(repeat("v", c["v"])))
#     print(c)
#     ss = "".join(repeat("r", c["r"])) + "".join(repeat("v", c["v"])) + "".join(repeat("b", c["b"]))+ "".join(repeat("g", c["g"])) + "".join(repeat("y", c["y"])) + "".join(repeat("o", c["o"]))
#     # print(ss)
#     print(ss)
#     # print(len(ss))
#     # print(len(lines[0]))
#     return(calc(ss) + 6)
#     raise NotImplementedError


# CLEANED UP SOLUTION

def calc(l: str):
    return sum(
        (s.find(i) - s.find(j) - 1) % 6 + 1 
        for i, j in zip(l, start+l)
    )


def part1(lines: list[str]):
    return calc(lines[0])


def part2(lines: list[str]):
    c = Counter()
    c.update(lines[0])
    order = "rvbgyo"
    return calc("".join(ch * c[ch] for ch in order))  
