"""3.6.2 (item 28): a takeover moves an old-layout board to board.md itself, never as an option for the lead."""
import os
import unittest

from test_lean_cc import HANDOFF, project, run
from zcc_testlib import CC_FILES, REPO, flat_all, load

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")


def flat(path):
    return " ".join(load(path).split())


class TakeoverMigratesTest(unittest.TestCase):
    def setUp(self):
        self.cc = flat_all(CC_FILES)

    def test_step_2_migrates_and_rewrites_a_stale_summary(self):
        for words in ('"Board: none" in the output (never in Classic, whose board stays in handoff.md): `board.py '
                      "migrate <project>` (it backs up handoff.md first and moves the board verbatim)",
                      '"Summary: stale", or the board just moved: Catch up from the board (command-center.md > After the '
                      "first command) and the handoff skill's full summary rewrite",
                      "before the first command only in takeover.md, step 2): fold",
                      "**Read only, then wait for the lead's command**, but for step 2's writes"):
            self.assertIn(words, self.cc)

    def test_no_migrate_option_left(self):
        for words in ("Migrate the old board", "only once the lead picks it", "(option 2)",
                      "the takeover itself stays read only", "migrating is an option"):
            self.assertNotIn(words, self.cc)

    def test_restated_copies(self):
        row = [l for l in load(os.path.join(REF, "tool-map", "claude.md")).splitlines()
               if l.startswith("| Take over as Command Center")][0]
        self.assertIn("(takeover.md)", row)
        self.assertNotIn("migrate", row)  # 3.14.0: one place, takeover.md
        readme = flat(os.path.join(REPO, "README.md"))
        self.assertIn("moves an old board to board.md itself (backup first)", readme)
        self.assertNotIn("migrate an old board", readme)

    def test_migrate_backs_up_without_a_tasks_folder(self):
        d = project(tasks=False)
        self.assertIn("backup tasks/_migration/handoff-before-3.0.0.md", run("migrate", d))
        self.assertEqual(load(os.path.join(d, "tasks", "_migration", "handoff-before-3.0.0.md")), HANDOFF)


if __name__ == "__main__":
    unittest.main()
