"""Z3 for Advent of Code: describe the answer with constraints, let the solver find it.

Z3 is an SMT solver ("Satisfiability Modulo Theories"). You do not write a search algorithm: you declare unknowns,
state facts that must hold about them, and ask "is there an assignment that satisfies all of this?". Z3 either returns
one (a *model*), says there is none (``unsat``), or, rarely, gives up (``unknown``).

It is NOT limited to linear equations over integers. Linear integer arithmetic is just one of the "theories" it knows.
It also handles reals, booleans, fixed-width bit vectors, nonlinear arithmetic, ``Distinct``, if-then-else and more.

Good fit: puzzles that read like "find the values such that ..." (equation systems, reverse-engineering a small
program, scheduling with rules, "minimum number of ... such that ...").
Poor fit: anything you can simply simulate or search step by step, and large pure-LP/ILP problems where a dedicated
solver (scipy.optimize.milp, OR-Tools) is faster. Install with: pip install z3-solver
"""
import z3

from examples import run_demos, show


def demo_solve_a_linear_system():
    """Int variables, Solver, add, check, model: the basic loop"""
    x, y = z3.Ints("x y")  # symbolic unknowns, not numbers: `x + y` builds an expression, it does not compute
    s = z3.Solver()
    s.add(x + y == 10, x - y == 2)  # == on symbolic values builds a constraint (it does not return a bool)
    assert s.check() == z3.sat  # check() is where the solving happens; it returns sat / unsat / unknown
    m = s.model()  # a concrete assignment satisfying every constraint
    show("x, y", (m[x].as_long(), m[y].as_long()))  # m[x] is a Z3 number; .as_long() makes it a Python int
    assert (m[x].as_long(), m[y].as_long()) == (6, 4)
    assert m.eval(x * y).as_long() == 24  # eval() plugs the model into any expression


def demo_unsat_and_integer_vs_real():
    """unsat means proven impossible; Int vs Real changes the answer"""
    x = z3.Int("x")
    s = z3.Solver()
    s.add(2 * x == 7)  # no whole number doubles to 7
    assert s.check() == z3.unsat  # a proof that no integer works, not just "I did not find one"

    r = z3.Real("r")
    s = z3.Solver()
    s.add(2 * r == 7)  # over the rationals there is an exact answer
    assert s.check() == z3.sat
    assert s.model()[r].as_fraction() == z3.Q(7, 2)  # exact 7/2, no floating-point 3.4999999
    show("2*r == 7 over Real", str(s.model()[r]))

    s = z3.Solver()
    s.add(x > 5, x < 3)  # contradictory facts
    assert s.check() == z3.unsat


def demo_all_solutions():
    """Z3 returns ONE model; to list them all, forbid each answer and ask again"""
    x, y = z3.Ints("x y")
    s = z3.Solver()
    s.add(x >= 0, y >= 0, x + y == 5)
    found = []
    while s.check() == z3.sat:
        m = s.model()
        vx, vy = m[x].as_long(), m[y].as_long()
        found.append((vx, vy))
        s.add(z3.Or(x != vx, y != vy))  # "next time, differ from this answer in at least one variable"
    assert sorted(found) == [(0, 5), (1, 4), (2, 3), (3, 2), (4, 1), (5, 0)]
    show("solutions of x+y==5, x,y>=0", len(found))


def min_presses(buttons: list[list[int]], target: list[int]) -> int:
    """Fewest button presses so that counter i ends at exactly target[i]; each button adds 1 to the counters it lists"""
    opt = z3.Optimize()  # a Solver that also accepts an objective to minimise or maximise
    presses = [z3.Int(f"p{j}") for j in range(len(buttons))]  # presses[j] = how often button j is pressed
    for p in presses:
        opt.add(p >= 0)
    for i, want in enumerate(target):
        touching = [presses[j] for j, b in enumerate(buttons) if i in b]
        opt.add(z3.Sum(touching) == want)  # counter i receives exactly `want` presses in total
    total = z3.Sum(presses)
    opt.minimize(total)
    assert opt.check() == z3.sat
    return opt.model().eval(total).as_long()


def demo_optimise():
    """Optimize + minimize: the Advent of Code 2025 day 10 'fewest presses' shape"""
    # The three machines of the puzzle's example; the known answers are 10, 12 and 11 (33 in total).
    machines = [
        ([[3], [1, 3], [2], [2, 3], [0, 2], [0, 1]], [3, 5, 4, 7]),
        ([[0, 2, 3, 4], [2, 3], [0, 4], [0, 1, 2], [1, 2, 3, 4]], [7, 5, 12, 7, 2]),
        ([[0, 1, 2, 3, 4], [0, 3, 4], [0, 1, 2, 4, 5], [1, 2]], [10, 11, 11, 5, 10, 5]),
    ]
    assert [min_presses(b, t) for b, t in machines] == [10, 12, 11]
    show("fewest presses per machine", [min_presses(b, t) for b, t in machines])

    # The small hand-worked machine: buttons A{0,1} B{1,2} C{0,2} D{0}, target (7, 5, 4). Gaussian elimination
    # showed the solutions are (4-D/2, 1+D/2, 3-D/2, D) with D even, so the minimum is 8 at D=0.
    assert min_presses([[0, 1], [1, 2], [0, 2], [0]], [7, 5, 4]) == 8


