"""3.0.2: after a takeover brief the new Command Center archives the old one by itself (try once, its link when
refused, no retry; no longer a numbered option), and every start line Command Center gives names the effort to open
that chat at (from the brief; a plan at max also names the work effort after the go)."""
import os
import unittest

from zcc_testlib import REPO, load

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")
CC = os.path.join(REF, "command-center.md")


def flat(text):
    return " ".join(text.split())


def taking_over():
    text = load(CC)
    start = text.index("- **Taking over**")
    return flat(text[start:text.index("- **Continuation chats across tools:**", start)])


class AutoArchiveTest(unittest.TestCase):
    def test_no_archive_option_left(self):
        sec = taking_over()
        self.assertNotIn("4. Archive the old Command Center chat", sec)
        opts = sec[sec.index("Below it, the numbered options"):sec.index("4. Wait for the lead's command")]
        self.assertIn("3. Block board.md and handoff-archive.md from the web", opts)
        self.assertNotIn("4. ", opts)

    def test_automatic_try_after_the_brief(self):
        sec = taking_over()
        auto = sec.index("Right after the brief, without asking")
        self.assertLess(sec.index("3. Report the takeover brief"), auto)
        self.assertLess(auto, sec.index("4. Wait for the lead's command"))
        for words in ("archive the old Command Center chat named on the holder line, once it is idle",
                      "Housekeeping, not task work", "Try once; not possible, refused or failed",
                      "one line with the old chat's link so the lead archives it by hand. No retry."):
            self.assertIn(words, sec[auto:])
        # Everything else at a takeover still waits for the lead.
        self.assertIn("each done only when the lead picks it", sec)
        self.assertIn("Do nothing else until then", sec)

    def test_tool_map_and_readme(self):
        tm = load(os.path.join(REF, "tool-map.md"))
        arch = next(l for l in tm.splitlines() if l.startswith("| Archive or revive a chat"))
        self.assertEqual(arch.count("automatically, once, right after the takeover brief"), 3)
        self.assertNotIn("picks that option", arch)
        take = next(l for l in tm.splitlines() if l.startswith("| Take over as Command Center"))
        self.assertIn("archive the old Command Center once", take)
        readme = flat(load(os.path.join(REPO, "README.md")))
        self.assertIn("archives the old Command Center once by itself", readme)
        self.assertNotIn("only when you pick that option", readme)


class StartLineEffortTest(unittest.TestCase):
    def test_start_line_message_carries_an_effort(self):
        cc = flat(load(CC))
        sec = cc[cc.index("**One start line, every tool**"):cc.index("**Brief** (the lead's rule")]
        self.assertIn('"Open a new chat at <medium|high|max> and paste:" and the line', sec)
        self.assertIn("with the effort to open that chat at, from the brief", sec)
        self.assertIn('A plan at max adds "After the go: set <high|medium>" (its work effort)', sec)
        self.assertLess(sec.index("Open a new chat at"), sec.index("<ID> <short title>. Load the zoho-command-center"))

    def test_follow_up_line_and_effort_rule(self):
        cc = flat(load(CC))
        self.assertIn('Gone or full: give him the line for a new tab, with its effort as for a start line: '
                      '"<TASK-ID> follow-up.', cc)
        self.assertIn("Put the level in the brief and with every start line you give (step 2)", cc)
        # The tab still checks its own effort on its first reply.
        self.assertIn("The tab checks its own level against the brief and asks the lead to set it", cc)

    def test_tool_map_and_readme(self):
        tm = flat(load(os.path.join(REF, "tool-map.md")))
        self.assertIn('gives the lead one line with the brief\'s effort ("Open a new chat at <medium|high|max> and '
                      'paste:"', tm)
        readme = flat(load(os.path.join(REPO, "README.md")))
        self.assertIn('comes as "Open a new chat at <medium|high|max> and paste:"', readme)
        self.assertIn("gives you the start line with its effort", readme)


if __name__ == "__main__":
    unittest.main()
