"""Runnable examples of the Python features covered in the tutorial.

Every topic is its own module with several ``demo_*`` functions. Each demo prints a few
results and uses ``assert`` to check them, so running the examples also proves they are right.

Run from the project root:

    python3 -m examples                      # every topic
    python3 -m examples --list               # list the topic names
    python3 -m examples comprehensions       # one or more chosen topics
    python3 -m examples.basics               # a single topic module directly

Read the source of a topic next to its output; the comments explain the "why".
"""

# Order matters: roughly easiest to most advanced, mirroring the tutorial.
TOPICS = [
    "basics",                # variables, types, unpacking, mutability, strings
    "flow",                  # if / for / while / try / with
    "functions",             # parameters, lambdas, decorators, generators, functools
    "fstrings",              # f-strings and other formatting styles
    "strings_and_regex",     # searching, splitting, replacing, regular expressions, parsing input
    "zip_and_match",         # zip and match/case
    "comprehensions",        # list / set / dict / generator comprehensions
    "collections_examples",  # Counter, defaultdict, deque, namedtuple, heapq, bisect
    "itertools_examples",    # itertools
    "math_examples",         # math.prod/gcd/lcm/isqrt/dist, statistics, Fraction, float pitfalls
    "classes_and_modules",   # classes, dunder methods, dataclasses, __name__, context managers
    "search",                # BFS / DFS / Dijkstra / memoised DP, putting it all together
    "numpy_examples",        # NumPy: grids, masks, slicing, broadcasting, prefix sums, pitfalls
    "networkx_examples",     # NetworkX: shortest paths, components, DAGs, cliques, MST, flow
    "shapely_examples",      # Shapely: polygons, covers/contains, intersections, boxes, area, STRtree
    "z3_examples",           # Z3: constraints and optimisation, equation systems, puzzles, bit vectors
    "aoc_style",             # how a solutions/dayNN.py looks, using utils
]


def show(label: str, value: object = None) -> None:
    """Print one result line: ``label -> repr(value)``."""
    print(f"  {label:<44} -> {value!r}")


def run_demos(namespace: dict) -> None:
    """Call every function named ``demo_*`` in a module's namespace, in definition order."""
    for name, obj in list(namespace.items()):
        if name.startswith("demo_") and callable(obj):
            title = (obj.__doc__ or name).strip().splitlines()[0]
            print(f"\n-- {title}")
            obj()
