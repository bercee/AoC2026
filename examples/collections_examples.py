"""The collections module (Counter, defaultdict, deque, namedtuple) plus heapq and bisect.

The file is named collections_examples.py on purpose: a file called collections.py would
shadow the standard library module of the same name.
"""
import bisect
import heapq
from collections import Counter, defaultdict, deque, namedtuple

from examples import run_demos, show


def demo_counter_basics():
    """Counter counts the items of ANY iterable of hashable things"""
    c = Counter("mississippi")
    assert c == {"i": 4, "s": 4, "p": 2, "m": 1}
    assert c["s"] == 4
    assert c["z"] == 0 and "z" not in c  # missing keys read as 0 and are NOT created
    assert c.most_common(2) == [("i", 4), ("s", 4)]  # ties keep first-seen order
    assert c.total() == 11  # sum of all counts (3.10+)

    assert Counter([1, 1, 2, (3, 4)]) == {1: 2, 2: 1, (3, 4): 1}  # not only strings: ints, tuples, ...
    assert Counter("a b a".split()) == {"a": 2, "b": 1}  # counting words
    assert Counter({"x": 3, "y": 1}) == {"x": 3, "y": 1}  # from a mapping of counts
    assert Counter(a=2, b=1) == {"a": 2, "b": 1}  # from keyword arguments
    assert sorted(Counter(a=2, b=1).elements()) == ["a", "a", "b"]  # expand back to items

    c.update("ss")  # update ADDS to the counts (dict.update would overwrite)
    assert c["s"] == 6
    c.subtract("s")  # subtract() keeps zero and negative counts
    assert c["s"] == 5
    show("Counter('mississippi')", Counter("mississippi"))


def demo_counter_min_max_and_arithmetic():
    """min/max look at KEYS; & and | compare counts of two Counters"""
    c = Counter("mississippi")  # i:4 s:4 p:2 m:1
    assert max(c) == "s" and min(c) == "i"  # builtin min/max iterate the KEYS alphabetically!
    assert max(c, key=lambda k: c[k]) == "i"  # the key with the highest count
    # (max(c, key=c.get) also runs, but type checkers complain: .get can return None.)
    assert min(c, key=lambda k: c[k]) == "m"  # the key with the lowest count
    assert max(c.values()) == 4  # the highest count itself
    assert max(c.items(), key=lambda kv: kv[1]) == ("i", 4)  # both at once
    assert c.most_common(1) == [("i", 4)]
    assert c.most_common()[-1] == ("m", 1)  # the least common

    a, b = Counter("aab"), Counter("abb")  # a:2 b:1   and   a:1 b:2
    assert a & b == {"a": 1, "b": 1}  # intersection: the minimum of each count
    assert a | b == {"a": 2, "b": 2}  # union: the maximum of each count
    assert a + b == {"a": 3, "b": 3}
    assert Counter(["a", "b"]) - Counter(["a", "a"]) == {"b": 1}  # zero and negative results are dropped


def demo_defaultdict():
    """dict that creates missing values with a factory"""
    words = ["pear", "fig", "banana", "kiwi", "plum"]
    groups = defaultdict(list)  # factory: list() -> []
    for word in words:
        groups[len(word)].append(word)  # no "if key not in" check
    assert dict(groups) == {4: ["pear", "kiwi", "plum"], 3: ["fig"], 6: ["banana"]}

    counts = defaultdict(int)  # int() -> 0
    for ch in "hello":
        counts[ch] += 1
    assert dict(counts) == {"h": 1, "e": 1, "l": 2, "o": 1}

    adj = defaultdict(set)  # graph adjacency
    for line in ["a-b", "b-c", "a-c"]:
        x, y = line.split("-")
        adj[x].add(y)
        adj[y].add(x)
    assert adj["a"] == {"b", "c"}

    grid = defaultdict(lambda: ".")  # any callable works as a factory
    grid[(1, 2)] = "#"
    assert grid[(9, 9)] == "."

    nested = defaultdict(lambda: defaultdict(int))  # two-level counting
    nested["x"]["y"] += 1
    assert nested["x"]["y"] == 1

    try:
        defaultdict(0)  # type: ignore  (the argument must be a callable, not a value)
    except TypeError as e:
        show("defaultdict(0)", str(e))

    # Gotcha 1: READING a missing key creates it.
    d = defaultdict(list)
    d["a"]
    assert "a" in d and len(d) == 1
    assert "b" not in d and d.get("b") is None and "b" not in d  # `in` and .get() do NOT create keys

    # Gotcha 2: creating keys while looping over the dict raises RuntimeError.
    counts2 = defaultdict(int, a=1)
    try:
        for key in counts2:
            counts2["new_" + key] += 1
    except RuntimeError as e:
        show("adding keys while iterating", str(e))
    for key in list(counts2):  # iterate over a copy of the keys instead
        counts2["copy_" + key] += 1


