"""3.15.0 (SKILLS-RELEASE-64): done means done in the Zoho comment, the SEO team's content is final, think as a designer.
Each rule has one home; the hard rules carry all three in short to every tool; draft_check.py warns and never blocks."""
import os
import subprocess
import sys
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
SCRIPT = os.path.join(SKILL, "scripts", "draft_check.py")
dc = load_module("draft_check_64", "skills/zoho-command-center/scripts/draft_check.py")


def flat(rel):
    return " ".join(load(os.path.join(REPO, *rel.split("/"))).split())


def ref(name):
    return flat("skills/zoho-command-center/references/" + name)


class RulesTest(unittest.TestCase):
    def test_every_tool_gets_the_three_rules(self):
        for rel in ("shared/hard-rules.md", "skills/zoho-command-center/SKILL.md", "codex/AGENTS-block.md",
                    "antigravity/rules/zcc-hard-rules.md"):
            text = flat(rel)
            for words in ("The SEO team's content is final", "A done comment says done", "A look change is designed",
                          "ask only when the task can't be finished without it", "a supplied design stays 1:1"):
                self.assertIn(words, text, rel)

    def test_each_rule_has_one_home_and_pointers(self):
        homes = {"- **Done means done**: we are": "close-out.md", "- **The SEO team's content is final**": "how-we-talk.md",
                 "## The design pass": "helper-skills.md"}
        refs = [n for n in os.listdir(os.path.join(SKILL, "references")) if n.endswith(".md")]
        for words, home in homes.items():
            self.assertEqual([n for n in refs if words in ref(n)], [home], words)
        for name, pointer in (("classic.md", "close-out.md > Done means done"),
                              ("how-we-talk.md", "close-out.md > Done means done"),
                              ("brief.md", "how-we-talk.md > Only the task"), ("qa-chat.md", "how-we-talk.md > Only the task"),
                              ("worker.md", "the design pass (helper-skills.md)")):
            self.assertIn(pointer, ref(name), name)

    def test_no_place_for_a_routine_question_but_a_blocker_may_be_asked(self):
        for name in ("close-out.md", "classic.md"):
            self.assertNotIn("to-do for the client only when truly needed", ref(name), name)
        self.assertIn("Only when the task can't be finished without an answer or access", ref("close-out.md"))


class DraftCheckTest(unittest.TestCase):
    def run_draft(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "zoho-draft.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            out = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True, encoding="utf-8")
        return out.returncode, out.stdout

    def test_asks_and_length_remarks_are_flagged_and_never_block(self):
        for kind, line in dc.ASKS:
            code, out = self.run_draft(line)
            self.assertEqual(code, 0, line)
            self.assertIn(kind, out, line)

    def test_a_clean_done_comment_passes(self):
        code, out = self.run_draft(dc.CLEAN)
        self.assertEqual((code, out.strip()), (0, "draft_check: 0 warning(s)"))

    def test_an_unreadable_draft_is_an_error_not_a_pass(self):
        out = subprocess.run([sys.executable, SCRIPT, os.path.join(SKILL, "no-such-draft.md")], capture_output=True)
        self.assertEqual(out.returncode, 2)


if __name__ == "__main__":
    unittest.main()
