"""3.0.3: draft first, always. Every Zoho comment, client email and Request Review is shown to the lead as a draft
(comment, tags, Request Review values) and done only on the lead's OK to that draft, in that tab. No standing, blanket
or earlier OK skips the draft; only the start transition at the go needs none (status only)."""
import glob
import os
import re
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module, save, tool_map_text

hr = load_module("hard_rules_draft", "shared/hard_rules.py")
tb = load_module("takeover_brief_draft", "skills/zoho-command-center/scripts/takeover_brief.py")
SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")


def flat(text):
    return " ".join(text.split())


def ref(name):
    return flat(load(os.path.join(REF, name)))


class HardRuleTest(unittest.TestCase):
    def test_rule_6_says_draft_first_in_every_copy(self):
        words = ("each on its draft (comment, tags, Request Review values) shown there first",
                 "no standing or earlier OK skips it; the start transition at the go needs none")
        copies = {"source": load(hr.SOURCE), "skill": load(hr.SKILL_FILE), "antigravity": load(hr.AG_FILE),
                  "codex": load(hr.CODEX_FILE)}
        for name, text in copies.items():
            rule6 = flat(text[text.index("6. Zoho only at the task's own link"):text.index("7. No change anywhere")])
            for w in words:
                self.assertIn(w, rule6, name)

    def test_project_rules_never_win_over_the_draft(self):
        skill = flat(load(os.path.join(SKILL_DIR, "SKILL.md")))
        self.assertIn("never over the draft before a Zoho post (hard rule 6): record a standing close-out OK as "
                      '"(draft still shown first)"', skill)


class CloseOutTest(unittest.TestCase):
    def test_close_out_shows_the_draft_first(self):
        co = ref("close-out.md")
        for w in ("**Draft first, always**: the lead says what to change before anything is posted",
                  'OK typed in this tab ("OK post") on the draft shown here: the comment, the tags, the Request '
                  "Review values and any email",
                  "no standing, blanket or earlier OK skips the draft",
                  "it only lets you go straight to the draft at QA 0 without first asking whether to prepare it",
                  "Only the start transition at the go needs no draft (status only)",
                  "Changes from the lead: show the new draft and wait again; post only the text that was OK'd",
                  "Request Review right after a hand-over comment is posted, with the values in the OK'd draft"):
            self.assertIn(w, co)
        # The draft comes before every post, email or status change in the file.
        self.assertLess(co.index("**Draft first, always**"), co.index('## After "OK post"'))

    def test_every_post_path_names_the_draft(self):
        self.assertIn("an OK to post answers a draft shown there (close-out.md: draft first, always; no standing or "
                      "earlier OK skips it)", ref("how-we-talk.md"))
        self.assertIn("the OK message (the drafts) in this tab", ref("how-we-talk.md"))
        self.assertIn("Draft first, always (3.0.3): no standing, blanket or earlier OK skips the draft",
                      ref("classic.md"))
        tool_map = flat(tool_map_text())
        self.assertIn('only on the lead\'s "OK post" to its draft in the tab', tool_map)
        self.assertIn("The task tab always shows the draft (comment, tags, Request Review values, any email) and waits "
                      "for the lead's OK on it, whatever standing OK a project records", tool_map)
        self.assertIn("the comment draft and its OK", tool_map)

    def test_no_standing_path_posts_without_a_draft(self):
        """Every "standing" in the skill is either the status-only start transition or says the draft still comes."""
        files = [os.path.join(SKILL_DIR, "SKILL.md")]
        files += sorted(glob.glob(os.path.join(REF, "**", "*.md"), recursive=True))
        for path in files:
            text = flat(load(path))
            for m in re.finditer(r"\bstanding\b(?! alone)", text, re.I):
                near = text[max(0, m.start() - 150):m.end() + 250]
                self.assertTrue("status only" in near or "draft" in near,
                                "%s: %r" % (os.path.basename(path), near))


HANDOFF = """# Handoff: example-shop

## Project rules
- Mode: Command Center
- Active Command Center: Claude since 2026-11-20 09:00 (chat: local_abc)
{rule}
## Changes Made
- 2026-11-20: ABC1-T7 shipping page copy changed on staging; waiting on the client's OK.

## Task chats
| Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes |
|---|---|---|---|---|---|---|---|
| ABC1-T7 Shipping | Zoho: Development | example.com | Claude: abc1-t7 / local_2 | M | IMPLEMENTING | the client | p |
"""


class TakeoverStandingOkTest(unittest.TestCase):
    def brief(self, rule):
        with tempfile.TemporaryDirectory() as p:
            save(os.path.join(p, "handoff.md"), HANDOFF.format(rule=rule))
            return tb.brief(p)

    def test_a_standing_close_out_ok_still_shows_drafts(self):
        for rule in ('- 2026-11-27 Lead: "by the way if task done comment and close please ok"\n',
                     "- Standing close-out OK (2026-11-27) (draft still shown first)\n",
                     "- Blanket OK to post the Zoho comment at QA 0\n"):
            lines = self.brief(rule)
            self.assertIn(tb.STANDING_LINE, lines, rule)
            self.assertEqual(lines[1], tb.STANDING_LINE)
            self.assertLessEqual(len(lines), 10)
            self.assertIn("drafts are still shown first (hard rule 6)", tb.STANDING_LINE)

    def test_no_standing_ok_no_line(self):
        for rule in ("", "- Task chats: never archived\n", "- Start transition at the go (standing permission)\n"):
            self.assertNotIn(tb.STANDING_LINE, self.brief(rule), rule)

    def test_command_center_says_so_at_a_takeover(self):
        cc = ref("command-center.md")
        self.assertIn('A standing close-out OK under the project rules (e.g. "comment and close"): one more line, '
                      '"Standing close-out OK in the project rules: drafts are still shown first (hard rule 6)."', cc)
        self.assertIn('Record any new one there as "(draft still shown first)"', cc)


if __name__ == "__main__":
    unittest.main()
