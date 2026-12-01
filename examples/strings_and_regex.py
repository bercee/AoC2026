"""String operations: searching, splitting, replacing, regular expressions and parsing input."""
import ast
import hashlib
import re

from examples import run_demos, show

TEXT = "the quick brown fox jumps over the lazy dog"


# ------------------------------------------------------------------------- plain str methods


def demo_searching():
    """in, find/index, count, startswith/endswith, all positions"""
    assert "quick" in TEXT and "slow" not in TEXT  # substring test
    assert TEXT.find("the") == 0
    assert TEXT.find("the", 1) == 31  # optional start (and end) arguments
    assert TEXT.rfind("the") == 31  # search from the right
    assert TEXT.find("cat") == -1  # find() returns -1 when missing...
    try:
        TEXT.index("cat")  # ...index() raises instead
    except ValueError as e:
        show("index of a missing substring", str(e))
    assert TEXT.count("the") == 2 and TEXT.count("o") == 4

    assert TEXT.startswith("the") and TEXT.endswith("dog")
    assert "photo.PNG".lower().endswith((".png", ".jpg"))  # a TUPLE means "any of these"
    assert "prefix_name".removeprefix("prefix_") == "name"  # 3.9+; only removes if present
    assert "file.txt".removesuffix(".txt") == "file"

    # All positions of a substring (str.find only gives the first one):
    assert [i for i in range(len(TEXT)) if TEXT.startswith("the", i)] == [0, 31]

    # count() does not count overlapping matches:
    assert "aaaa".count("aa") == 2
    assert sum("aaaa".startswith("aa", i) for i in range(4)) == 3  # overlapping, manually
    assert "ab" not in ["abc"]  # careful: in on a LIST tests whole items, not substrings


def demo_splitting_and_joining():
    """split, rsplit, partition, splitlines, join, strip, chunking"""
    assert "a,b,,c".split(",") == ["a", "b", "", "c"]  # empty fields are kept
    assert "a  b   c".split(" ") == ["a", "", "b", "", "", "c"]  # one separator: lots of empties
    assert "a  b   c".split() == ["a", "b", "c"]  # no argument: any whitespace run, no empties
    assert "a=b=c".split("=", 1) == ["a", "b=c"]  # maxsplit
    assert "a=b=c".rsplit("=", 1) == ["a=b", "c"]  # split from the right
    assert "k: v: w".partition(": ") == ("k", ": ", "v: w")  # always (before, sep, after)
    assert "k: v: w".rpartition(": ") == ("k: v", ": ", "w")
    assert "nosep".partition(":") == ("nosep", "", "")  # no exception when the separator is missing

    assert "l1\r\nl2\nl3".splitlines() == ["l1", "l2", "l3"]  # handles \n and \r\n
    assert "10\n\n20\n30\n\n40".split("\n\n") == ["10", "20\n30", "40"]  # blank-line separated blocks
    assert ",".join(["a", "b", "c"]) == "a,b,c"  # join is a method of the SEPARATOR
    assert "".join(sorted("banana")) == "aaabnn"
    assert ", ".join(str(n) for n in [1, 2, 3]) == "1, 2, 3"  # join needs strings: convert first

    assert "  padded \n".strip() == "padded"
    assert "xxhixx".strip("x") == "hi"  # strip(chars) removes ANY of those characters, not a substring
    assert "abcxcba".strip("abc") == "x"
    assert "  a ".lstrip() == "a " and "  a ".rstrip() == "  a"

    s = "abcdefgh"
    assert [s[i : i + 3] for i in range(0, len(s), 3)] == ["abc", "def", "gh"]  # fixed-size chunks
    assert [s[i : i + 3] for i in range(len(s) - 2)] == ["abc", "bcd", "cde", "def", "efg", "fgh"]  # sliding window
    assert list(map(int, "1,2,3".split(","))) == [1, 2, 3]
    assert dict(item.split("=") for item in "a=1;b=2".split(";")) == {"a": "1", "b": "2"}


