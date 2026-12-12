"""3.4.0, the lean release: items 20 (lighter takeover), 21 (stay inside the task), 22 (right the first time)."""
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "skills", "zoho-command-center")


def load(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def flat(text):
    return re.sub(r"\s+", " ", text)


def ref(name):
    return flat(load(SKILL, "references", name))


class TakeoverTest(unittest.TestCase):  # item 20
    def test_opens_only_its_section(self):
        self.assertIn('a takeover opens only "Switching tools > Taking over" and step 1', flat(load(SKILL, "SKILL.md")))
        self.assertIn("Of this file, only this section and step 1", ref("command-center.md"))

    def test_no_zoho_reads_at_takeover(self):
        cc = ref("command-center.md")
        self.assertIn("no Zoho page is read at a takeover", cc)
        self.assertIn("No Zoho page reads (option 1 re-checks", cc)
        self.assertIn("1. Re-check the open tasks' Zoho pages, files and site", cc)
        self.assertNotIn("its Zoho page by its own link as text", cc)
        self.assertNotIn("each open task's Zoho page", cc)
        self.assertIn("a takeover reads no Zoho page", flat(load(SKILL, "scripts", "takeover_brief.py")))
        self.assertNotIn("reads each open task's Zoho page", flat(load(SKILL, "scripts", "takeover_brief.py")))
        for tool in ("claude.md",):
            self.assertNotIn("Zoho page as text", ref(os.path.join("tool-map", tool)))

    def test_housekeeping_after_the_first_command(self):
        cc = ref("command-center.md")
        self.assertIn("5. After the lead's first command, with Board hygiene (housekeeping, backup first): a handoff.md "
                      "over 30 KB is archived once (handoff skill), and a project with no board.md gets "
                      "`board.py migrate` (option 2).", cc)
        self.assertLess(cc.index("4. Wait for the lead's command"), cc.index("5. After the lead's first command"))


class InsideTheTaskTest(unittest.TestCase):  # item 21
    def test_rule_8_in_every_copy(self):
        words = 'the rest you saw while doing it under "Findings (not touched)" (never search for it)'
        for path in (("shared", "hard-rules.md"), ("codex", "AGENTS-block.md"),
                     ("antigravity", "rules", "zcc-hard-rules.md"), ("skills", "zoho-command-center", "SKILL.md")):
            self.assertIn(words, flat(load(ROOT, *path)), path)

    def test_findings_only_from_what_was_seen(self):
        self.assertIn("only what you saw while doing the task, never searched for", flat(load(SKILL, "SKILL.md")))

    def test_reader_at_most_three_outside_scope(self):
        qa = ref("qa-chat.md")
        self.assertIn("reports nothing outside it, but for at most 3 one-liners it happened to see", qa)
        self.assertIn("nothing searched for; at most 3 one-liners you happened to see", qa)
        for path in (("codex", "agents", "zcc-reviewer.toml"), ("antigravity", "agents", "wp-qa.md")):
            self.assertIn("search nothing outside it; at most 3 one-liners you happened to see",
                          flat(load(ROOT, *path)), path)

    def test_every_task_urgent_s_path_default(self):
        skill = flat(load(SKILL, "SKILL.md"))
        self.assertIn("**Every task is urgent** (speed, then quality, then fewer edit rounds; the hard rules are "
                      "quality's floor): the S-path discipline is the default", skill)

    def test_recommended_additions_one_line(self):
        self.assertIn("one line from what you already know", flat(load(SKILL, "SKILL.md")))
        self.assertIn("never a review of the five areas", flat(load(SKILL, "SKILL.md")))
        self.assertIn("never a review of the five areas", ref("how-we-talk.md"))
        self.assertNotIn("per area one line", ref("how-we-talk.md"))
        for path in (("codex", "agents", "zcc-task-worker.toml"), ("antigravity", "agents", "task-worker.md")):
            self.assertIn("one line of Recommended additions for a website task, from what you already know",
                          flat(load(ROOT, *path)), path)


class RightFirstTimeTest(unittest.TestCase):  # item 22
    def test_build_to_the_checklist(self):
        skill = flat(load(SKILL, "SKILL.md"))
        self.assertIn("Build to the checklist: run checks.md's lines after each section or page and fix a failing one "
                      "on the spot", skill)
        self.assertIn("write each deliberate difference from the source as a decision when you make it", skill)
        self.assertIn("**Run them while you build**, after each section or page", ref("brief.md"))

    def test_shared_doc_checker_pointer(self):
        b = ref("brief.md")
        self.assertIn("scripts/doc_check.py <source doc> <URL or .html>", b)
        self.assertIn("`--selftest` proves it catches planted faults", b)
        self.assertTrue(os.path.isfile(os.path.join(SKILL, "scripts", "doc_check.py")))

    def test_lessons_and_measure(self):
        self.assertIn("`tasks/qa-lessons.md`", ref("qa-chat.md"))
        self.assertIn("copy the lines of `tasks/qa-lessons.md`", ref("brief.md"))
        self.assertIn('"QA pass 1: <n> findings"', ref("close-out.md"))


class WindowTest(unittest.TestCase):  # item 24
    def test_window_by_task(self):
        cw = ref("context-watch.md")
        for words in ("**400k by default, 500k or 1M when the task needs it**", "500k for an L task or a long build",
                      "1M only when badly needed: a read-heavy research or review that cannot split its reading into "
                      "subagents", "A window other than 400k is named in the plan with why",
                      "set it back with /autocompact 400000 when this task ends", "not per chat",
                      "Above what the plan named"):
            self.assertIn(words, cw)
        self.assertNotIn("Above 500,000", cw)
        row = ref(os.path.join("tool-map", "claude.md"))
        self.assertIn("set it back with `/autocompact 400000` when the task ends", row)
        self.assertNotIn("400-500k", row + cw)


class QaPass1FixesTest(unittest.TestCase):  # QA pass 1 findings 3-10
    def test_fixes(self):
        cc = ref("command-center.md")
        self.assertNotIn("400k, 500k at most", cc)
        self.assertNotIn("<newest comment", cc)
        self.assertIn("or the housekeeping after his first command: Taking over, step 5", cc)
        self.assertIn("(a takeover: only Switching tools > Taking over and step 1)", cc)
        self.assertIn("returned: <why> (<TASK-ID>)", ref("qa-chat.md"))
        self.assertIn("doc_check.py", ref("helper-skills.md"))
        self.assertIn("doc_check.py", ref(os.path.join("tool-map", "shared.md")))
        for path in (("codex", "agents", "zcc-task-worker.toml"), ("antigravity", "agents", "task-worker.md")):
            self.assertIn("Every task is urgent: the S-path discipline is the default", flat(load(ROOT, *path)), path)


if __name__ == "__main__":
    unittest.main()
