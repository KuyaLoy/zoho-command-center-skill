"""3.7.1 (item 30): the brief's effort really gets set: Command Center sets it at the start, the tab reads it."""
import json
import os
import unittest

from zcc_testlib import REPO, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
MAPS = os.path.join(REF, "tool-map")


def flat(path):
    return " ".join(load(path).split())


def row(tool, name):
    for line in load(os.path.join(MAPS, tool + ".md")).splitlines():
        if line.startswith("| " + name + " |"):
            return line
    raise AssertionError("no row %r in %s" % (name, tool))


class CommandCenterSetsEffortTest(unittest.TestCase):
    def setUp(self):
        self.cc = flat(os.path.join(REF, "command-center.md"))

    def test_effort_set_and_confirmed_right_after_the_start(self):
        self.assertIn("Right after you start a tab, set its effort to the brief's level and confirm it from its "
                      "session info (tool map: Set a chat's effort); refused or another level shown: one line to "
                      "the lead to set it.", self.cc)

    def test_scheduled_start_is_caught_by_the_first_reply(self):
        self.assertIn("A scheduled start has no effort setting: its tab's first reply catches it.", self.cc)

    def test_claude_bullet_points_to_the_effort_rule(self):
        self.assertIn("Its effort: set and confirmed at once (Effort, above).", self.cc)
        self.assertNotIn("Its effort: the tab's first-reply check asks the lead when it differs from the brief.",
                         self.cc)


class TabReadsItsEffortTest(unittest.TestCase):
    def setUp(self):
        self.skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))

    def test_first_reply_reads_the_real_effort_and_notes_it(self):
        self.assertIn("read your real effort (tool map: Set a chat's effort; never assume) into notes.md; not the "
                      "brief's (or max on \"use max\"): ask the lead in one line; again at the go.",
                      self.skill)
        self.assertNotIn("check your effort against the brief's", self.skill)


class ToolMapsTest(unittest.TestCase):
    def test_claude_start_sets_the_effort_after_the_detach(self):
        start = row("claude", "Start a task tab (one way per reply, never a button and a paste line together; "
                              "Classic: classic.md)")
        self.assertIn("then `set_session_effort` (the new id, the brief's level; the app may ask the lead to "
                      "approve) and `get_session` on it to confirm", start)

    def test_claude_effort_row_button_and_scheduled_start(self):
        effort = row("claude", "Set a chat's effort")
        self.assertIn("Command Center sets it right after the start (row \"Start a task tab\")", effort)
        self.assertIn("a scheduled run has no effort setting and starts at the app's default", effort)
        self.assertIn("the button [Set to <level>]: the click is the lead's ask, so the tab calls "
                      "`set_session_effort` (\"self\", that level;", effort)
        self.assertNotIn("the lead sets it in the tab (a detached tab is not linked to Command Center", effort)

    def test_every_tool_map_says_how_the_tab_reads_its_effort(self):
        for tool in ("claude", "codex", "antigravity", "t3"):
            cells = row(tool, "Set a chat's effort").strip().strip("|").split(" | ")[1:]
            self.assertTrue(cells)
            for cell in cells:  # every column a tab can run in (QA pass 1)
                self.assertIn("first reply", cell, tool)


class TaskSizeTest(unittest.TestCase):
    def test_no_claim_that_a_chat_cannot_raise_its_own(self):
        size = flat(os.path.join(REF, "task-size.md"))
        self.assertNotIn("a chat cannot raise its own", size)
        self.assertIn("Claude: on the lead's click (tool map: Set a chat's effort)", size)


class VersionTest(unittest.TestCase):
    def test_version_3_7_1(self):
        self.assertIn("Version: 3.7.1", load(os.path.join(SKILL_DIR, "SKILL.md")))
        with open(os.path.join(REPO, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["version"], "3.7.1")
        self.assertIn("## [3.7.1] - 2026-12-15", load(os.path.join(REPO, "CHANGELOG.md")))


if __name__ == "__main__":
    unittest.main()
