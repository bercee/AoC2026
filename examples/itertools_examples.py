"""The itertools module: lazy building blocks for loops."""
import itertools
import operator
from itertools import (
    accumulate,
    chain,
    combinations,
    combinations_with_replacement,
    compress,
    count,
    cycle,
    dropwhile,
    groupby,
    islice,
    pairwise,
    permutations,
    product,
    repeat,
    starmap,
    takewhile,
    tee,
    zip_longest,
)

from examples import run_demos, show

# Almost everything here returns a lazy ITERATOR, so the examples wrap results in list(...).


def demo_combinatorics():
    """product, permutations, combinations"""
    assert list(product([1, 2], "ab")) == [(1, "a"), (1, "b"), (2, "a"), (2, "b")]  # cartesian product
    assert len(list(product(range(2), repeat=3))) == 8  # all 3-bit patterns
    assert list(product(range(2), range(2))) == [(0, 0), (0, 1), (1, 0), (1, 1)]  # replaces a nested loop

    assert list(permutations("abc", 2)) == [
        ("a", "b"), ("a", "c"), ("b", "a"), ("b", "c"), ("c", "a"), ("c", "b")]  # ordered, no repeats
    assert len(list(permutations(range(4)))) == 24  # 4!

    assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]  # unordered pairs
    assert list(combinations_with_replacement("ab", 2)) == [("a", "a"), ("a", "b"), ("b", "b")]

    points = [(0, 0), (3, 4), (6, 8)]  # every unordered pair of points, once each
    distances = [abs(r1 - r2) + abs(c1 - c2) for (r1, c1), (r2, c2) in combinations(points, 2)]
    assert distances == [7, 14, 7]


def demo_joining_and_slicing():
    """chain, islice, compress"""
    assert list(chain([1, 2], [3], [4, 5])) == [1, 2, 3, 4, 5]
    assert list(chain.from_iterable([[1, 2], [3]])) == [1, 2, 3]  # flatten ONE level
    assert list(islice(count(), 5)) == [0, 1, 2, 3, 4]  # first 5 items of any iterator, even an infinite one
    assert list(islice("abcdefgh", 2, 8, 2)) == ["c", "e", "g"]  # like [2:8:2], but lazy
    assert list(compress("abcd", [1, 0, 1, 0])) == ["a", "c"]  # keep items whose selector is truthy


def demo_running_totals_and_pairs():
    """accumulate, pairwise, batched"""
    assert list(accumulate([1, 2, 3, 4])) == [1, 3, 6, 10]  # prefix sums
    assert list(accumulate([3, 1, 4, 1, 5], max)) == [3, 3, 4, 4, 5]  # running maximum
    assert list(accumulate([1, 2, 3], initial=100)) == [100, 101, 103, 106]
    assert list(accumulate([1, 2, 3, 4], operator.mul)) == [1, 2, 6, 24]  # running product

    assert list(pairwise([1, 2, 4, 7])) == [(1, 2), (2, 4), (4, 7)]  # 3.10+; replaces zip(xs, xs[1:])
    depths = [199, 200, 208, 210, 200, 207]
    assert sum(b > a for a, b in pairwise(depths)) == 4  # AoC 2021 day 1 in one line

    if hasattr(itertools, "batched"):  # Python 3.12+
        assert list(itertools.batched("abcdefg", 3)) == [("a", "b", "c"), ("d", "e", "f"), ("g",)]
    else:
        show("itertools.batched", "needs Python 3.12+")


def demo_infinite_iterators():
    """count, cycle, repeat: always combine with islice, zip or a break"""
    assert list(islice(count(10, 5), 3)) == [10, 15, 20]
    assert list(islice(cycle("ab"), 5)) == ["a", "b", "a", "b", "a"]
    assert list(repeat(0, 3)) == [0, 0, 0]
    for step, color in zip(range(4), cycle(["red", "green"])):  # zip stops when the finite one ends
        assert color == ("red" if step % 2 == 0 else "green")


def demo_conditional_taking():
    """takewhile, dropwhile"""
    assert list(takewhile(lambda n: n < 4, [1, 2, 5, 3])) == [1, 2]  # stops at the first failure
    assert list(dropwhile(lambda n: n < 4, [1, 2, 5, 3])) == [5, 3]  # skips while true, then keeps ALL the rest


def demo_groupby():
    """groupby groups only CONSECUTIVE equal keys"""
    runs = [(key, len(list(group))) for key, group in groupby("aaabbca")]
    assert runs == [("a", 3), ("b", 2), ("c", 1), ("a", 1)]  # the last 'a' is a separate group: run-length encoding

    words = ["pear", "fig", "kiwi", "plum", "banana"]
    by_length = {k: list(g) for k, g in groupby(sorted(words, key=len), key=len)}  # SORT by the same key first
    assert by_length == {3: ["fig"], 4: ["pear", "kiwi", "plum"], 6: ["banana"]}

    # Splitting input on blank lines (utils.blocks does the same job without groupby):
    lines = ["1", "2", "", "3", "", "4", "5"]
    chunks = [list(g) for blank, g in groupby(lines, key=lambda s: s == "") if not blank]
    assert chunks == [["1", "2"], ["3"], ["4", "5"]]
    # Each group is a one-shot iterator tied to the outer loop: consume it before moving on.


def demo_other_useful_ones():
    """zip_longest, starmap, tee"""
    assert list(zip_longest([1, 2, 3], "ab", fillvalue=0)) == [(1, "a"), (2, "b"), (3, 0)]
    assert list(starmap(pow, [(2, 3), (3, 2)])) == [8, 9]  # calls pow(*args) for each tuple
    first, second = tee([1, 2, 3], 2)  # two independent iterators over one source
    assert list(first) == [1, 2, 3] and list(second) == [1, 2, 3]


def demo_combined_with_other_tools():
    """Putting itertools together with comprehensions and collections"""
    from collections import Counter

    assert [Counter(col).most_common(1)[0][0] for col in zip(*["abc", "abd", "xbc"])] == ["a", "b", "c"]  # most common per column
    assert sum(1 for a, b in combinations([1, 2, 3, 4], 2) if (a + b) % 2 == 0) == 2  # pairs with an even sum
    assert sorted(set(chain.from_iterable(["ab", "bc"]))) == ["a", "b", "c"]


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
