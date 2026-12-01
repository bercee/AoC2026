"""Pure HTML parsing helpers (no network, no file access), so they are easy to test."""
import html
import re

ARTICLE_RE = re.compile(r'<article class="day-desc">(.*?)</article>', re.S)
PRE_RE = re.compile(r"<pre><code>(.*?)</code></pre>", re.S)
EM_CODE_RE = re.compile(r"<code><em>(.*?)</em></code>|<em><code>(.*?)</code></em>", re.S)
RESPONSE_RE = re.compile(r"<main>(.*?)</main>", re.S)
WAIT_RE = re.compile(r"(?:(\d+)\s*m)?\s*(?:(\d+)\s*s)\s+left to wait")
TAG_RE = re.compile(r"<[^>]+>")


def strip_tags(fragment: str) -> str:
    return html.unescape(TAG_RE.sub("", fragment))


def articles(page: str) -> list[str]:
    """One entry per revealed part of the puzzle (1 before part 1 is solved, 2 after)."""
    return ARTICLE_RE.findall(page)


def example_input(article: str) -> str | None:
    """First <pre><code> block of the article, which is almost always the example."""
    match = PRE_RE.search(article)
    return strip_tags(match.group(1)).rstrip("\n") if match else None


def example_answer(article: str) -> str | None:
    """Last emphasised code after the example block, e.g. <code><em>11</em></code>.

    This is a heuristic and will occasionally be wrong or missing.
    """
    pre = PRE_RE.search(article)
    start = pre.end() if pre else 0
    found = [m.group(1) or m.group(2) for m in EM_CODE_RE.finditer(article, start)]
    return strip_tags(found[-1]).strip() if found else None


def parse_submit_response(page: str) -> tuple[str, str, int]:
    """Classify the reply to an answer submission.

    Returns (status, message, wait_seconds) where status is one of:
    correct, wrong, rate_limited, wrong_level, unknown.
    """
    match = RESPONSE_RE.search(page)
    message = " ".join(strip_tags(match.group(1) if match else page).split())
    lowered = message.lower()
    wait = 0
    wait_match = WAIT_RE.search(message)
    if wait_match:
        wait = int(wait_match.group(1) or 0) * 60 + int(wait_match.group(2))

    if "that's the right answer" in lowered:
        status = "correct"
    elif "answer too recently" in lowered:
        status = "rate_limited"
    elif "not the right answer" in lowered:
        status = "wrong"
    elif "solving the right level" in lowered:
        status = "wrong_level"
    else:
        status = "unknown"
    return status, message, wait
