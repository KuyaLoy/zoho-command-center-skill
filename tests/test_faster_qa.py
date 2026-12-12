"""3.3.0 (the lead, 11 and 12 Dec 2026, item 17): faster QA without lowering quality.

The fresh reader proves every check and re-runs only what can be wrong, QA is sized to the task, logged decisions and
wording calls go to the lead, the tab drafts while QA runs, pass 1, a pass 2 only for its fixes, a pass 3 only for client-facing errors, and "not checked" names assumptions.
"""
import os
import unittest

from zcc_testlib import SKILL_MAX_BYTES

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL, "references")


def flat(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return " ".join(f.read().split())


class ProvesNotRepeatsTest(unittest.TestCase):
    def test_reader_proves_then_reruns_what_can_be_wrong(self):
        qa = flat(REF, "qa-chat.md")
        for words in ("**Proves every check itself, re-runs what can be wrong**",
                      "its \"## <check>\" section exists and holds the command and its output",
                      "a check that cannot fail (a hard-coded pass, a compare that strips what it compares)",
                      "one or two strong lines of its own choosing as a sample",
                      "A sample that does not reproduce is a finding, and then it re-runs every line",
                      "\"Verified from checks.md\"", "never a claim taken on trust", "Command Center never runs QA"):
            self.assertIn(words, qa)

    def test_rule_11_in_every_copy(self):
        for parts in (("shared", "hard-rules.md"), ("antigravity", "rules", "zcc-hard-rules.md"),
                      ("codex", "AGENTS-block.md"), ("skills", "zoho-command-center", "SKILL.md")):
            text = flat(REPO, *parts)
            self.assertIn("it proves every check, re-running risky and weak ones", text, parts)
            self.assertNotIn("it runs every check itself", text, parts)

    def test_agents_say_the_same(self):
        for parts in (("codex", "agents", "zcc-reviewer.toml"), ("antigravity", "agents", "wp-qa.md")):
            text = flat(REPO, *parts)
            for words in ("You prove every check yourself", "every weak line", "QA size sets the widths and budget",
                          "\"Seen after pass 1\"", "\"Decisions for the lead\", never findings",
                          "names any assumption the result rests on"):
                self.assertIn(words, text, (parts, words))

    def test_tool_maps(self):
        for tool in ("claude", "codex", "antigravity", "t3"):
            text = flat(REF, "tool-map", tool + ".md")
            self.assertIn("(QA at the end; it proves every check itself)", text, tool)
            self.assertIn("one new fresh reader on pass 1's findings and what their fixes touched", text, tool)
            self.assertNotIn("what they touch, until 0", text, tool)


class SizedTest(unittest.TestCase):
    def test_qa_size_and_template(self):
        qa = flat(REF, "qa-chat.md")
        for words in ("**QA size**", "**S or a page on an existing template**", "about 15 tool calls, 1440 and 390",
                      "**Layout:** a layout, template, CSS, header or footer change: 1440, 768 and 390",
                      "**L or a go-live:** the full run", "- QA size: <S or a page on an existing template | layout",
                      "Budget: about <15 (S or a page on an existing template) | 40 (layout, M) | 80 (L)>",
                      "QA size S or a page on an existing template: 1440 and 390 only"):
            self.assertIn(words, qa)

    def test_brief_evidence_can_fail(self):
        brief = flat(REF, "brief.md")
        self.assertIn("**Evidence that can fail**", brief)
        self.assertIn("its widths and budget follow the QA size", brief)


class DecisionsAndLoopTest(unittest.TestCase):
    def setUp(self):
        self.qa = flat(REF, "qa-chat.md")

    def test_decisions_for_the_lead(self):
        for words in ("**Decisions for the lead, not findings**", "before pass 1 started",
                      "a wording, tone or other judgment item", "Still a finding: a decision that breaks a hard rule",
                      "one logged after pass 1 started"):
            self.assertIn(words, self.qa)
        self.assertIn("\"Decisions for the lead\" go in the OK message", flat(REF, "close-out.md"))

    def test_two_passes_then_stop(self):
        for words in ("**The loop: pass 1, then only what needs it (at most 3)**", "pass 1 always runs, and it is the only full sweep",
                      "Pass 1 finds 0: QA 0, no pass 2", "Pass 2 only then", "Pass 3 only when pass 2 still finds real errors",
                      "re-checks only pass 1's findings and what their fixes touched",
                      "left goes to the lead here in one list", "with no further reader", "never a third pass for wording or judgment items",
                      "pass 3 re-checks only those items", "Every pass after pass 1 reads only what it re-checks",
                      "\"Seen after pass 1\"", "Items left after the last pass: board row WAITING"):
            self.assertIn(words, self.qa)
        self.assertIn("or after the last pass on the lead's word on its list", flat(REF, "close-out.md"))
        self.assertIn("fix, re-check (The loop): QA 0 or the lead's list", flat(SKILL, "SKILL.md"))

    def test_background_and_not_checked(self):
        self.assertIn("**In the background**: while the fresh reader runs, draft report.md", self.qa)
        self.assertIn("draft from it while the fresh reader runs; nothing is shown or posted before QA 0",
                      flat(REF, "close-out.md"))
        self.assertIn("also names any assumption the result rests on", self.qa)
        self.assertIn("no list of the files read", self.qa)

    def test_readme_and_command_center(self):
        self.assertIn("a fresh reader that proves every check and re-runs the risky and weak ones",
                      flat(REPO, "README.md"))
        self.assertIn("then a fresh reader: pass 1, a pass 2 only for its fixes, a pass 3 only for client-facing errors; QA 0", flat(REF, "command-center.md"))
        self.assertNotIn("checks everything again until it finds nothing", flat(REPO, "README.md"))

    def test_every_tool(self):  # the lead, 12 Dec 2026: "codex and antigravity too ... other ai like muse code"
        self.assertIn("any other tool (e.g. Muse Code, with no tool map of its own)", self.qa)
        self.assertIn("(Cursor, OpenCode, Cline, Muse Code and others)", flat(REF, "tool-map.md"))
        for parts in (("codex", "agents", "zcc-reviewer.toml"), ("antigravity", "agents", "wp-qa.md")):
            self.assertIn("(pass 2, only after pass 1 had findings, or a pass 3 for client-facing errors only)", flat(REPO, *parts), parts)
        for tool in ("claude", "codex", "antigravity", "t3"):
            self.assertIn("pass 1 finds 0: QA 0; else it fixes every item in one pass", flat(REF, "tool-map", tool + ".md"), tool)
            self.assertIn("a third pass only for client-facing errors, then the lead's list",
                          flat(REF, "tool-map", tool + ".md"), tool)

    def test_classic_keeps_its_rule(self):
        self.assertIn("After 3 passes without 0", flat(REF, "classic.md"))


class VersionTest(unittest.TestCase):
    def test_version(self):
        self.assertIn("Version: 3.4.0", flat(SKILL, "SKILL.md"))
        self.assertIn('"version": "3.4.0"', flat(REPO, ".claude-plugin", "plugin.json"))
        self.assertIn("## [3.3.0] - 2026-12-12", flat(REPO, "CHANGELOG.md"))
        self.assertLessEqual(os.path.getsize(os.path.join(SKILL, "SKILL.md")), SKILL_MAX_BYTES)  # 3.4.0: one shared cap (zcc_testlib)


if __name__ == "__main__":
    unittest.main()
