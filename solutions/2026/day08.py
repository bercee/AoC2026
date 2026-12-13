"""Advent of Code 2026 - Day 8"""

import math

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


def algo(seed, max) -> str:
    pwd = seed
    count = 0
    while True:
        chunk = pwd[count : 2 * count + 1]
        chunk = chunk[::-1]
        pwd += chunk
        # print(pwd)
        count += 1
        # print(count, len(pwd))
        # break
        if len(pwd) > max:
            return pwd


def part1(lines: list[str]):
    seed = lines[0].split()[1]
    start = int(lines[1].split()[2])
    length = int(lines[2].split()[2])

    return algo(seed, start + length)[start - 1 : start + length - 1]
    while True:
        chunk = pwd[count : 2 * count + 1]
        chunk = chunk[::-1]
        pwd += chunk
        # print(pwd)
        count += 1
        # print(count, len(pwd))
        # break
        if len(pwd) > start + length:
            break

    return pwd[start - 1 : start + length - 1]


def find_stepnum(length: int, init_length: int) -> int:
    candidate = int((math.sqrt(1 + 8*(length - init_length)) - 1) / 2)
    control = find_length(candidate, init_length)
    if control < length:
        return candidate + 1
    else:
        return candidate


def find_length(steps: int, init_length: int) -> int:
    return init_length + steps * (steps + 1) // 2

def get_char_at(pos: int, init_length: int) -> str:

    stepnum = find_stepnum(pos, init_length)
    dif = stepnum - pos
    return get_char_at(stepnum + dif, init_length)


def part2(lines: list[str]):


    seed = lines[0].split()[1]
    start = int(lines[1].split()[2])
    length = int(lines[2].split()[2])
    init_length = len(seed)

    def find_stepnum(length: int) -> int:
        candidate = int((math.sqrt(1 + 8*(length - init_length)) - 1) / 2)
        control = find_length(candidate)
        if control < length:
            return candidate + 1
        else:
            return candidate


    def find_length(steps: int) -> int:
        return init_length + steps * (steps + 1) // 2

    def get_char_at(pos: int) -> str:
        # print(pos)
        if pos <= len(seed):
            return seed[pos-1]
        
        stepnum = find_stepnum(pos)
        dif = find_length(stepnum) - pos
        return get_char_at(stepnum + dif)


    for step in range(10):
        print(f"step={step}, len={find_length(step)}")

    random_lengths = [11,12,15,41,45,50,51]

    for rl in random_lengths:
        print(f"length: {rl}, step: {find_stepnum(rl)}")
    
    print(get_char_at(49))

    extension = 100000000000000
    start_e  = start + extension
    end = start_e + length

    res = ""
    for i in range(start_e, end):
        print(f"i: {i}")
        res += get_char_at(i)

    return res
    raise NotImplementedError
