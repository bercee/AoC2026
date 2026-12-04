"""Advent of Code 2026 - Day 4"""

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


# I have not used AI to clean this up. This is all natural, baby :) 

def split_to_chucks(s, l):
    return [s[i : i + l] for i in range(0, len(s), l)]


def first_non_question_mark(s) -> str:
    for c in s:
        if c != "?":
            return c
    return ""


def find_shortest_instr(s: str):
    for l in range(1, len(s) + 1):
        chunks = split_to_chucks(s, l)
        chunks[-1] += '?' * (l - len(chunks[-1]))
        good = True
        for col in zip(*chunks):
            base = first_non_question_mark(col)
            if not base:
                continue
            if not all(c == base or c == "?" for c in col):
                good = False
                break
        if good:
            return l
    return len(s)



def part1(lines: list[str]):
    return sum(find_shortest_instr(l) for l in lines)


def part2(lines: list[str]):
    return find_shortest_instr("".join(lines))
