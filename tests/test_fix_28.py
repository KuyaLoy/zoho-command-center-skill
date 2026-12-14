"""3.6.2 (item 28): a takeover moves an old-layout board to board.md itself, never as an option for the lead."""
import os
import unittest

from test_lean_cc import HANDOFF, project, run
from zcc_testlib import REPO, load

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")


def flat(path):
    return " ".join(load(path).split())


class TakeoverMigratesTest(unittest.TestCase):
    def setUp(self):
        self.cc = flat(os.path.join(REF, "command-center.md"))

    def test_step_2_migrates_and_rewrites_a_stale_summary(self):
        for words in ("a project with no board.md (not Classic): `board.py migrate <project>` (it backs up handoff.md "
                      "first and moves the board verbatim)",
                      "then, when the board moved or ai-handoff-summary.md's Updated date is older than handoff.md's "
                      "newest dated entry, Catch up from the board (step 1) and the handoff skill's full summary "
                      "rewrite",
                      "his first command (before it only in Taking over, step 2), fold",
                      "no edits (step 2's writes aside)",
                      "the takeover moves it at once (Taking over, step 2)",
                      "the takeover itself writes only Taking over, step 2"):
            self.assertIn(words, self.cc)

    def test_no_migrate_option_left(self):
        for words in ("Migrate the old board", "only once the lead picks it", "(option 2)",
                      "the takeover itself stays read only", "migrating is an option"):
            self.assertNotIn(words, self.cc)

    def test_restated_copies(self):
        row = [l for l in load(os.path.join(REF, "tool-map", "claude.md")).splitlines()
               if l.startswith("| Take over as Command Center")][0]
        self.assertIn("`board.py migrate` when there is no board.md (not Classic) and Catch up plus the summary's full rewrite when "
                      "it is stale (Taking over, step 2)", row)
        readme = flat(os.path.join(REPO, "README.md"))
        self.assertIn("moves an old board to board.md itself (backup first)", readme)
        self.assertNotIn("migrate an old board", readme)

    def test_migrate_backs_up_without_a_tasks_folder(self):
        d = project(tasks=False)
        self.assertIn("backup tasks/_migration/handoff-before-3.0.0.md", run("migrate", d))
        self.assertEqual(load(os.path.join(d, "tasks", "_migration", "handoff-before-3.0.0.md")), HANDOFF)

    def test_version(self):
        self.assertIn("Version: 3.6.2", load(os.path.join(REPO, "skills", "zoho-command-center", "SKILL.md")))
        self.assertIn('"version": "3.6.2"', load(os.path.join(REPO, ".claude-plugin", "plugin.json")))


if __name__ == "__main__":
    unittest.main()
