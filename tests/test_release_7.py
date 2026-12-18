"""3.6.0 (release 7): connected work (item 26), context watch inside long steps (item 25), plan/brief length
warnings (F18), Classic text in classic.md (F19), effort and line endings (F21), the release 6 leftovers."""
import os
import subprocess
import sys
import tempfile
import unittest

from zcc_testlib import CC_FILES, REPO, WORKER_FILES, flat_all, load

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL, "references")
CHECKS = os.path.join(SKILL, "scripts", "checks.py")
RULE_COPIES = ("shared/hard-rules.md", "codex/AGENTS-block.md", "antigravity/rules/zcc-hard-rules.md",
               "skills/zoho-command-center/SKILL.md")


def flat(path):
    return " ".join(load(path).split())


class ConnectedWorkTest(unittest.TestCase):
    def test_rule_8_in_every_copy(self):
        for rel in RULE_COPIES:
            text = flat(os.path.join(REPO, rel))
            for words in ("8. Only the task, plus connected work we can do ourselves (no client, SEO team or CXM)",
                          '"Connected fixes"', "else re-plan", "unrelated minor findings are not reported"):  # 3.9.0
                self.assertIn(words, text, (rel, words))

    def test_how_we_talk_section(self):
        text = flat(os.path.join(REF, "how-we-talk.md"))
        for words in ("## Connected work", 'its own plan heading "Connected work", so the go covers it',
                      "small and reversible: do it, log it in notes.md and in report.md under \"Connected fixes\"",
                      "Big, live-risky or needing a new decision: RE-PLAN first",
                      "readers keep their scope lock and never fix", "**Needs the client, SEO team or CXM:**"):
            self.assertIn(words, text, words)

    def test_plan_report_and_workers(self):
        skill = flat_all(WORKER_FILES)
        self.assertIn("Recommended additions, Connected work, real blockers only", skill)
        self.assertIn('obvious and "Connected fixes" made', skill)
        self.assertIn("(how-we-talk.md > Connected work)", skill)
        self.assertIn("how-we-talk.md > Connected work", flat(os.path.join(REF, "qa-chat.md")))
        for rel in ("codex/agents/zcc-task-worker.toml", "antigravity/agents/task-worker.md"):
            self.assertIn('connected work we can do ourselves under "Connected work"', flat(os.path.join(REPO, rel)))


class LongStepContextTest(unittest.TestCase):
    def test_rule_10_and_context_watch(self):
        for rel in RULE_COPIES:
            self.assertIn("also after each helper and every ~10 tool calls in a long step",
                          flat(os.path.join(REPO, rel)), rel)
        text = flat(os.path.join(REF, "context-watch.md"))
        self.assertIn("after each helper or subagent returns and about every 10 tool calls, so 320k is caught mid-step",
                      text)
        self.assertIn("stop at the next safe point (mid-step too)", flat_all(WORKER_FILES))


class QaPass1Test(unittest.TestCase):
    def test_long_step_trigger_in_tool_maps_and_workers(self):
        for rel in ("skills/zoho-command-center/references/tool-map/codex.md",
                    "skills/zoho-command-center/references/tool-map/shared.md",
                    "codex/agents/zcc-task-worker.toml", "antigravity/agents/task-worker.md"):
            self.assertIn("after each helper and every ~10 tool calls in a long step", flat(os.path.join(REPO, rel)), rel)

    def test_plan_ready_names_connected_work(self):
        self.assertIn("rollback; Recommended additions, Connected work, blockers)", flat_all(WORKER_FILES))


class LengthWarningTest(unittest.TestCase):
    def run_checks(self, size, plan_lines):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "checks.md"), "w", encoding="utf-8") as f:
                f.write("not checked | live form | needs the lead\n")
            with open(os.path.join(tmp, "brief.md"), "w", encoding="utf-8") as f:
                f.write("> the lead's words\n> more words\nTask: X-1. Size %s, effort medium.\n" % size)
            with open(os.path.join(tmp, "plan.md"), "w", encoding="utf-8") as f:
                f.write("".join("line %d\n\n" % i for i in range(plan_lines)))
            return subprocess.run([sys.executable, CHECKS, tmp], capture_output=True, text=True,
                                  encoding="utf-8").stdout

    def test_warns_over_the_size_length_only(self):
        self.assertIn("WARN length: plan.md has 26 lines, over 25 for size M", self.run_checks("M", 26))
        self.assertNotIn("WARN length", self.run_checks("M", 25))
        self.assertNotIn("WARN length", self.run_checks("L", 45))
        self.assertIn("over 8 for size S", self.run_checks("S", 9))

    def test_size_never_from_the_quoted_words(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "checks.md"), "w", encoding="utf-8") as f:
                f.write("not checked | live form | needs the lead\n")
            with open(os.path.join(tmp, "brief.md"), "w", encoding="utf-8") as f:
                f.write("> the lead: Size S is fine\nTask: X-1. Size: L, effort high.\n")
            with open(os.path.join(tmp, "plan.md"), "w", encoding="utf-8") as f:
                f.write("".join("line %d\n" % i for i in range(20)))
            out = subprocess.run([sys.executable, CHECKS, tmp], capture_output=True, text=True, encoding="utf-8").stdout
        self.assertNotIn("WARN length: plan.md", out)

    def test_warning_does_not_fail(self):
        self.assertIn("checks.py: OK", self.run_checks("M", 40))


class ClassicAndEffortTest(unittest.TestCase):
    def test_classic_lives_in_classic_md(self):
        self.assertNotIn("Classic:", load(os.path.join(SKILL, "SKILL.md")))
        self.assertNotIn("Classic:", load(os.path.join(REF, "how-we-talk.md")))
        self.assertIn('sends "GO: <TASK-ID>" to Command Center instead of the start transition',
                      flat(os.path.join(REF, "classic.md")))
        claude = load(os.path.join(REF, "tool-map", "claude.md"))
        self.assertEqual(claude.count("(subagent option)"), 0)
        self.assertIn("| Subagent option (Subagent mode, shared.md", claude)

    def test_l_task_runs_at_high(self):
        self.assertIn('| high (max on "use max" or at a hard point) |', load(os.path.join(REF, "task-size.md")))  # 3.10.0
        text = flat(os.path.join(REF, "task-size.md"))
        self.assertIn("An L task runs at high from its plan to its close (one effort, no effort asks)", text)
        self.assertNotIn("every L plan", text)

    def test_line_endings_and_codex_state_line(self):
        self.assertIn("checks.md gets one line \"line endings unchanged\"", flat(os.path.join(REF, "code-quality.md")))
        self.assertIn("never a status line per step", flat(os.path.join(REF, "tool-map", "codex.md")))
        desc = load(os.path.join(SKILL, "SKILL.md")).split("\n")[2]
        self.assertIn("Not for:", desc)


class Release6LeftoversTest(unittest.TestCase):
    def test_tap_target_one_rule(self):
        self.assertIn("tap targets at least 24x24 px (a fail below; under 44 px only a look note)",
                      flat(os.path.join(REF, "qa-chat.md")))

    def test_board_py_stop_named(self):
        self.assertIn("(`board.py stop` at a stop, else `board.py set`)", flat(os.path.join(REF, "safety.md")))
        self.assertIn("with `board.py stop`, `board.py set` and `board.py eod`",
                      flat(os.path.join(REF, "command-center.md")))


if __name__ == "__main__":
    unittest.main()
