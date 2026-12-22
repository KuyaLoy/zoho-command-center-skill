"""3.12.7 (SKILLS-FIX-57, item 58): a tab still above its brief's effort says so, visibly, at the go and after a clear."""
import os
import unittest

from zcc_testlib import REPO, load

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")


def flat(*parts):
    return " ".join(load(os.path.join(REF, *parts)).split())


class StillAboveTest(unittest.TestCase):
    def test_worker_says_it_at_the_go_and_after_a_clear(self):
        text = flat("worker.md")
        self.assertIn("**Still above** the brief's effort at the go or after a clear", text)
        self.assertIn('one visible line plus a button (no buttons: the line alone), "Still on <max>, switch to <high>?"', text)
        self.assertIn("A line in notes.md alone does not count", text)
        self.assertIn("ends with the plan, unless the lead says max for the build", text)

    def test_the_go_step_and_the_clear_point_to_it(self):
        self.assertIn("the effort read at the go (Still above)", flat("worker.md"))
        chat = flat("context-watch.md").split("**The continuing chat**", 1)[1]
        self.assertIn("worker.md > Still above", chat)

    def test_claude_has_the_button(self):
        self.assertIn("[Switch to <high>]", flat("tool-map", "claude.md"))


if __name__ == "__main__":
    unittest.main()
