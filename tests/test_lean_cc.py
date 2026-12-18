"""3.0.0 (Lean Command Center): the board file and its script, the stop routing, the start line, the intake and Classic.
"""
import json
import os
import re
import tempfile
import threading
import unittest

from zcc_testlib import REPO, SKILL_MAX_BYTES, SKILL_MAX_LINES, load, load_module, save, tool_map_text

board = load_module("board", "skills/zoho-command-center/scripts/board.py")
tb = load_module("takeover_brief_lean", "skills/zoho-command-center/scripts/takeover_brief.py")
SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
START = ("<ID> <short title>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and "
         "tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.")

HANDOFF = """# Handoff: example-shop

## Project rules
- Mode: Command Center
- Active Command Center: Claude since 2026-11-20 09:00 (chat: local_abc)

## Open requests
- 2026-11-20 "fix the footer links" (DONE)
- 2026-11-26 "check the shipping page on mobile" (open)

## Task chats
| Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes |
|---|---|---|---|---|---|---|---|
| ABC1-T5 Footer | Zoho: Closed | example.com | Claude: abc1-t5 / local_1 | S | ARCHIVED | nobody | tasks/ABC1-T5/plan.md |
| ABC1-T7 Shipping | Zoho: Development | example.com | Claude: abc1-t7 / local_2 | M | IMPLEMENTING | the client's OK | tasks/ABC1-T7/plan.md |
Note: ABC1-T5 archived 2026-11-21.

## Changes Made
- 2026-11-20: ABC1-T7 shipping page copy changed on staging.
"""


def flat(path):
    return " ".join(load(path).split())


def project(handoff=HANDOFF, tasks=True):
    d = tempfile.mkdtemp()
    save(os.path.join(d, "handoff.md"), handoff)
    if tasks:
        os.makedirs(os.path.join(d, "tasks"))
    return d


def run(*argv):
    try:
        return board.main(list(argv))
    except board.Fail as e:
        return "FAIL %s" % e


class MigrateTest(unittest.TestCase):
    def test_nothing_lost_and_pointers_left(self):
        d = project()
        out = run("migrate", d)
        self.assertTrue(out.startswith("OK moved 2 open request lines and 2 board rows"), out)
        b = load(os.path.join(d, "board.md"))
        old = HANDOFF.split("## Open requests\n")[1].split("## Changes Made")[0]
        for line in old.splitlines():
            if line.strip() and not line.startswith("## ") and not line.startswith("|---") \
                    and not line.startswith("| Task |"):
                self.assertIn(line.rstrip(" |"), b, line)
        self.assertIn("| Next | Updated |", b)
        h = load(os.path.join(d, "handoff.md"))
        self.assertEqual(h.count("Moved to board.md ("), 2)
        self.assertNotIn("| ABC1-T7", h)
        self.assertIn("## Changes Made", h)
        self.assertEqual(load(os.path.join(d, "tasks", "_migration", "handoff-before-3.0.0.md")), HANDOFF)

    def test_rows_get_the_two_new_cells(self):
        d = project()
        run("migrate", d)
        rows = [l for l in load(os.path.join(d, "board.md")).splitlines() if l.startswith("| ABC1-")]
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(len(board.cells(row)), 10, row)

    def test_idempotent_and_dry_run(self):
        d = project()
        self.assertIn("dry run, nothing written", run("migrate", d, "--dry-run"))
        self.assertFalse(os.path.exists(os.path.join(d, "board.md")))
        self.assertEqual(load(os.path.join(d, "handoff.md")), HANDOFF)
        run("migrate", d)
        before = (load(os.path.join(d, "board.md")), load(os.path.join(d, "handoff.md")))
        self.assertTrue(run("migrate", d).startswith("OK nothing to move"))
        self.assertEqual(before, (load(os.path.join(d, "board.md")), load(os.path.join(d, "handoff.md"))))

    def test_new_project_gets_an_empty_board(self):
        d = project("# Handoff: new-site\n\n## Goal\nRun tasks.\n", tasks=False)
        self.assertTrue(run("migrate", d).startswith("OK board.md created"))
        b = load(os.path.join(d, "board.md"))
        for part in ("## Open requests", "## Task chats", "| Task | Source / status"):
            self.assertIn(part, b)

    def test_no_handoff_fails_and_writes_nothing(self):
        d = tempfile.mkdtemp()
        self.assertTrue(run("migrate", d).startswith("FAIL"))
        self.assertEqual(os.listdir(d), [])


