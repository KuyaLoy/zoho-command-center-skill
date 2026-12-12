"""3.5.0 (F12, F3): board.py stop writes the row, the notes.md Stops line and the report in one call; a phase with a
state prefix ("✓ DONE") counts as DONE everywhere; archive --done --review also moves IN REVIEW rows."""
import os
import re
import tempfile
import unittest

from zcc_testlib import load, load_module, save

board = load_module("board", "skills/zoho-command-center/scripts/board.py")


def row(task, phase):
    return board.row_line([task, "lead", "site", "Claude: x", "M", phase, "-", "plan", "-", "-"])


class BoardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        text = board.board_template("Test") + "\n".join(
            [row("ABC1-T8", "BUILD"), row("ABC1-T9", "\u2713 DONE"), row("ABC1-T10", "IN REVIEW")]) + "\n"
        save(os.path.join(self.root, "board.md"), text)
        save(os.path.join(self.root, "tasks", "ABC1-T8", "notes.md"), "# notes\n\n## Stops\n- old stop\n\n## Later\nx\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_stop_one_call(self):
        out = board.main(["stop", self.root, "ABC1-T8", "plan ready", "plan.md written",
                          "--next", "the go", "--waiting", "the lead"])
        self.assertTrue(out.startswith("OK board ABC1-T8"), out)
        self.assertIn("PLAN READY: ABC1-T8 plan.md written. Decisions: none. Next: the go \u2014 waiting on the lead",
                      out)
        b = load(os.path.join(self.root, "board.md"))
        self.assertIn("| PLAN READY | the lead |", b)
        notes = load(os.path.join(self.root, "tasks", "ABC1-T8", "notes.md"))
        stops = notes[notes.index("## Stops"):notes.index("## Later")]
        self.assertIn("- old stop\n", stops)
        self.assertRegex(stops, r"- \d{4}-\d\d-\d\d \d\d:\d\d PLAN READY: plan.md written\. Next: the go")
        self.assertIn("## Later\nx", notes)

    def test_stop_needs_next_and_waiting(self):
        with self.assertRaises(board.Fail):
            board.main(["stop", self.root, "ABC1-T8", "BLOCKED", "why", "--next", "x"])

    def test_stop_adds_a_stops_section(self):
        board.main(["stop", self.root, "ABC1-T10", "BLOCKED", "login expired", "--next", "sign in",
                    "--waiting", "the lead", "--decisions", "none taken"])
        notes = load(os.path.join(self.root, "tasks", "ABC1-T10", "notes.md"))
        self.assertIn("## Stops\n- ", notes)

    def test_new_stops_section_goes_at_the_top(self):
        save(os.path.join(self.root, "tasks", "ABC1-T10", "notes.md"), "# T10 notes\n\n## 2026-12-12 start\n- log\n")
        board.main(["stop", self.root, "ABC1-T10", "PLAN READY", "plan written", "--next", "go", "--waiting", "lead"])
        notes = load(os.path.join(self.root, "tasks", "ABC1-T10", "notes.md"))
        self.assertTrue(notes.startswith("# T10 notes\n\n## Stops\n- "), notes)
        self.assertLess(notes.index("## Stops"), notes.index("## 2026-12-12 start"))

    def test_later_stops_stay_under_the_heading_with_a_preamble(self):
        save(os.path.join(self.root, "tasks", "ABC1-T10", "notes.md"),
             "# T10 notes\nTask: x\n- 2026-12-04 18:47 Tab started.\n- 2026-12-04 19:10 Plan written.\n")
        for why in ("first", "second", "third"):
            board.main(["stop", self.root, "ABC1-T10", "BLOCKED", why, "--next", "n", "--waiting", "lead"])
        notes = load(os.path.join(self.root, "tasks", "ABC1-T10", "notes.md"))
        stops = re.findall(r"^- \d{4}-\d\d-\d\d \d\d:\d\d BLOCKED: (\w+)\.", notes, re.M)
        self.assertEqual(stops, ["first", "second", "third"])
        self.assertLess(notes.index("third"), notes.index("Task: x"))
        self.assertTrue(notes.rstrip().endswith("Plan written."), notes)

    def test_part_done_stays_open(self):
        save(os.path.join(self.root, "board.md"), board.board_template("Test") + "\n".join(
            [row("ABC1-T1", "PART DONE"), row("ABC1-T2", "NOT DONE YET"), row("ABC1-T3", "DONE 12 Dec")]) + "\n")
        shown = board.show(self.root, True)
        self.assertIn("ABC1-T1", shown)
        self.assertIn("ABC1-T2", shown)
        self.assertNotIn("ABC1-T3", shown)
        self.assertIn("1 row(s)", board.main(["archive", self.root, "--done", "--dry-run"]))

    def test_prefixed_done_is_done(self):
        shown = board.show(self.root, True)
        self.assertNotIn("ABC1-T9", shown)
        out = board.main(["archive", self.root, "--done"])
        self.assertIn("1 row(s)", out)

    def test_archive_review_moves_in_review(self):
        out = board.main(["archive", self.root, "--done", "--review"])
        self.assertIn("2 row(s)", out)
        self.assertNotIn("ABC1-T10", load(os.path.join(self.root, "board.md")))
        self.assertIn("ABC1-T10", load(os.path.join(self.root, "handoff-archive.md")))
        self.assertTrue(re.search(r"ABC1-T8", load(os.path.join(self.root, "board.md"))))


if __name__ == "__main__":
    unittest.main()
