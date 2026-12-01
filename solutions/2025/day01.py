"""Advent of Code 2025 - Day 1"""


def parse(lines: list[str]):
    """Turn 'L68' / 'R48' into signed steps: -68, +48 (blank lines skipped)."""
    for line in lines:
        line = line.strip()
        if line:
            direction = 1 if line[0] == "R" else -1
            yield direction * int(line[1:])


def part1(lines: list[str]):
    """Count how often the dial *rests* on 0 after a rotation."""
    pos = 50
    count = 0
    for step in parse(lines):
        pos = (pos + step) % 100  # % 100 wraps around the circular dial
        if pos == 0:
            count += 1
    return count


def part2(lines: list[str]):
    """Count how often *any click* lands on 0, including mid-rotation.

    Simplest idea: don't do clever math, just turn the dial one click at a
    time. The input is only a few thousand rotations, so this is fast enough.
    """
    pos = 50
    count = 0
    for step in parse(lines):
        direction = 1 if step > 0 else -1
        for _ in range(abs(step)):
            pos = (pos + direction) % 100
            if pos == 0:
                count += 1
    return count
