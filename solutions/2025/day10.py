"""Advent of Code 2025 - Day 10"""

from functools import reduce
from itertools import combinations_with_replacement, repeat
from math import prod

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


def add_binary(v1: list[int], v2: list[int]) -> list[int]:
    return [(x + y) % 2 for x, y in zip(v1, v2)]

def add_normal(v1: list[int], v2: list[int]) -> list[int]:
    return [(x + y) for x, y in zip(v1, v2)]

def parse(l: str):
    dat = l.split()
    target = [int(i) for i in dat[0][1:-1].replace(".", "0").replace("#", "1")]

    vecs = [[int(n) for n in s[1:-1].split(",")] for s in dat[1:-1]]
    buttons = []
    for v in vecs:
        vv = [0] * len(target)
        for idx in v:
            vv[idx] = 1
        buttons.append(vv)    
    return(target, buttons)

def parse2(l: str):
    dat = l.split()
    target = [int(i) for i in dat[-1][1:-1].split(",")]

    vecs = [[int(n) for n in s[1:-1].split(",")] for s in dat[1:-1]]
    buttons = []
    for v in vecs:
        vv = [0] * len(target)
        for idx in v:
            vv[idx] = 1
        buttons.append(vv)    
    return(target, buttons)

def alg1(target: list[int], buttons: list[list[int]]):
    for i in range(1, 50):
        for combo in combinations_with_replacement(buttons, i):
            sum_after_push = reduce(lambda res, curr: add_binary(res, curr), combo)
            if sum_after_push == target:
                return i
    raise NameError


def alg2(target: list[int], buttons: list[list[int]]):
    print(f"target {target}")
    for i in range(1, 50):
        for combo in combinations_with_replacement(buttons, i):
            sum_after_push = reduce(lambda res, curr: add_normal(res, curr), combo)
            if sum_after_push == target:
                return i
    raise NameError    


def part1(lines: list[str]):
    return sum([alg1(*parse(l)) for l in lines])


def part2(lines: list[str]):
    # [print(parse2(l)) for l in lines]
    # raise NotImplementedError
    return sum([alg2(*parse2(l)) for l in lines])
