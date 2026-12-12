"""3.0.5: always read every Zoho comment (the lead, 30 Nov 2026: often the real details are only in the comments).
Command Center's intake reads the description and every comment, oldest to newest, collapsed and paged ones too; the
brief carries a "From the comments" line (or "Comments: none (read <time>)"); the task tab reads the task again in full
before its plan, and the plan names what came from comments."""
import os
import unittest

from zcc_testlib import REPO, SKILL_MAX_BYTES, SKILL_MAX_LINES, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")


def flat(text):
    return " ".join(text.split())


def ref(name):
    return flat(load(os.path.join(REF, name)))


class IntakeTest(unittest.TestCase):
    def read_it(self):
        cc = ref("command-center.md")
        return cc[cc.index("**Read it.**"):cc.index("**Size it**")]

    def test_intake_reads_description_and_every_comment(self):
        step = self.read_it()
        for w in ("description", "then **every comment, oldest to newest**",
                  'Open collapsed comments, "show more", older or paged comments and replies until none is left',
                  "note each file or link attached to a comment", "Never stop at the description",
                  "light means no site or code checks, never skipped comments",
                  'The brief\'s "From the comments" line (brief.md)'):
            self.assertIn(w, step)

    def test_comments_are_no_longer_just_a_field_in_the_list(self):
        # 3.0.4 listed "comments" among the fields next to "Only light reading"; a chat could stop at the description.
        self.assertNotIn("due date, comments, attachments", self.read_it())

    def test_classic_uses_the_same_intake(self):
        self.assertIn('the intake (command-center.md step 1 "Look first", step 2', ref("classic.md"))
        self.assertIn("the intake and the plan read every comment, command-center.md step 2 and Worker rules > Phase 1",
                      ref("classic.md"))


class BriefTemplateTest(unittest.TestCase):
    def test_template_has_the_from_the_comments_line(self):
        text = load(os.path.join(REF, "brief.md"))
        template = flat(text[text.index("```markdown"):text.index("```", text.index("```markdown") + 3)])
        self.assertIn('- From the comments: <date, author, "short quote"> each; the newest word wins. Or: Comments: '
                      "none (read <time>).", template)
        self.assertLess(template.index("Goal and why"), template.index("From the comments"))

    def test_rule_for_the_line(self):
        b = ref("brief.md")
        for w in ("**From the comments** (often the real details are only in the Zoho comments)",
                  "a Zoho task's brief always has this line, from reading the description and every comment, oldest "
                  "to newest",
                  "its date, its author and a short quote, plus any file or link attached to it",
                  "A comment that changes or contradicts the description: the newest word wins, and the line says so",
                  'No comments: "Comments: none (read <time>)"'):
            self.assertIn(w, b)


class WorkerStartTest(unittest.TestCase):
    def test_phase_1_reads_the_task_again_in_full(self):
        skill = flat(load(os.path.join(SKILL_DIR, "SKILL.md")))
        phase1 = skill[skill.index("Phase 1, plan, read-only"):skill.index("Phase 2, work")]
        for w in ("a Zoho task first: read it again in full, the description and every comment oldest to newest "
                  "(new ones follow the brief)",
                  "the plan names what came from comments"):
            self.assertIn(w, phase1)
        # Reading comes before investigating.
        self.assertLess(phase1.index("every comment"), phase1.index("Investigate by reading only"))

    def test_start_transition_keeps_the_log_line(self):
        hw = ref("how-we-talk.md")
        self.assertIn("the comments newer than the last check, opening collapsed or paged ones (the plan already read "
                      "every comment: Worker rules > Phase 1", hw)
        self.assertIn('log "status: <status> at <time>; comments to <time>" in notes.md', hw)


class ReChecksUnchangedTest(unittest.TestCase):
    def test_takeover_and_close_out_still_read_newer_comments(self):
        cc = ref("command-center.md")
        self.assertIn("the task tab re-reads its Zoho task when it starts", cc)  # 3.4.0 item 20: no Zoho reads at a takeover
        self.assertIn("**Re-check the task's Zoho comments**", ref("classic.md"))


class ReleaseTest(unittest.TestCase):
    def test_changelog_keeps_3_0_5(self):
        self.assertIn("## [3.0.5] - 2026-11-30", load(os.path.join(REPO, "CHANGELOG.md")))

    def test_skill_md_not_larger_than_3_0_4(self):
        path = os.path.join(SKILL_DIR, "SKILL.md")
        with open(path, encoding="utf-8") as f:
            lines = f.read().count("\n")
        self.assertLessEqual(lines, SKILL_MAX_LINES)
        self.assertLessEqual(os.path.getsize(path), SKILL_MAX_BYTES)  # 3.4.0: one shared cap (zcc_testlib)


if __name__ == "__main__":
    unittest.main()
