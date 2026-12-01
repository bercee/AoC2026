"""Basics: variables, unpacking, numbers, truthiness, mutability, containers, strings."""
import copy
import math

from examples import run_demos, show


def demo_variables_and_unpacking():
    """Variables have no declared type; tuple unpacking and the star"""
    x = 5
    x = "now a string"  # legal: names have no fixed type, values do
    show("x", x)

    a, b = 1, 2
    a, b = b, a  # swap without a temporary variable
    assert (a, b) == (2, 1)

    first, *rest = [1, 2, 3]  # the star collects the leftovers into a list
    assert (first, rest) == (1, [2, 3])
    *init, last = [1, 2, 3, 4]
    assert (init, last) == ([1, 2, 3], 4)
    head, *middle, tail = [1, 2, 3, 4, 5]
    assert (head, middle, tail) == (1, [2, 3, 4], 5)
    _only, *nothing = [1]
    assert nothing == []  # the star may capture zero items
    show("head, *middle, tail", (head, middle, tail))

    (p, q), r = (1, 2), 3  # nested unpacking
    assert (p, q, r) == (1, 2, 3)
    _, second, _ = "xyz"  # _ by convention means "I don't care about this one"
    assert second == "y"

    # Unpacking in a for loop is everywhere in AoC code.
    pairs = [("a", 1), ("b", 2)]
    assert [f"{k}{v}" for k, v in pairs] == ["a1", "b2"]


def demo_numbers():
    """int is unbounded; / vs // vs %; float precision"""
    assert 2**100 == 1267650600228229401496703205376  # no overflow, ever
    assert 7 / 2 == 3.5  # / is always a float
    assert 7 // 2 == 3  # floor division
    assert -7 // 2 == -4  # floors toward -infinity (Java would give -3)
    assert -7 % 3 == 2  # modulo takes the sign of the divisor (Java would give -1)
    assert divmod(17, 5) == (3, 2)
    assert 0.1 + 0.2 != 0.3  # binary floating point, as in Java and JS
    assert math.isclose(0.1 + 0.2, 0.3)
    assert 1_000_000 == 10**6  # underscores for readability
    assert int("42") + int("-3") == 39
    assert round(2.5) == 2 and round(3.5) == 4  # banker's rounding: ties go to even
    assert abs(-3) == 3 and pow(2, 10) == 1024 and pow(2, 10, 1000) == 24  # 3-arg pow = modular
    assert math.gcd(12, 18) == 6 and math.lcm(4, 6) == 12  # handy for AoC cycle puzzles
    assert int(3.9) == 3 and int(-3.9) == -3  # int() truncates toward zero
    show("2 ** 100", 2**100)


def demo_truthiness_and_operators():
    """Truthiness, and/or/not, chained comparison, == vs is"""
    assert not [] and not {} and not "" and not 0 and not None  # all falsy
    assert [0] and "0"  # non-empty containers are truthy even if their content is falsy
    assert True + True == 2  # bool is a subclass of int
    assert sum(c == "#" for c in "#.#.#") == 3  # so counting with booleans works

    n = 5
    assert 0 <= n < 10  # chained comparison
    assert ("" or "default") == "default"  # `or` returns the first truthy operand
    assert (3 and 4) == 4  # `and` returns the first falsy operand, else the last
    assert (not 0) is True

    a, b = [1], [1]
    assert a == b  # equal values...
    assert a is not b  # ...but different objects. `is` compares identity.
    nothing = None
    assert nothing is None  # always use `is None`, never `== None`

    assert 3 in [1, 2, 3] and "ell" in "hello" and "k" in {"k": 1}  # `in` works on all containers
    assert 3 not in {1, 2}


def demo_mutability_and_copies():
    """Assignment does not copy; the 2D-grid trap; deepcopy; immutability"""
    a = [1, 2]
    b = a  # b is another name for the SAME list
    b.append(3)
    assert a == [1, 2, 3]

    c = a.copy()  # shallow copy; also list(a) or a[:]
    c.append(4)
    assert a == [1, 2, 3]

    wrong = [[0] * 3] * 2  # the same inner row, repeated twice
    wrong[0][0] = 1
    assert wrong[1][0] == 1  # surprise: both rows changed
    right = [[0] * 3 for _ in range(2)]  # a fresh row per iteration
    right[0][0] = 1
    assert right[1][0] == 0

    nested = [[1], [2]]
    shallow = nested.copy()
    shallow[0].append(9)  # the inner list is shared!
    assert nested == [[1, 9], [2]]
    deep = copy.deepcopy(nested)
    deep[0].append(8)
    assert nested == [[1, 9], [2]]

    t = (1, 2)
    try:
        t[0] = 5  # type: ignore  (tuples are immutable)
    except TypeError as e:
        show("assigning into a tuple", str(e))

    assert {(1, 2): "tuples can be dict keys"}[(1, 2)]
    try:
        {[1, 2]: "lists cannot"}  # type: ignore  (unhashable)
    except TypeError as e:
        show("list as dict key", str(e))


