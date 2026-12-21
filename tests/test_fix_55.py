"""3.12.2 (SKILLS-FIX-55, item 55): Command Center on the $20 Claude CLI seat (team_standard) routes like a budget day
by itself, and tool_status.py usage points to claude.ai for that seat's usage, never to the Claude app."""
import json
import os
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module

ts = load_module("tool_status_55", "skills/zoho-command-center/scripts/tool_status.py")
SKILL = os.path.join(REPO, "skills", "zoho-command-center")


def usage_for(account):
    with tempfile.TemporaryDirectory() as home:
        with open(os.path.join(home, ".claude.json"), "w", encoding="utf-8") as f:
            json.dump({"oauthAccount": account}, f)
        return ts.usage(home, 0)


class SeatTest(unittest.TestCase):
    def test_twenty_dollar_seat_is_a_budget_day(self):
        # Robin's T3 sample, 2026-12-21: "Claude CLI seat: team_standard (claude_team)"
        out = usage_for({"seatTier": "team_standard", "organizationType": "claude_team",
                         "emailAddress": "e@x.test", "accessToken": "secret"})
        self.assertIn("Claude CLI seat: team_standard (claude_team) = the $20 seat", out)
        self.assertIn("claude.ai > Settings > Usage", out)
        self.assertIn("budget day: yes (seat)", out)
        self.assertNotIn("get_usage in the Claude app", out)
        self.assertNotIn("e@x.test", out)
        self.assertNotIn("secret", out)

    def test_personal_pro_login_is_a_budget_day(self):
        self.assertIn("budget day: yes (seat)", usage_for({"organizationType": "claude_pro"}))

    def test_main_seat_unchanged(self):
        out = usage_for({"seatTier": "team_premium", "organizationType": "claude_team"})
        self.assertEqual(out.splitlines()[:2], ["Claude CLI seat: team_premium (claude_team)",
                                                "Claude app usage: get_usage in the Claude app (not in a file)"])
        self.assertNotIn("budget day", out)

    def test_no_seat_unchanged(self):
        out = usage_for({})
        self.assertTrue(out.startswith("Claude CLI seat: not found"), out)
        self.assertNotIn("budget day", out)


class RuleTest(unittest.TestCase):
    def test_budget_days_names_the_seat(self):
        text = load(os.path.join(SKILL, "references", "task-size.md"))
        rule = text[text.index("- **Budget days**"):text.index("- **BugHerd**")]
        for phrase in ("team_standard", "$20 seat: budget-day routing", "budget day: yes (seat)", "normal day"):
            self.assertIn(phrase, rule)

    def test_no_codex_fallback(self):
        # 3.12.3, Robin 2026-12-21: "opus lang no codex"
        text = load(os.path.join(SKILL, "references", "task-size.md"))
        rule = text[text.index("- **Budget days**"):text.index("- **BugHerd**")]
        for phrase in ("No Codex", '"Codex available?"', "Opus at medium for S and M", "short risky step",
                       "tool and the effort"):
            self.assertIn(phrase, rule)


if __name__ == "__main__":
    unittest.main()
