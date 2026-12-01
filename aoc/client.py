"""Talks to adventofcode.com and caches everything under assets/.

Be a good citizen: every file is fetched at most once, and nothing polls.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from . import parsing

BASE_URL = "https://adventofcode.com"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
# AoC asks automated clients to identify themselves. Deliberately contains no personal details.
USER_AGENT = "personal-aoc-python-helper (cached; no polling)"


class AocError(Exception):
    pass


def session_cookie() -> str:
    env = os.environ.get("AOC_SESSION")
    if env:
        return env.strip()
    path = ROOT / "session_id.txt"
    if path.exists():
        return path.read_text().strip()
    raise AocError(
        "No session cookie. Put the value of your adventofcode.com 'session' cookie into "
        f"{path} (or set AOC_SESSION)."
    )


def _request(url: str, form: dict[str, str] | None = None) -> str:
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Cookie": f"session={session_cookie()}",
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        hint = {
            400: "bad request - is the session cookie missing or expired?",
            401: "not logged in - session cookie expired?",
            404: "not found - has this puzzle been released yet?",
        }.get(e.code, e.reason)
        raise AocError(f"HTTP {e.code} for {url}: {hint}") from e
    except urllib.error.URLError as e:
        raise AocError(f"Could not reach {url}: {e.reason}") from e


def _read_lines(text: str) -> list[str]:
    return text.rstrip("\n").split("\n")


class Puzzle:
    """All cached data and network access for a single day."""

    def __init__(self, year: int, day: int):
        self.year = year
        self.day = day
        self.dir = ASSETS / str(year) / f"day{day:02d}"
        self.url = f"{BASE_URL}/{year}/day/{day}"

    def _file(self, name: str) -> Path:
        return self.dir / name

    def _write(self, name: str, text: str) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        self._file(name).write_text(text)

    # ---- puzzle input ---------------------------------------------------------------------

    def input(self) -> list[str]:
        path = self._file("input.txt")
        if not path.exists():
            print(f"Downloading input for {self.year} day {self.day}...")
            self._write("input.txt", _request(f"{self.url}/input"))
        return _read_lines(path.read_text())

    # ---- puzzle page / examples -------------------------------------------------------------

    def _page(self, need_parts: int = 1) -> str:
        """The puzzle page; re-downloaded if part 2 is needed but the cache predates it."""
        path = self._file("puzzle.html")
        if path.exists():
            cached = path.read_text()
            if len(parsing.articles(cached)) >= need_parts:
                return cached
        print(f"Downloading puzzle page for {self.year} day {self.day}...")
        page = _request(self.url)
        self._write("puzzle.html", page)
        return page

    def example(self, part: int) -> list[str] | None:
        """Example input for a part. Edit assets/.../example_<part>.txt to override."""
        path = self._file(f"example_{part}.txt")
        if not path.exists():
            found = parsing.articles(self._page(part))
            text = parsing.example_input(found[part - 1]) if len(found) >= part else None
            if text is None and part > 1:
                return self.example(1)  # part 2 usually reuses the part 1 example
            if text is None:
                return None
            self._write(f"example_{part}.txt", text + "\n")
        return _read_lines(path.read_text())

    def _answers(self) -> dict[str, str]:
        path = self._file("example_answers.json")
        return json.loads(path.read_text()) if path.exists() else {}

    def example_answer(self, part: int) -> str | None:
        """Expected example answer. Edit assets/.../example_answers.json to fix a wrong guess."""
        answers = self._answers()
        if str(part) not in answers:
            found = parsing.articles(self._page(part))
            guess = parsing.example_answer(found[part - 1]) if len(found) >= part else None
            if guess is None and sys.stdin.isatty():
                guess = input(f"Could not detect the part {part} example answer. Type it (empty to skip): ").strip()
            if not guess:
                return None
            answers[str(part)] = guess
            self._write("example_answers.json", json.dumps(answers, indent=2) + "\n")
        return answers[str(part)]

    # ---- submissions ------------------------------------------------------------------------

    def _submissions(self) -> dict:
        path = self._file("submissions.json")
        return json.loads(path.read_text()) if path.exists() else {"cooldown_until": 0, "parts": {}}

    def _save_submissions(self, data: dict) -> None:
        self._write("submissions.json", json.dumps(data, indent=2) + "\n")

    def solved(self, part: int) -> bool:
        attempts = self._submissions()["parts"].get(str(part), [])
        return any(a["status"] == "correct" for a in attempts)

    def check_can_submit(self, part: int, answer: str) -> None:
        """Raise AocError if submitting would be pointless or premature."""
        subs = self._submissions()
        attempts = subs["parts"].get(str(part), [])
        if any(a["status"] == "correct" for a in attempts):
            raise AocError(f"Part {part} is already solved.")
        for attempt in attempts:
            if attempt["answer"] == answer and attempt["status"] == "wrong":
                raise AocError(f"{answer!r} was already rejected for part {part}: {attempt['message']}")
        remaining = int(subs["cooldown_until"] - time.time())
        if remaining > 0:
            raise AocError(f"Rate limited by AoC: wait another {remaining}s before submitting.")

    def submit(self, part: int, answer: str) -> tuple[str, str]:
        """Submit and record the outcome. Returns (status, message)."""
        self.check_can_submit(part, answer)
        page = _request(f"{self.url}/answer", form={"level": str(part), "answer": answer})
        status, message, wait = parsing.parse_submit_response(page)

        subs = self._submissions()
        if status == "rate_limited":
            subs["cooldown_until"] = time.time() + wait
        else:
            if wait:
                subs["cooldown_until"] = time.time() + wait
            subs["parts"].setdefault(str(part), []).append({
                "answer": answer,
                "status": status,
                "message": message,
                "time": datetime.now().isoformat(timespec="seconds"),
            })
        self._save_submissions(subs)

        if status == "correct":
            # Part 2 (or the star banner) only shows up on a fresh page.
            self._file("puzzle.html").unlink(missing_ok=True)
        return status, message