def demo_lists():
    """List operations, indexing and slicing, sorting"""
    lst = [3, 1, 2]
    lst.append(4)
    lst.extend([5])
    lst.insert(0, 0)
    assert lst.pop() == 5  # pop() removes and returns the last item
    lst.remove(0)  # remove by value
    assert lst == [3, 1, 2, 4]

    assert lst[0] == 3 and lst[-1] == 4  # negative indexes count from the end
    assert lst[1:3] == [1, 2]  # slice: start inclusive, end exclusive
    assert lst[::-1] == [4, 2, 1, 3]  # reversed copy
    assert lst[::2] == [3, 2]  # every second item
    assert lst[:2] + lst[2:] == lst  # slices never go out of range

    assert sorted(lst) == [1, 2, 3, 4]  # returns a NEW sorted list
    assert lst == [3, 1, 2, 4]  # original untouched
    assert lst.sort(reverse=True) is None  # in-place sort returns None
    assert lst == [4, 3, 2, 1]
    assert sorted(["bb", "a", "ccc"], key=len) == ["a", "bb", "ccc"]
    assert sorted(["bb", "a", "cc"], key=lambda s: (-len(s), s)) == ["bb", "cc", "a"]  # sort by several keys

    assert (min(lst), max(lst), sum(lst), len(lst)) == (1, 4, 10, 4)
    assert lst.index(3) == 1 and lst.count(3) == 1
    assert [0] * 3 == [0, 0, 0]
    assert list(range(3)) + list("ab") == [0, 1, 2, "a", "b"]


def demo_dicts_and_sets():
    """dict and set operations"""
    d = {"a": 1}
    d["b"] = 2
    assert d.get("z") is None and d.get("z", 0) == 0  # get never raises
    try:
        d["z"]
    except KeyError as e:
        show("d['z'] raises", e)
    assert list(d.items()) == [("a", 1), ("b", 2)]  # insertion ordered
    d.setdefault("c", []).append(1)  # create-if-missing then use
    assert d["c"] == [1]
    assert ({"x": 1} | {"y": 2}) == {"x": 1, "y": 2}  # merge (3.9+)
    del d["a"]
    assert d.pop("b") == 2
    assert d.pop("nope", "fallback") == "fallback"
    assert list(d) == ["c"]  # iterating a dict gives its KEYS
    assert "c" in d

    s = {1, 2, 3}
    assert s & {2, 3, 4} == {2, 3}  # intersection
    assert s | {4} == {1, 2, 3, 4}  # union
    assert s - {1} == {2, 3}  # difference
    assert s ^ {3, 4} == {1, 2, 4}  # symmetric difference
    assert {1, 2} <= s  # subset
    assert set([1, 1, 2]) == {1, 2}  # de-duplicate
    empty = {}
    assert isinstance(empty, dict) and isinstance(set(), set)  # {} is a dict; use set() for an empty set
    s.add(9)
    s.discard(100)  # no error if missing (remove() would raise)
    assert 9 in s


def demo_strings():
    """The most useful str methods"""
    s = "  Hello, World  "
    assert s.strip() == "Hello, World"
    assert s.strip().lower().split(", ") == ["hello", "world"]
    assert "-".join(["a", "b", "c"]) == "a-b-c"
    assert "abc"[::-1] == "cba"
    assert "a,b".partition(",") == ("a", ",", "b")
    assert "x=1=2".split("=", 1) == ["x", "1=2"]  # at most 1 split
    assert "a b  c".split() == ["a", "b", "c"]  # no argument: any whitespace, no empty strings
    assert "l1\nl2".splitlines() == ["l1", "l2"]
    assert "42".isdigit() and "abc".isalpha() and "ab1".isalnum()
    assert "hello".replace("l", "L") == "heLLo"
    assert "abc".startswith("ab") and "abc".endswith("c")
    assert "ab" * 3 == "ababab"
    assert "5".zfill(3) == "005"
    assert ord("a") == 97 and chr(98) == "b"
    assert "hello".find("l") == 2 and "hello".count("l") == 2
    assert "hello".find("z") == -1  # find returns -1, index() would raise
    text = "hello"
    assert text.upper() == "HELLO" and text == "hello"  # strings are immutable: methods return new strings
    assert r"C:\new" == "C:\\new" and len(r"C:\new") == 6  # raw string: backslashes stay literal
    assert "a" "b" == "ab"  # adjacent literals are concatenated
    triple = """line one
line two"""
    assert triple.count("\n") == 1
    assert "".join(reversed("abc")) == "cba"
    assert sorted("cab") == ["a", "b", "c"]  # sorting a string gives a list of characters
    assert list("abc") == ["a", "b", "c"]


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
