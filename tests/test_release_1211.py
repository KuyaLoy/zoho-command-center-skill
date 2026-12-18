"""3.1.0 (the lead, 11 Dec 2026): the 400k window, escalation to max, the design skill line, QA scope lock, budget and
three widths, one task one tab (clear and continue, never a chat under a chat), the tool map split per tool, and a
lean Command Center (board.py show --open and archive --done)."""
import json
import os
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module, save

board = load_module("board_1211", "skills/zoho-command-center/scripts/board.py")
SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
TM = os.path.join(REF, "tool-map")


def flat(path):
    return " ".join(load(path).split())


class VersionTest(unittest.TestCase):
    def test_version_and_size(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("## [3.1.0] - 2026-12-11", load(os.path.join(REPO, "CHANGELOG.md")))  # 3.2.0 pins the version
        self.assertLess(len(skill.splitlines()), 330)
        for line in skill.splitlines()[5:]:
            if not line.startswith("|"):
                self.assertLessEqual(len(line), 120, line[:60])


class WindowTest(unittest.TestCase):
    def test_window_rule(self):
        cw = flat(os.path.join(REF, "context-watch.md"))
        for words in ("auto-compact window of 400k", "500k for an L task or a long build",
                      "read `contextWindow` from `get_usage`",
                      '"Context window is <n>k: run /autocompact 400000 (skill rule: 400k default)"', "set it back with /autocompact 400000",  # 3.4.0 item 24
                      "A chat cannot set it itself", "(`get_usage`'s `autoCompactsAtPercent`; 92% at 400k)",
                      "**150k:**", "**200k** (the lead's limit)", "Never work on past 250k"):  # 3.9.0
            self.assertIn(words, cw)
        for rel in ("context-watch.md", "classic.md"):
            self.assertNotIn("about 97%", flat(os.path.join(REF, rel)), rel)
        self.assertIn("`/autocompact 400000`", load(os.path.join(REPO, "README.md")))
        self.assertIn("contextWindow", flat(os.path.join(REF, "command-center.md")))
        self.assertIn("The context window (Claude)", load(os.path.join(TM, "claude.md")))


class EffortTest(unittest.TestCase):
    def test_medium_work_and_one_jump_to_max(self):
        ts = flat(os.path.join(REF, "task-size.md"))
        for words in ("a minor SEO fix, one blog post, a text edit, a check, an investigation",  # 3.2.0: by difficulty
                      "a step that failed twice, a bug that survived a fix, or a plan that turned risky",
                      "One jump from medium to max, never one level at a time", "[Raise to max]",
                      '`set_session_effort` ("self", max', "Other tools: one line asking the lead to set it",
                      "back to the work effort the same way"):
            self.assertIn(words, ts)
        brief = load(os.path.join(REF, "brief.md"))
        for words in ("Scope: <exactly in, and out>", "Read first:", "Pitfalls:"):
            self.assertIn(words, brief)


class DesignSkillTest(unittest.TestCase):
    def test_design_skill_line(self):
        hs = flat(os.path.join(REF, "helper-skills.md"))
        for words in ("## Design skill", "**hallmark:** a new page or app with no design",
                      "**impeccable:** polish an existing design we own", "**unslop-anything:**", "**shadcn:**",
                      "the plan names one to install (source, licence, what it adds)", "installed after the go",
                      '"Design skill: none (the design is the spec)"', "**The 1:1 guard wins:**"):
            self.assertIn(words, hs)
        self.assertIn("- Design skill: <hallmark | impeccable | unslop-anything | shadcn", load(os.path.join(REF,
                                                                                                         "brief.md")))
        self.assertIn('"Design skill:" for design work', flat(os.path.join(SKILL_DIR, "SKILL.md")))


class QaTest(unittest.TestCase):
    def setUp(self):
        self.qa = flat(os.path.join(REF, "qa-chat.md"))

    def test_scope_lock(self):
        for words in ("**Scope lock**", "the exact pages, files or posts the task changed or named",
                      "The fresh reader checks only that list", "unrelated minor ones are not reported (lean rule 1)",  # 3.9.0
                      "never a fix item", 'No "A or B" option that adds scope',
                      "A fix pass may not add pages to the list", "Scope list (locked before pass 1",
                      "A second reader only for a blocker or major"):  # 3.9.0: one pass
            self.assertIn(words, self.qa)

    def test_tiers_budget_and_cheapest_proof(self):
        for words in ("**Risk tiers**", "(the live status of each URL in scope, forms, payments, tracking, SEO tags)",
                      "L or a go-live gets the full run", "2 or 3 read-only readers",
                      "report what is not checked",
                      "**Cheapest proof first:**", '"add to the skill\'s checks"'):
            self.assertIn(words, self.qa)

    def test_three_widths(self):
        for words in ("three widths, 1440, 768 and 390", "one DOM script run", "no horizontal scroll",
                      "text at least about 14 px on the phone", "tap targets at least 24x24 px (a fail below; under 44 px only a look note)",
                      "one scaled-down screenshot per page per width", "Re-checks look again only at changed pages",
                      "No pixel diff unless the brief or the lead says pixel-perfect",
                      "visual (<1440 and 390 | 1440, 768 and 390>", "after the loading state and one scroll"):
            self.assertIn(words, self.qa)
        self.assertNotIn("full-page screenshots at the widths compared", self.qa)


class OneTaskOneTabTest(unittest.TestCase):
    def setUp(self):
        self.cw = flat(os.path.join(REF, "context-watch.md"))

    def test_order_and_clear_and_continue(self):
        for words in ("**Stay under 200k:**", "run as this tab's own subagents (inside the tab, no sidebar row)",
                      "**At 200k, clear and continue in the same tab**", "[Clear and continue here]",
                      '"Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on."',
                      'call `clear_session` ("self")', '"Resume previous session"',
                      "**Only if the clear is refused or the tool has none:**"):
            self.assertIn(words, self.cw)
        self.assertLess(self.cw.index("**Stay under 200k:**"), self.cw.index("**At 200k, clear and continue"))
        self.assertLess(self.cw.index("**At 200k, clear and continue"), self.cw.index("**Only if the clear"))

    def test_no_side_session_continuation(self):
        self.assertIn("Never a side session, nested tab or chat started by a chat for a continuation", self.cw)
        self.assertIn('never a "(3)" under a "(2)"', self.cw)
        self.assertNotIn("[Open continuation tab]", self.cw)
        claude = load(os.path.join(TM, "claude.md"))
        row = next(l for l in claude.splitlines() if l.startswith("| Continue after a 200k checkpoint"))
        self.assertNotIn("detach_session", row)
        self.assertIn("Never `start_session`, a side session or a nested chat for a continuation", row)

    def test_checkpoint_is_the_one_start_file(self):
        for words in ("checkpoint.md is the one start file", "at most about 60 lines", '"Read next:"',
                      "Update it at every phase end and at 200k", "notes.md and report.md never whole",
                      "re-run only the last finished step's check", "its own reads stay small"):
            self.assertIn(words, self.cw)


class ToolMapSplitTest(unittest.TestCase):
    def test_one_file_per_tool_and_a_short_index(self):
        for name in ("claude.md", "codex.md", "antigravity.md", "t3.md", "shared.md"):
            self.assertTrue(os.path.isfile(os.path.join(TM, name)), name)
        index = load(os.path.join(REF, "tool-map.md"))
        self.assertIn("Read only your tool's", index)
        self.assertLess(len(index.splitlines()), 25)
        self.assertIn("## Claude Code in an IDE or terminal", load(os.path.join(TM, "claude.md")))
        self.assertIn("## Codex mode", load(os.path.join(TM, "codex.md")))
        self.assertIn("## Antigravity mode", load(os.path.join(TM, "antigravity.md")))
        self.assertIn("## T3 Code", load(os.path.join(TM, "t3.md")))
        shared = load(os.path.join(TM, "shared.md"))
        for heading in ("## Start-line mode", "## Subagent mode", "## Browser rules"):
            self.assertIn(heading, shared)

    def test_every_tool_file_has_every_row(self):
        heads = {}
        for name in ("claude.md", "codex.md", "antigravity.md", "t3.md"):
            heads[name] = {l.split("|")[1].strip() for l in load(os.path.join(TM, name)).splitlines()
                           if l.startswith("| ") and not l.startswith("| Provider")}
        common = heads["codex.md"]
        for name in ("antigravity.md", "t3.md"):
            self.assertEqual(heads[name] - {"Claude", "Codex", "Antigravity"}, common - {"Claude", "Codex",
                                                                                         "Antigravity"}, name)
        self.assertTrue({"Rename your own chat", "Set a chat's effort"} <= heads["claude.md"])

    def test_no_pointer_to_a_tool_map_column(self):
        for root, _, files in os.walk(REPO):
            if ".git" in root or os.sep + "tests" in root:
                continue
            for f in files:
                if f.endswith(".md") and f != "CHANGELOG.md":
                    self.assertNotIn("column of `references/tool-map.md`", flat(os.path.join(root, f)), f)


HEAD = ("| Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes "
        "| Next | Updated |")
BOARD = """# Board: example-shop
Intro line.

## Open requests

- 2026-12-01 "fix the footer links". Status: DONE (verified).
- 2026-12-02 "check the shipping page on mobile"
  on phones only. Status: OPEN.
- 2026-12-03 "add a blog" Status: DROPPED (the lead).
- 2026-12-04 "what does the plugin do?". Status: ANSWERED (read-only).
Note line kept as it is.

## Task chats
%s
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ABC1-T5 Footer | Zoho | example.com | Claude: t5 | S | DONE, reviewed | none | tasks/ABC1-T5/plan.md | none | x |
| ABC1-T7 Shipping | Zoho | example.com | Claude: t7 | M | IMPLEMENTING | none | tasks/ABC1-T7/plan.md | QA | x |
| ABC1-T8 Old | Zoho | example.com | Claude: t8 | S | ARCHIVED | none | tasks/ABC1-T8/plan.md | none | x |
""" % HEAD


def call(*argv):
    try:
        return board.main(list(argv))
    except board.Fail as e:
        return "FAIL %s" % e


class BoardOpenAndDoneTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        save(os.path.join(self.d, "board.md"), BOARD)

    def test_show_open_lists_only_what_is_open(self):
        out = call("show", self.d, "--open")
        self.assertIn("Open requests: 1 open of 4", out)
        self.assertIn('"check the shipping page on mobile"', out)
        self.assertIn("on phones only. Status: OPEN.", out)
        for gone in ("fix the footer links", "add a blog", "what does the plugin do", "| ABC1-T5", "| ABC1-T8"):
            self.assertNotIn(gone, out)
        self.assertIn("Board: 1 open of 3 rows", out)
        self.assertIn("| ABC1-T7 Shipping", out)
        self.assertEqual(call("show", "--open", self.d), out)  # either order
        self.assertEqual(load(os.path.join(self.d, "board.md")), BOARD)  # read only

    def test_show_open_cuts_long_lines(self):
        long = BOARD.replace("on phones only. Status: OPEN.", "on phones only. " + "x" * 400 + " Status: OPEN.")
        save(os.path.join(self.d, "board.md"), long)
        out = call("show", self.d, "--open")
        self.assertTrue(all(len(ln) <= 200 for ln in out.splitlines()), out)
        self.assertIn("... (board.md)", out)

    def test_plain_show_is_unchanged(self):
        out = call("show", self.d)
        self.assertIn("| ABC1-T5 Footer", out)
        self.assertNotIn("| ABC1-T8", out)
        self.assertIn("Board: 2 open of 3 rows", out)
        self.assertTrue(call("show", self.d, "--all").startswith("FAIL"))

    def test_archive_done_dry_run_writes_nothing(self):
        out = call("archive", self.d, "--done", "--dry-run")
        self.assertEqual(out, "OK board: 3 open request(s) and 1 row(s) to move (dry run, nothing written)")
        self.assertEqual(load(os.path.join(self.d, "board.md")), BOARD)
        self.assertFalse(os.path.exists(os.path.join(self.d, "handoff-archive.md")))

    def test_archive_done_moves_closed_items_and_keeps_the_rest(self):
        self.assertEqual(call("archive", self.d, "--done"),
                         "OK board: 3 open request(s) and 1 row(s) moved to handoff-archive.md")
        b = load(os.path.join(self.d, "board.md"))
        arch = load(os.path.join(self.d, "handoff-archive.md"))
        for kept in ('"check the shipping page on mobile"', "  on phones only. Status: OPEN.", "Note line kept",
                     "| ABC1-T7 Shipping", "| ABC1-T8 Old", HEAD, "Intro line."):
            self.assertIn(kept, b)
        for moved in ("fix the footer links", "add a blog", "what does the plugin do", "| ABC1-T5 Footer"):
            self.assertNotIn(moved, b)
            self.assertIn(moved, arch)
        self.assertIn("## Open requests (archived)", arch)
        self.assertIn("## Task chats (archived)", arch)
        for line in BOARD.splitlines():  # nothing lost
            self.assertTrue(line in b or line in arch, line)
        self.assertEqual(call("archive", self.d, "--done"), "OK board: 0 open request(s) and 0 row(s) to move")
        self.assertFalse(os.path.exists(os.path.join(self.d, "board.md.lock")))

    def test_archive_done_keeps_an_existing_archive(self):
        save(os.path.join(self.d, "handoff-archive.md"), "# Handoff archive\n\n## Changes Made (archived)\n- old\n")
        call("archive", self.d, "--done")
        arch = load(os.path.join(self.d, "handoff-archive.md"))
        self.assertIn("## Changes Made (archived)\n- old", arch)
        self.assertIn("| ABC1-T5 Footer", arch)

    def test_archive_done_waits_for_the_lock(self):
        lock = os.path.join(self.d, "board.md.lock")
        save(lock, "")
        board_time = board.time
        try:
            board.time = type("T", (), {"time": staticmethod(lambda: os.path.getmtime(lock)),
                                        "sleep": staticmethod(lambda s: None)})
            self.assertTrue(call("archive", self.d, "--done").startswith("FAIL board.md is locked"))
        finally:
            board.time = board_time
        self.assertEqual(load(os.path.join(self.d, "board.md")), BOARD)

    def test_archive_one_task_still_works(self):
        self.assertTrue(call("archive", self.d, "ABC1-T7").startswith("OK board ABC1-T7: 1 row"))
        self.assertTrue(call("archive", self.d, "--done", "--now").startswith("FAIL"))

    def test_command_center_reads_the_filter(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        for words in ("**Lean Command Center**", "A takeover reads only what Switching tools > Taking over, step 1, names", "`board.py show <project> --open`", "never the whole board and "
                      "never `cat`", "one read-only subagent that returns at most 10 lines",
                      "deep research belongs in the task tab", "`board.py archive <project> --done`"):
            self.assertIn(words, cc)
        doc = board.__doc__
        self.assertIn("show <project> --open", doc)
        self.assertIn("archive <project> --done", doc)


if __name__ == "__main__":
    unittest.main()
