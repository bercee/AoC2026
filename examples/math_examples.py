"""The math module (plus statistics/fractions/decimal): number-crunching helpers that show up in puzzles."""
import itertools
import math
import statistics
from decimal import Decimal
from fractions import Fraction
from math import comb, dist, gcd, isqrt, lcm, perm, prod

from examples import run_demos, show


def demo_prod_and_friends():
    """prod, fsum, factorial, comb, perm"""
    assert prod([2, 3, 4]) == 24
    assert prod([]) == 1  # empty product is 1 (the identity), unlike max([]) which raises
    assert prod(range(1, 6)) == 120
    assert prod([2, 3], start=10) == 60  # start multiplies in as well
    show("prod of 3 largest", prod(sorted([5, 1, 9, 7, 3])[-3:]))  # classic "multiply the top N" puzzle step

    assert math.fsum([0.1] * 10) == 1.0  # exact-ish float summing; sum() would give 0.9999999999999999
    assert math.factorial(5) == 120
    assert comb(5, 2) == 10  # n choose k: unordered
    assert perm(5, 2) == 20  # ordered
    assert comb(5, 2) == len(list(itertools.combinations(range(5), 2)))  # matches itertools


def demo_gcd_lcm():
    """gcd, lcm, and combining many values"""
    assert gcd(12, 18) == 6 and lcm(4, 6) == 12
    assert gcd(12, 18, 24) == 6 and lcm(2, 3, 4) == 12  # both accept many arguments (3.9+)
    cycles = [4, 6, 10]  # cycle lengths of independent loops: they align again after their lcm
    assert lcm(*cycles) == 60
    assert math.gcd(*[48, 36, 60]) == 12  # unpack a list into the arguments


def demo_roots_and_rounding():
    """sqrt, isqrt, floor, ceil, trunc"""
    assert math.sqrt(16) == 4.0  # always a float
    assert isqrt(17) == 4  # exact integer square root: no float errors on huge ints
    assert isqrt(10**30) == 10**15
    assert math.floor(-2.5) == -3 and math.ceil(-2.5) == -2 and math.trunc(-2.5) == -2  # trunc rounds toward 0
    assert 7 // 2 == 3 and -7 // 2 == -4  # // floors, same as math.floor(a / b) but stays an int
    assert -(-7 // 2) == 4  # integer ceiling division trick: no import, no floats
    assert divmod(17, 5) == (3, 2)  # quotient and remainder together
    assert round(2.5) == 2 and round(3.5) == 4  # banker's rounding: halves go to the even number!


def demo_floats():
    """isclose, inf, nan, comparing floats"""
    assert 0.1 + 0.2 != 0.3
    assert math.isclose(0.1 + 0.2, 0.3)  # never == on floats
    assert math.isclose(1e-10, 0, abs_tol=1e-9)  # compare near zero needs abs_tol
    assert math.inf > 10**100  # handy "infinity" start value for min searches
    assert min(math.inf, 5) == 5
    assert math.isnan(math.nan) and math.nan != math.nan  # nan is not equal even to itself
    assert math.isfinite(1.0) and not math.isfinite(math.inf)


def demo_logs_and_powers():
    """log, log2, log10, pow, modular pow"""
    assert math.log2(1024) == 10 and math.log10(1000) == 3
    assert math.isclose(math.log(math.e), 1)
    assert 10**18 == int(1e18)  # fine here, but 10**23 != int(1e23): floats lose precision, so prefer ints
    assert (12345).bit_length() == 14  # number of binary digits
    digits = len(str(2**100))  # digit count of a big number
    assert digits == 31 and int(math.log10(2**100)) + 1 == 31
    assert pow(2, 100, 1_000_007) == 2**100 % 1_000_007  # 3-arg pow: modular exponent, fast for huge exponents
    assert pow(3, -1, 7) == 5  # modular inverse (3.8+): 3 * 5 = 15 = 1 (mod 7)


def demo_geometry():
    """dist, hypot, trig, degrees"""
    assert math.hypot(3, 4) == 5.0
    assert dist((0, 0), (3, 4)) == 5.0  # euclidean distance between two points, any dimension
    assert dist((1, 2, 3), (1, 2, 3)) == 0.0
    assert math.isclose(math.sin(math.pi / 2), 1)
    assert math.isclose(math.degrees(math.pi), 180) and math.isclose(math.radians(90), math.pi / 2)
    assert math.isclose(math.atan2(1, 1), math.pi / 4)  # angle of the vector (x=1, y=1); handles all quadrants
    # Manhattan distance has no helper, it is just:
    assert sum(abs(a - b) for a, b in zip((1, 2), (4, 6))) == 7


def demo_statistics():
    """statistics: mean, median, mode, stdev"""
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    assert statistics.mean(data) == 5
    assert statistics.median(data) == 4.5
    assert statistics.mode(data) == 4
    assert statistics.pstdev(data) == 2.0  # population standard deviation
    assert statistics.median([5, 1, 3]) == 3  # median sorts for you
    assert statistics.multimode([1, 1, 2, 2]) == [1, 2]  # all ties, not just the first


def demo_exact_arithmetic():
    """fractions.Fraction and decimal.Decimal avoid float error"""
    assert Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2)  # exact, always reduced
    assert Fraction(6, 4) == Fraction(3, 2) and Fraction(3, 2).numerator == 3
    assert Fraction("0.25") == Fraction(1, 4)
    assert float(Fraction(1, 4)) == 0.25
    # Gaussian elimination / line intersections: Fractions keep the answer exact, so no isclose needed.
    assert Fraction(1, 3) * 3 == 1
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")  # exact decimal arithmetic (money-like values)


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
