"""Advent of Code 2026 - Day 7"""

from collections import defaultdict
from itertools import combinations

from utils import blocks, grid, ints
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

coords: dict[str, Vec2] = {}

deps: dict[str, list[set[str]]] = defaultdict(list)
ops: dict[str, list] = defaultdict(list)


def from_one_factory(ref: str, v: Vec2):
    return lambda: coords[ref] + v


def calc_middle(v1: Vec2, v2: Vec2) -> Vec2:
    x, y = v1 + v2
    return Vec2(x // 2, y // 2)


def from_two_between(ref1: str, ref2: str):
    return lambda: calc_middle(coords[ref1], coords[ref2])



def from_two_outside(edge: str, center: str):
    # assert edge in coords
    # assert center in coords
    return lambda: coords[edge] + coords[edge] - coords[center]


def from_identity(name: str):
    # assert name in coords
    return lambda: coords[name]


def parse_v(s: str) -> Vec2:
    return Vec2(*[int(s) for s in s.split(",")])


def parse_from_line(l: str) -> tuple[str, str, Vec2]:
    dat = l.split()
    v = parse_v(dat[2])
    target = dat[0]
    source = dat[4]
    return target, source, v


def parse(l: str):
    dat = l.split()
    if dat[2] == "at":
        coords[dat[0]] = parse_v(dat[3])
    elif dat[3] == "from":
        target, source, v = parse_from_line(l)

        ops[target].append(from_one_factory(source, v))
        deps[target].append({source})

        ops[source].append(from_one_factory(target, -v))
        deps[source].append({target})

    elif dat[2] == "between":
        target = dat[0]
        ref1 = dat[3]
        ref2 = dat[5]

        ops[target].append(from_two_between(ref1, ref2))
        deps[target].append({ref1, ref2})

        ops[ref1].append(from_two_outside(ref2, target))
        deps[ref1].append({target, ref2})

        ops[ref2].append(from_two_outside(ref1, target))
        deps[ref2].append({target, ref1})


def create_identity(name1: str, name2: str):
    ops[name1].append(from_identity(name2))
    deps[name1].append({name2})

    ops[name2].append(from_identity(name1))
    deps[name2].append({name1})

# def from_double_dist(a: str, b: str, d: str):


# def create_collinearity(a: str, b: str, c: str, d: str):



def find_same_froms(lines: list[str]):
    for l1, l2 in combinations(lines, 2):
        target1, source1, v1 = parse_from_line(l1)
        target2, source2, v2 = parse_from_line(l2)

        if source1 == source2 and v1 == v2:
            create_identity(target1, target2)

        if v1 == -v2:
            if target1 == source2:
                create_identity(target2, source1)
            if target2 == source1:
                create_identity(target1, source2)


def find_same_betweens(lines: list[str]):
    for l1, l2 in combinations(lines, 2):
        target1, _, _, ref11, _, ref12 = l1.split()
        target2, _, _, ref21, _, ref22 = l2.split()

        if ref11 == ref21 and ref12 == ref22:
            create_identity(target1, target2)

# def find_colinear_betweens(lines: list[str]):
#     for l1, l2 in combinations(lines, 2):
#         target1, _, _, ref11, _, ref12 = l1.split()
#         target2, _, _, ref21, _, ref22 = l2.split()

#         if target1 == ref21 and target2 == ref12:
#             create_collinearity(ref11, ref21, ref12, ref22)
#         if target2 == ref11 and target1 == ref22:
#             create_collinearity(ref21, ref11, ref22, ref21)

#         ref21, ref22 = ref22, ref21

#         if target1 == ref21 and target2 == ref12:
#             create_collinearity(ref11, ref21, ref12, ref22)
#         if target2 == ref11 and target1 == ref22:
#             create_collinearity(ref21, ref11, ref22, ref21)



def all_has_coord(l: set[str]) -> bool:
    return all(n in coords for n in l)


def iter():
    for name in deps.keys():
        if name in coords:
            continue
        for idx, dep_list in enumerate(deps[name]):
            if all_has_coord(dep_list):
                op = ops[name][idx]
                coords[name] = op()


def part1(lines: list[str]):

    raise NotImplementedError


def part2(lines: list[str]):


    [parse(l) for l in lines]
    find_same_froms([l for l in lines if l.split()[3] == "from"])
    find_same_betweens([l for l in lines if l.split()[2] == "between"])
    # find_colinear_betweens([l for l in lines if l.split()[2] == "between"])

    # print(deps)
    l = 1
    while l < len(coords):
        l = len(coords)
        print(l)
        # print(coords)
        iter()

    print(l)
    print(coords["X"] if "X" in coords else "soooorrrry")

    # print(len(coords))
    # iter()
    # print(len(coords))
    raise NotImplementedError