def demo_replacing_and_transforming():
    """replace, translate, case, padding"""
    assert "hello".replace("l", "L") == "heLLo"
    assert "hello".replace("l", "L", 1) == "heLlo"  # replace only the first occurrence
    assert "hello".replace("l", "") == "heo"  # replace with "" deletes

    swap = str.maketrans("abc", "xyz")  # translate: character-to-character mapping, very fast
    assert "aabbcc".translate(swap) == "xxyyzz"
    assert "hello world".translate(str.maketrans("", "", "aeiou")) == "hll wrld"  # 3rd argument: delete these
    assert "(()(".translate(str.maketrans({"(": "+", ")": "-"})) == "++-+"  # from a dict (AoC 2015 day 1)

    assert "Hello".swapcase() == "hELLO"
    assert "hello world".title() == "Hello World" and "hello world".capitalize() == "Hello world"
    assert "ß".casefold() == "ss"  # casefold: aggressive lower-casing for comparisons
    assert "7".zfill(3) == "007" and "7".rjust(3, "0") == "007"
    assert "ab".ljust(4, ".") == "ab.." and "ab".center(6, "*") == "**ab**"

    assert "".join(c for c in "a1b2c3" if c.isdigit()) == "123"  # keep only some characters
    assert "".join(reversed("abc")) == "cba" == "abc"[::-1]
    assert "abc" < "abd" and "10" < "9"  # strings compare character by character, NOT numerically
    assert sorted(["10", "9", "100"], key=int) == ["9", "10", "100"]


# -------------------------------------------------------------------------------- regexes


def demo_regex_search_functions():
    """re.search / match / fullmatch / findall / finditer"""
    text = "abc 123 def 45"

    m = re.search(r"\d+", text)  # first match ANYWHERE, or None
    assert m is not None  # narrow the type: m is a Match, not None
    assert m.group() == "123" and m.start() == 4 and m.end() == 7 and m.span() == (4, 7)

    assert re.search(r"\d+", "no digits") is None  # always handle None before using .group()
    assert re.match(r"\d+", text) is None  # match() only matches at the START of the string
    assert re.match(r"\w+", text) is not None
    assert re.fullmatch(r"\d+", "123") and not re.fullmatch(r"\d+", "123a")  # must match the WHOLE string

    assert re.findall(r"\d+", text) == ["123", "45"]  # all matches, as a list of strings
    assert [m.start() for m in re.finditer(r"\d+", "a1 bb22")] == [1, 5]  # match objects, with positions
    assert re.findall(r"-?\d+", "x=3, y=-4") == ["3", "-4"]  # what utils.ints is built on

    if m := re.search(r"(\w+)@(\w+)\.com", "mail ann@example.com now"):  # walrus: test AND keep the match
        assert m.group(1) == "ann"
    show("re.findall(r'\\d+', text)", re.findall(r"\d+", text))


def demo_regex_groups():
    """Capturing groups, named groups, optional groups, findall with groups"""
    m = re.search(r"(\d+)-(\d+)", "range 10-20")
    assert m is not None
    assert m.group(0) == "10-20"  # group 0 is the entire match
    assert m.group(1) == "10" and m.groups() == ("10", "20")
    lo, hi = map(int, m.groups())  # the usual AoC pattern: convert all captured groups
    assert (lo, hi) == (10, 20)

    named = re.search(r"(?P<key>\w+)=(?P<val>\d+)", "x=42")
    assert named is not None
    assert named.group("key") == "x" and named["val"] == "42"  # m["name"] also works
    assert named.groupdict() == {"key": "x", "val": "42"}

    assert re.findall(r"(\w)=(\d)", "a=1 b=2") == [("a", "1"), ("b", "2")]  # with groups: a list of TUPLES
    assert re.findall(r"\w=\d", "a=1 b=2") == ["a=1", "b=2"]  # without groups: whole matches

    opt = re.search(r"(a)(b)?", "a")
    assert opt is not None and opt.groups() == ("a", None)  # a group that did not take part is None
    assert re.search(r"(?:ab)+", "ababab") is not None  # (?:...) groups WITHOUT capturing
    assert re.fullmatch(r"(\w)\1", "aa") and not re.fullmatch(r"(\w)\1", "ab")  # \1: repeat what group 1 matched


def demo_regex_substitution_and_split():
    """re.sub (with backreferences and functions), re.split, count"""
    assert re.sub(r"\d+", "#", "a1b22c333") == "a#b#c#"
    assert re.sub(r"(\w+)@(\w+)", r"\2 at \1", "user@host") == "host at user"  # \1, \2: captured groups
    assert re.sub(r"(?P<w>\w+)@", r"\g<w> at ", "user@host") == "user at host"
    assert re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "a1 b20") == "a2 b40"  # a FUNCTION computes each replacement
    assert re.sub(r"\s+", " ", "too    many \n spaces") == "too many spaces"  # normalise whitespace
    assert re.sub(r"\d", "#", "1234", count=2) == "##34"

    assert re.split(r"[,;]\s*", "a, b;c") == ["a", "b", "c"]  # split on a pattern
    assert re.split(r"(,)", "a,b") == ["a", ",", "b"]  # a capturing group keeps the separators
    assert re.split(r"\s+", "  leading and trailing  ") == ["", "leading", "and", "trailing", ""]  # careful with edges
    assert re.subn(r"a", "b", "banana") == ("bbnbnb", 3)  # also returns how many replacements were made


