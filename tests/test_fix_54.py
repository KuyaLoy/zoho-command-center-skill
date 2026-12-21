"""3.12.1 (SKILLS-FIX-54, item 54): the takeover decides option 2 (block the board files) from a read-only check, and
names the old Command Center's tool with the one step that archives it there (Claude, Codex, Antigravity, T3 Code)."""
import os
import re
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module, save

tb = load_module("takeover_brief_54", "skills/zoho-command-center/scripts/takeover_brief.py")
SKILL = os.path.join(REPO, "skills", "zoho-command-center")

# the awanbuyersagency sample (2026-12-21): option 2 was offered although this rule already denies the files
BLOCKED = """# BEGIN WordPress
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteRule . /index.php [L]
</IfModule>
# END WordPress

# BEGIN handoff files (keeps the project notes off the web)
<FilesMatch "^(handoff|handoff-archive|ai-handoff-summary|AGENTS|board)\\.md$">
    Require all denied
</FilesMatch>
# END handoff files
"""
UNBLOCKED = """# BEGIN Private project files
<FilesMatch "^(BUILD-MAP|handoff|ai-handoff-summary|PLAN)\\.md$|^debug\\.log$">
\tRequire all denied
</FilesMatch>
# END Private project files
"""
HANDOFF = """# Handoff: sample

## Project rules
- Mode: Command Center
- Active Command Center: %s
"""


