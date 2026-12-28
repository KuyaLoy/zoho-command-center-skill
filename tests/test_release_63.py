"""3.14.0 (SKILLS-RELEASE-63): a lighter takeover (one file, one command), a lighter task tab start, requests that close
themselves, and one test per hard rule so a slimmer SKILL.md never loses one."""
import os
import re
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module, save

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
tb = load_module("takeover_brief_63", "skills/zoho-command-center/scripts/takeover_brief.py")
board = load_module("board_63", "skills/zoho-command-center/scripts/board.py")
HEAD = ("| Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes | Next "
        "| Updated |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
CHAT = "local_002d8e98-0cfc-4847-80aa-8f7621a93992"


def flat(rel):
    return " ".join(load(os.path.join(SKILL, *rel.split("/"))).split())


def row(task, phase):
    return "| %s x | Zoho | site | Claude: %s / local_x | S | %s | lead | tasks/%s/plan.md | - | 2026-12-28 09:00 |\n" % (
        task, task, phase, task)


class Project:
    def __init__(self, requests="", rows="", updated="2026-12-20 09:00", entry="2026-12-20 08:00", rules=""):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = self.tmp.name
        self.put("handoff.md", "# Handoff: sample\n\n## Project rules\n- Mode: Command Center\n- Active Command Center: "
                 "Claude since 2026-12-28 09:00 (chat: %s, \"take over\"); before: local_old\n%s\n## Changes Made\n- %s: x\n"
                 % (CHAT, rules, entry))
        self.put("ai-handoff-summary.md", "# AI handoff summary: sample\nUpdated: %s | By: x\n\n## Next action\n- go\n" % updated)
        self.put("board.md", "# Board: sample\n\n## Open requests\n%s\n## Task chats\n%s%s" % (requests, HEAD, rows))

    def put(self, rel, text):
        path = os.path.join(self.p, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        save(path, text)

    def board(self):
        return load(os.path.join(self.p, "board.md"))


class OneCommandTest(unittest.TestCase):
    def test_full_prints_all_a_takeover_needs_and_writes_nothing(self):
        pr = Project(rows=row("ABC1-T1", "QA") + row("ABC1-T2", "DONE"))
        pr.put("tasks/ABC1-T1/notes.md", "# n\n\n## Stops\n- 2026-12-27 10:00 PLAN READY: a\n- 2026-12-28 08:30 QA: checking\n")
        before = {f: os.path.getmtime(os.path.join(pr.p, f)) for f in os.listdir(pr.p)}
        out = tb.full(pr.p, http=False)
        self.assertIn("Old chat: %s\n" % CHAT, out)  # the full id: a cut one sent the chat to a list of all chats
        self.assertIn("Holder line: handoff.md line 5\n", out)
        self.assertIn("Summary: current", out)
        self.assertIn("- ABC1-T1: 2026-12-28 08:30 QA: checking", out)
        self.assertNotIn("- ABC1-T2:", out)
        for part in ("== Brief (draft)", "== Board (board.py show --open)", "Board: 1 open of 2 rows",
                     "== ai-handoff-summary.md", "== Usage"):
            self.assertIn(part, out)
        self.assertEqual({f: os.path.getmtime(os.path.join(pr.p, f)) for f in os.listdir(pr.p)}, before)

    def test_stale_summary_missing_board_and_old_rules(self):
        for entry, state in (("2026-12-20 09:30", "stale"), ("2026-12-21", "stale"), ("2026-12-20", "current")):
            pr = Project(entry=entry)
            self.assertIn("Summary: " + state, tb.full(pr.p, http=False), entry)
        pr = Project(rules='- the lead: "Command Center resets at 35%"\n')
        os.remove(os.path.join(pr.p, "board.md"))
        out = tb.full(pr.p, http=False)
        self.assertIn("Board: none (run board.py migrate)", out)
        self.assertIn("Old rules: resets at 35%", out)

    def test_the_file_says_one_command_and_nothing_else(self):
        text = flat("references/takeover.md")
        self.assertIn("takeover_brief.py <project folder> --full`", text)
        self.assertIn("**Nothing else before the lead's command**", text)
        self.assertIn("No Python: read", text)
        self.assertIn("also `references/takeover.md`, in the same call", flat("SKILL.md"))


class RequestsCloseThemselvesTest(unittest.TestCase):
    REQ = '- 2026-12-20 lead: "a". Status: LOGGED item 3. Status: OPENED %s\n'

    def test_done_task_closes_its_request(self):
        pr = Project(requests=self.REQ % "ABC1-T1", rows=row("ABC1-T1", "QA"))
        self.assertIn("1 open request(s) set DONE", board.set_row(pr.p, "ABC1-T1", ["Phase=DONE"], None))
        self.assertRegex(pr.board(), r"OPENED ABC1-T1 Status: DONE \(ABC1-T1, ")
        self.assertIn("1 open request(s) and 1 row(s) moved", board.main(["archive", pr.p, "--done"]))

    def test_stays_open(self):
        for req, phase in ((self.REQ % "ABC1-T1 and ABC1-T2", "DONE"), (self.REQ % "ABC1-T1", "IN REVIEW"),
                           ('- lead: "b". Status: PARKED, see ABC1-T1\n', "DONE"), (self.REQ % "a new task", "DONE"),
                           (self.REQ % "ABC1-T1, LOGO", "DONE"), (self.REQ % "ABC1-T1 (zoho) and 8B-1218", "DONE")):
            pr = Project(requests=req, rows=row("ABC1-T1", "QA") + row("ABC1-T2", "QA") + row("LOGO", "IMPLEMENTING"))
            board.set_row(pr.p, "ABC1-T1", ["Phase=%s" % phase], None)
            self.assertNotIn("Status: DONE", pr.board(), (req, phase))

    def test_a_follow_up_on_a_finished_task_stays_open(self):
        pr = Project(requests=self.REQ % "ABC1-T1", rows=row("ABC1-T1", "DONE") + row("ABC1-T2", "QA"))
        board.set_row(pr.p, "ABC1-T2", ["Phase=DONE"], None)
        board.set_row(pr.p, "ABC1-T1", ["Next=x"], None)
        self.assertNotIn("Status: DONE", pr.board())
        board.set_row(pr.p, "ABC1-T1", ["Phase=IMPLEMENTING"], None)
        board.set_row(pr.p, "ABC1-T1", ["Phase=DONE"], None)
        self.assertIn("Status: DONE (ABC1-T1, ", pr.board())

    def test_two_tasks_one_already_archived(self):
        pr = Project(requests=self.REQ % "ABC1-T1, ABC1-T2", rows=row("ABC1-T1", "DONE") + row("ABC1-T2", "QA"))
        board.main(["archive", pr.p, "ABC1-T1"])
        board.main(["stop", pr.p, "ABC1-T2", "DONE", "shipped", "--next", "nothing", "--waiting", "nobody"])
        self.assertIn("Status: DONE (ABC1-T1, ABC1-T2, ", pr.board())


class ReaderFindingsTest(unittest.TestCase):
    """What the fresh reader of 3.14.0 found in the --full output."""

    def test_only_stop_lines_count(self):
        pr = Project(rows=row("ABC1-T1", "QA"))
        pr.put("tasks/ABC1-T1/notes.md", "# n\n## Stops\n- 2026-12-28 08:30 PLAN READY: a\n\nLog\n- 2026-12-28 08:40 reader started\n")
        self.assertIn("- ABC1-T1: 2026-12-28 08:30 PLAN READY: a", tb.full(pr.p, http=False))

    def test_the_old_chat_is_the_one_in_the_chat_part(self):
        pr = Project()
        for holder, want in (("Codex since 2026-12-28 (chat: Command Center - x); before: local_old1", "Command Center - x"),
                             ("Claude since 2026-12-28 (chat: CC / local_new); before: local_old1", "local_new")):
            pr.put("handoff.md", "# Handoff: s\n\n## Project rules\n- Mode: Command Center\n- Active Command Center: %s\n" % holder)
            self.assertIn("Old chat: %s\n" % want, tb.full(pr.p, http=False))

    def test_no_mode_asks_first(self):
        pr = Project()
        pr.put("handoff.md", "# Handoff: s\n\n## Project rules\n- x\n")
        os.remove(os.path.join(pr.p, "board.md"))
        out = tb.full(pr.p, http=False)
        self.assertIn("Mode: none: ask the lead once", out)
        self.assertIn("Holder line: none: add it", out)
        self.assertNotIn("board.py migrate", out)
        self.assertIn('"Mode: none" in the output: write nothing', flat("references/takeover.md"))

    def test_no_false_old_rule_or_stale_summary(self):
        pr = Project(entry="2099-01-15 deadline", rules="- Command Center never relays the go\n- Subagent mode: off\n- Default branch: main\n")
        out = tb.full(pr.p, http=False)
        self.assertNotIn("Old rules:", out)
        self.assertIn("Summary: current", out)

    def test_board_hygiene_is_named_in_the_core(self):
        self.assertIn("Board hygiene there at each milestone too", flat("references/cc-core.md"))


class HardRulesStayTest(unittest.TestCase):
    """The words each hard rule cannot lose, in SKILL.md (all tools: shared/hard-rules.md, test_rules.py)."""
    RULES = {1: "open the skill section you need", 2: "No check reported without its output",
             3: "Copy kit files (prefix swap only) and source text verbatim", 4: "No guessed defaults",
             5: "No secrets (passwords, keys, pasted logins)", 6: "each on its draft",
             7: "No change anywhere before the lead types the go", 8: "Only the task, plus connected work",
             9: "Your state at the front of your title", 10: "Checkpoint and clear past 320k",
             11: "A fresh reader only for risk"}

    def test_each_hard_rule(self):
        text = load(os.path.join(SKILL, "SKILL.md"))
        part = text[text.index("## Hard rules"):text.index("## Shared rules")]
        rules = {int(n): " ".join(body.split()) for n, body in re.findall(r"^(\d+)\. (.+?)(?=^\d+\. |\Z)", part, re.M | re.S)}
        self.assertEqual(sorted(rules), list(range(1, 12)))
        for n, words in self.RULES.items():
            self.assertIn(words, rules[n], n)


class TaskTabStartTest(unittest.TestCase):
    def test_window_check_without_context_watch(self):
        worker = load(os.path.join(SKILL, "references", "worker.md"))
        self.assertIn("run /autocompact 400000", " ".join(worker.split()))
        rows = [l for l in worker.splitlines() if l.startswith("| `context-watch.md`")]
        self.assertEqual(len(rows), 1)
        self.assertNotIn("first reply", rows[0])


if __name__ == "__main__":
    unittest.main()
