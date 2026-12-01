"""f-strings and the older formatting styles."""
from datetime import datetime

from examples import run_demos, show


def demo_basics():
    """Expressions inside {}"""
    name, age = "Ada", 36
    assert f"{name} is {age}" == "Ada is 36"
    assert f"{age + 1}" == "37"  # any expression works
    assert f"{name.upper()}" == "ADA"
    assert f"{len(name)} letters" == "3 letters"
    assert f"{'yes' if age > 18 else 'no'}" == "yes"
    scores = {"k": 1}
    assert f"{scores['k']}" == "1"  # use a different quote type inside the braces
    assert f"{[1, 2]}" == "[1, 2]" and f"{None}" == "None"  # str() is applied to every value
    show("f'{name} is {age}'", f"{name} is {age}")


def demo_number_formats():
    """Format specs after the colon: {value:spec}"""
    assert f"day{5:02d}" == "day05"  # zero-padded to width 2 (used in aoc/cli.py)
    assert f"{0.123456:.3f}" == "0.123"  # 3 decimals (used for the timing output)
    assert f"{1234567:,}" == "1,234,567"  # thousands separator
    assert f"{1234.5:,.2f}" == "1,234.50"
    assert f"{3.14159:08.2f}" == "00003.14"  # width 8, zero-padded, 2 decimals
    assert f"{0.256:.1%}" == "25.6%"
    assert f"{5:+d}" == "+5"  # always show the sign
    assert f"{255:b}" == "11111111" and f"{255:x}" == "ff" and f"{255:X}" == "FF"
    assert f"{255:#x}" == "0xff" and f"{255:08b}" == "11111111" and f"{5:08b}" == "00000101"
    assert f"{12345.678:e}" == "1.234568e+04"  # scientific notation
    assert f"{1e-7:.2g}" == "1e-07"  # general format with 2 significant digits


def demo_alignment():
    """Width, alignment and fill characters"""
    assert f"{'hi':>8}" == "      hi"  # right-align in width 8
    assert f"{'hi':<8}" == "hi      "  # left-align
    assert f"{'hi':^8}" == "   hi   "  # centre
    assert f"{5:*>4}" == "***5"  # fill character before the alignment
    assert f"{5:<4}|" == "5   |"
    width, precision = 6, 2
    assert f"{'ab':>{width}}" == "    ab"  # the spec itself may contain {} expressions
    assert f"{3.14159:.{precision}f}" == "3.14"
    assert f"{3.14159:{width}.{precision}f}" == "  3.14"

    rows = [("alice", 3.5), ("bob", 12.25)]  # a small aligned table
    table = "\n".join(f"{n:<8}{v:>8.2f}" for n, v in rows)
    assert table == "alice       3.50\nbob        12.25"
    print(table)


def demo_conversions_and_debugging():
    """!r, !s and the {x=} debugging shortcut"""
    name = "Ada"
    assert f"{name!r}" == "'Ada'"  # repr(): shows the quotes; used in client.py error messages
    assert f"{name!s}" == "Ada"  # str(): the default
    assert f"{'5'!r} vs {5!r}" == "'5' vs 5"  # !r makes str-vs-int confusion visible

    x = 42
    assert f"{x=}" == "x=42"  # prints the expression text AND its value
    assert f"{x + 1 = }" == "x + 1 = 43"
    assert f"{name=!r}" == "name='Ada'"
    show("f'{x=}'", f"{x=}")


def demo_escaping_and_multiline():
    """Literal braces, triple quotes, dates"""
    assert f"{{literal}}" == "{literal}"  # double the braces to print one
    assert f"{{{1 + 1}}}" == "{2}"
    name, age = "Ada", 36
    block = f"""Name: {name}
Age:  {age}"""
    assert block == "Name: Ada\nAge:  36"
    assert f"{datetime(2025, 12, 1):%Y-%m-%d}" == "2025-12-01"  # objects can define their own specs
    assert rf"\d{{3}}-{name}" == r"\d{3}-Ada"  # rf"" = raw + f-string (handy for regexes)


def demo_older_styles():
    """str.format and % formatting, and why an f-string cannot be a reusable template"""
    assert "{} {}".format("a", "b") == "a b"
    assert "{1} {0}".format("a", "b") == "b a"
    assert "{name} is {age}".format(name="Ada", age=36) == "Ada is 36"
    assert "{:>5}".format("x") == "    x"
    assert "%s-%03d-%.1f" % ("a", 7, 2.55) in ("a-007-2.5", "a-007-2.6")  # C-style, seen in old code

    # An f-string is evaluated immediately where it is written. For a template you
    # define once and fill in later, use str.format:
    template = "Hello {name}, you are {age}"
    assert template.format(name="Ada", age=36) == "Hello Ada, you are 36"
    assert template.format(name="Bob", age=41) == "Hello Bob, you are 41"


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
