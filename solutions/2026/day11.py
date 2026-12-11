"""Advent of Code 2026 - Day 11"""

from functools import reduce
from itertools import chain, combinations

from utils import blocks, grid, ints
from utils.range import Range  # noqa: F401  (handy helpers, delete what you don't need)


def generate(line: str):

    dat = line.split()

    def condition():
        if len(dat) == 5:
            return lambda n: True
        elif dat[7] == "<":
            return lambda n: n < int(dat[8])
        else:
            return lambda n: n > int(dat[8])

    # num = int(dat[2]) if dat[4] == "acc" else int(dat[4])

    def operation():
        return (lambda a, b: a + b) if dat[3] == "+" else (lambda a, b: a - b)

    op = operation()
    cond = condition()

    if dat[2] == "acc":

        return lambda n: op(n, int(dat[4])) if cond(n) else n
    else:
        return lambda n: op(int(dat[2]), n) if cond(n) else n


def generate_reverse(line: str):
    dat = line.split()

    def operation_sinlge(r: Range) -> Range:
        r1, r2 = r
        if (dat[3]) == "+":
            num = int(dat[2]) if dat[4] == "acc" else int(dat[4])
            return Range(r1 - num, r2 - num)
        else:
            num = int(dat[2])
            return Range(num - r2, num - r1)

    # def transform_range(r_orig: Range, r_opped: Range, cond_num: int, cond_str: str) -> list[Range]:

    #     res = []
    #     if cond_str == ">":
    #         if r_opped.all_above(cond_num, False):
    #             res.append(r_opped)
    #         if r_opped.all_below(cond_num, True):
    #             res.append(r_orig)

    #     elif cond_str == "<":
    #         if r_opped.all_below(cond_num, False):
    #             res.append(r_opped)
    #         if r_opped.all_above(cond_num, True):
    #             res.append(r_orig)

    #     return res

    def keep_violators(r: Range, cond_str: str, cond_num: int) -> Range | None:
        r1, r2 = r

        if cond_str == "<":
            if r.all_above(cond_num, True):
                return r
            elif r.all_below(cond_num, False):
                return None
            else:
                return Range(cond_num, r2)
        else:
            if r.all_below(cond_num, True):
                return r
            elif r.all_above(cond_num, False):
                return None
            else:
                return Range(r1, cond_num)

    r_test = Range(10, 15)
    assert keep_violators(r_test, ">", 15) == r_test
    assert keep_violators(r_test, ">", 9) == None
    assert keep_violators(r_test, ">", 12) == Range(10, 12)
    assert keep_violators(r_test, "<", 16) == None
    assert keep_violators(r_test, "<", 9) == r_test
    assert keep_violators(r_test, "<", 13) == Range(13, 15)
    assert keep_violators(Range(1, 1), "<", 1) == Range(1, 1)
    assert keep_violators(Range(1, 1), "2", 1) == Range(1, 1)

    def keep_compliants(r: Range, cond_str: str, cond_num: int) -> Range | None:
        r1, r2 = r

        if cond_str == "<":
            if r.all_below(cond_num, False):
                return r
            elif r.all_above(cond_num, True):
                return None
            else:
                return Range(r1, cond_num - 1)
        else:
            if r.all_above(cond_num, False):
                return r
            elif r.all_below(cond_num, True):
                return None
            else:
                return Range(cond_num + 1, r2)

    r_test = Range(10, 15)
    assert keep_compliants(r_test, ">", 15) == None
    assert keep_compliants(r_test, ">", 9) == r_test
    assert keep_compliants(r_test, ">", 12) == Range(13, 15)
    assert keep_compliants(r_test, "<", 16) == r_test
    assert keep_compliants(r_test, "<", 9) == None
    assert keep_compliants(r_test, "<", 13) == Range(10, 12)
    assert keep_compliants(Range(1, 1), ">", 1) == None
    assert keep_compliants(Range(1, 1), "<", 1) == None


    def merge_if_possible(r1: Range, r2: Range) -> Range | None:
        if r1.start == r2.end + 1:
            return Range(r2.start, r1.end)
        elif r2.start == r1.end + 1:
            return Range(r1.start, r2.end)

        return None

    def find_pair(ranges: set[Range]) -> tuple[Range, Range, Range] | None:
        for r1, r2 in combinations(ranges, 2):
            m = merge_if_possible(r1, r2)
            if m is not None:
                return (r1, r2, m)
        return None

            

    # def merge_all(ranges: set[Range]) -> set[Range]:

    #     current_set = set(ranges)
    #     while pp:= find_pair(current_set):
    #         r1, r2, p = pp
    #         current_set.remove(r1)
    #         current_set.remove(r2)
    #         current_set.add(p)

    #     return current_set
    def merge_all(ranges):
        out = []
        for r in sorted(ranges, key=lambda r: r.start):
            if out and r.start == out[-1].end + 1:
                out[-1] = Range(out[-1].start, r.end)
            else:
                out.append(r)
        return set(out)


    # assert merge_all([Range(1,2), Range(3,4)]) == [Range(1,4)]
    # assert merge_all([Range(3, 4), Range(1,2)]) == [Range(1,4)]
    # assert merge_all([Range(1,2), Range(4, 5)]) == [Range(1,2), Range(4, 5)]
    # assert merge_all([Range(1,2), Range(3,4), Range(5, 6)]) == [Range(1,6)]
    # assert set(merge_all([Range(5,6), Range(10,15), Range(3,4)])) == {Range(3, 6), Range(10, 15)}








    def operation(ranges: set[Range]) -> set[Range]:
        ops_bare_results = {operation_sinlge(r) for r in ranges}
        if len(dat) == 5:
            return ops_bare_results
        else:
            cond_num = int(dat[8])
            cond_str = dat[7]
            # check if the expected values (ranges) violate the condition. if so, they can stay.
            violators = [
                v
                for r in ranges
                if (v := keep_violators(r, cond_str, cond_num)) is not None
            ]

            # check if the calculated input values violate the conditions, those that do, need to be removed.
            good_guys = [
                v
                for r in ops_bare_results
                if (v := keep_compliants(r, cond_str, cond_num)) is not None
            ]


            # return list(chain.from_iterable([transform_range(r1, r2, cond_num, cond_str) for r1, r2 in zip(ranges, ops_bare_results)]))
            return merge_all(set(chain.from_iterable([violators, good_guys])))
            # return list(chain.from_iterable([violators, good_guys]))

    return lambda rs: operation(rs)


def part1(lines: list[str]):
    START = 412

    lambdas = [generate(l) for l in lines]
    n = START
    for line, lam in zip(lines, lambdas):
        n_prev = n
        n = lam(n)
        print(line, "::", n_prev, "--->", n)

    return reduce(lambda r, c: c(r), lambdas, 413)


def part2(lines: list[str]):
    lambdas = [generate_reverse(l) for l in lines]

    rs = [Range(2026, 2026)]
    for lam, line in zip(lambdas[::-1], lines[::-1]):
        rs = lam(rs)
        idx = len(lines) - lines.index(line)
        perc = idx / len(lines)
        print(f"idx: {idx} rs: {len(rs)} at {perc:.0%}")
        # print(rs)

    return sum(r.total() for r in rs)


    # raise NotImplementedError
