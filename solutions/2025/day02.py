"""Advent of Code 2025 - Day 2"""
from itertools import repeat

from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)

def isInvalid(n: int):
    s = str(n)
    half = len(s) // 2
    return s[:half] == s[half:]

def isInvalid2(n: int):
    s = str(n)
    for i in range(1, len(s)):
        if len(s) % i != 0:
            continue
        repCount = len(s) // i
        p = s[0:i]
        test = "".join(repeat(p, repCount))
        if test == s:
            return True
    return False

        




def parse(line: str):
    return [tuple(map(int, data.split("-"))) for data in line.split(",")]


def part1(lines: list[str]):
    return sum(
        n
        for x, y in parse(lines[0])
        for n in range(x, y+1)
        if isInvalid(n)
    )




def part2(lines: list[str]):
    return sum(
        n
        for x, y in parse(lines[0])
        for n in range(x, y+1)
        if isInvalid2(n)
    )