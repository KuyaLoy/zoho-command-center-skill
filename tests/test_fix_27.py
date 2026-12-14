"""3.6.1 (item 27): never ask the lead what the project rules in handoff.md already answer."""
import os
import unittest

from zcc_testlib import REPO, load

RULE_COPIES = ("shared/hard-rules.md", "codex/AGENTS-block.md", "antigravity/rules/zcc-hard-rules.md",
               "skills/zoho-command-center/SKILL.md")
HOW_WE_TALK = os.path.join(REPO, "skills", "zoho-command-center", "references", "how-we-talk.md")


def flat(path):
    return " ".join(load(path).split())


class ProjectRulesAnswerTest(unittest.TestCase):
    def test_rule_4_in_every_copy(self):
        for rel in RULE_COPIES:
            text = flat(os.path.join(REPO, rel))
            self.assertIn("4. No guessed defaults: brief, project rules (handoff.md), profile or skill, else ask the "
                          "lead once; never ask what the project rules answer: act on them, say so in one line.",
                          text, rel)

    def test_box_points_to_rule_4(self):
        self.assertIn("A question the project rules in handoff.md answer gets no box: act on the rule and say so in "
                      'one line, e.g. "Handoff files ride with the next commit (project rule)" (hard rule 4).',
                      flat(HOW_WE_TALK))


if __name__ == "__main__":
    unittest.main()