def demo_deque():
    """Fast queue and sliding window"""
    q = deque([1, 2, 3])
    q.append(4)  # add right, O(1)
    q.appendleft(0)  # add left, O(1)
    assert q.popleft() == 0  # remove left, O(1): list.pop(0) is O(n)
    assert q.pop() == 4
    assert list(q) == [1, 2, 3] and q[0] == 1

    q.rotate(1)  # rotate right by one
    assert list(q) == [3, 1, 2]
    q.extend([9])
    assert len(q) == 4

    window = deque(maxlen=3)  # when full, adding drops the item at the other end
    for n in range(6):
        window.append(n)
    assert list(window) == [3, 4, 5]

    # Queue (BFS) vs stack (DFS), the same loop with a different end:
    todo = deque([1])
    order = []
    while todo:
        n = todo.popleft()  # popleft = queue (BFS); pop() = stack (DFS)
        order.append(n)
        if n < 4:
            todo.extend([n * 2, n * 2 + 1])
    assert order == [1, 2, 3, 4, 5, 6, 7]


def demo_namedtuple():
    """A tuple whose fields have names"""
    Point = namedtuple("Point", "x y")
    p = Point(3, 4)
    assert p.x == 3 and p[1] == 4  # by name or by index
    x, y = p  # still unpacks
    assert (x, y) == (3, 4) and p == (3, 4)
    assert p._replace(x=10) == Point(10, 4)  # immutable: "modify" by making a copy
    assert p._asdict() == {"x": 3, "y": 4}
    assert Point._fields == ("x", "y")
    seen = {Point(0, 0), Point(0, 0), Point(1, 1)}  # hashable: usable in sets and as dict keys
    assert len(seen) == 2


def demo_heapq():
    """Priority queue: always pops the smallest item (Dijkstra, A*, 'top k')"""
    heap: list[tuple[int, str]] = []
    heapq.heappush(heap, (5, "five"))
    heapq.heappush(heap, (1, "one"))
    heapq.heappush(heap, (3, "three"))  # tuples compare element by element: priority first
    assert heapq.heappop(heap) == (1, "one")
    assert heap[0] == (3, "three")  # heap[0] peeks at the smallest without removing it

    nums = [5, 1, 8, 3, 9, 2]
    heapq.heapify(nums)  # turn a list into a heap in place
    assert [heapq.heappop(nums) for _ in range(3)] == [1, 2, 3]
    assert heapq.nlargest(2, [5, 1, 8, 3]) == [8, 5]
    assert heapq.nsmallest(2, [5, 1, 8, 3]) == [1, 3]
    # For a max-heap, push negated values: heappush(h, -value).


def demo_bisect():
    """Binary search on a sorted list"""
    data = [10, 20, 30, 40]
    assert bisect.bisect_left(data, 30) == 2  # index where 30 is, or would be inserted
    assert bisect.bisect_right(data, 30) == 3  # just after any existing 30s
    assert bisect.bisect_left(data, 25) == 2
    bisect.insort(data, 25)  # insert while keeping the list sorted
    assert data == [10, 20, 25, 30, 40]
    assert bisect.bisect_right(data, 20) == 2  # how many items are <= 20


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
