"""Advent of Code 2026 - Day 7"""

from collections import defaultdict
from itertools import combinations, product

from utils import blocks, grid, ints
from utils.vectors import (
    Vec2,
)  # noqa: F401  (handy helpers, delete what you don't need)

# coords_exact: dict[str, Vec2] = {}
# coords_from: dict[str, tuple[str, Vec2]] = {}
# coords_between: dict[str, tuple[str, str]] = {}

coords_exact: dict[str, Vec2] = {}
coords_from: dict[str, list[tuple[str, Vec2]]] = defaultdict(list)
coords_between: dict[str, list[tuple[str, str]]] = defaultdict(list)
identicals: dict[str, list[str]] = defaultdict(list)

all_objects: set[str] = set()

visited: set[str] = set()


def is_identical_from(ref1: tuple[str, Vec2], ref2: tuple[str, Vec2]) -> bool:
    (
        n1,
        v1,
    ) = ref1
    n2, v2 = ref2
    return n1 == n2 and v1 == v2


def is_identical_between(ref1: tuple[str, str], ref2: tuple[str, str]) -> bool:
    r1n1, r1n2 = ref1
    r2n1, r2n2 = ref2
    return (r1n1 == r2n1 and r1n2 == r2n2) or (r1n2 == r2n1 and r1n1 == r2n2)

def has_identical_from(l1: list[tuple[str, Vec2]], l2: list[tuple[str, Vec2]]) -> bool:
    return any(is_identical_from(ref1, ref2) for ref1, ref2 in product(l1, l2))

def has_identical_between(l1: list[tuple[str, str]], l2: list[tuple[str, str]]) -> bool:
    return any(is_identical_between(ref1, ref2) for ref1, ref2 in product(l1, l2))
        


def find_identicals():
    for name in coords_from.keys():
        for ref in coords_from.keys():
            if name == ref:
                continue
            if has_identical_from(coords_from[name], coords_from[ref]):
                identicals[name].append(ref)
    for name in coords_between.keys():
        for ref in coords_between.keys():
            if name == ref:
                continue
            if has_identical_between(coords_between[name], coords_between[ref]):
                identicals[name].append(ref)

    assert "TGKW" in identicals["CD"]


def parse(l: str):
    global coords_exact, coords_from, coords_between, all_objects

    dat = l.split()
    if len(dat) == 4:
        coords = [int(s) for s in dat[3].split(",")]
        v = Vec2(*coords)
        coords_exact[dat[0]] = v
        all_objects.add(dat[0])
    if dat[2] == "between":
        coords_between[dat[0]].append((dat[3], dat[5]))
        all_objects.add(dat[0])
        all_objects.add(dat[3])
        all_objects.add(dat[5])
    if dat[3] == "from":
        v = Vec2(*[int(s) for s in dat[2].split(",")])
        coords_from[dat[0]].append((dat[4], v))
        all_objects.add(dat[0])
        all_objects.add(dat[4])



def find_obj(name: str) -> tuple[Vec2, bool]:
    global visited
    if name in visited:
        return Vec2(0,0), False
    visited.add(name)
    print(f"searching for {name}...")
    if name == "PVDV":
        pass
    if name in coords_exact.keys():
        return (coords_exact[name], True)
    elif name in coords_from.keys():
        refs = coords_from[name]
        for ref, v in refs:
            v_orig = Vec2(0, 0)

            if ref in coords_exact.keys():
                v_orig = coords_exact[ref]
            else:
                v_orig, found = find_obj(ref)
                if not found:
                    continue

            v_new = v_orig + v
            del coords_from[name]
            coords_exact[name] = v_new
            return v_new, True

    elif name in coords_between.keys():
        refs = coords_between[name]

        # ref1, ref2 = coords_between[name]
        for ref1, ref2 in refs:
            v1, found1 = find_obj(ref1)
            v2, found2 = find_obj(ref2)

            if not found1 or not found2:
                continue

            coords_exact[ref1] = v1
            coords_exact[ref2] = v2
            del coords_between[name]
            x, y = v1 + v2
            assert x % 2 == 0
            assert y % 2 == 0
            v = Vec2(x // 2, y // 2)
            coords_exact[name] = v
            return (v, True)
        

    if name in identicals.keys():
        for identical in identicals[name]:
            if identical in visited:
                continue
            v, found = find_obj(identical)
            if found:
                coords_exact[name] = v    
    
    # visited.remove(name)
    return (Vec2(0, 0), False)


def part1(lines: list[str]):
    [parse(l) for l in lines]



    # starts = [l.split()[0] for l in lines]
    # starst_set = set(starts)
    # print(len(starts) - len(starst_set))
    # assert len(starts) == len(starst_set)

    print(coords_from)
    print(coords_exact)
    print(coords_between)
    # print(len(all_objects))
    # assert len(lines) == len(coords_from) + len(coords_between) + len(coords_exact)
    # print(find_obj("SHOVEL"))
    res, found = find_obj("SHOVEL")
    if not found:
        print(f"i have an issue")
    return f"{res.x},{res.y}"
    raise NotImplementedError


def part2(lines: list[str]):
    global visited
    [parse(l) for l in lines]
    find_identicals()
    print(identicals)

    target = "X"

    res, found = find_obj(target)
    print(f"{len(coords_exact)} {len(coords_from)} {len(coords_between)}")
    # visited = set()

    res, found = find_obj(target)
    print(f"{len(coords_exact)} {len(coords_from)} {len(coords_between)}")
    # visited = set()

    res, found = find_obj(target)
    print(f"{len(coords_exact)} {len(coords_from)} {len(coords_between)}")
    # visited = set()


    # while not found:
    #     res, found = find_obj(target)
    #     print(f"{len(coords_exact)} {len(coords_from)} {len(coords_between)}")

    if not found:
        print(f"i have an issue")
    else:
        return f"{res.x},{res.y}"
    raise NotImplementedError
