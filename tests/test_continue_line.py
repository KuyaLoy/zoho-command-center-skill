"""3.2.1 (the lead, 11 Dec 2026): the continue line comes before the [Clear and continue here] button, a bare
`continue` in a cleared tab works, the board row's Next cell holds the line, and checkpoint times come from `date`."""
import json
import os
import re
import unittest

from zcc_testlib import REPO, SKILL_MAX_BYTES, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
TM = os.path.join(REF, "tool-map")
LINE = "Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on."


def flat(path):
    return " ".join(load(path).split())


def row(tool, name="| Continue after an 80% checkpoint"):
    return next(l for l in load(os.path.join(TM, tool + ".md")).splitlines() if l.startswith(name))


class VersionTest(unittest.TestCase):
    def test_version(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("Version: 3.4.0", skill)
        self.assertEqual(json.loads(load(os.path.join(REPO, ".claude-plugin", "plugin.json")))["version"], "3.4.0")  # 3.3.0 follows
        self.assertIn("## [3.2.1] - 2026-12-11", load(os.path.join(REPO, "CHANGELOG.md")))
        self.assertLessEqual(len(skill.encode("utf-8")), SKILL_MAX_BYTES)  # 3.4.0: one shared cap (zcc_testlib)


class LineBeforeButtonTest(unittest.TestCase):
    def setUp(self):
        self.cw = flat(os.path.join(REF, "context-watch.md"))

    def test_line_then_button(self):
        msg = '"⚠ Context 80%: checkpoint saved. Copy this first, then click Clear and continue here."'
        for words in (msg, "the continue line in its own code block", '"%s"' % LINE,
                      "and only after it one button, [Clear and continue here]",
                      "**The line comes before the button**"):
            self.assertIn(words, self.cw)
        step = self.cw[self.cw.index("**At 80%, clear and continue"):self.cw.index("**Only if the clear")]
        self.assertLess(step.index(msg), step.index(LINE))
        self.assertLess(step.index(LINE), step.index("one button, [Clear and continue here]"))

    def test_the_click_only_clears(self):
        step = self.cw[self.cw.index("**At 80%, clear and continue"):self.cw.index("**Only if the clear")]
        self.assertIn('The click is the lead\'s ask: call `clear_session` ("self")', step)
        self.assertIn("with nothing new to copy", step)
        self.assertNotIn("first say the line he will type next", step)

    def test_claude_row(self):
        cell = row("claude").split(" | ")[1]
        msg = "Copy this first, then click Clear and continue here."
        for words in (msg, "the continue line in its own code block", "and only after it one button",
                      "the line comes before the button, never after the click", 'calls `clear_session` ("self")',
                      "types a bare `continue`", '`get_session` ("self")', "asks for the ID in one line"):
            self.assertIn(words, cell)
        self.assertLess(cell.index(msg), cell.index("[Clear and continue here]"))
        self.assertNotIn("first gives the line he types next", cell)

    def test_every_tool_gives_the_line_in_a_code_block(self):
        self.assertIn("in its own code block (context-watch.md)", row("claude").split(" | ")[2])
        for tool in ("codex", "antigravity", "t3"):
            r = row(tool)
            self.assertIn("gives the lead the continue line in its own code block, so it copies in one click", r)
            self.assertNotIn("gives the lead the continue line (context-watch.md)", r)
        self.assertIn("In every tool the part to paste also stands alone in its own code block", self.cw)
        # The prefixes stay as they were.
        self.assertIn("(In Codex the pasted part starts with `$zoho-command-center `, in Antigravity with "
                      "`/zoho-command-center `.)", self.cw)

    def test_not_a_second_way(self):
        hwt = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("never a button and a paste line in the same reply", hwt)
        self.assertIn("The 80% clear opens no new chat (the same tab): its continue line comes before its button", hwt)


class BareContinueTest(unittest.TestCase):
    def test_context_watch(self):
        cw = flat(os.path.join(REF, "context-watch.md"))
        for words in ("**A bare `continue`** (Claude app)", 'reads its own title with `get_session` ("self")',
                      "takes the task ID from it", "opens `tasks/<ID>/checkpoint.md`",
                      'ask in one line, "Which task ID do I continue?", and wait',
                      "its first message is a continue line or a bare `continue`"):
            self.assertIn(words, cw)
        # The bare continue comes before the continuing chat it hands over to.
        self.assertLess(cw.index("**A bare `continue`**"), cw.index("**The continuing chat**"))

    def test_skill_md_role_pointer(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        role = skill[skill.index("## Which role am I?"):skill.index("- **Command Center:** anything else")]
        self.assertIn("A bare `continue` after a clear: you are the task in your title (context-watch.md).", role)


class BoardAndTimesTest(unittest.TestCase):
    def setUp(self):
        self.cw = flat(os.path.join(REF, "context-watch.md"))

    def test_board_next_holds_the_line(self):
        self.assertIn('(Phase CHECKPOINT, Next: the continue line itself, "%s", so the lead can copy it' % LINE, self.cw)
        self.assertNotIn('Next "continue from checkpoint.md"', self.cw)

    def test_checkpoint_times_from_date(self):
        part = self.cw[self.cw.index("**Real times in the checkpoint**"):self.cw.index("Bring `notes.md`")]
        for words in ("run `date` when you write it", "never estimated, rounded or marked \"~\"",
                      "Shared rules: Real times only"):
            self.assertIn(words, part)

    def test_no_client_task_ids(self):
        # Public repo: no real task IDs in the new text; only the documented example "ABC1-T8".
        for path in (os.path.join(REF, "context-watch.md"), os.path.join(REPO, "CHANGELOG.md")):
            ids = set(re.findall(r"\b[A-Z][A-Z0-9]{1,5}-{1,2}T\d+\b", load(path)))
            self.assertLessEqual(ids, {"ABC1-T8"}, path)


if __name__ == "__main__":
    unittest.main()
