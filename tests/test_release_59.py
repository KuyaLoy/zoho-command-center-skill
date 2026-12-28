"""3.13.0 (SKILLS-RELEASE-59): the 320k stop really comes ("auto" or no window setting counts as 400k, the line repeats
every 20k), the clear is offered from 240k with an answer the lead gives anyway, extra work of its own size gets a fresh
tab, the upload table has one home, and the files a chat reads at start are smaller than in 3.12.7."""
import os
import re
import unittest

from test_overhaul_51 import Ctx, claude_line, said
from zcc_testlib import REPO, load

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
# worker.md: 3.14.0 holds the window check itself, so context-watch.md (9 KB) is not read at start (test_core_size)
SIZE_3127 = {"SKILL.md": 15074, "references/cc-core.md": 5679, "references/context-watch.md": 9020}


def flat(rel):
    return " ".join(re.sub(r"[`*]", "", load(os.path.join(SKILL, *rel.split("/")))).split())


class StopComesAt320Test(unittest.TestCase):
    def check(self, window, model):
        w = Ctx(window=window)
        try:
            for tokens, stop in ((205000, None), (242000, False), (321000, True), (330000, None), (342000, True),
                                 (350000, None), (363000, True)):
                w.write(claude_line(tokens, model=model))
                a = w.run()
                if stop is None:
                    self.assertIsNone(a, tokens)
                else:
                    self.assertEqual("Stop at the next safe point" in said(a), stop, tokens)
        finally:
            w.close()

    def test_auto_window(self):
        self.check("auto", "claude-opus-5-5")

    def test_model_with_no_entry(self):
        self.check("auto", "claude-opus-5-6")

    def test_no_settings_file(self):
        self.check(None, "claude-opus-5-6")

    def test_a_number_still_wins(self):
        w = Ctx(window=250000)
        try:
            w.write(claude_line(205000))
            self.assertIn("Stop at the next safe point", said(w.run()))
        finally:
            w.close()

    def test_a_chat_stopped_by_the_old_hook_gets_the_real_stop(self):
        w = Ctx(window="auto")
        try:
            os.makedirs(os.path.join(w.dir, "state"))
            with open(os.path.join(w.dir, "state", "s1.json"), "w", encoding="utf-8") as f:
                f.write('{"level": 2}')  # the 3.12.7 hook at 200k
            w.write(claude_line(321000))
            self.assertIn("Stop at the next safe point", said(w.run()))
        finally:
            w.close()

    def test_a_dip_under_the_stop_arms_it_again(self):
        w = Ctx(window="auto")
        try:
            for tokens, stop in ((361000, True), (250000, False), (325000, True)):
                w.write(claude_line(tokens))
                a = w.run()
                self.assertEqual(bool(a) and "Stop at the next safe point" in said(a), stop, tokens)
        finally:
            w.close()


class RulesTest(unittest.TestCase):
    def test_clear_offered_from_240k_firm_at_320k(self):
        cw = flat("references/context-watch.md")
        for words in ("the clear comes with the next answer he gives anyway (the go, the go-live go, a draft OK)",
                      "[Go, clear first]", "never as a stop of its own or inside a hard part",
                      "320k (the lead's limit): firm.", "the 320k stop every 20k until the clear"):
            self.assertIn(words, cw)
        self.assertNotIn("250k and warns", cw)

    def test_extra_work_gets_a_fresh_tab(self):
        self.assertIn("After the task's checks pass, an initiative or a serious unconnected finding "
                      "gets a fresh tab on the lead's yes",
                      flat("SKILL.md"))
        self.assertIn("A hacked site stays in the task", flat("SKILL.md"))

    def test_the_upload_way_is_a_pointer(self):
        row = [x for x in load(os.path.join(SKILL, "references", "tool-map", "shared.md")).splitlines()
               if "stops at 10 MB" in x]
        self.assertEqual(len(row), 1)
        self.assertIn("references/launch.md` > The move", row[0])
        self.assertNotIn("zip", row[0])

    def test_start_files_are_smaller_than_3127(self):
        for rel, old in SIZE_3127.items():
            self.assertLess(len(load(os.path.join(SKILL, *rel.split("/"))).replace("\r\n", "\n").encode("utf-8")), old, rel)


if __name__ == "__main__":
    unittest.main()