class SetArchiveShowTest(unittest.TestCase):
    def setUp(self):
        self.d = project()
        run("migrate", self.d)

    def test_set_changes_only_that_row(self):
        before = load(os.path.join(self.d, "board.md"))
        out = run("set", self.d, "ABC1-T7", "--set", "Phase=QA", "--set", "Waiting on=QA chat", "--set",
                  "Next=fix qa-1")
        self.assertTrue(out.startswith("OK board ABC1-T7"), out)
        after = load(os.path.join(self.d, "board.md"))
        changed = [(a, b) for a, b in zip(before.splitlines(), after.splitlines()) if a != b]
        self.assertEqual(len(changed), 1)
        row = board.cells(changed[0][1])
        self.assertEqual(row[5:9], ["QA", "QA chat", "tasks/ABC1-T7/plan.md", "fix qa-1"])
        self.assertRegex(row[9], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")

    def test_unknown_task_column_or_pipe_fails(self):
        before = load(os.path.join(self.d, "board.md"))
        self.assertTrue(run("set", self.d, "ABC1-T99", "--set", "Phase=QA").startswith("FAIL no row"))
        self.assertTrue(run("set", self.d, "ABC1-T7", "--set", "Colour=red").startswith("FAIL no column"))
        self.assertTrue(run("set", self.d, "ABC1-T7", "--set", "Next=a | b").startswith("FAIL"))
        self.assertEqual(before, load(os.path.join(self.d, "board.md")))

    def test_new_row_and_replace(self):
        row = "| NEW-1 Test | other | example.com | Codex: new-1 | S | PLAN READY | lead go | tasks/NEW-1/plan.md | go | |"
        self.assertEqual(run("set", self.d, "NEW-1", "--row", row), "OK board NEW-1: row added")
        self.assertEqual(run("set", self.d, "NEW-1", "--row", row.replace("PLAN READY", "QA")),
                         "OK board NEW-1: row replaced")
        self.assertEqual(sum(l.startswith("| NEW-1") for l in load(os.path.join(self.d, "board.md")).splitlines()), 1)
        self.assertTrue(run("set", self.d, "NEW-2", "--row", "| NEW-2 | too few |").startswith("FAIL"))

    def test_lock_two_writers(self):
        errors = []

        def write(i):
            out = run("set", self.d, "ABC1-T7", "--set", "Next=step %d" % i)
            if not out.startswith("OK"):
                errors.append(out)
        threads = [threading.Thread(target=write, args=(i,)) for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        text = load(os.path.join(self.d, "board.md"))
        self.assertEqual(sum(l.startswith("| ABC1-T7") for l in text.splitlines()), 1)
        self.assertFalse(os.path.exists(os.path.join(self.d, "board.md.lock")))

    def test_stale_lock_is_broken(self):
        lock = os.path.join(self.d, "board.md.lock")
        save(lock, "")
        os.utime(lock, (0, 0))
        self.assertTrue(run("set", self.d, "ABC1-T7", "--set", "Next=x").startswith("OK"))

    def test_archive_moves_the_row(self):
        self.assertTrue(run("archive", self.d, "ABC1-T5").startswith("OK board ABC1-T5: 1 row"))
        self.assertNotIn("| ABC1-T5", load(os.path.join(self.d, "board.md")))
        arch = load(os.path.join(self.d, "handoff-archive.md"))
        self.assertIn("## Task chats (archived)", arch)
        self.assertIn("| ABC1-T5 Footer", arch)

    def test_show_lists_open_rows_and_requests(self):
        out = run("show", self.d)
        self.assertIn("Open requests: 2", out)
        self.assertIn("| ABC1-T7 Shipping", out)
        self.assertNotIn("| ABC1-T5 Footer", out)
        self.assertIn("Board: 1 open of 2 rows", out)

    def test_takeover_brief_reads_board_md(self):
        lines = tb.brief(self.d)
        self.assertTrue(any("ABC1-T7 Shipping: IMPLEMENTING" in l for l in lines), lines)


class TaskTabDoesEverythingTest(unittest.TestCase):
    """Re-plan 2 (the lead's model, 27 Nov 2026): the task tab does the whole task; Command Center is the front desk."""

    def test_worker_rules_route_stops_to_the_board_only(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("**Stops go to the board**, never to Command Center", skill)  # 3.6.0: Classic text in classic.md
        self.assertIn("**Everything about a task happens in its task tab**", skill)
        self.assertNotIn("**Talk to Command Center directly at each milestone**", skill)
        self.assertNotIn("EFFORT: <TASK-ID>", skill)

    def test_command_center_is_the_front_desk(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        for words in ("You are the front desk", "**Stateless and short-lived**", "board.py show", "board.py migrate",
                      "board.py archive", "The lead may clear this chat", "**Catch up from the board**",
                      "4. **The plan and the go happen in the task tab**", "5. **QA happens in the task tab**",
                      "6. **The close-out happens in the task tab**", "Task tabs never message you"):
            self.assertIn(words, cc)
        self.assertNotIn("Move to a fresh chat at milestones; never clear yourself", cc)
        start = [l for l in tool_map_text().splitlines()
                 if l.startswith("| Start a task tab")][0]
        self.assertIn("then at once `detach_session` on the new id", start)  # 3.0.4: one button, top level
        self.assertIn("**One way to open the tab, never two**", cc)
        self.assertIn("**Ask once, then the brief**", cc)

    def test_close_out_is_the_tabs(self):
        co = flat(os.path.join(REF, "close-out.md"))
        for words in ('"OK post"', "Request Review", "A client email", "CC: @<name>", "## Zoho comment posted",
                      "Close your browser tabs", "`board.py eod`"):
            self.assertIn(words, co)
        rules = flat(os.path.join(REPO, "shared", "hard-rules.md"))
        self.assertIn("Comments, status changes and client emails only on the lead's OK typed in that task's tab, by "
                      "that tab", rules)
        self.assertIn("## The start transition", load(os.path.join(REF, "how-we-talk.md")))

    def test_fresh_reader_qa(self):
        qa = flat(os.path.join(REF, "qa-chat.md"))
        for words in ("**The fresh reader**", "`Agent`",  # 3.9.0: a reader only for risk "`zcc-reviewer`", "`wp-qa`", "**No subagents**",
                      "QA thread rules", "Checks required: visual", "**Proves every check itself, re-runs what can be wrong**"):
            self.assertIn(words, qa)
        self.assertIn("fresh reader", flat(os.path.join(REPO, "shared", "hard-rules.md")))

    def test_first_reply_names_the_tab(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn('**First reply** (your first message is the start line): name this chat "<TASK-ID> <short '
                      'title>"', skill)
        tm = tool_map_text()
        row = [l for l in tm.splitlines() if l.startswith("| Rename your own chat")][0]
        for words in ('set_session_title', 'UpdateConversation', 'set_thread_title',
                      '[verified: the lead saw it in T3', '[unverified]'):
            self.assertIn(words, row)
        self.assertIn('"<TASK-ID> (2)"', flat(os.path.join(REF, "context-watch.md")))
        self.assertIn("the build skill to load", load(os.path.join(REF, "brief.md")))

    def test_command_center_full_line_and_quiet_archiving(self):  # re-plan 3b
        cc = flat(os.path.join(REF, "command-center.md"))
        for words in ("**Full at 200k**", "no percentages and no heads-up",
                      '"Continue as Command Center: read ai-handoff-summary.md and the board, then carry on."',
                      "**Archive finished tabs quietly**", "Never a tab that is working or waiting on the lead",
                      "archive the old Command Center chat named on the holder line", "do nothing and say nothing"):
            self.assertIn(words, cc)
        self.assertNotIn("safe to clear now", cc)
        tm = tool_map_text()
        row = [l for l in tm.splitlines() if l.startswith("| Archive or revive a chat")][0]
        for words in ("archive_session", "set_thread_archived", "UpdateConversation", "nothing, silently"):
            self.assertIn(words, row)

    def test_context_warning_60_80(self):
        cw = flat(os.path.join(REF, "context-watch.md"))
        for words in ("**150k:** one heads-up line", "**200k** (the lead's limit)",  # 3.9.0: was 60% / 80%
                      "⚠ Context 200k: checkpoint saved. Open a new tab and paste: Continue task <ID>: read "
                      "tasks/<ID>/checkpoint.md, then carry on.", "**No meter**",
                      "**80% of the 5-hour limit:**", "**95% of the 5-hour or the weekly limit:**"):
            self.assertIn(words, cw)
        self.assertIn("past 200k tokens of context", flat(os.path.join(REPO, "shared", "hard-rules.md")))


class EodTest(unittest.TestCase):
    def test_eod_line_appended_under_log(self):
        d = project()
        self.assertTrue(run("eod", d, "ABC1-T7 Shipping: plan ready, M [verified: plan.md written]").startswith("OK eod"))
        self.assertTrue(run("eod", d, "ABC1-T7 Shipping: in review [verified: status read back]").startswith("OK"))
        files = os.listdir(os.path.join(d, "eod"))
        self.assertEqual(len(files), 1)
        text = load(os.path.join(d, "eod", files[0]))
        self.assertIn("## Log", text)
        self.assertRegex(text, r"\n- \d{2}:\d{2} ABC1-T7 Shipping: plan ready")
        self.assertEqual(text.count("ABC1-T7 Shipping"), 2)
        self.assertTrue(run("eod", d, "no tag here").startswith("FAIL"))


class StartLineTest(unittest.TestCase):
    def test_same_start_line_everywhere(self):
        for rel in ("skills/zoho-command-center/references/command-center.md",
                    "skills/zoho-command-center/references/tool-map/shared.md", "README.md"):
            self.assertIn(START, flat(os.path.join(REPO, rel)), rel)
        for rel in ("skills/zoho-command-center/references/command-center.md",
                    "skills/zoho-command-center/references/tool-map/shared.md"):
            text = flat(os.path.join(REPO, rel))
            self.assertIn("`$zoho-command-center `", text, rel)
            self.assertIn("`/zoho-command-center `", text, rel)

    def test_playbook_line_matches_when_present(self):
        playbook = os.path.join(os.path.dirname(REPO), "tasks", "lean-cc", "task-playbook.html")
        if not os.path.exists(playbook):
            self.skipTest("the human guide lives outside the repo")
        text = " ".join(re.sub(r"<[^>]+>", " ", load(playbook)).split()).replace("&lt;", "<").replace("&gt;", ">")
        self.assertRegex(text, r"[A-Z0-9]+-T\d+ [^.]+\. Load the zoho-command-center skill \(Worker rules\)\. Read "
                               r"ai-handoff-summary\.md and tasks/[A-Z0-9-]+/brief\.md\. Plan first")
        self.assertIn("Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on.", text)

    def test_tool_map_has_ide_and_t3(self):
        tm = tool_map_text()
        self.assertIn("## Claude Code in an IDE or terminal", tm)
        self.assertIn("## Start-line mode", tm)
        header = [l for l in tm.splitlines() if l.startswith("| Action |")][0]
        self.assertIn("Claude Code (IDE, terminal), T3 Code", header)
        self.assertIn("Record a stop on the board", tm)


class IntakeTest(unittest.TestCase):
    def test_intake_lines(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        self.assertIn("check the folder for handoff.md, ai-handoff-summary.md and board.md", cc)
        self.assertIn("**Where and access**", cc)
        self.assertIn("the requester's chat the lead pastes", cc)
        self.assertIn("Where and access:", load(os.path.join(REF, "brief.md")))
        self.assertIn("## No cPanel: careful mode", load(os.path.join(REF, "safety.md")))
        self.assertIn("**A local copy is outdated until shown otherwise**", load(os.path.join(REF, "code-quality.md")))
        self.assertIn("pasted logins", flat(os.path.join(REPO, "shared", "hard-rules.md")))

    def test_board_md_is_kept_off_the_web(self):
        self.assertIn('<Files "board.md">', flat(os.path.join(REF, "command-center.md")))
        self.assertIn("check 403 for the handoff files, board.md", flat(os.path.join(REF, "code-quality.md")))


class ClassicAndSizeTest(unittest.TestCase):
    def test_mode_lines_and_classic_file(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("`Mode: Command Center (classic)`", skill)
        classic = flat(os.path.join(REF, "classic.md"))
        for words in ("Move to a fresh chat at milestones; never clear yourself", "Antigravity and Codex: subagent mode",
                      '"GO: <TASK-ID>" means status at the go', "**Talk to Command Center directly at each milestone**",
                      "One signal per stop"):
            self.assertIn(words, classic)

    def test_classic_uses_60_80_too(self):  # the lead's choice for every project, 30 Nov 2026
        classic = flat(os.path.join(REF, "classic.md"))
        for words in ("**60%:** one heads-up line to the lead", "**80%:** checkpoint and reset at the next safe point",
                      "Never work on past 85%", "from 70%, checkpoint at the next safe point"):
            self.assertIn(words, classic)
        self.assertNotIn("**50%:**", classic)
        self.assertNotIn("**75%:** hard cap", classic)

    def test_skill_no_larger_than_2_13_0(self):
        path = os.path.join(SKILL_DIR, "SKILL.md")
        self.assertLessEqual(len(load(path).encode("utf-8")), SKILL_MAX_BYTES)  # 3.4.0: one shared cap (zcc_testlib)
        self.assertLessEqual(len(load(path).splitlines()), SKILL_MAX_LINES)
        version = json.loads(load(os.path.join(REPO, ".claude-plugin", "plugin.json")))["version"]
        self.assertIn("Version: " + version, load(path))  # 3.0.1: follows plugin.json


if __name__ == "__main__":
    unittest.main()