class Project:
    def __init__(self, holder="Claude since 2026-12-21 09:00 (chat: local_abc)", htaccess=None, web=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = self.tmp.name
        save(os.path.join(self.p, "handoff.md"), HANDOFF % holder)
        save(os.path.join(self.p, "board.md"), "# Board\n")
        save(os.path.join(self.p, "handoff-archive.md"), "# Archive\n")
        if web:
            save(os.path.join(self.p, "index.php"), "<?php\n")
        if htaccess is not None:
            save(os.path.join(self.p, ".htaccess"), htaccess)

    def lines(self):
        return tb.brief(self.p)


def option_2_offered(lines):
    """Taking over, step 3: option 2 only when the brief says the board files are served."""
    return any(l.startswith("Board files: served, not blocked") for l in lines)


class BoardFilesTest(unittest.TestCase):
    def test_blocked_sample_gives_no_option_2(self):
        lines = Project(htaccess=BLOCKED).lines()
        self.assertIn("Board files: blocked (.htaccess)", lines)
        self.assertFalse(option_2_offered(lines))

    def test_no_rule_gives_option_2(self):
        for text in (None, UNBLOCKED, "# BEGIN WordPress\n# END WordPress\n"):
            lines = Project(htaccess=text).lines()
            self.assertTrue(option_2_offered(lines), (text, lines))
            line = [l for l in lines if l.startswith("Board files:")][0]
            self.assertIn("board.md", line)

    def test_only_one_file_denied_is_still_served(self):
        one = '<Files "board.md">\nRequire all denied\n</Files>\n'
        line = [l for l in Project(htaccess=one).lines() if l.startswith("Board files:")][0]
        self.assertTrue(line.startswith("Board files: served, not blocked"), line)
        self.assertIn("handoff-archive.md", line)
        self.assertNotIn("board.md,", line)

    def test_other_deny_forms(self):
        for text in ('<Files "board.md">\nDeny from all\n</Files>\n<Files "handoff-archive.md">\nDeny from all\n</Files>\n',
                     "Require all denied\n",  # the whole folder, as step 1 sets up a new one
                     "<IfModule mod_alias.c>\nRedirectMatch 403 ^/(board|handoff-archive)\\.md$\n</IfModule>\n"):
            self.assertIn("Board files: blocked (.htaccess)", Project(htaccess=text).lines(), text)

    def test_a_deny_inside_another_container_does_not_count(self):
        text = '<Directory "/x">\nRequire all denied\n</Directory>\n'
        self.assertTrue(option_2_offered(Project(htaccess=text).lines()))

    def test_not_a_web_root_prints_no_line(self):
        lines = Project(htaccess=None, web=False).lines()
        self.assertFalse(any(l.startswith("Board files:") for l in lines))

    def test_the_head_answer_wins(self):
        pr = Project(htaccess=UNBLOCKED)
        orig = tb.head_status
        try:
            tb.head_status = lambda url: 403
            self.assertTrue(tb.board_files_line(pr.p, http=True).startswith("Board files: blocked (HEAD http://"))
            tb.head_status = lambda url: 200
            pr2 = Project(htaccess=BLOCKED)
            self.assertTrue(tb.board_files_line(pr2.p, http=True).startswith("Board files: served, not blocked (HEAD"))
            tb.head_status = lambda url: None  # the site does not answer: the .htaccess result
            self.assertEqual(tb.board_files_line(pr2.p, http=True), "Board files: blocked (.htaccess)")
        finally:
            tb.head_status = orig

    def test_still_ten_lines_and_read_only(self):
        pr = Project(htaccess=BLOCKED)
        before = sorted(os.listdir(pr.p))
        rows = "".join("| T%d | Zoho | x | Claude: t / x | S | IMPLEMENTING | lead | p |\n" % i for i in range(12))
        save(os.path.join(pr.p, "board.md"), "# Board\n\n## Task chats\n| Task | a | b | c | d | Phase | Waiting | p |\n"
             "|---|---|---|---|---|---|---|---|\n" + rows)
        lines = pr.lines()
        self.assertEqual(len(lines), 10)
        self.assertTrue(lines[-1].startswith("Next: "))
        self.assertTrue(all(len(l) <= 120 for l in lines))
        self.assertEqual(sorted(os.listdir(pr.p)), before)


class OldCommandCenterTest(unittest.TestCase):
    CASES = (
        ("T3 Code since 2026-12-20 18:00 (thread: CC awan)", "T3 Code", "archive the thread in T3 Code"),
        ("Codex desktop since 2026-12-20 18:00 (chat: Command Center - awan)", "Codex", "archive the chat in Codex"),
        ("Antigravity since 2026-12-20 18:00 (conversation: 8f2c)", "Antigravity", "archive the conversation in Antigravity"),
        ("Claude since 2026-12-20 18:00 (chat: local_abc)", "Claude", "archive it in the Claude app"),
    )

    def test_each_tool_gets_its_own_step(self):
        for holder, tool, step in self.CASES:
            line = [l for l in Project(holder=holder).lines() if l.startswith("Old Command Center")][0]
            self.assertTrue(line.startswith("Old Command Center in %s; from another tool: %s" % (tool, step)), line)

    def test_unknown_tool_and_no_holder(self):
        line = tb.old_cc_line("Muse since 2026-12-20")
        self.assertIn("tool unverified", line)
        self.assertIsNone(tb.old_cc_line(None))


class DocsTest(unittest.TestCase):
    def test_command_center_rules(self):
        text = " ".join(load(os.path.join(SKILL, "references", "command-center.md")).split())
        self.assertIn('only when the brief\'s "Board files" line says "served, not blocked"', text)
        self.assertIn("never offered from a guess", text)
        self.assertIn("(any tool, before step 2 overwrites the holder line;", text)
        self.assertIn('In another tool: the brief\'s "Old Command Center" step for the lead (archive it there: T3 Code '
                      'thread, Codex chat, Antigravity conversation, Claude app session)', text)
        self.assertNotIn("when the folder is a web root and they are served", text)  # the 3.12.0 guess

    def test_every_tool_map_has_the_cross_tool_row(self):
        for tool in ("claude", "codex", "antigravity", "t3"):
            text = load(os.path.join(SKILL, "references", "tool-map", tool + ".md"))
            self.assertIn("| The old Command Center in another tool (takeover) |", text, tool)

    def test_changelog(self):
        self.assertIn("## [3.12.1]", load(os.path.join(REPO, "CHANGELOG.md")))


if __name__ == "__main__":
    unittest.main()
