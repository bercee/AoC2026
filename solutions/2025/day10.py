"""Advent of Code 2025 - Day 10"""

from functools import reduce
from itertools import combinations_with_replacement, repeat
from math import prod
import numpy as np
import z3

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

# def parse2(l: str):
#     dat = l.split()
#     target = [int(i) for i in dat[-1][1:-1].split(",")]

#     vecs = [[int(n) for n in s[1:-1].split(",")] for s in dat[1:-1]]
#     buttons = []
#     for v in vecs:
#         vv = [0] * len(target)
#         for idx in v:
#             vv[idx] = 1
#         buttons.append(vv)    
#     return(target, buttons)

def parse2(line: str):
    parts = line.split()
    target = [int(i) for i in parts[-1][1:-1].split(",")]
    buttons = [[int(n) for n in p[1:-1].split(",")] for p in parts[1:-1]]
    A = np.zeros((len(target), len(buttons)), dtype=int)
    for j, b in enumerate(buttons):
        A[b, j] = 1          # column j = which counters button j touches
    return A, np.array(target)

def solve(A, t):
    m, n = A.shape
    
    opt = z3.Optimize()
    x = [z3.Int(f"x{j}") for j in range(n)]
    for v in x:
        opt.add(v >= 0)
    for i in range(m):
        opt.add(z3.Sum([x[j] for j in range(n) if A[i, j]]) == int(t[i]))
    total = z3.Sum(x)
    opt.minimize(total)
    assert opt.check() == z3.sat
    return opt.model().eval(total).as_long()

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
    # # [print(parse2(l)) for l in lines]
    # # raise NotImplementedError
    # # return sum([alg2(*parse2(l)) for l in lines])
    # for l in lines:
    #     print(parse2(l))

    return sum(solve(*parse2(l)) for l in lines)