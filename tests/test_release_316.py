"""3.16.0: solid from the start (lean rule 10), and a chat that continues after a clear reads one short section."""
import os
import unittest

from zcc_testlib import SKILL_DIR, load

REF = os.path.join(SKILL_DIR, "references")


def flat(path):
    return " ".join(load(path).split())


class SolidFromTheStartTest(unittest.TestCase):
    def test_the_four_lines(self):
        rule = flat(os.path.join(SKILL_DIR, "SKILL.md")).split("10. **Solid from the start**", 1)[1]
        rule = rule.split("<!-- lean-rules:end -->", 1)[0]
        for words in ("search the whole site for every place and wording the change touches", "0 left before QA",
                      "390, 768, 1024 and 1440", "click and Tab through what changed", "a returning visitor",
                      "the second run changes nothing, the undo works", "live files match the local ones"):
            self.assertIn(words, rule)


class AfterAClearTest(unittest.TestCase):
    def setUp(self):
        self.cw = load(os.path.join(REF, "context-watch.md"))

    def test_the_section_is_first_and_short(self):
        self.assertIn("read only > After a clear", " ".join(self.cw.split()))
        head = self.cw[:self.cw.index("\n## The window")]
        self.assertIn("## After a clear", head)
        self.assertLess(len(head.encode("utf-8")), 1750)
        for words in ("**A bare `continue`**", "**The continuing chat**", "Which task ID do I continue?"):
            self.assertIn(words, head)

    def test_size(self):
        self.assertLess(len(self.cw.encode("utf-8")), 8320)

    def test_the_worker_row_names_only_that_section(self):
        row = next(l for l in load(os.path.join(REF, "worker.md")).splitlines() if l.startswith("| `context-watch.md`"))
        self.assertIn("a continue after a clear: only its > After a clear", row)


if __name__ == "__main__":
    unittest.main()
