"""Advent of Code 2026 - Day 3"""
from utils import blocks, grid, in_bounds, ints  # noqa: F401  (handy helpers, delete what you don't need)

def tree(g, id_r, id_c) -> bool: 
    return in_bounds(g, id_r, id_c) and g[id_r][id_c] == "#"

def square(g, id_r, id_c, a) -> bool: 
    # My original way of doing this was not quite 'pythonic'
    # return tree(g, id_r, id_c) and tree(g, id_r + a, id_c) and tree(g, id_r, id_c + a) and tree(g, id_r+ a, id_c + a) 
    return all(tree(g, id_r + dr, id_c + dc) for dr in (0, a) for dc in (0, a))



def square2(g, id_r, id_c, a, b) -> bool: 

    # now let's make this even more pythonic...

    # corners = [
    #     (id_r, id_c),
    #     (id_r + b, id_c + a),
    #     (id_r + b + a, id_c + a - b),
    #     (id_r + b + a - b, id_c + a - b - a)
    # ]

    # return all(tree(g, *p) for p in corners)

    offsets = [
        (0, 0),
        (b, a),
        (a, -b),
        (a+b, a-b)
    ]

    return all(tree(g, id_r + dr, id_c + dc) for dr, dc in offsets)



def part1(lines: list[str]):
    count = 0
    g = grid(lines)
    n = len(g)
    for id_r, r in enumerate(g):
        for id_c, c in enumerate(r):
            for i in range(1, n - max(id_c, id_r)):
                if square(g, id_r, id_c, i):
                    count += 1

    return count
                

def part2(lines: list[str]):
    count = 0
    g = grid(lines)
    # print(g)
    n = len(g)

    for id_r, r in enumerate(g):
        for id_c, c in enumerate(r):
            for i in range(1, n - max(id_c, id_r)):
                if square(g, id_r, id_c, i):
                    count += 1


    for id_r, r in enumerate(g):
        for id_c, c in enumerate(r):
            for a in range(1, n):
                for b in range(1, n):
                    if a == 0 and b == 0:
                        continue
                    # if c == "#":
                        # print (f"id_r, id_c: {id_r}, {id_c}, a, b: {a}, {b}")
                    if square2(g, id_r, id_c, a, b):
                        # print (id_r, id_c)
                        print(f"square! (id_r, id_c): ({id_r}, {id_c}), (a, b): ({a},{b})")
                        count += 1
    return count
