"""3.11.0 (SKILLS-RELEASE-52, item 52): the 400k window (the max and the default), heads-up at 240k and clear at
320k (60% and 80%), the button kept for the clear (clear_session runs only on the lead's ask), and the idle gate
judging only the turn's own state lines (two real false positives from 2026-12-19)."""
import glob
import hashlib
import json
import os
import re
import unittest

from test_overhaul_51 import BLOCK, Ctx, claude_line, codex_line, said
from zcc_testlib import REPO, hook, load

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL, "references")
LEAN_SHA = "75462f200e96a32124497f32ac70d96a5ca14825f7c62eb6ddb2279e3ab49786"


def flat(path):
    return " ".join(re.sub(r"[`*]", "", load(path)).split())


class LeanRule8Test(unittest.TestCase):
    def test_block_says_400k_240k_320k(self):
        block = BLOCK.search(load(os.path.join(SKILL, "SKILL.md")).replace("\r\n", "\n")).group(0)
        self.assertEqual(hashlib.sha256(block.encode("utf-8")).hexdigest(), LEAN_SHA)
        rule8 = " ".join(block.split("8. **Context**")[1].split("9. ")[0].split())
        for words in ("the window is 400k, the max and the default", "heads-up at 60% (240k)",
                      "past 80% (320k), checkpoint and clear at the next safe point", "no subagent works past 250k"):
            self.assertIn(words, rule8)
        self.assertNotIn("200k", rule8)
        self.assertNotIn("150k", rule8)


class ContextAt240And320Test(unittest.TestCase):
    def setUp(self):
        self.e = Ctx(window=400000)  # the lead's /autocompact 400000

    def tearDown(self):
        self.e.close()

    def test_silent_under_240k(self):
        self.e.write(claude_line(205000))
        self.assertIsNone(self.e.run())

    def test_240k_once_then_320k_once(self):
        self.e.write(claude_line(242000))
        a = self.e.run()
        self.assertIn("242k", a["systemMessage"])
        self.assertIn("320k", said(a))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(321000))
        a = self.e.run(event="UserPromptSubmit")
        self.assertIn("321k", a["systemMessage"])
        self.assertIn("safe point", said(a))
        self.assertIn("Full at 320k", said(a))
        self.assertIsNone(self.e.run())

    def test_a_bigger_window_is_capped_at_400k(self):
        for window in (500000, 1000000):
            w = Ctx(window=window)
            try:
                w.write(claude_line(300000))
                self.assertIn("300k", w.run()["systemMessage"])  # the heads-up, not the stop
                w.write(claude_line(325000))
                self.assertIn("safe point", said(w.run()))
            finally:
                w.close()

    def test_a_smaller_window_keeps_60_and_80_percent(self):
        w = Ctx(window=200000)
        try:
            w.write(claude_line(118000))
            self.assertIsNone(w.run())
            w.write(claude_line(122000))  # 61% of 200k
            self.assertIn("122k", w.run()["systemMessage"])
            w.write(claude_line(161000))  # 80.5%
            self.assertIn("safe point", said(w.run()))
        finally:
            w.close()

    def test_codex_240k_and_320k(self):
        c = Ctx()
        try:
            c.write(codex_line(245000, 475000))
            self.assertIn("I checkpoint and clear past 320k",
                          c.run(tool="codex")["hookSpecificOutput"]["additionalContext"])
            c.write(codex_line(322000, 475000))
            self.assertIn("safe point", said(c.run(tool="codex")))
        finally:
            c.close()


# Two real Command Center turns (2026-12-19 01:18 and 01:22 +04) the 3.10.0 gate blocked: a wait quoted in the body.
QUOTE_1 = ("**Most tasks never reach that stop.** S and M tasks usually finish under the limit.\n\n"
           "**The bad case from before is fixed:** CHA-T7 sat stuck for 38 min waiting on a hung command. The new "
           "Stop hook blocks a tab from ending its turn like that.\n\n"
           "If you want it to clear and continue with no click, I can log that as **item 52**.\n\n"
           "Next: item 52 or your next task \u2014 waiting on Robin")
QUOTE_2 = ("What it will do:\n- **Context:** task tabs get a 400k window by default.\n"
           "- **Idle-gate hook:** it fixes the false alarm, so the hook only blocks when the turn's own \"waiting on\" "
           "line names a job.\n\nYour go in that tab covers the push and the release once QA finds 0.\n\n"
           "Next: the tab's plan, then your go in that tab \u2014 waiting on Robin")


