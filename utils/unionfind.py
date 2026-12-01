"""Union-Find (disjoint set union) for "who is connected to whom" puzzles.

Items are the integers ``0..n-1``. Every item starts in its own group;
``union`` merges two groups, ``find`` returns a group's representative (root).
Both are effectively O(1) thanks to path compression and union by size.
"""
from __future__ import annotations


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))  # everyone is their own root
        self.size = [1] * n           # group size, valid at roots only
        self.groups = n               # current number of groups

    def find(self, x: int) -> int:
        """Return the root of x's group."""
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]  # path halving
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        """Merge the groups of a and b. Return True if they were separate."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.groups -= 1
        return True

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, x: int) -> int:
        """Size of the group containing x."""
        return self.size[self.find(x)]

    def group_sizes(self) -> list[int]:
        """Sizes of all groups, largest first."""
        roots = (i for i in range(len(self.parent)) if self.find(i) == i)
        return sorted((self.size[r] for r in roots), reverse=True)