def demo_regex_flags_and_lazy_matching():
    """Flags, greedy vs lazy, anchors, compile, escape, VERBOSE"""
    assert re.search("HELLO", "say hello", re.IGNORECASE)
    assert re.findall(r"^\w", "ab\ncd", re.MULTILINE) == ["a", "c"]  # ^ and $ then match at every line
    assert re.findall(r"^\w", "ab\ncd") == ["a"]
    assert re.search(r"a.b", "a\nb") is None  # . does not match a newline...
    assert re.search(r"a.b", "a\nb", re.DOTALL)  # ...unless DOTALL

    group = re.search(r"<.+>", "<a><b>")  # greedy: as much as possible
    lazy = re.search(r"<.+?>", "<a><b>")  # lazy (the ?): as little as possible
    assert group is not None and lazy is not None
    assert group.group() == "<a><b>" and lazy.group() == "<a>"

    assert re.search(r"\bcat\b", "a cat sat") and not re.search(r"\bcat\b", "concatenate")  # \b: word boundary

    digits = re.compile(r"\d+")  # compile once, reuse; also names the intent
    assert digits.findall("a1 b22") == ["1", "22"] and digits.sub("#", "a1") == "a#"

    assert re.escape("1+1") == r"1\+1"
    assert re.search("1+1", "1+1=2") is None  # unescaped, + means "one or more": looks for "11"!
    assert re.search(re.escape("1+1"), "1+1=2")  # escape user text that must match literally

    pattern = re.compile(
        r"""
        (?P<lo>\d+)   # first number
        -
        (?P<hi>\d+)   # second number
        """,
        re.VERBOSE,  # whitespace and comments are ignored: readable long patterns
    )
    verbose = pattern.fullmatch("3-9")
    assert verbose is not None and verbose["hi"] == "9"


def demo_regex_lookarounds_and_overlaps():
    """Lookahead for overlapping matches: AoC 2023 day 1, part 2"""
    assert re.findall(r"\d\d", "1234") == ["12", "34"]  # normal matches do not overlap
    assert re.findall(r"(?=(\d\d))", "1234") == ["12", "23", "34"]  # a lookahead consumes nothing: overlaps allowed

    words = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
             "six": "6", "seven": "7", "eight": "8", "nine": "9"}
    pattern = "(?=(" + "|".join(words) + r"|\d))"

    def calibration(line: str) -> int:
        found = [words.get(token, token) for token in re.findall(pattern, line)]
        return int(found[0] + found[-1])

    assert calibration("eightwothree") == 83  # "eightwo" is eight AND two
    assert calibration("7pqrstsixteen") == 76
    assert calibration("two1nine") == 29

    assert re.findall(r"\d(?=px)", "5px 7em 9px") == ["5", "9"]  # positive lookahead: followed by px
    assert re.findall(r"\d(?!px)", "5px 7em") == ["7"]  # negative lookahead
    assert re.findall(r"(?<=\$)\d+", "cost $30 or 40") == ["30"]  # lookbehind: preceded by $


# ------------------------------------------------------------------------------- parsing


