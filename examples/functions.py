"""Functions: parameters, lambdas, closures, decorators, generators, functools."""
import math
from functools import cache, partial, reduce, wraps
from itertools import islice

from examples import run_demos, show


def demo_parameters():
    """Defaults, *args, **kwargs, keyword-only, positional-only, spreading"""

    def f(a, b=10, *args, key=None, **kwargs):
        return a, b, args, key, kwargs

    assert f(1) == (1, 10, (), None, {})
    assert f(1, 2, 3, 4, key="k", extra=True) == (1, 2, (3, 4), "k", {"extra": True})
    assert f(b=5, a=1) == (1, 5, (), None, {})  # arguments can be passed by name in any order

    def g(a, /, b, *, c):  # a: positional-only, b: either, c: keyword-only
        return a + b + c

    assert g(1, 2, c=3) == 6
    try:
        g(1, 2, 3)  # type: ignore
    except TypeError as e:
        show("g(1, 2, 3)", str(e))

    nums = [3, 9, 4]
    assert max(*nums) == max(nums) == 9  # * spreads a list into separate arguments
    options = {"key": "k"}
    assert f(1, **options)[3] == "k"  # ** spreads a dict into keyword arguments

    def minmax(values):
        return min(values), max(values)  # "returning several values" is returning a tuple

    low, high = minmax([5, 2, 8])
    assert (low, high) == (2, 8)


def demo_mutable_default_trap():
    """Never use a mutable default argument"""

    def bad(x, acc=[]):  # the list is created ONCE, when the def runs
        acc.append(x)
        return acc

    assert bad(1) == [1]
    assert bad(2) == [1, 2]  # surprise: state leaked between calls

    def good(x, acc=None):
        if acc is None:
            acc = []
        acc.append(x)
        return acc

    assert good(1) == [1]
    assert good(2) == [2]


def demo_annotations_are_not_enforced():
    """Type annotations are documentation; Python itself does not check them"""

    def half(n: int) -> int:
        return n / 2  # type: ignore  (a type checker flags this; the interpreter does not)

    assert half(5) == 2.5  # runs fine despite "-> int"
    assert half.__annotations__ == {"n": int, "return": int}


def demo_first_class_functions():
    """Functions are objects: lambdas, key=, map/filter, dispatch tables, closures"""
    words = ["pear", "fig", "banana", "kiwi"]
    assert sorted(words, key=lambda w: (len(w), w)) == ["fig", "kiwi", "pear", "banana"]
    scores = {"a": 3, "b": 9, "c": 5}
    assert max(scores, key=lambda k: scores[k]) == "b"  # key of the largest value
    assert list(map(str.upper, ["a", "b"])) == ["A", "B"]
    assert list(filter(lambda n: n > 1, [0, 1, 2, 3])) == [2, 3]

    ops = {"+": lambda a, b: a + b, "*": lambda a, b: a * b}  # dispatch table instead of if/elif
    assert ops["*"](3, 4) == 12

    def make_adder(n: int):
        def add(x: int) -> int:
            return x + n  # `add` remembers n: that is a closure

        return add

    add5 = make_adder(5)
    assert add5(10) == 15


def demo_decorators():
    """A decorator is a function that wraps another function"""
    calls: list[str] = []

    def logged(fn):
        @wraps(fn)  # keep the original name and docstring
        def wrapper(*args, **kwargs):
            calls.append(fn.__name__)
            return fn(*args, **kwargs)

        return wrapper

    @logged  # same as: add = logged(add)
    def add(a, b):
        return a + b

    assert add(1, 2) == 3 and add(3, 4) == 7
    assert calls == ["add", "add"] and add.__name__ == "add"


def demo_functools():
    """cache (memoisation), reduce, partial; math.prod"""

    @cache  # remembers results per argument: turns exponential recursion into linear
    def fib(n: int) -> int:
        return n if n < 2 else fib(n - 1) + fib(n - 2)

    assert fib(80) == 23416728348467685

    assert reduce(lambda a, b: a * b, range(1, 6)) == 120
    assert math.prod(range(1, 6)) == 120  # prefer the dedicated function when one exists
    from_binary = partial(int, base=2)  # pre-fill an argument
    assert from_binary("101") == 5


def demo_generators():
    """yield, lazy sequences, generator expressions, yield from"""

    def countdown(n: int):
        while n > 0:
            yield n  # pauses here and hands a value out; resumes on the next request
            n -= 1

    assert list(countdown(3)) == [3, 2, 1]

    it = countdown(2)
    assert next(it) == 2 and next(it) == 1 and next(it, "done") == "done"  # next(it, default) never raises

    def fibonacci():
        a, b = 0, 1
        while True:  # infinite, but lazy: it only computes what you ask for
            yield a
            a, b = b, a + b

    assert list(islice(fibonacci(), 8)) == [0, 1, 1, 2, 3, 5, 8, 13]

    def flatten(nested):
        for sub in nested:
            yield from sub  # delegate to another iterable

    assert list(flatten([[1, 2], [3]])) == [1, 2, 3]

    gen = (n * n for n in range(3))
    assert list(gen) == [0, 1, 4]
    assert list(gen) == []  # a generator is single-use

    # The same idea powers utils/__init__.py: neighbours() is a generator.


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
