"""3.12.6 (SKILLS-FIX-56, item 56): the Zoho status moves once, at done (no start transition at the go);
Development Review = finished on our side (Waiting on nobody); a clarification may go to Development Review after its
drafted, approved comment."""
import os
import re
import unittest

from zcc_testlib import REPO, load

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL, "references")
TEXT_DIRS = ("skills", "shared", "codex", "antigravity", "claude", "hooks")


def all_texts():
    out = {}
    for d in TEXT_DIRS:
        for root, dirs, files in os.walk(os.path.join(REPO, d)):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                if f.endswith((".md", ".py", ".toml", ".json")):
                    p = os.path.join(root, f)
                    out[os.path.relpath(p, REPO)] = load(p)
    out["README.md"] = load(os.path.join(REPO, "README.md"))
    return out


class StatusAtDoneTest(unittest.TestCase):
    def test_no_start_transition_at_the_go(self):
        for path, text in all_texts().items():
            flat = re.sub(r"\s+", " ", text)
            for bad in ("start transition at the go", "The start transition", "start transition was done at the go",
                        "do the start transition first", "Zoho task's start transition"):
                self.assertNotIn(bad, flat, path)

    def test_status_moves_once_at_done(self):
        how = re.sub(r"\s+", " ", load(os.path.join(REF, "how-we-talk.md")))
        self.assertIn("## Zoho status: once, at done", load(os.path.join(REF, "how-we-talk.md")))
        self.assertIn("No status change at the go", how)
        self.assertIn("both back to back at done", how)
        close = re.sub(r"\s+", " ", load(os.path.join(REF, "close-out.md")))
        self.assertIn("The status changes once, at done", close)

    def test_development_review_is_done_on_our_side(self):
        for path, text in all_texts().items():
            flat = re.sub(r"\s+", " ", text)
            self.assertNotIn("Waiting on the reviewer or the client", flat, path)
            self.assertNotIn("waiting on the reviewer", flat.lower(), path)
        close = re.sub(r"\s+", " ", load(os.path.join(REF, "close-out.md")))
        self.assertIn("Waiting on nobody", close)
        self.assertIn("done (Development Review)", close)
        how = re.sub(r"\s+", " ", load(os.path.join(REF, "how-we-talk.md")))
        self.assertIn("finished on our side", how)

    def test_clarification_goes_to_development_review_after_its_draft(self):
        close = re.sub(r"\s+", " ", load(os.path.join(REF, "close-out.md")))
        self.assertIn("## A clarification", load(os.path.join(REF, "close-out.md")))
        self.assertIn("question comment as a draft", close)
        self.assertIn("on the lead's OK typed in this tab", close)


if __name__ == "__main__":
    unittest.main()