def demo_parsing_puzzle_lines():
    """Typical AoC line formats, with split and with regex"""
    # 1. A command with fixed words: split is enough.
    _, n, _, src, _, dst = "move 3 from 1 to 2".split()
    assert (int(n), int(src), int(dst)) == (3, 1, 2)

    # 2. The same with a regex, which also validates the format.
    m = re.fullmatch(r"move (\d+) from (\d+) to (\d+)", "move 3 from 1 to 2")
    assert m is not None
    assert tuple(map(int, m.groups())) == (3, 1, 2)

    # 3. Password policy lines (AoC 2020 day 2).
    def valid(line: str) -> bool:
        policy = re.fullmatch(r"(\d+)-(\d+) (\w): (\w+)", line)
        assert policy is not None, f"bad line: {line!r}"
        lo, hi, char, password = policy.groups()
        return int(lo) <= password.count(char) <= int(hi)

    assert valid("1-3 a: abcde") and not valid("1-3 b: cdefg") and valid("2-9 c: ccccccccc")

    # 4. Ranges separated by commas.
    assert [tuple(map(int, r.split("-"))) for r in "11-22,95-115".split(",")] == [(11, 22), (95, 115)]

    # 5. Blocks separated by blank lines (AoC 2022 day 1).
    text = "1000\n2000\n\n3000\n\n4000\n5000"
    assert [sum(map(int, block.split("\n"))) for block in text.split("\n\n")] == [3000, 3000, 9000]

    # 6. A grid into a dict keyed by (row, col).
    lines = ["#.", ".#"]
    cells = {(r, c): ch for r, row in enumerate(lines) for c, ch in enumerate(row)}
    assert cells[(1, 1)] == "#" and len(cells) == 4

    # 7. Fixed-width columns: just slice.
    line = "abc  123  xyz"
    assert (line[0:3], line[5:8], line[10:]) == ("abc", "123", "xyz")


def demo_parsing_nested_records():
    """A multi-level format: AoC 2023 day 2"""
    line = "Game 7: 3 blue, 4 red; 1 red, 2 green, 6 blue; 2 green"

    def parse_game(text: str):
        head, rest = text.split(": ")
        game_id = int(head.split()[1])
        rounds = []
        for chunk in rest.split("; "):  # level 1: rounds
            cubes = {}
            for item in chunk.split(", "):  # level 2: cubes
                count, color = item.split()
                cubes[color] = int(count)
            rounds.append(cubes)
        return game_id, rounds

    game_id, rounds = parse_game(line)
    assert game_id == 7
    assert rounds == [{"blue": 3, "red": 4}, {"red": 1, "green": 2, "blue": 6}, {"green": 2}]

    # A regex can skip the nesting when only maxima are needed:
    assert {c: max(int(n) for n in re.findall(rf"(\d+) {c}", line)) for c in ("red", "green", "blue")} == {
        "red": 4, "green": 2, "blue": 6}


def demo_converting_and_special_inputs():
    """int/float conversion, other bases, literal_eval, hashing"""
    assert int("0042") == 42 and int(" 7 ") == 7 and int("-5") == -5  # int() strips spaces and zeros
    assert int("1_000") == 1000  # underscores are accepted: a surprise
    for bad in ("4.5", "", "12a"):
        try:
            int(bad)
        except ValueError as e:
            show(f"int({bad!r})", str(e))
    assert float("4.5") == 4.5 and float("1e3") == 1000.0

    assert int("ff", 16) == 255 and int("101", 2) == 5 and int("777", 8) == 511
    assert bin(5) == "0b101" and hex(255) == "0xff" and format(5, "b") == "101" and format(5, "08b") == "00000101"

    assert ast.literal_eval("[1, [2, 3], 'a']") == [1, [2, 3], "a"]  # safely parse Python literals (AoC 2022 day 13)
    # (never use eval() on input you did not write; literal_eval only accepts plain literals)

    assert hashlib.md5(b"abcdef609043").hexdigest().startswith("00000")  # AoC 2015 day 4 example
    assert "abc".encode() == b"abc" and b"abc".decode() == "abc"  # str <-> bytes


def demo_common_pitfalls():
    """The mistakes worth remembering"""
    assert "a  b".split(" ") != "a  b".split()  # split(" ") keeps empty strings
    assert re.match(r"b", "abc") is None and re.search(r"b", "abc")  # match() anchors at the start
    assert re.findall(r"(a)(b)", "abab") == [("a", "b"), ("a", "b")]  # groups change what findall returns
    assert "abcxcba".strip("abc") == "x" and "abcabc".removeprefix("abc") == "abc"  # strip takes a character SET

    s = "hello"
    try:
        s[0] = "J"  # type: ignore  (strings are immutable)
    except TypeError as e:
        show("assigning into a string", str(e))
    assert "J" + s[1:] == "Jello"  # build a new string instead
    chars = list(s)  # or work on a list of characters and join at the end
    chars[0] = "J"
    assert "".join(chars) == "Jello"

    parts = []
    for i in range(3):  # building a big string: collect parts, join once (repeated += can be slow)
        parts.append(str(i))
    assert "".join(parts) == "012"

    assert r"\d" == "\\d" and len("\n") == 1 and len(r"\n") == 2  # use raw strings (r"...") for regexes


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
