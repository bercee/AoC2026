"""Immutable 2D and 3D integer vectors for grid / coordinate puzzles.

Both classes are frozen dataclasses: hashable (usable in sets and as dict keys),
iterable (``x, y = v``), and support ``+``, ``-``, unary ``-`` and scalar ``*``.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True, slots=True, order=True)
class Vec2:
    x: int
    y: int

    # --- construction ---
    @classmethod
    def parse(cls, text: str) -> Vec2:
        """'3,-4' (or '3, -4') -> Vec2(3, -4)."""
        x, y = (int(p) for p in text.split(","))
        return cls(x, y)

    # --- arithmetic ---
    def __add__(self, o: Vec2) -> Vec2:
        return Vec2(self.x + o.x, self.y + o.y)

    def __sub__(self, o: Vec2) -> Vec2:
        return Vec2(self.x - o.x, self.y - o.y)

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

    def __mul__(self, k: int) -> Vec2:
        return Vec2(self.x * k, self.y * k)

    __rmul__ = __mul__

    def __iter__(self) -> Iterator[int]:
        yield self.x
        yield self.y

    def __bool__(self) -> bool:
        return bool(self.x or self.y)

    # --- measures ---
    def dot(self, o: Vec2) -> int:
        return self.x * o.x + self.y * o.y

    def cross(self, o: Vec2) -> int:
        """z-component of the 3D cross product (twice the signed triangle area)."""
        return self.x * o.y - self.y * o.x

    def manhattan(self, o: Vec2 | None = None) -> int:
        """Manhattan length, or distance to ``o``."""
        d = self - o if o is not None else self
        return abs(d.x) + abs(d.y)

    def chebyshev(self, o: Vec2 | None = None) -> int:
        d = self - o if o is not None else self
        return max(abs(d.x), abs(d.y))

    def sq_dist(self, o: Vec2 | None = None) -> float:
        d = self - o if o is not None else self
        return float(d.dot(d))

    # --- grid helpers ---
    def rot_cw(self) -> Vec2:
        """Rotate 90 degrees clockwise in screen coordinates (y grows downwards)."""
        return Vec2(-self.y, self.x)

    def rot_ccw(self) -> Vec2:
        return Vec2(self.y, -self.x)

    def neighbors4(self) -> list[Vec2]:
        return [self + d for d in DIRS4]

    def neighbors8(self) -> list[Vec2]:
        return [self + d for d in DIRS8]

    def in_bounds(self, width: int, height: int) -> bool:
        return 0 <= self.x < width and 0 <= self.y < height


@dataclass(frozen=True, slots=True, order=True)
class Vec3:
    x: int
    y: int
    z: int

    @classmethod
    def parse(cls, text: str) -> Vec3:
        """'1,2,-3' (or '1, 2, -3') -> Vec3(1, 2, -3)."""
        x, y, z = (int(p) for p in text.split(","))
        return cls(x, y, z)

    def __add__(self, o: Vec3) -> Vec3:
        return Vec3(self.x + o.x, self.y + o.y, self.z + o.z)

    def __sub__(self, o: Vec3) -> Vec3:
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def __neg__(self) -> Vec3:
        return Vec3(-self.x, -self.y, -self.z)

    def __mul__(self, k: int) -> Vec3:
        return Vec3(self.x * k, self.y * k, self.z * k)

    __rmul__ = __mul__

    def __iter__(self) -> Iterator[int]:
        yield self.x
        yield self.y
        yield self.z

    def __bool__(self) -> bool:
        return bool(self.x or self.y or self.z)

    def dot(self, o: Vec3) -> int:
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o: Vec3) -> Vec3:
        return Vec3(
            self.y * o.z - self.z * o.y,
            self.z * o.x - self.x * o.z,
            self.x * o.y - self.y * o.x,
        )

    def manhattan(self, o: Vec3 | None = None) -> int:
        d = self - o if o is not None else self
        return abs(d.x) + abs(d.y) + abs(d.z)

    def chebyshev(self, o: Vec3 | None = None) -> int:
        d = self - o if o is not None else self
        return max(abs(d.x), abs(d.y), abs(d.z))

    def sq_dist(self, o: Vec3 | None = None) -> float:
        """Squared Euclidean length / distance, as a float."""
        d = self - o if o is not None else self
        return float(d.dot(d))

    def neighbors6(self) -> list[Vec3]:
        return [self + d for d in DIRS6]

    def neighbors26(self) -> list[Vec3]:
        return [self + d for d in DIRS26]


# Direction tables. Vec2 uses screen coordinates: y grows downwards, so "up" is y - 1.
UP, RIGHT, DOWN, LEFT = Vec2(0, -1), Vec2(1, 0), Vec2(0, 1), Vec2(-1, 0)
DIRS4: list[Vec2] = [UP, RIGHT, DOWN, LEFT]
DIRS8: list[Vec2] = DIRS4 + [Vec2(1, -1), Vec2(1, 1), Vec2(-1, 1), Vec2(-1, -1)]
DIRS6: list[Vec3] = [
    Vec3(1, 0, 0), Vec3(-1, 0, 0),
    Vec3(0, 1, 0), Vec3(0, -1, 0),
    Vec3(0, 0, 1), Vec3(0, 0, -1),
]
DIRS26: list[Vec3] = [Vec3(*d) for d in product((-1, 0, 1), repeat=3) if any(d)]
