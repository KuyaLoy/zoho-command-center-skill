"""3.0.1: a takeover (the phrase, a first turn, the "Command Center is full" handover) reads only (the three files and
each open task's Zoho page), checks each task's assigned developer against the lead and waits for the lead's command;
file and site re-checks, the board migration, the web block and archiving the old Command Center are options."""
import os
import re
import unittest

from zcc_testlib import REPO, load

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")
CC = os.path.join(REF, "command-center.md")
ACTIONS = re.compile(r"migrate|block|archive|edit|subagent|site|write|mark", re.I)


def flat(text):
    return " ".join(text.split())


def taking_over():
    text = load(CC)
    start = text.index("- **Taking over**")
    return text[start:text.index("- **Continuation chats across tools:**", start)]


class TakeoverWaitsTest(unittest.TestCase):
    def test_every_way_in_reads_only_and_waits(self):
        sec = flat(taking_over())
        for words in ("the lead's phrase, step 1", 'the "Command Center is full" handover',
                      "a first turn in an existing project", "**Read only, then wait for the lead's command**",
                      "its Zoho page by its own link as text",
                      "no other site or file checks, no edits, no subagents. Close the browser tabs you opened",
                      "the takeover itself and the only write",
                      "4. Wait for the lead's command: an option's number, a task or a question. Do nothing else"):
            self.assertIn(words, sec)

    def test_no_check_or_edit_step_before_the_lead_picks(self):
        # Steps 1 and 2 (before the brief) name actions only to forbid or defer them; every action is an option.
        sec = taking_over()
        before_brief = flat(sec[:sec.index("3. Report the takeover brief")])
        for sentence in re.split(r"(?<=[.:])\s", before_brief):
            allowed = (r"\bno\b|Nothing else|wait for|reading everything|edited a site file|"
                       r"the holder line with this|the only write")
            if ACTIONS.search(sentence) and not re.search(allowed, sentence):
                self.fail("action before the lead's command: " + sentence)
        brief = flat(sec[sec.index("3. Report the takeover brief"):])
        self.assertIn("each done only when the lead picks it", brief)
        options = [brief.index(o) for o in ("1. Re-check the open tasks' files and site", "2. Migrate the old board to board.md",
                                            "3. Block board.md and handoff-archive.md from the web",
                                            "4. Archive the old Command Center chat")]
        self.assertEqual(options, sorted(options))
        self.assertLess(options[-1], brief.index("4. Wait for the lead's command"))

    def test_each_open_task_by_its_assigned_developer(self):
        brief = flat(taking_over())
        brief = brief[brief.index("3. Report the takeover brief"):]
        for words in ("by its assigned developer against the lead's name (settings, `Lead:`)",
                      "The lead's: \"<TASK-ID>: Last we did: <from report.md or notes.md>. New request:",
                      "Someone else's: \"<TASK-ID>: Last done: <...>. Now assigned to <name>: closed for us.\"",
                      "Never act on it and never give a start line for it",
                      "mark its board row \"handed to <name>\" only on the lead's OK",
                      "A Zoho page you could not read, or a task with no Zoho link: \"from the files, not re-checked\""):
            self.assertIn(words, brief)
        self.assertLess(brief.index("closed for us"), brief.index("Below it, the numbered options"))

    def test_refused_archive_gives_the_link_once(self):
        sec = flat(taking_over())
        self.assertIn("Try once; not possible, refused or failed", sec)
        self.assertIn("one line with the old chat's link so the lead archives it by hand. No retry.", sec)
        self.assertNotIn("nothing, silently", sec)

    def test_step_1_no_longer_rechecks_or_migrates_at_a_takeover(self):
        cc = flat(load(CC))
        self.assertNotIn("Re-check the open tasks (Switching tools, step 2) before you report it", cc)
        self.assertNotIn("run `board.py migrate <project>` first", cc)
        self.assertNotIn("Re-check each open task's real state instead of trusting the summary", cc)
        self.assertIn('"from the files, not re-checked"', cc)
        self.assertIn("only once the lead picks it", cc)
        self.assertIn("once the lead has given his first command (3.0.1: never at a takeover or a first turn", cc)
        self.assertIn("after the lead's first command at a start, and when you take a task in", cc)

    def test_tool_map_and_readme_say_the_same(self):
        tm = load(os.path.join(REF, "tool-map.md"))
        row = next(l for l in tm.splitlines() if l.startswith("| Take over as Command Center"))
        self.assertIn("read only", row)
        self.assertIn("each open task's Zoho page as text: status, assignee, newer comments", row)
        self.assertIn("someone else's: closed for us", row)
        self.assertIn("wait for the lead's command", row)
        self.assertNotIn("re-check each task", row)
        arch = next(l for l in tm.splitlines() if l.startswith("| Archive or revive a chat"))
        self.assertIn("only when the lead picks that option", arch)
        full = next(l for l in tm.splitlines() if l.startswith("| Replace Command Center when it is full"))
        self.assertIn("the new chat reads, briefs and waits", full)
        readme = flat(load(os.path.join(REPO, "README.md")))
        self.assertIn("and waits for your command", readme)


if __name__ == "__main__":
    unittest.main()
