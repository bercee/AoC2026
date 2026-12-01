"""Graph and grid search: BFS, DFS, Dijkstra, flood fill, memoised DP.

These pull together deque, defaultdict, heapq, functools.cache, zip and the utils helpers.
"""
import heapq
from collections import defaultdict, deque
from functools import cache

from utils import DIRS8, find_all, grid, neighbours
from examples import run_demos, show

EDGES = ["a-b", "b-c", "c-d", "a-e", "e-d", "x-y"]  # two separate components: {a..e} and {x, y}


def build_graph(edges: list[str]) -> dict[str, set[str]]:
    adj: defaultdict[str, set[str]] = defaultdict(set)
    for line in edges:
        left, right = line.split("-")
        adj[left].add(right)
        adj[right].add(left)
    return adj


def demo_bfs_on_a_graph():
    """BFS: shortest number of steps in an unweighted graph"""
    adj = build_graph(EDGES)

    def distance(start: str, goal: str):
        queue = deque([(start, 0)])
        seen = {start}  # without this set, cycles would loop forever
        while queue:
            node, dist = queue.popleft()  # FIFO: nodes come out in rings of increasing distance
            if node == goal:
                return dist
            for neighbour in adj[node]:  # <- `neighbour` is just a loop variable
                if neighbour not in seen:
                    seen.add(neighbour)
                    queue.append((neighbour, dist + 1))
        return None  # unreachable

    assert distance("a", "d") == 2  # a-e-d
    assert distance("a", "a") == 0
    assert distance("a", "y") is None  # different component
    show("a -> d", distance("a", "d"))


def demo_connected_components_and_dfs():
    """DFS with a stack: the same loop, popping from the other end"""
    adj = build_graph(EDGES)
    seen: set[str] = set()
    components = []
    for start in sorted(adj):
        if start in seen:
            continue
        stack, component = [start], set()
        while stack:
            node = stack.pop()  # LIFO: pop() instead of popleft() turns BFS into DFS
            if node in component:
                continue
            component.add(node)
            stack.extend(adj[node] - component)
        seen |= component
        components.append(component)
    assert components == [{"a", "b", "c", "d", "e"}, {"x", "y"}]


MAZE = [
    "S..#",
    ".#..",
    "...E",
]


def demo_bfs_on_a_grid():
    """BFS on a grid using utils.grid, find_all and neighbours"""
    g = grid(MAZE)
    (start,) = find_all(g, "S")  # a one-item list unpacked into a name
    (goal,) = find_all(g, "E")

    queue = deque([(start, 0)])
    seen = {start}
    result = None
    while queue:
        (r, c), dist = queue.popleft()
        if (r, c) == goal:
            result = dist
            break
        for nr, nc in neighbours(g, r, c):  # only in-bounds cells are yielded
            if g[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append(((nr, nc), dist + 1))
    assert result == 5  # equals the Manhattan distance 2 + 3: the wall is not in the way
    show("shortest path S -> E", result)


def demo_flood_fill():
    """Counting regions of a grid, with 8-direction neighbours"""
    g = grid(["##..#", "#...#", "..#.."])
    seen: set[tuple[int, int]] = set()
    regions = 0
    for start in find_all(g, "#"):
        if start in seen:
            continue
        regions += 1  # a new, unvisited '#' means a new region
        stack = [start]
        while stack:
            r, c = stack.pop()
            if (r, c) in seen:
                continue
            seen.add((r, c))
            stack.extend((nr, nc) for nr, nc in neighbours(g, r, c, DIRS8) if g[nr][nc] == "#")
    assert regions == 3  # top-left group, right-hand group, and the lone '#' at the bottom


def demo_dijkstra():
    """Dijkstra with heapq: shortest path in a weighted graph"""
    graph = {"A": {"B": 1, "C": 4}, "B": {"C": 2, "D": 5}, "C": {"D": 1}, "D": {}}
    best = {"A": 0}
    heap = [(0, "A")]  # (cost so far, node): the heap pops the cheapest first
    while heap:
        cost, node = heapq.heappop(heap)
        if cost > best.get(node, float("inf")):
            continue  # a stale heap entry: we already found something cheaper
        for nxt, weight in graph[node].items():
            new_cost = cost + weight
            if new_cost < best.get(nxt, float("inf")):
                best[nxt] = new_cost
                heapq.heappush(heap, (new_cost, nxt))
    assert best == {"A": 0, "B": 1, "C": 3, "D": 4}  # A-B-C-D = 1 + 2 + 1


def demo_memoised_dp():
    """@cache turns recursion into dynamic programming"""

    @cache
    def paths(r: int, c: int) -> int:
        """Routes from the top-left to (r, c) moving only right or down."""
        if r == 0 or c == 0:
            return 1
        return paths(r - 1, c) + paths(r, c - 1)

    assert paths(2, 2) == 6  # C(4, 2)
    assert paths(16, 16) == 601080390  # far too slow without the cache
    # Arguments must be hashable: use tuples, not lists, for cached parameters.


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
