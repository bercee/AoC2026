"""NumPy for Advent of Code: grids, masks, slicing, broadcasting, prefix sums and the traps to avoid.

The rule of thumb: use NumPy when a puzzle is "do the same thing to every cell / every row / every pair".
Replace Python loops with whole-array operations (vectorise); keep plain Python for branching, small data
and anything that needs arbitrarily large integers.
"""
import numpy as np

from utils import ints
from examples import run_demos, show

SAMPLE_GRID = [
    "#..#",
    ".#..",
    "..##",
]


def demo_building_arrays():
    """np.array, dtype, shape, and parsing puzzle lines into a 2D grid"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    assert a.shape == (2, 3) and a.ndim == 2 and a.size == 6 and a.dtype == np.int64
    assert a[1, 2] == 6 and a[1][2] == 6  # a[r, c] is the idiom: one lookup instead of two

    # Rows of numbers: ints() each line, then np.array stacks them (all rows must be the same length).
    nums = np.array([ints(line) for line in ["1 2 3", "4 5 6"]])
    assert (nums == a).all()

    # A character grid: list("#..#") per line, giving an array of 1-character strings.
    g = np.array([list(line) for line in SAMPLE_GRID])
    assert g.shape == (3, 4) and g[0, 0] == "#"
    show("character grid shape", g.shape)

    # Handy constructors
    assert np.zeros((2, 2), dtype=int).sum() == 0 and np.ones(3, dtype=int).sum() == 3
    assert list(np.arange(5)) == [0, 1, 2, 3, 4] and list(np.arange(2, 10, 3)) == [2, 5, 8]
    assert np.full((2, 2), 7).sum() == 28


def demo_boolean_masks():
    """Comparisons give boolean arrays; use them to count, select and assign"""
    g = np.array([list(line) for line in SAMPLE_GRID])
    walls = g == "#"  # a boolean array of the same shape: no loop needed
    assert walls.sum() == 5  # True counts as 1, so sum() counts matches
    assert walls.any() and not walls.all()
    assert walls.sum(axis=0).tolist() == [1, 1, 1, 2]  # walls per column (see the axis demo for what axis means)

    # Positions of the matches. argwhere gives (row, col) pairs, one row per hit.
    assert np.argwhere(walls).tolist() == [[0, 0], [0, 3], [1, 1], [2, 2], [2, 3]]
    rows, cols = np.nonzero(walls)  # the same positions as two parallel arrays
    assert rows.tolist() == [0, 0, 1, 2, 2] and cols.tolist() == [0, 3, 1, 2, 3]

    # Select with a mask / assign through a mask.
    a = np.array([5, 12, 7, 20, 3])
    assert a[a > 6].tolist() == [12, 7, 20]
    a[a > 10] = 0  # assignment through a mask changes the array in place
    assert a.tolist() == [5, 0, 7, 0, 3]
    # Combine conditions with & | ~ (not `and` / `or` / `not`) and put each comparison in parentheses.
    b = np.arange(10)
    assert b[(b > 2) & (b % 2 == 0)].tolist() == [4, 6, 8]
    # np.where(cond, if_true, if_false) is a vectorised ternary.
    assert np.where(b > 6, 1, 0).sum() == 3


def demo_axes_and_reductions():
    """sum / min / max / argmax along rows (axis=1) or columns (axis=0)"""
    a = np.array([[1, 2, 3], [4, 5, 6]])
    assert a.sum() == 21
    assert a.sum(axis=0).tolist() == [5, 7, 9]  # axis=0 collapses the rows: one result per column
    assert a.sum(axis=1).tolist() == [6, 15]  # axis=1 collapses the columns: one result per row
    assert a.max() == 6 and a.min(axis=1).tolist() == [1, 4]
    assert a.argmax() == 5  # index into the flattened array
    assert np.unravel_index(a.argmax(), a.shape) == (1, 2)  # ... converted back to (row, col)
    assert a.prod() == 720 and a.mean() == 3.5
    # Mnemonic: the axis you name is the one that disappears from the shape.


def demo_slicing_views_and_copies():
    """Slices are views, not copies: writing through them changes the original"""
    a = np.arange(12).reshape(3, 4)  # 0..11 as 3 rows x 4 columns
    assert a[1].tolist() == [4, 5, 6, 7]  # one row
    assert a[:, 2].tolist() == [2, 6, 10]  # one column
    assert a[1:, :2].tolist() == [[4, 5], [8, 9]]  # a sub-rectangle: rows 1.., columns ..2
    assert a[::-1, 0].tolist() == [8, 4, 0]  # negative steps work too

    view = a[0:2, 0:2]
    view[0, 0] = 99  # modifies `a` as well!
    assert a[0, 0] == 99

    safe = a[0:2, 0:2].copy()  # take .copy() whenever you intend to modify independently
    safe[0, 0] = -1
    assert a[0, 0] == 99

    # Fancy indexing (a list or array of indices, or a mask) always returns a copy.
    picked = a[[0, 2]]  # rows 0 and 2
    picked[0, 0] = 5
    assert a[0, 0] == 99

    # reshape / ravel / T give views too. Shape -1 means "work it out".
    assert a.reshape(-1).shape == (12,) and a.T.shape == (4, 3)
    show("a.reshape(2, -1).shape", a.reshape(2, -1).shape)


def demo_grid_transformations():
    """Flip, rotate, transpose, roll and pad: all one-liners"""
    a = np.array([[1, 2], [3, 4]])
    assert np.flipud(a).tolist() == [[3, 4], [1, 2]]  # flip up-down
    assert np.fliplr(a).tolist() == [[2, 1], [4, 3]]  # flip left-right
    assert np.rot90(a).tolist() == [[2, 4], [1, 3]]  # 90 degrees counter-clockwise
    assert np.rot90(a, k=-1).tolist() == [[3, 1], [4, 2]]  # k=-1: clockwise
    assert a.T.tolist() == [[1, 3], [2, 4]]

    row = np.array([1, 2, 3, 4])
    assert np.roll(row, 1).tolist() == [4, 1, 2, 3]  # wraps around, like a circular shift
    assert np.roll(row, -1).tolist() == [2, 3, 4, 1]

    # Padding adds a border, so neighbour lookups never fall off the edge.
    padded = np.pad(a, 1, constant_values=0)
    assert padded.shape == (4, 4) and padded[0].tolist() == [0, 0, 0, 0] and padded[1].tolist() == [0, 1, 2, 0]


def demo_counting_neighbours():
    """Count the 8 neighbours of every cell at once with shifted slices (no loops)"""
    cells = np.array([list(line) for line in SAMPLE_GRID]) == "#"
    p = np.pad(cells.astype(int), 1)  # zero border; astype(int) so True/False add up as numbers
    h, w = cells.shape
    # For each of the 8 offsets, take the h x w window of the padded array shifted by (dr, dc), and add them up.
    counts = sum(
        p[1 + dr : 1 + dr + h, 1 + dc : 1 + dc + w]
        for dr in (-1, 0, 1)
        for dc in (-1, 0, 1)
        if (dr, dc) != (0, 0)
    )
    assert counts.shape == cells.shape
    assert counts[1, 1] == 2  # the middle-left cell touches the walls at (0, 0) and (2, 2)
    # Check it against the slow, obvious version so the vectorised one is trusted.
    for r in range(h):
        for c in range(w):
            slow = sum(
                cells[r + dr, c + dc]
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if (dr, dc) != (0, 0) and 0 <= r + dr < h and 0 <= c + dc < w
            )
            assert counts[r, c] == slow
    # One Game-of-Life style step is then a single expression:
    alive_next = (counts == 3) | (cells & (counts == 2))
    show("next generation", alive_next.astype(int).tolist())


def demo_broadcasting():
    """Arrays of different shapes combine by stretching size-1 axes: pairwise distances without loops"""
    a = np.array([1, 2, 3])
    assert (a + 10).tolist() == [11, 12, 13]  # a scalar stretches over everything
    col = a.reshape(3, 1)  # shape (3, 1)
    row = a.reshape(1, 3)  # shape (1, 3)
    table = col * row  # (3, 1) with (1, 3) -> (3, 3): a multiplication table
    assert table.tolist() == [[1, 2, 3], [2, 4, 6], [3, 6, 9]]

    # Pairwise Manhattan distances between n points: points[:, None] is (n, 1, 2), points[None] is (1, n, 2).
    points = np.array([[0, 0], [3, 4], [-1, 2]])
    diff = points[:, None, :] - points[None, :, :]  # (n, n, 2): every point minus every point
    manhattan = np.abs(diff).sum(axis=2)  # (n, n)
    assert manhattan.tolist() == [[0, 7, 3], [7, 0, 6], [3, 6, 0]]
    sq = (diff**2).sum(axis=2)  # squared Euclidean distances, still exact integers
    assert sq[0, 1] == 25
    # Beware: this uses n*n*dims memory. Fine for a few thousand points, not for a few hundred thousand.


def demo_prefix_sums_and_diffs():
    """cumsum, diff, and 2D prefix sums for fast range queries"""
    a = np.array([3, 1, 4, 1, 5])
    assert np.cumsum(a).tolist() == [3, 4, 8, 9, 14]
    assert np.diff(a).tolist() == [-2, 3, -3, 4]  # differences between neighbours

    # Sum of any rectangle in O(1) after one pass, using a 2D prefix-sum table with a zero row/column.
    g = np.arange(1, 13).reshape(3, 4)
    pre = np.zeros((4, 5), dtype=int)
    pre[1:, 1:] = g.cumsum(axis=0).cumsum(axis=1)

    def rect_sum(r0: int, c0: int, r1: int, c1: int) -> int:  # rows r0..r1-1, columns c0..c1-1
        return int(pre[r1, c1] - pre[r0, c1] - pre[r1, c0] + pre[r0, c0])

    assert rect_sum(0, 0, 3, 4) == g.sum() == 78
    assert rect_sum(1, 1, 3, 3) == g[1:3, 1:3].sum() == 6 + 7 + 10 + 11


def demo_sorting_and_counting():
    """sort, argsort, unique, bincount, searchsorted"""
    a = np.array([3, 1, 2, 3, 3, 1])
    assert np.sort(a).tolist() == [1, 1, 2, 3, 3, 3]
    assert np.argsort(a, kind="stable").tolist() == [1, 5, 2, 0, 3, 4]  # indices that would sort it
    values, counts = np.unique(a, return_counts=True)  # a Counter, but as two arrays
    assert values.tolist() == [1, 2, 3] and counts.tolist() == [2, 1, 3]
    assert np.bincount(a).tolist() == [0, 2, 1, 3]  # counts for 0, 1, 2, 3 (small non-negative ints only)

    s = np.array([10, 20, 30, 40])  # must already be sorted
    assert np.searchsorted(s, 25) == 2  # where 25 would be inserted: the bisect module, vectorised
    # Sorting rows of a 2D array: sort by column 0, then column 1, with lexsort (the LAST key is primary).
    pairs = np.array([[2, 9], [1, 5], [2, 1]])
    order = np.lexsort((pairs[:, 1], pairs[:, 0]))
    assert pairs[order].tolist() == [[1, 5], [2, 1], [2, 9]]


def demo_integer_overflow_trap():
    """NumPy ints are fixed-size (int64) and silently wrap; Python ints never overflow"""
    big = np.array([2**62], dtype=np.int64)
    assert (big * 4).tolist() == [0]  # 2**64 wraps to 0 with no error or warning!
    assert 2**62 * 4 == 2**64  # plain Python is exact

    # Puzzles with huge answers (products, modular exponents, part 2 explosions): do that arithmetic in Python ints,
    # or use dtype=object (slow, but exact).
    exact = np.array([2**62], dtype=object) * 4
    assert exact[0] == 2**64

    # Results are NumPy scalars (np.int64), not Python ints. Convert with int() before big arithmetic,
    # before printing in a submission, or when using them as dictionary keys alongside plain ints.
    total = np.array([1, 2, 3]).sum()
    assert isinstance(total, np.integer) and isinstance(int(total), int)
    # Division with / always gives floats: use // for integer division.
    assert (np.array([7, 8]) / 2).tolist() == [3.5, 4.0] and (np.array([7, 8]) // 2).tolist() == [3, 4]


def demo_when_not_to_use_numpy():
    """Know when plain Python is the better tool"""
    # Each of these is faster to write (and often to run) with ordinary lists, dicts and sets:
    #  - sparse or infinite grids  -> a dict or set of (x, y) / Vec2 keys
    #  - small inputs (< ~1000 items) -> NumPy's per-call overhead outweighs the saving
    #  - step-by-step simulation where each step depends on the previous one -> a normal loop
    #  - graph searches -> collections.deque / heapq / networkx (see examples/networkx_examples.py)
    #  - numbers beyond 64 bits -> Python ints
    # NumPy shines on: dense rectangular grids, per-cell rules, pairwise comparisons, large numeric arrays.
    sparse = {(0, 0), (10**9, 10**9)}  # two points a billion apart: trivial as a set, impossible as a dense array
    assert len(sparse) == 2


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
