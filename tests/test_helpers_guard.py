"""3.0.6: six helper skills for the lead's own apps, and the 1:1 guard (the lead, 3 Dec 2026). impeccable and
unslop-anything trigger on "landing page / audit / polish", so on a 1:1 build (Figma, designer code, an existing site)
they could restyle the design; the guard keeps them off it."""
import os
import unittest

from zcc_testlib import REPO, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
HELPERS = os.path.join(SKILL_DIR, "references", "helper-skills.md")


def flat(text):
    return " ".join(text.split())


class HelperRowsTest(unittest.TestCase):
    def test_six_new_rows(self):
        text = load(HELPERS)
        for row in ("| impeccable | apps or pages with NO design (the lead's own apps): design, polish, critique |",
                    "| unslop-anything | UI review before an app's go-live (own apps only) |",
                    "| security-and-hardening | any form, login, user input, upload or API work, and every app's "
                    "go-live |",
                    "| diagnosing-bugs | hard bugs and regressions |",
                    "| vercel-react-best-practices | Next.js work |",
                    "| shadcn | apps on shadcn/ui |"):
            self.assertIn(row, text)

    def test_old_rows_kept(self):
        text = load(HELPERS)
        for name in ("web-quality-audit", "performance, core-web-vitals", "accessibility", "seo", "best-practices",
                     "wp-plugin-development", "wp-wpcli-and-ops", "wp-performance", "wp-phpstan",
                     "Chrome DevTools MCP"):
            self.assertIn("| %s |" % name, text)


class GuardTest(unittest.TestCase):
    def test_guard_line(self):
        self.assertIn("impeccable and unslop-anything never run on a 1:1 build (Figma, designer code, an existing "
                      "site's look); there the design is the spec.", flat(load(HELPERS)))

    def test_skill_md_still_points_to_the_file(self):
        self.assertIn("`references/helper-skills.md` says which one for what",
                      flat(load(os.path.join(SKILL_DIR, "SKILL.md"))))


class ReleaseTest(unittest.TestCase):
    def test_version(self):
        self.assertIn("Version: 3.0.6", load(os.path.join(SKILL_DIR, "SKILL.md")))
        self.assertIn('"version": "3.0.6"', load(os.path.join(REPO, ".claude-plugin", "plugin.json")))
        self.assertIn("## [3.0.6] - 2026-12-03", load(os.path.join(REPO, "CHANGELOG.md")))


if __name__ == "__main__":
    unittest.main()
