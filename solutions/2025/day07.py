"""Advent of Code 2025 - Day 7"""

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


def part1(lines: list[str]):
    beams = set()
    count = 0
    for line in lines:
        if not len(beams):
            beams.add(line.find("S"))
            continue
        for pos in beams.copy():
            if line[pos] == "^":
                count = count + 1
                beams.remove(pos)
                beams.add(pos + 1)
                beams.add(pos - 1)
    return count


def part2(lines: list[str]):
    beams = dict()
    for line in lines:
        if not len(beams):
            beams[line.find("S")] = 1
            continue
        for pos in beams.copy():
            ways = beams[pos]
            if line[pos] == "^":
                del beams[pos]
                beams[pos + 1] = ways if not beams.get(pos + 1) else beams[pos + 1] + ways
                beams[pos - 1] = ways if not beams.get(pos - 1) else beams[pos - 1] + ways
    return sum(beams.values())
