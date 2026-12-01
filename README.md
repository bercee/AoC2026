### My solutions to [Advent of Code](https://adventofcode.com/) (Python)

A small helper that downloads the input and example, runs your solution, and submits the answer.
The helper itself uses only the standard library; solutions may use `networkx`, `numpy` and `shapely` (see
`pyproject.toml`). Python 3.11+.

#### How I work on the puzzles

I try to solve each puzzle on my own, without help. Once it has been accepted, I polish the solution and may get a
little help with that, possibly from AI. My original solution stays in the file as commented-out code, so both versions
are visible side by side.

#### Setup

1. Create and activate a virtual environment, then install the project and its dependencies into it:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   pip install -e .
   ```

   Activate it again (`source .venv/bin/activate`) in every new terminal before running any command below. In
   VS Code, select `.venv/bin/python` as the interpreter. Leave the environment with `deactivate`.
2. Log in to adventofcode.com, copy the value of the `session` cookie (browser dev tools -> Storage/Application ->
   Cookies) and put it in `session_id.txt` in this folder (git-ignored). `AOC_SESSION` also works.

#### Daily workflow

```bash
python -m aoc new            # creates solutions/<year>/dayNN.py, downloads input + example (today's day)
python -m aoc new -d 5       # same for an explicit day
python -m aoc new -y 2025 -d 5   # any command takes -y/--year; default is the current year
python -m aoc test 1         # run part 1 against the example
python -m aoc run 1          # run part 1 against your real input
python -m aoc submit 1       # example first, then real input, then submits if the example passed
python -m aoc test           # no part: both parts
```

Each `solutions/<year>/dayNN.py` defines `part1(lines)` and `part2(lines)`, taking the input as a list of lines and returning
the answer. `utils/` holds the reusable helpers: `utils` (`ints`, `blocks`, `grid`, `neighbours`, ...), `utils.vectors` and `utils.unionfind`.

#### Behaviour worth knowing

- Everything is cached under `assets/<year>/dayNN/` (git-ignored, since AoC asks that personal inputs not be
  published). Each page and input is fetched at most once; the puzzle page is refetched only when part 2 is needed.
- The example input and expected answer are scraped from the puzzle text, which is a heuristic. If it guesses wrong,
  edit `example_1.txt`, `example_2.txt` or `example_answers.json` in the day's folder.
- `submit` refuses to resubmit an answer that was already rejected, stops once a part is solved, and respects AoC's
  "wait N minutes" cooldown. Outcomes are logged in `submissions.json`. If the example fails, it won't submit unless
  you pass `--force`.

#### Tests

```bash
python -m unittest discover tests
```

#### Examples

`examples/` is an extensive set of AI-generated code meant to assist learning Python. It is a guided tour of the most
important language features (basics, control flow, functions, f-strings, regex, comprehensions, `collections`,
`itertools`, `math`, classes and dataclasses, search algorithms) as well as external dependencies that can come in handy for
puzzles (`numpy`, `networkx`, `shapely`). Each topic is a module of small `demo_*` functions with explanatory comments,
and each demo checks its results with `assert`, so running the examples also proves they are right.

```bash
python3 -m examples --list            # list the topics
python3 -m examples                   # run every topic
python3 -m examples comprehensions    # run one or more chosen topics
```

Read the source of a topic next to its output.

#### Playground

A scratch space for trying out Python snippets, independent of the solver: `playground/scratch.py` is the file you
edit and `playground/run.py` is a standalone runner (standard library only, it imports nothing from `aoc`).

```bash
python3 playground/run.py                 # run scratch.py once
python3 playground/run.py -w              # watch mode: re-run every time you save the file
python3 playground/run.py other.py        # run any other file the same way
python3 playground/run.py --timeout 5     # stop runaway code after 5 seconds (default 20)
```

- **Isolated:** every run happens in a fresh Python process, so nothing carries over between runs, and a crash or an
  infinite loop (stopped by the timeout) cannot take the runner down.
- **REPL-style output:** a bare expression on its own line is echoed as `[line N] value`, like in the interactive
  interpreter (`None` results are not shown). `print()` works as usual. The first statement of the file is treated as
  its docstring, so a lone string there is not echoed.
- **Tracebacks** show only your own code, not the runner's frames.
- **Project helpers are importable:** `from utils import ints` works in the scratch file.

Only top-level expressions are echoed; inside functions and loops use `print()`.
