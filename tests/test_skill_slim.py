"""2.11.0: SKILL.md is slim (about 5,000 tokens), and no rule of 2.10.2 is lost: every bullet and paragraph of the
2.10.2 SKILL.md (tests/data/skill-2.10.2.md) is still there, word for word, in SKILL.md or a reference file."""
import glob
import os
import re
import unittest

from zcc_testlib import HISTORY_TAG, REPO, SKILL_MAX_BYTES, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
SNAPSHOT = os.path.join(REPO, "tests", "data", "skill-2.10.2.md")
# Changed on purpose in 2.11.0 (not moved): the Files paragraph now lists the new reference files.
# 2.11.1: the Command Center role line says the holder line is a record ("the one the lead works with").
# 2.11.2: the leads portal line says it applies only when the settings name one.
# 2.12.0 (token diet): self-check wording removed; checks are the pass/fail list in checks.md.
# 2.13.0 (effort by need): "high by default" replaced; two bullets shortened to keep SKILL.md no larger.
# 3.0.3 (draft first): project rules never win over the draft, an OK to post answers a draft; three bullets shortened
# to keep SKILL.md no larger.
CHANGED = ("**A project's own rules win:**", "One go covers the whole plan.",
           "**Ask the lead only for real decisions or blockers**", "A go, or an OK to post in Zoho, counts",
           "Anything you notice that is NOT connected to the task",
           "**High by default, max for a plan that needs it**", "**Don't complicate the task: do only what was",
           "Phase 2, work (high, also for every follow-up after the go)",
           "**Files** (beside this one)", "**Command Center:** anything else in a Command Center project.",
           "**Leads portal** (optional)", "Quality stays fixed:", "What we can fix on our side for the task",
           "At your page end from 50%", "Phase 1, plan, read-only", "**QA findings** (before any Zoho post;",
           "**Cheaper checks, with proof**", "Final report `tasks/<TASK-ID>/report.md`",
           # 3.0.0 (Lean Command Center): stops go to the board, the task chat starts QA and does the start
           # transition, intake and pasted logins; the 2.13.0 wording of what changed is in references/classic.md.
           "Read the lead's settings from the", "**Always CC** (optional)", "**Usage pacing**",
           "**Worker (task chat):**", "**Subagent mode** (Antigravity and Codex", "Never type passwords or create",
           "In `references/command-center.md`: steps 1 to 7", "Also bring `notes.md` up to date",
           "**In the Claude desktop app:**", "A new task from Command Center: finish or park",
           "Keep your own log in `tasks/<TASK-ID>/notes.md`", "Never post in Zoho or change task status",
           "Done: send Command Center a handover", "**A QA chat** (Command Center step 5",
           # 3.0.0 re-plan 2: the task tab does everything; Command Center is the front desk.
           "A read-only QA or helper chat may use", "**The next-step box only for a new decision**",
           "**Task talk happens in the task chat;", "Browser tabs: never close a tab",
           "The lead says \"use max\" here: tell Command Center",
           # 30 Nov 2026: 60%/80% context for every project, Classic included (references/classic.md).
           "Thresholds (context % of the task chat;", "**Under 50%:**", "**50%:**", "**75%:**", "**Fast growth**",
           "Command Center answers \"Continue, no reset\"",
           # 3.1.0: the tool map is one file per tool; auto-compact starts at the tool's own point (92% at 400k).
           "**Use the newest skill version**", "Why: a task chat that ran to 100% auto-compacted mid-work")
# 3.4.0, items 20-22 (not item 18): units whose words changed on purpose, each with its reason. Nothing else is
# skipped; item 18 only moved dated tags (HISTORY_TAG, dropped on both sides) and merged duplicates.
CHANGED_3_4_0 = (
    # item 21: Vocalise early names one line from what the tab already knows, never a review of the five areas.
    "**Vocalise early**",
)


def norm(text):
    return " ".join(HISTORY_TAG.sub("", " ".join(text.split())).split())


def units(text):
    """Each bullet (its own lines only) and each paragraph of a SKILL.md, without frontmatter, headings, the version
    line, table rows and the generated Hard rules section."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"## Hard rules \(every tool, every turn\)\n.*?(?=\n## )", "", text, flags=re.S)
    out, cur = [], []
    for line in text.split("\n"):
        starts = re.match(r"^\s*- ", line) or line.startswith("#") or line.startswith("|") or not line.strip()
        if starts and cur:
            out.append(norm(" ".join(cur)))
            cur = []
        if line.startswith("#") or line.startswith("|") or not line.strip() or line.startswith("Version:"):
            continue
        cur.append(re.sub(r"^\s*- ", "", line))
    if cur:
        out.append(norm(" ".join(cur)))
    return [u for u in out if u and not u.startswith(CHANGED + CHANGED_3_4_0)]


class SlimSkillTest(unittest.TestCase):
    def test_about_5000_tokens(self):
        size = len(load(os.path.join(SKILL_DIR, "SKILL.md")).encode("utf-8"))
        self.assertLessEqual(size, SKILL_MAX_BYTES, "SKILL.md is %d bytes (about %d tokens)" % (size, size // 4))

    def test_no_rule_of_2_10_2_is_lost(self):
        union = norm(" ".join([load(os.path.join(SKILL_DIR, "SKILL.md"))] +
                              [load(p) for p in sorted(glob.glob(os.path.join(SKILL_DIR, "references", "*.md")))]))
        union = union.replace("- ", "")  # moved nested bullets lost their indent; compare the words
        lost = [u for u in units(load(SNAPSHOT)) if u.replace("- ", "") not in union]
        self.assertEqual(lost, [], "\n\n".join(u[:160] for u in lost))

    def test_every_moved_part_has_a_pointer(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        for ref in ("task-size.md", "how-we-talk.md", "safety.md", "context-watch.md", "qa-chat.md"):
            self.assertIn(ref, skill)
            text = load(os.path.join(SKILL_DIR, "references", ref))
            for part in re.findall(r"^## (.+)$", text, re.M):
                self.assertIn(part.split(" (")[0].split(",")[0], skill + text, (ref, part))

    def test_worker_rules_and_sections_kept(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        for heading in ("## Settings", "## Task size and effort", "## Which role am I?",
                        "## Hard rules (every tool, every turn)", "## Shared rules (both roles)",
                        "## Command Center rules (PM/TL)",
                        "## Context watch: never let a task chat hit auto-compact",
                        "## Worker rules (task chat)"):
            self.assertIn(heading, skill)
        for words in ("Phase 1, plan, read-only", "Phase 2, work", "**Cheaper checks, with proof**",
                      "**Stops go to the board**", "Final report"):
            self.assertIn(words, skill)


if __name__ == "__main__":
    unittest.main()
