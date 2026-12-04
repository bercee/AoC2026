"""Advent of Code 2026 - Day 4"""
from utils import blocks, grid, ints  # noqa: F401  (handy helpers, delete what you don't need)

def split_to_chucks(s, l):
    chunks, chunk_size = len(s), l
    return [ s[i:i+chunk_size] for i in range(0, chunks, chunk_size) ]


def find_shortest_instr(s: str) -> tuple[int, str]:
    for i in range(1, len(s)+1):
        times = (len(s) // i) + 1
        test = (s[:i]*times)[:len(s)]
        if test == s:
            return i, test
    return len(s), s

def find_shortest_instr2(s: str):
    for i in range(1, len(s)+1):
        chunks = split_to_chucks(s, i)
        good = True
        # print(chunks)
        for pos in range(i):
            col = ""
            for c in chunks:
                col += c[pos] if len(c) > pos else "?"
            # print(col)
            filtered = [cc for cc in col if cc != "?"]
            if len(filtered) == 0:
                # print(chunks)
                continue
            pivot = filtered[0]
            if not all(cc == pivot or cc == "?" for cc in col):
                # print(chunks)
                # return i, chunks[0]
                good = False
                break
        if good:
            # return i, chunks[0]
            return i
    # return len(s), s
    return len(s)
        
            


        

def part1(lines: list[str]):
    print(lines[2], find_shortest_instr2(lines[2]))
    # print(split_to_chucks(lines[0], 3))
    # for l in lines:
        # print(l, find_shortest_instr2(l))
    return sum(find_shortest_instr2(l) for l in lines)
    raise NotImplementedError


def part2(lines: list[str]):
    l = "".join(lines)
    return find_shortest_instr2(l)
    raise NotImplementedError
