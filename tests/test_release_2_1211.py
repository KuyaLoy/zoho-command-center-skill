"""3.2.0 (the lead, 11 Dec 2026): effort by difficulty, the Nova line at a WordPress go-live, and the 3.1.0 leftovers
(board --open, the Codex worker's light start, classic.md row names, the task tab detached at once)."""
import json
import os
import unittest

from zcc_testlib import REPO, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")


def flat(path):
    return " ".join(load(path).split())


class VersionTest(unittest.TestCase):
    def test_version(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("Version: 3.2.0", skill)
        self.assertEqual(json.loads(load(os.path.join(REPO, ".claude-plugin", "plugin.json")))["version"], "3.2.0")
        self.assertIn("## [3.2.0] - 2026-12-11", load(os.path.join(REPO, "CHANGELOG.md")))
        self.assertLess(len(skill.splitlines()), 330)


class EffortByDifficultyTest(unittest.TestCase):
    def test_easy_medium_complicated_high_to_max(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        for words in ("by difficulty: easy or minor (one blog post) medium, complicated (blog + service pages) high to max",
                      "Command Center always high"):
            self.assertIn(words, skill)
        ts = flat(os.path.join(REF, "task-size.md"))
        for words in ("By difficulty, not by task type", "Easy or minor = medium: a minor SEO fix, one blog post",
                      "Complicated = high, max when really needed, whatever the type: blog + service pages",
                      "The brief and the plan name the level and why (easy or minor, or complicated) in one line",
                      "**Command Center: high, always**"):
            self.assertIn(words, ts)
        self.assertNotIn("Medium is the work for SEO tasks, blog posts", ts)
        self.assertIn("complicated", flat(os.path.join(REF, "brief.md")) + ts)
        self.assertIn("effort <medium|high|max for the plan> (<why>)", flat(os.path.join(REF, "brief.md")))


class NovaLineTest(unittest.TestCase):
    def test_close_out_line_never_connected(self):
        co = flat(os.path.join(REF, "close-out.md"))
        self.assertIn('"Nova: <lead> connects and confirms."', co)
        self.assertIn("nova-ready.py", co)
        for root, _dirs, files in os.walk(SKILL_DIR):
            for name in files:
                if name.endswith(".md"):
                    text = load(os.path.join(root, name))
                    self.assertNotIn("Nova is connected", text, name)
                    for line in text.splitlines():
                        if "Nova connected" in line:
                            self.assertIn("Never", line, name)


class LeftoversTest(unittest.TestCase):
    def test_board_open(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        self.assertIn('"EOD": answer from `board.py show <project> --open` (the whole board only on "full board")', cc)

    def test_codex_worker_reads_checkpoint_first(self):
        toml = flat(os.path.join(REPO, "codex", "agents", "zcc-task-worker.toml"))
        self.assertIn("then checkpoint.md first when it exists", toml)
        self.assertNotIn("checkpoint.md and notes.md in that folder", toml)

    def test_classic_row_names(self):
        classic = load(os.path.join(REF, "classic.md"))
        claude = load(os.path.join(REF, "tool-map", "claude.md"))
        for old, new in (("a chat's state)", "A chat's state and effort"),
                         ("the window layout)", "What is on the lead's screen")):
            self.assertNotIn("(tool map: " + old, classic)
            self.assertIn("(tool map: " + new + ")", classic)
            self.assertIn("| " + new + " |", claude)

    def test_task_tab_detached_at_once(self):
        row = [line for line in load(os.path.join(REF, "tool-map", "claude.md")).splitlines()
               if line.startswith("| Start a task tab")][0]
        self.assertIn("then at once `detach_session` on the new id", row)
        self.assertIn("not nested under Command Center", row)
        self.assertIn("detach it to top level at once", flat(os.path.join(REF, "command-center.md")))


if __name__ == "__main__":
    unittest.main()
