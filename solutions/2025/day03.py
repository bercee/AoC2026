"""Advent of Code 2025 - Day 3"""

from utils import (
    blocks,
    grid,
    ints,
)  # noqa: F401  (handy helpers, delete what you don't need)


def max_in_bank(part: str) -> int:
    return max(map(int, part))


def largest(bank: str) -> int:
    x1 = max_in_bank(bank[:-1])
    x1_idx = bank.find(str(x1))
    rest = bank[x1_idx + 1 :]
    x2 = max_in_bank(rest)

    return int(f"{x1}{x2}")


def largest2(bank: str) -> int:
    N = 12
    chunk = bank
    result = ""
    for i in range(N):
        max_volt = max_in_bank(chunk[: len(chunk) - (N - i - 1)])
        result = result + str(max_volt)
        max_idx = chunk.find(str(max_volt))
        chunk = chunk[max_idx + 1 :]
    return int(result)    


def part1(lines: list[str]):
    return sum(map(largest, lines))


def part2(lines: list[str]):
    return sum(map(largest2, lines))
