"""3.0.0 (Lean Command Center): the board file and its script, the stop routing, the start line, the intake and Classic.
"""
import os
import re
import tempfile
import threading
import unittest

from zcc_testlib import REPO, load, load_module, save

board = load_module("board", "skills/zoho-command-center/scripts/board.py")
tb = load_module("takeover_brief_lean", "skills/zoho-command-center/scripts/takeover_brief.py")
SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
START = ("Task <ID>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and "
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


class StopRoutingTest(unittest.TestCase):
    def test_worker_rules_route_stops_to_the_board(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("**Stops go to the board**", skill)
        self.assertIn("Message Command Center (tool map) only for DONE (after QA 0), BLOCKED, QA STUCK, CHECKPOINT, "
                      "PAUSED and anything that needs Zoho", skill)
        self.assertIn("PLAN READY, WAITING, PART DONE and questions stay in this chat and on the board", skill)
        self.assertNotIn("**Talk to Command Center directly at each milestone**", skill)

    def test_command_center_is_woken_only_when_needed(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        for words in ("**Stateless and short-lived**", "**Woken only when needed**", "**Wake notes off**",
                      "board.py show", "board.py migrate", "board.py archive", "the lead may clear"):
            self.assertIn(words.replace("the lead may clear", "The lead may clear"), cc)
        self.assertNotIn("Move to a fresh chat at milestones; never clear yourself", cc)
        start = [l for l in load(os.path.join(REF, "tool-map.md")).splitlines()
                 if l.startswith("| Start a task, QA or review chat")][0]
        self.assertIn("wake_when_done false", start)

    def test_start_transition_is_the_task_chats(self):
        rules = flat(os.path.join(REPO, "shared", "hard-rules.md"))
        self.assertIn("the start transition at the go by the task chat (Classic, subagents: Command Center)", rules)
        self.assertIn("Comments and Request Review only on the lead's OK", rules)
        talk = load(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("## The start transition", talk)
        self.assertIn('"EFFORT: <TASK-ID>', flat(os.path.join(SKILL_DIR, "SKILL.md")))

    def test_qa_is_started_by_the_task_chat(self):
        qa = flat(os.path.join(REF, "qa-chat.md"))
        for words in ("**Start QA yourself**", "**The QA brief** (template; Command Center's brief.md stays the scope",
                      "Checks required: visual", "QA 0: send Command Center DONE"):
            self.assertIn(words, qa)


class StartLineTest(unittest.TestCase):
    def test_same_start_line_everywhere(self):
        for rel in ("skills/zoho-command-center/references/command-center.md",
                    "skills/zoho-command-center/references/tool-map.md", "README.md"):
            self.assertIn(START, flat(os.path.join(REPO, rel)), rel)
        for rel in ("skills/zoho-command-center/references/command-center.md",
                    "skills/zoho-command-center/references/tool-map.md"):
            text = flat(os.path.join(REPO, rel))
            self.assertIn("`$zoho-command-center `", text, rel)
            self.assertIn("`/zoho-command-center `", text, rel)

    def test_playbook_line_matches_when_present(self):
        playbook = os.path.join(os.path.dirname(REPO), "tasks", "lean-cc", "task-playbook.html")
        if not os.path.exists(playbook):
            self.skipTest("the human guide lives outside the repo")
        text = " ".join(re.sub(r"<[^>]+>", " ", load(playbook)).split())
        self.assertIn(START, text.replace("&lt;", "<").replace("&gt;", ">"))

    def test_tool_map_has_ide_and_t3(self):
        tm = load(os.path.join(REF, "tool-map.md"))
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

    def test_skill_no_larger_than_2_13_0(self):
        path = os.path.join(SKILL_DIR, "SKILL.md")
        self.assertLessEqual(len(load(path).encode("utf-8")), 20958)
        self.assertLessEqual(len(load(path).splitlines()), 213)
        self.assertIn("Version: 3.0.0", load(path))


if __name__ == "__main__":
    unittest.main()
