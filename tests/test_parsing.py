import unittest

from aoc import parsing

PAGE = """
<main>
<article class="day-desc"><h2>--- Day 1: Test ---</h2>
<p>Consider this example:</p>
<pre><code>3   4
4   3
</code></pre>
<p>The total distance is <code><em>11</em></code>.</p>
</article>
<article class="day-desc"><h2>--- Part Two ---</h2>
<p>For example:</p>
<pre><code>1 &lt; 2
</code></pre>
<p>The score is <em><code>31</code></em>.</p>
</article>
</main>
"""


class ParsingTest(unittest.TestCase):
    def test_articles(self):
        self.assertEqual(len(parsing.articles(PAGE)), 2)

    def test_example_input(self):
        part1, part2 = parsing.articles(PAGE)
        self.assertEqual(parsing.example_input(part1), "3   4\n4   3")
        self.assertEqual(parsing.example_input(part2), "1 < 2")

    def test_example_answer(self):
        part1, part2 = parsing.articles(PAGE)
        self.assertEqual(parsing.example_answer(part1), "11")
        self.assertEqual(parsing.example_answer(part2), "31")

    def test_example_answer_missing(self):
        self.assertIsNone(parsing.example_answer("<article class=\"day-desc\"><p>none</p></article>"))

    def test_submit_responses(self):
        def reply(text):
            return f"<html><body><main><article><p>{text}</p></article></main></body></html>"

        self.assertEqual(parsing.parse_submit_response(reply("That's the right answer! <a>[Continue]</a>"))[0], "correct")
        status, message, _ = parsing.parse_submit_response(reply("That's not the right answer; your answer is too high."))
        self.assertEqual(status, "wrong")
        self.assertIn("too high", message)
        status, _, wait = parsing.parse_submit_response(
            reply("You gave an answer too recently; you have to wait after submitting an answer before trying again. "
                  "You have 4m 12s left to wait."))
        self.assertEqual((status, wait), ("rate_limited", 252))
        status, _, wait = parsing.parse_submit_response(reply("You gave an answer too recently. You have 45s left to wait."))
        self.assertEqual((status, wait), ("rate_limited", 45))
        self.assertEqual(parsing.parse_submit_response(reply("You don't seem to be solving the right level."))[0], "wrong_level")
        self.assertEqual(parsing.parse_submit_response(reply("Something else"))[0], "unknown")


if __name__ == "__main__":
    unittest.main()
