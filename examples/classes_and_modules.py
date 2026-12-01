"""Classes, dunder methods, dataclasses, enums, context managers, modules and __name__."""
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum

from examples import run_demos, show


class Vec:
    """A tiny 2D vector showing the common dunder ("magic") methods."""

    def __init__(self, x: int, y: int):  # the constructor; `self` is the explicit `this`
        self.x = x
        self.y = y
        self._cache = None  # a leading underscore means "private by convention"

    def __repr__(self) -> str:  # what you see in debuggers, show() and the REPL
        return f"Vec({self.x}, {self.y})"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Vec) and (self.x, self.y) == (other.x, other.y)

    def __hash__(self) -> int:  # define together with __eq__ to use instances in sets / as dict keys
        return hash((self.x, self.y))

    def __add__(self, other: "Vec") -> "Vec":  # makes `a + b` work
        return Vec(self.x + other.x, self.y + other.y)

    def __iter__(self):  # makes unpacking and list(v) work
        yield self.x
        yield self.y

    def __len__(self) -> int:
        return 2

    def __bool__(self) -> bool:  # truthiness: the zero vector is falsy
        return bool(self.x or self.y)

    def manhattan(self) -> int:  # an ordinary method
        return abs(self.x) + abs(self.y)


def demo_classes_and_dunder_methods():
    """__init__, __repr__, __eq__, __hash__, __add__, __iter__, __len__, __bool__"""
    a, b = Vec(1, 2), Vec(3, 4)
    assert a + b == Vec(4, 6)
    assert repr(a) == "Vec(1, 2)"
    x, y = a  # unpacking uses __iter__
    assert (x, y) == (1, 2) and list(a) == [1, 2] and len(a) == 2
    assert {Vec(1, 1): "found"}[Vec(1, 1)] == "found"  # equal vectors hash the same
    assert len({Vec(0, 0), Vec(0, 0)}) == 1
    assert not Vec(0, 0) and Vec(0, 1)
    assert Vec(-3, 4).manhattan() == 7
    assert a._cache is None  # "private" is only a convention: Python does not stop you
    show("a + b", a + b)


class Shape:
    sides = 0  # a class attribute: shared by every instance

    def __init__(self, name: str):
        self.name = name  # an instance attribute: one per object

    def describe(self) -> str:
        return f"{self.name} with {self.sides} sides"

    @classmethod
    def unnamed(cls):  # receives the class, not an instance; often used as an alternative constructor
        return cls("unnamed")

    @staticmethod
    def is_valid_side_count(n: int) -> bool:  # receives neither: just a function living in the class
        return n >= 3


class Square(Shape):  # inheritance: class Child(Parent)
    sides = 4

    def __init__(self, size: int):
        super().__init__("square")  # call the parent's constructor
        self.size = size

    @property
    def area(self) -> int:  # accessed as square.area, without parentheses
        return self.size**2

    def describe(self) -> str:  # override
        return super().describe() + f" of size {self.size}"


def demo_inheritance_and_properties():
    """Inheritance, super(), class vs instance attributes, @property, @classmethod, @staticmethod"""
    s = Square(3)
    assert s.describe() == "square with 4 sides of size 3"
    assert s.area == 9
    assert isinstance(s, Shape) and issubclass(Square, Shape)
    assert Shape.unnamed().name == "unnamed"
    assert type(Shape.unnamed()) is Shape and Square.unnamed.__self__ is Square  # cls is whichever class you call it on
    assert Shape.is_valid_side_count(3) and not Shape.is_valid_side_count(2)
    assert Shape.sides == 0 and Square.sides == 4  # class attributes, looked up on the class
    # Python has no method overloading: use default arguments (or match) instead.


@dataclass
class Particle:
    """@dataclass writes __init__, __repr__ and __eq__ for you from the annotated fields."""

    x: int
    y: int
    tags: list[str] = field(default_factory=list)  # mutable defaults need default_factory
    mass: float = 1.0


@dataclass(frozen=True, order=True)  # frozen: immutable and hashable; order: <, > compare field by field
class Version:
    major: int
    minor: int = 0


def demo_dataclasses_and_enums():
    """dataclass, frozen/order options, Enum"""
    p = Particle(1, 2)
    assert p == Particle(1, 2) and p.tags == [] and p.mass == 1.0
    assert repr(p) == "Particle(x=1, y=2, tags=[], mass=1.0)"
    p.tags.append("hot")
    assert Particle(1, 2).tags == []  # each instance gets its own list

    assert Version(1, 2) < Version(1, 10) and sorted([Version(2), Version(1, 5)])[0] == Version(1, 5)
    try:
        Version(1).major = 5  # type: ignore  (frozen)
    except AttributeError as e:
        show("assigning to a frozen dataclass", type(e).__name__)

    class Color(Enum):
        RED = 1
        GREEN = 2

    assert Color.RED.value == 1 and Color(2) is Color.GREEN and Color["RED"] is Color.RED
    assert [c.name for c in Color] == ["RED", "GREEN"]


class Timer:
    """A context manager written as a class: __enter__ and __exit__."""

    def __init__(self, log: list[str]):
        self.log = log

    def __enter__(self):
        self.log.append("enter")
        return self  # the value bound by `with ... as t`

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.log.append("exit")
        return False  # False: do not swallow exceptions


def demo_context_managers():
    """with-statements: a class with __enter__/__exit__, or @contextmanager"""
    log: list[str] = []
    with Timer(log) as t:
        assert t.log is log
    assert log == ["enter", "exit"]

    try:
        with Timer(log):
            raise ValueError("boom")
    except ValueError:
        pass
    assert log[-1] == "exit"  # cleanup ran even though an exception happened

    @contextmanager
    def tag(name: str):  # the generator-based shortcut
        log.append(f"open {name}")
        try:
            yield name  # the body of the `with` runs here
        finally:
            log.append(f"close {name}")

    with tag("div") as name:
        assert name == "div"
    assert log[-2:] == ["open div", "close div"]


def demo_modules_and_name():
    """Modules, packages, imports and the __name__ == "__main__" guard"""
    import math  # a whole module
    from pathlib import Path  # one name from a module
    from aoc import utils as aoc_utils  # your own package, with an alias

    assert math.sqrt(16) == 4 and Path("a") / "b" == Path("a/b")
    assert aoc_utils.ints("x=3, y=-4") == [3, -4]
    # Run via `python3 -m examples` the name is "examples.classes_and_modules";
    # run directly via `python3 -m examples.classes_and_modules` it is "__main__".
    assert __name__ in ("examples.classes_and_modules", "__main__")
    show("__name__", __name__)
    assert __doc__ is not None and __doc__.startswith("Classes")  # the module docstring
    # The guard at the bottom of this file means: only call main() when run as a script,
    # not when another module imports this one.


def demo_type_hints():
    """Annotations: unions, optionals, generics. Documentation and editor help only"""

    def first_or_none(items: list[int]) -> int | None:  # `int | None` replaces Optional[int]
        return items[0] if items else None

    def total(values: list[int | float], *, start: float = 0) -> float:
        return start + sum(values)

    ages: dict[str, int] = {"ann": 3}  # variable annotation
    maybe: str | None = None
    assert first_or_none([]) is None and first_or_none([5]) == 5
    assert total([1, 2.5]) == 3.5 and ages["ann"] == 3 and maybe is None
    # `list[int]` is not checked at runtime; Pylance / mypy / pyright check it in the editor.


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