class IdleGateOwnLineTest(unittest.TestCase):
    def claude(self, msg):
        return hook("zcc_idle_gate.py", "claude", {"hook_event_name": "Stop", "stop_hook_active": False,
                                                   "last_assistant_message": msg})

    def blocked(self, answer):
        return bool(answer) and answer.get("decision") in ("block", "continue")

    def test_the_two_real_quotes_pass(self):
        for msg in (QUOTE_1, QUOTE_2):
            self.assertFalse(self.blocked(self.claude(msg)), msg)
            self.assertEqual(hook("zcc_evidence_gate.py", "codex", {"last_assistant_message": msg}), {})

    def test_a_quoted_wait_on_the_next_line_passes(self):
        msg = 'Explained the "waiting on the background seodiff run" case.\nNext: your call \u2014 waiting on Robin'
        self.assertFalse(self.blocked(self.claude(msg)))

    def test_a_real_wait_still_blocks(self):
        for msg in ("Part 1 built.\nNext: merge the diff \u2014 waiting on the background seodiff run",
                    "RUNNING, not stopped: seodiff run, started 14:02\n\nSome text.\nMore text.\nNext: QA",
                    "\u23f8 WAITING on the wp-cli command\n\na\nb\nc\nd\ne",
                    "I'll wait for the background build to end."):
            self.assertTrue(self.blocked(self.claude(msg)), msg)

    def test_qa1_f1_code_spans_are_still_read(self):
        for msg in ("RUNNING, not stopped: `python seodiff.py`, started 14:02\nok",
                    "Part 1 built.\nNext: merge \u2014 waiting on `npm run build`"):
            self.assertTrue(self.blocked(self.claude(msg)), msg)

    def test_qa1_f2_next_inside_a_line_and_bold(self):
        for msg in ("PART DONE: CWP-T3 part 2 built. Decisions: none. Next: merge the diff \u2014 waiting on the "
                    "background seodiff run\nProgress page updated.",
                    "**Next**: merge \u2014 waiting on the background seodiff run\nCC: x",
                    "Next step: merge \u2014 waiting on the background seodiff run\nThanks."):
            self.assertTrue(self.blocked(self.claude(msg)), msg)
        self.assertFalse(self.blocked(self.claude(
            "PLAN READY: T1 plan. Decisions: none. Next: the go \u2014 waiting on Robin\nBoth handoff files are updated.")))

    def test_qa1_f3_no_next_line_reads_the_last_two(self):
        for msg in ("Part 1 built.\nI am waiting on the background seodiff run.\nIt should end soon.",
                    "Status: waiting on the background seodiff run.\nMore later."):
            self.assertTrue(self.blocked(self.claude(msg)), msg)

    def test_qa2_r1_a_status_line_in_the_body_passes(self):
        for msg in ("**Status:** all checks green; no more waiting for the background build.\na\nb\nc\nd\n"
                    "Next: your go \u2014 waiting on Robin",
                    "Status: done, nothing is waiting on the deploy script now.\na\nb\nc\nd\nNext: your go \u2014 waiting on Robin"):
            self.assertFalse(self.blocked(self.claude(msg)), msg)

    def test_only_the_last_next_line_counts(self):
        msg = ("Earlier: Next: QA \u2014 waiting on the script output (that was before).\n"
               "Next: QA \u2014 waiting on the script output was fixed\nNext: the go \u2014 waiting on Robin")
        self.assertFalse(self.blocked(self.claude(msg)))


class UnsetWindowTest(unittest.TestCase):
    def test_qa1_f4_a_model_without_a_window_setting_warns_early(self):
        w = Ctx(window=400000)  # set for claude-opus-5-5 only
        try:
            w.write(claude_line(155000, model="claude-sonnet-5-5"))  # not set: counted as 250k (60% = 150k)
            self.assertIn("155k", w.run()["systemMessage"])
            w.write(claude_line(205000, model="claude-sonnet-5-5"))  # 80% of 250k = 200k
            self.assertIn("safe point", said(w.run()))
        finally:
            w.close()


class DocsTest(unittest.TestCase):
    TEXT = (glob.glob(os.path.join(SKILL, "**", "*.md"), recursive=True)
            + glob.glob(os.path.join(REPO, "codex", "**", "*.*"), recursive=True)
            + glob.glob(os.path.join(REPO, "antigravity", "**", "*.md"), recursive=True)
            + glob.glob(os.path.join(REPO, "shared", "**", "*.*"), recursive=True)
            + [os.path.join(REPO, "hooks", "hooks.json"), os.path.join(REPO, "claude", "install.py"),
               os.path.join(REPO, "README.md")])

    def test_no_old_context_numbers_left(self):
        old = re.compile(r"\b(150|200) ?k\b", re.I)  # QA pass 1 F-5: "200K" too
        hits = []
        for path in self.TEXT:
            if not os.path.isfile(path) or path.endswith((".pyc",)) or "__pycache__" in path:
                continue
            for n, line in enumerate(load(path).splitlines(), 1):
                if old.search(line) and 'chat at about 200K" or' not in line:  # a quoted superseded rule (history)
                    hits.append("%s:%d" % (os.path.relpath(path, REPO), n))
        self.assertEqual(hits, [])

    def test_hard_rule_10_and_context_watch(self):
        for path in (os.path.join(SKILL, "SKILL.md"), os.path.join(REPO, "shared", "hard-rules.md"),
                     os.path.join(REPO, "codex", "AGENTS-block.md"),
                     os.path.join(REPO, "antigravity", "rules", "zcc-hard-rules.md")):
            self.assertIn("Checkpoint and clear past 320k tokens of context (heads-up at 240k", flat(path), path)
        cw = flat(os.path.join(REF, "context-watch.md"))
        for words in ("400k is the max and the default", "240k: one heads-up line", "320k (the lead's limit)",
                      "Call it only when the user asks", "run /autocompact 400000"):
            self.assertIn(words, cw)
        self.assertNotIn("500k for an L task", cw)
        self.assertIn("Full at 320k", flat(os.path.join(REF, "cc-core.md")))

    def test_tool_map_rows(self):
        for name in ("claude", "codex", "t3", "antigravity"):
            text = load(os.path.join(REF, "tool-map", name + ".md"))
            self.assertIn("| Continue after a 320k checkpoint", text, name)
        claude = load(os.path.join(REF, "tool-map", "claude.md"))
        row = next(ln for ln in claude.splitlines() if ln.startswith("| The context window (Claude)"))
        self.assertIn("400k", row)
        self.assertNotIn("1M", row)

    def test_hooks_json_description(self):
        d = json.loads(load(os.path.join(REPO, "hooks", "hooks.json")))["description"]
        self.assertIn("240k", d)
        self.assertIn("320k", d)


if __name__ == "__main__":
    unittest.main()