def demo_beyond_linear_puzzles():
    """Distinct, nonlinear terms and if-then-else: where a plain linear solver cannot follow"""
    # SEND + MORE = MONEY: each letter is a different digit, no leading zeros.
    letters = {c: z3.Int(c) for c in "SENDMORY"}
    s = z3.Solver()
    for v in letters.values():
        s.add(v >= 0, v <= 9)
    s.add(z3.Distinct(*letters.values()))  # "all different" in one constraint
    s.add(letters["S"] != 0, letters["M"] != 0)

    def word(w):  # "SEND" -> 1000*S + 100*E + 10*N + D, still just a linear expression
        return z3.Sum([letters[c] * 10 ** (len(w) - 1 - k) for k, c in enumerate(w)])

    s.add(word("SEND") + word("MORE") == word("MONEY"))
    assert s.check() == z3.sat
    m = s.model()
    sent = {c: m[v].as_long() for c, v in letters.items()}
    assert (sent["S"], sent["E"], sent["N"], sent["D"]) == (9, 5, 6, 7)
    show("SEND + MORE = MONEY", "9567 + 1085 = 10652")
    s.add(z3.Or(*[v != m[v] for v in letters.values()]))  # forbid that answer...
    assert s.check() == z3.unsat  # ...and none is left: the puzzle's solution is unique

    # Nonlinear: multiplying two unknowns is allowed (slower, but fine for small puzzles).
    a, b = z3.Ints("a b")
    s = z3.Solver()
    s.add(a * b == 91, a > 1, b > a)
    assert s.check() == z3.sat
    assert (s.model()[a].as_long(), s.model()[b].as_long()) == (7, 13)

    # If-then-else inside an expression: |n| without a branch.
    n = z3.Int("n")
    s = z3.Solver()
    s.add(z3.If(n < 0, -n, n) == 4, n < 0)
    assert s.check() == z3.sat and s.model()[n].as_long() == -4


def demo_bit_vectors():
    """BitVec: fixed-width integers with real overflow, XOR and shifts (reverse-engineering puzzles)"""
    b = z3.BitVec("b", 8)  # an 8-bit unsigned/two's-complement value; arithmetic wraps around like real hardware
    s = z3.Solver()
    # `<` on bit vectors is a SIGNED compare; z3.ULT / UGT / ULE / UGE are the unsigned ones.
    s.add(z3.ULT(b + 1, b))  # only true when adding 1 overflows
    assert s.check() == z3.sat
    assert s.model()[b].as_long() == 255  # 255 + 1 wraps to 0

    # Work backwards through bit operations: find x with (x ^ 0b1010) << 1 == 0b110100 (8 bits wide).
    x = z3.BitVec("x", 8)
    s = z3.Solver()
    s.add(((x ^ 0b1010) << 1) == 0b110100)
    assert s.check() == z3.sat
    found = s.model()[x].as_long()
    assert ((found ^ 0b1010) << 1) & 0xFF == 0b110100  # confirm with ordinary Python (masking to 8 bits)
    show("x with (x ^ 10) << 1 == 52", found)


def demo_when_not_to_use_z3():
    """Know when another tool is the better fit"""
    # Z3 solves *constraint* problems. For these, something else is simpler or faster:
    #  - you can just simulate the process               -> a normal loop
    #  - shortest path / reachability on a graph         -> BFS / Dijkstra / networkx (examples/search.py)
    #  - large pure linear / integer programs            -> scipy.optimize.milp or OR-Tools CP-SAT
    #  - huge unknown counts (thousands of variables)    -> Z3 can slow down badly; model more cleverly first
    # Pitfalls worth remembering:
    #  - `x == 3` on symbolic values builds a constraint; use z3.is_true(...) / .eval() to get Python values.
    #  - Python's `and` / `or` / `not` do not work on Z3 expressions: use z3.And / z3.Or / z3.Not (or & | ~).
    #  - Mixing Int and Real silently promotes to Real; use ToInt / is_int when you need whole numbers.
    #  - unsat is a proof; unknown means "gave up", so assert sat (or handle unknown) instead of assuming.
    x = z3.Int("x")
    s = z3.Solver()
    s.add(z3.And(x > 0, z3.Or(x == 3, x == 4)))  # And / Or, not `and` / `or`
    assert s.check() == z3.sat and s.model()[x].as_long() in (3, 4)


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()
