"""Advent of Code 2026 - Day 1"""
from collections import Counter
from functools import reduce
import math
from operator import mul

from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)


def part1(lines: list[str]):
    #ORIGINAL SOLUTION


    # d = dict()
    # for l in lines:
    #     d[l] = d.get(l, 0) + 1
    # ds = dict(sorted(d.items(), key=lambda item: item[1]))
    # # reduce(mul, [v for k, v in reversed(list(ds.values())[:3]], 1)
    # items = list(reversed(ds.keys()))
    # # print (items)
    # return reduce(mul, [int(i) for i in items[:3]], 1)
    # # return items[0] * items[1] * items[2]

    #the correct way (with a little help)
    c = Counter()
    for l in lines:
        c.update([l])
    return math.prod(int(k) for k, _ in c.most_common(3))




def part2(lines: list[str]):
    #ORIGINAL SOLUTION

    # d = dict()
    # for l in lines:
    #     d[l] = d.get(l, 0) + 1
    # ds = dict(sorted(d.items(), key=lambda item: item[1]))
    # # reduce(mul, [v for k, v in reversed(list(ds.values())[:3]], 1)
    # items = list(ds.keys())
    # # print (items)
    # return reduce(mul, [int(i) for i in items[:3]], 1)
    # # return items[0] * items[1] * items[2]
    # raise NotImplementedError

    #the correct way (with a little help)
    c = Counter()
    for l in lines:
        c.update([l])
    return math.prod(int(k) for k, _ in c.most_common()[:-4:-1])
