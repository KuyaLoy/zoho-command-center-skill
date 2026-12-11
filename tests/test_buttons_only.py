"""3.0.4: in the Claude desktop app (Lean mode) every "open a new chat" moment is ONE button that starts the chat and
detaches it to top level at once; one way per reply, never a button and a paste line together. A takeover archive that
auto mode refuses gets one [Archive old Command Center] button. Codex, Antigravity, T3 and Classic keep the start line."""
import glob
import os
import re
import unittest

from zcc_testlib import REPO, load, tool_map_text

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
CC = os.path.join(REF, "command-center.md")
CW = os.path.join(REF, "context-watch.md")
HWT = os.path.join(REF, "how-we-talk.md")
BUTTONS = ("[Open it]", "[Clear and continue here]", "[Open new Command Center]")  # 3.1.0: the same-tab clear


def flat(text):
    return " ".join(text.split())


def claude_cell(action):
    for line in tool_map_text().splitlines():
        if line.startswith("| " + action):
            return [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]][1]
    raise AssertionError(action)


def step_2_claude_bullet():
    cc = flat(load(CC))
    return cc[cc.index("- **Claude desktop app (Lean):**"):cc.index("- **Every other tool**")]


def all_skill_text():
    files = glob.glob(os.path.join(SKILL_DIR, "**", "*.md"), recursive=True)
    files += [os.path.join(REPO, "README.md"), os.path.join(REPO, "shared", "hard-rules.md")]
    return {f: flat(load(f)) for f in files}


class ClaudeAppStartTest(unittest.TestCase):  # (a)
    def test_start_is_start_session_then_detach(self):
        cell = claude_cell("Start a task tab")
        self.assertTrue(cell.startswith("one button, no paste line"), cell[:60])
        for words in ("`start_session`", 'initiation "user_asked"', 'context "fresh"', "`use_worktree` false",
                      "`prompt` the start line", "then at once `detach_session` on the new id",
                      "a normal top-level chat in the project folder, not nested under Command Center",
                      "not archived with it, no wake notes", "one line with its link"):
            self.assertIn(words, cell)
        self.assertLess(cell.index("`start_session`"), cell.index("`detach_session`"))
        self.assertNotIn("pastes the start line", cell)
        self.assertNotIn("no `start_session`", cell)

    def test_step_2_button_without_a_paste_line(self):
        sec = step_2_claude_bullet()
        for words in ('"Open the <ID> tab now?" with [Open it] [Not now]', "no start line in the reply",
                      "the click is the lead's words", "start the chat and detach it to top level at once",
                      "not nested under you, not archived with you, with no wake notes", '"Not now": nothing'):
            self.assertIn(words, sec)
        # The start line only on request or as the fallback, never as a second way in the same reply.
        self.assertIn("The start line only when the lead asks for it", sec)
        self.assertIn("as the fallback when the start or the detach is refused", sec)
        self.assertNotIn("<ID> <short title>. Load the zoho-command-center", sec)

    def test_continuation_and_new_command_center_buttons(self):
        # 3.1.0: the continuation clears the same tab (one task, one tab); the new Command Center keeps its button.
        cont = claude_cell("Continue after an 80% checkpoint (one task, one tab)")
        # 3.2.1: the continue line comes before the button (no new-tab paste line); the click only clears.
        for words in ("[Clear and continue here]", "no new-tab paste line", '`clear_session` ("self")', "Refused:",
                      "Never `start_session`, a side session or a nested chat for a continuation"):
            self.assertIn(words, cont)
        self.assertNotIn("detach_session", cont)
        full = claude_cell("Replace Command Center when it is full")
        for words in ("[Open new Command Center]", "no paste line", "`start_session`", "`detach_session` at once",
                      '`prompt` "take over"', "refused:"):
            self.assertIn(words, full)
        cw = flat(load(CW))
        self.assertIn('with no new-tab paste line, say "⚠ Context 80%: checkpoint saved. Copy this first, then click '
                      'Clear and continue here."', cw)
        self.assertIn("and only after it one button, [Clear and continue here]", cw)
        self.assertNotIn("[Open continuation tab]", cw)
        cc = flat(load(CC))
        self.assertIn('"Command Center is full: files are current." and the box\'s one button [Open new Command '
                      'Center], which starts a chat whose first message is "take over" and detaches it at once', cc)


