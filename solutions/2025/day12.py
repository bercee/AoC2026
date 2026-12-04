"""Advent of Code 2025 - Day 12"""
from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)

s0="""
###
..#
###
"""

s1="""
##.
.##
###
"""

s2="""
..#
.##
###
"""

s3="""
###
##.
##.
"""

s4="""
###
.#.
###
"""

s5="""
.##
##.
#..
"""

shapes = [s0, s1, s2, s3, s4, s5]

def parse_line(s: str):
    dat = s.split()
    n = int(dat[0][:2])
    m = int(dat[0][3:5])

    return n, m, [int(i) for i in dat[1:]]

def calc_total_hashes(presents: list[int], hashes: dict[int, int]) -> int:
    return sum(j * hashes[i] for i, j in enumerate(presents))



def part1(lines: list[str]):
    d = dict()
    def count_hashes(s: str):
        return sum(1 for c in s if c == "#")

    d = {i: count_hashes(s) for i, s in enumerate(shapes)}

    print (d)

    # print (lines[30:])

    no_way = 0
    trivial_fit = 0

    for l in lines[30:]:
        n, m, presents = parse_line(l)
        if n * m < calc_total_hashes(presents, d):
            no_way += 1

        total = sum(presents)

        if (n // 3) * (m // 3) >= total:
            trivial_fit += 1


        # print(n, m, presents, n * m >= calc_total_hashes(presents, d))
        # print(parse_line(l))

    print(f"no way: {no_way}, trivial: {trivial_fit}")
    return trivial_fit



def part2(lines: list[str]):
    raise NotImplementedError
