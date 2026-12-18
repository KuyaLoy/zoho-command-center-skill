"""3.5.0 (F8): behaviour and structure tests instead of sentence locks. The skill text may be reworded freely; these
guard what must not break: size caps, the hard rules (one source, every copy), the section names and Command Center
steps that running chats reload, every "file > Section" pointer, no dated tag in the Lean files, no client task IDs,
and every Python script printing safely on a Windows console (cp1252): the skill's scripts are run, every other
Python file (hooks, installers: running them would change the machine) carries the utf-8 line."""
import glob
import os
import re
import subprocess
import sys
import unittest

from zcc_testlib import CC_MAX_BYTES, REPO, SKILL_MAX_BYTES, SKILL_MAX_LINES, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
MD_FILES = ["SKILL.md"] + sorted(
    os.path.relpath(p, SKILL_DIR).replace(os.sep, "/")
    for p in glob.glob(os.path.join(REF, "**", "*.md"), recursive=True))
LEAN_FILES = [f for f in MD_FILES if not f.endswith("classic.md")]
DATED = re.compile(r"[Ll]earned \d|\b\d{1,2} (?:Nov|Dec) 2026|2026-1\d-\d\d|\(the lead(?:'s [a-z]+)?, \d")
SAMPLE_ROW = "| ABC1-T8 Metadata | Zoho: Ready For Development |"
# One operative phrase per hard rule (the only wording this suite pins).
HARD_RULE_PHRASES = (
    "1. Before each phase, open the skill section you need",
    "2. No check reported without its output",
    "3. Copy kit files (prefix swap only) and source text verbatim",
    "4. No guessed defaults",
    "5. No secrets (passwords, keys, pasted logins)",
    "6. Zoho only at the task's own link",
    "7. No change anywhere before the lead types the go on the plan",
    "8. Only the task, plus connected work",
    "9. Your state at the front of your title",
    "10. Checkpoint",  # 3.9.0: "past 200k tokens" (was "at 80% context")
    "11. QA in the task's own tab",
)
SKILL_SECTIONS = ("## Settings", "## Task size and effort", "## Which role am I?",
                  "## Hard rules (every tool, every turn)", "## Shared rules (both roles)",
                  "## Command Center rules (PM/TL)", "## Context watch: never let a task chat hit auto-compact",
                  "## Worker rules (task chat)")
POINTER = re.compile(r"`?(?:references/)?((?:tool-map/)?[a-z][a-z0-9_-]*\.md)`? > `?([A-Z][^`.;:()\n]*)")


def flat(text):
    return " ".join(re.sub(r"[^\w<> -]", " ", text.replace("**", "")).split()).lower()


def headings(path):
    """Every heading and bold label of a file, flattened: what a "file > Section" pointer may name."""
    out = []
    for line in load(path).splitlines():
        m = re.match(r"^#+ (.+)$", line) or re.match(r"^\s*(?:- |\d+\. )?\*\*(.+?)\*\*", line)
        if m:
            out.append(flat(m.group(1)).rstrip(":"))
    return out


def find_target(name):
    for p in [os.path.join(REF, name), os.path.join(REF, "tool-map", os.path.basename(name)),
              os.path.join(SKILL_DIR, name)]:
        if os.path.isfile(p):
            return p
    return None


class CapsTest(unittest.TestCase):
    def test_skill_md(self):
        path = os.path.join(SKILL_DIR, "SKILL.md")
        text = load(path)
        self.assertLessEqual(os.path.getsize(path), SKILL_MAX_BYTES)
        self.assertLessEqual(len(text.splitlines()), SKILL_MAX_LINES)
        for line in text.split("\n---\n", 1)[1].splitlines():
            if not line.startswith("|"):
                self.assertLessEqual(len(line), 120, line[:60])

    def test_command_center_md(self):
        self.assertLessEqual(os.path.getsize(os.path.join(REF, "command-center.md")), CC_MAX_BYTES)


class HardRulesTest(unittest.TestCase):
    def test_every_rule_in_every_copy(self):
        copies = [os.path.join(SKILL_DIR, "SKILL.md"), os.path.join(REPO, "shared", "hard-rules.md"),
                  os.path.join(REPO, "antigravity", "rules", "zcc-hard-rules.md"),
                  os.path.join(REPO, "codex", "AGENTS-block.md")]
        for path in copies:
            text = load(path)
            for words in HARD_RULE_PHRASES:
                self.assertIn(words, text, (os.path.basename(path), words))


class StableNamesTest(unittest.TestCase):
    def test_skill_sections(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        for heading in SKILL_SECTIONS:
            self.assertIn(heading, skill)

    def test_command_center_steps_1_to_7(self):
        cc = load(os.path.join(REF, "command-center.md"))
        for n in range(1, 8):
            self.assertRegex(cc, r"(?m)^(?:#+ )?(?:Step )?%d[.:] " % n)


class PointerTest(unittest.TestCase):
    def test_every_pointer_resolves(self):
        bad = []
        for rel in MD_FILES:
            text = " ".join(load(os.path.join(SKILL_DIR, rel)).split())
            for name, section in POINTER.findall(text):
                target = find_target(name)
                if target is None:
                    continue  # another skill's file (convert-to-wordpress, figma-to-wordpress): its own tests
                want = flat(section)
                if not any((want + " ").startswith(h + " ") or (h + " ").startswith(want + " ")
                           or h.split()[:3] == want.split()[:3]
                           for h in headings(target) if h):
                    bad.append("%s -> %s > %s" % (rel, name, section.strip()[:60]))
        self.assertEqual(bad, [], "\n".join(bad))


class HygieneTest(unittest.TestCase):
    def test_lean_files_hold_no_dated_tag(self):
        for rel in LEAN_FILES:
            for n, line in enumerate(load(os.path.join(SKILL_DIR, rel)).splitlines(), 1):
                if SAMPLE_ROW not in line:
                    self.assertIsNone(DATED.search(line), "%s:%d: %s" % (rel, n, line[:100]))

    def test_no_client_task_ids(self):
        for rel in MD_FILES + ["../../CHANGELOG.md"]:
            ids = set(re.findall(r"\b[A-Z][A-Z0-9]{1,5}-{1,2}T\d+\b", load(os.path.join(SKILL_DIR, rel))))
            self.assertLessEqual(ids, {"ABC1-T8"}, rel)


class WindowsConsoleTest(unittest.TestCase):
    """The skill's scripts run with stdout a cp1252 pipe (the Windows default); every other Python file is checked
    for the utf-8 line only (hooks and installers are not run)."""

    def test_scripts_under_cp1252(self):
        env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        scripts = sorted(glob.glob(os.path.join(SKILL_DIR, "scripts", "*.py")))
        self.assertTrue(scripts)
        for path in scripts:
            src = load(path)
            self.assertTrue("reconfigure(encoding=\"utf-8\"" in src.replace("'", "\""), path)
            out = subprocess.run([sys.executable, path, "--selftest" if "--selftest" in src else "--help"],
                                 capture_output=True, env=env, timeout=120)
            self.assertNotIn(b"UnicodeEncodeError", out.stderr, (path, out.stderr[-300:]))

    def test_every_python_file_sets_utf8(self):
        for path in glob.glob(os.path.join(REPO, "**", "*.py"), recursive=True):
            if os.sep + "tests" + os.sep in path or os.sep + ".git" + os.sep in path:
                continue
            src = load(path).replace("'", "\"")
            if "print(" in src or "stdout" in src:
                self.assertTrue("reconfigure(encoding=\"utf-8\"" in src, path)


if __name__ == "__main__":
    unittest.main()