class NeverBothTest(unittest.TestCase):  # (b)
    def test_the_rule_is_one_way_per_reply(self):
        hwt = flat(load(HWT))
        self.assertIn("**One way per reply, never both**", hwt)
        self.assertIn("never a button and a paste line in the same reply", hwt)
        cc = flat(load(CC))
        self.assertIn("**One way to open the tab, never two**", cc)
        self.assertIn("offer the tab ONE way per reply: a button or a start line, never a button and a paste line "
                      "together", cc)

    def test_no_text_allows_both(self):
        both = re.compile(r"(start line|paste line|line to paste)[^.]{0,40}\b(and|plus|with)\b[^.]{0,20}\bbutton"
                          r"|button[^.]{0,40}\b(and|plus|also)\b[^.]{0,20}(the )?(start line|paste line)", re.I)
        for path, text in all_skill_text().items():
            for m in both.finditer(text):
                window = text[max(0, m.start() - 60):m.end() + 10]
                self.assertRegex(window, r"never|not|instead|or as the fallback|AND an", (path, window))
        for path, text in all_skill_text().items():
            self.assertNotIn("I'll open it", text, path)
            self.assertNotIn("the Claude app included: you never start", text, path)

    def test_every_open_button_comes_alone(self):
        texts = all_skill_text()
        for button in BUTTONS:
            hits = [(p, t) for p, t in texts.items() if button in t]
            self.assertTrue(hits, button)
            for path, text in hits:
                for m in re.finditer(re.escape(button), text):
                    window = text[max(0, m.start() - 500):m.end() + 500]
                    self.assertRegex(window, r"no (new-tab )?paste line|no start line in the reply|"
                                             r"instead of that line|"
                                             r"never a button and a paste line|never two", (path, button))

    def test_other_tools_keep_the_start_line(self):
        start = [c.strip() for c in re.split(r"(?<!\\)\|", next(
            l for l in tool_map_text().splitlines() if l.startswith("| Start a task tab")))[1:-1]]
        for cell in start[2:6]:
            self.assertTrue(cell.startswith("the lead opens a new"), cell[:60])
            self.assertNotIn("detach_session", cell)
        for rel in ("codex/AGENTS-block.md", "antigravity/rules/zcc-hard-rules.md",
                    "skills/zoho-command-center/references/classic.md"):
            text = load(os.path.join(REPO, rel))
            self.assertNotIn("detach_session", text, rel)
            for button in BUTTONS:
                self.assertNotIn(button, text, rel)
        cc = flat(load(CC))
        other = cc[cc.index("- **Every other tool**"):cc.index("- **Brief** (the lead's rule")]
        self.assertIn('"Open a new chat at <medium|high|max> and paste:" and the line', other)
        self.assertIn('"Command Center is full: files are current. Open a new chat and type: take over"', cc)
        self.assertIn("⚠ Context 80%: checkpoint saved. Open a new tab and paste: Continue task <ID>",
                      flat(load(CW)))


class ArchiveRefusedButtonTest(unittest.TestCase):  # (c)
    def taking_over(self):
        text = flat(load(CC))
        return text[text.index("- **Taking over**"):text.index("- **Continuation chats across tools:**")]

    def test_one_button_then_one_link_no_retry(self):
        sec = self.taking_over()
        start = sec.index("Right after the brief, without asking")
        part = sec[start:sec.index("4. Wait for the lead's command")]
        for words in ("Try once. Refused or blocked (auto mode refused it, 30 Nov 2026): in the Claude app, one "
                      "button [Archive old Command Center] in the box (the click is the lead's word: archive once).",
                      "That fails too, or another tool: one line with the old chat's link so the lead archives it "
                      "by hand. No retry.", "Whether auto mode needs the click is the app's call."):
            self.assertIn(words, part)
        self.assertEqual(part.count("[Archive old Command Center]"), 1)
        self.assertLess(part.index("[Archive old Command Center]"), part.index("one line with the old chat's link"))

    def test_reason_quotes_the_leads_words(self):
        part = self.taking_over()
        self.assertIn("Its reason quotes the lead's own takeover words and, when his settings have one, the line "
                      "that a takeover archives the old chat too (3.0.4); never words he did not type.", part)
        self.assertIn('"take over and archive old" also asks for the old chat\'s archive', flat(load(CC)))
        cell = claude_cell("Archive or revive a chat")
        for words in ("its `reason` quoting the lead's takeover words",
                      "one button [Archive old Command Center] in the box, the click archives once",
                      "that fails too: one line with its link for the lead, no retry", "`archive_session`"):
            self.assertIn(words, cell)
        self.assertIn("blocked: its one button", claude_cell("Take over as Command Center"))

    def test_readme_says_the_same(self):
        readme = flat(load(os.path.join(REPO, "README.md")))
        for words in ("one [Archive old Command Center] button in the Claude app", '"take over and archive old"',
                      "never a button and a paste line together", "one button ([Open it])"):
            self.assertIn(words, readme)


class ReleaseTest(unittest.TestCase):
    def test_version_and_size(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("## [3.0.4] - 2026-11-30", load(os.path.join(REPO, "CHANGELOG.md")))  # 3.0.5 pins the version
        # Not larger than 3.0.3 (212 lines, 20928 bytes).
        self.assertLessEqual(len(skill.splitlines()), 212)
        self.assertLessEqual(len(skill.encode("utf-8")), 20972)  # 3.2.0: +62 bytes, the lead's effort-by-difficulty line (item 13)


if __name__ == "__main__":
    unittest.main()
