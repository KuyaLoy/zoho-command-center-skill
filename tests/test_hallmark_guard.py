"""3.0.7: hallmark and security-audit as helper skills, and hallmark under the 1:1 guard (the lead, 3 Dec 2026).
hallmark designs new pages, so on a 1:1 build (Figma, designer code, an existing site) it could restyle the design."""
import os
import unittest

from zcc_testlib import REPO, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
HELPERS = os.path.join(SKILL_DIR, "references", "helper-skills.md")


def flat(text):
    return " ".join(text.split())


class HallmarkGuardTest(unittest.TestCase):
    def test_two_new_rows(self):
        text = load(HELPERS)
        self.assertIn("| hallmark | new pages or apps with NO design (the lead's own apps): themes, credited photos, "
                      "sloplint checks |", text)
        self.assertIn('| security-audit | only on "security audit this codebase": a full audit with a verifier per '
                      "finding; security-and-hardening stays for building |", text)

    def test_guard_names_hallmark(self):
        self.assertIn("**1:1 guard** (added 3 Dec 2026): impeccable, unslop-anything and hallmark never run on a 1:1 "
                      "build (Figma, designer code, an existing site's look); there the design is the spec.",
                      flat(load(HELPERS)))


class ReleaseTest(unittest.TestCase):
    def test_version(self):
        self.assertIn("Version: 3.0.7", load(os.path.join(SKILL_DIR, "SKILL.md")))
        self.assertIn('"version": "3.0.7"', load(os.path.join(REPO, ".claude-plugin", "plugin.json")))
        self.assertIn("## [3.0.7] - 2026-12-03", load(os.path.join(REPO, "CHANGELOG.md")))


if __name__ == "__main__":
    unittest.main()
