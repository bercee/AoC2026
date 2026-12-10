"""Advent of Code 2026 - Day 10"""

from collections import deque
import heapq
from math import prod

from utils import (
    DIRS4,
    blocks,
    grid,
    in_bounds,
    ints,
    neighbours,
)  # noqa: F401  (handy helpers, delete what you don't need)
import networkx as nx

from utils.vectors import Vec2


def create_graph(grid: list[str]) -> nx.Graph:
    g = nx.Graph()
    for i, l in enumerate(grid):
        for j, c in enumerate(l):
            if c == "#":
                continue
            v = Vec2(i, j)
            [
                g.add_edge(v, Vec2(x, y))
                for x, y in neighbours(grid, i, j)
                if char_at_map(grid, x, y) == "."
            ]
    return g


def dfs(
    grid: list[str], g: nx.Graph, visited: set[Vec2], path: list[Vec2]
) -> list[Vec2]:
    last = path[-1]
    if char_at_map(grid, *last) == "S":
        return path

    for n in g.neighbors(last):
        if n in visited:
            continue
        visited.add(n)
        path.append(n)
        if result := dfs(grid, g, visited, path):
            return result
        path.pop()
    return []


def char_at_map(grid: list[str], i: int, j: int) -> str:
    return grid[i][j] if in_bounds(grid, i, j) else ""


def get_all_chars_in(grid: list[str], g: nx.Graph, target: str) -> list[Vec2]:
    return [
        Vec2(i, j) for i, l in enumerate(grid) for j, c in enumerate(l) if c == target
    ]


def process_map(grid: list[str]):
    g = create_graph(grid)
    robots = get_all_chars_in(grid, g, "@")
    return sum([len(dfs(grid, g, {r}, [r])) - 1 for r in robots])


DIRS4_V = [Vec2(*d) for d in DIRS4]


def robot_pos_hash(robots: list[Vec2]) -> str:
    return "".join([str(r) for r in robots])


def a_star(
    grid: list[str], g: nx.Graph, start_state: list[Vec2], dists: dict[Vec2, int], ends: list[Vec2]
) -> int:


    def heuristic(state: tuple[Vec2, ...]) -> int:
        return max(dists[v] for v in state)

        # {state: (g, h, f)}

    # open_list: dict[tuple[Vec2, ...], tuple[int, int, int]] = {
    #     tuple(start_state): (0, heuristic(tuple(start_state)), 0)
    # }
    # closed_list: dict[tuple[Vec2, ...], tuple[int, int, int]] = {}

                 # f, g, state
    open_list: list[tuple[int, int, tuple[Vec2, ...]]] = []
    closed_list = {tuple(start_state): 0}    

    heapq.heappush(open_list, (heuristic(tuple(start_state)), 0, tuple(start_state)))


    def get_smallest_from_open_list() -> tuple[int, int, tuple[Vec2, ...]]:
        return heapq.heappop(open_list)

    def is_solved(state: tuple[Vec2, ...]) -> bool:
        return all(state[i] == ends[i] for i in range(len(ends)))

    def gen_neighbor(d: Vec2, state: tuple[Vec2, ...]) -> tuple[Vec2, ...]:

        nexts = tuple(
            [
                (
                    r + d
                    if in_bounds(grid, *(r + d)) and char_at_map(grid, *(r + d)) != "#"
                    else r
                )
                for r in state
            ]
        )
        return nexts

    while len(open_list):
        f_current, g_current, current = get_smallest_from_open_list()

        if g_current > closed_list[current]:
            continue

        if is_solved(current):
            return g_current  



        # print(f"open list: {len(open_list)} closed list: {len(closed_list)}")
        for neighbor in [gen_neighbor(d, current) for d in DIRS4_V]:
            tentative_g = g_current + 1
            if tentative_g < closed_list.get(neighbor, 99999999):
                closed_list[neighbor] = tentative_g
                heapq.heappush(open_list, (tentative_g + heuristic(neighbor), tentative_g, neighbor))

    return -1


def bfs(
    grid: list[str], g: nx.Graph, start_state: list[Vec2], dists: dict[Vec2, float]
) -> int:
    visited: set[str] = set()
    queue = deque([(start_state, 0)])

    def generate_new_state(d: Vec2, state: list[Vec2]) -> tuple[list[Vec2], str]:

        nexts = [
            (
                r + d
                if in_bounds(grid, *(r + d)) and char_at_map(grid, *(r + d)) != "#"
                else r
            )
            for r in state
        ]
        hash = robot_pos_hash(nexts)
        return (nexts, hash)

    def is_solved(state: list[Vec2]) -> bool:
        return all(char_at_map(grid, *r) == "S" for r in state)

    while queue:
        state, steps = queue.popleft()
        # print(f"steps: {steps}")
        if is_solved(state):
            return steps
        nexts = [generate_new_state(d, state) for d in DIRS4_V]
        min(nexts, key=lambda x: 1)

        for d in DIRS4_V:
            next, hash = generate_new_state(d, state)
            if hash not in visited:
                visited.add(hash)
                queue.append((next, steps + 1))
                # print (f" queue len: {len(queue)}")
    return -1


def print_state(grid: list[str], robots: list[Vec2]):
    def find_char(i, j) -> str:
        if grid[i][j] == "#":
            return "#"
        elif Vec2(i, j) in robots:
            if grid[i][j] != "S":
                return "@"
            else:
                return "X"
        elif grid[i][j] == "S":
            return "S"
        return "."

    for i in range(len(grid)):
        s = ""
        for j in range(len(grid[0])):
            s += find_char(i, j)
        print(s)


def shortest_distances(grid: list[str], g: nx.Graph) -> dict[Vec2, int]:
    res: dict[Vec2, float] = {}
    [
        res.update(nx.single_source_dijkstra_path_length(g, n))
        for n in g.nodes()
        if char_at_map(grid, *n) != "#"
    ][0]

    return {k: int(v) for k, v in res.items()}


def process_map2(grid: list[str]) -> int:
    print("processing map...")
    g = create_graph(grid)
    dists = shortest_distances(grid, g)
    robots = get_all_chars_in(grid, g, "@")
    ends = [dfs(grid, g, {r}, [r])[-1] for r in robots]

    # return sum([len(dfs(grid, g, {r}, [r])) - 1 for r in robots])
    # res = bfs(grid, g, robots, dists)
    res = a_star(grid, g, robots, dists, ends)
    assert res != -1
    return res


def part1(lines: list[str]):
    maps = []
    curr = []
    for s in lines:
        if s == "":
            maps.append(curr)
            curr = []
        else:
            curr.append(s)
    maps.append(curr)

    # print(maps)

    return prod([process_map(m) for m in maps])


def part2(lines: list[str]):
    maps = []
    curr = []
    for s in lines:
        if s == "":
            maps.append(curr)
            curr = []
        else:
            curr.append(s)
    maps.append(curr)
    # print(process_map2(maps[2]))
    return prod([process_map2(m) for m in maps])
