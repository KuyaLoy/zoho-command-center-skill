"""3.10.0 (SKILLS-OVERHAUL-51 wave 2): the core a chat reads at its start, measured the way the chat loads it.

A chat loads SKILL.md, then the files its role's bullet in "Which role am I?" tells it to read (the backticked
`references/...` paths): the Worker core for a task chat, Command Center's core for Command Center. Every other file
is read when its row in a Read | When table says, never at start.
"""
import os
import re
import unittest

from zcc_testlib import (CC_CORE_MAX_BYTES, SKILL_DIR, TAKEOVER_MAX_BYTES, SKILL_MAX_BYTES, WORKER_CORE_MAX_BYTES, load)

SKILL = os.path.join(SKILL_DIR, "SKILL.md")


def role_bullet(role):
    """The text of one role's bullet in SKILL.md "Which role am I?" (up to the next top-level bullet)."""
    text = load(SKILL)
    section = text[text.index("## Which role am I?"):]
    section = section[:section.index("\n## ") if "\n## " in section else len(section)]
    m = re.search(r"^- \*\*" + re.escape(role) + r".*?(?=^- |\Z)", section, re.M | re.S)
    assert m, role
    return m.group(0)


def start_files(role):
    """SKILL.md plus every file the role's bullet says to read (its backticked references/ paths)."""
    names = re.findall(r"`(references/[\w/.-]+\.md)`", role_bullet(role))
    return [SKILL] + [os.path.join(SKILL_DIR, *n.split("/")) for n in names]


def size(paths):
    return sum(os.path.getsize(p) for p in paths)


def read_when_rows(path):
    """The (Read, When) cells of a core file's Read | When table."""
    rows, on = [], False
    for line in load(path).splitlines():
        if line.startswith("| Read"):
            on = True
            continue
        if on and not line.startswith("|"):
            break
        if on and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip()[1:-1].split(" | ")]
            rows.append((cells[0], cells[-1]))
    return rows


class CoreSizeTest(unittest.TestCase):
    def test_worker_core(self):
        files = start_files("Worker")
        self.assertEqual([os.path.relpath(f, SKILL_DIR).replace(os.sep, "/") for f in files],
                         ["SKILL.md", "references/worker.md"])
        self.assertLessEqual(size(files[1:]), WORKER_CORE_MAX_BYTES)  # the Worker core: 8 KB
        self.assertLessEqual(size(files), SKILL_MAX_BYTES + WORKER_CORE_MAX_BYTES)  # what a task chat loads at start

    def test_command_center_core(self):
        files = start_files("Command Center")
        self.assertEqual([os.path.relpath(f, SKILL_DIR).replace(os.sep, "/") for f in files],
                         ["SKILL.md", "references/cc-core.md", "references/takeover.md"])
        self.assertLessEqual(size(files[1:2]), CC_CORE_MAX_BYTES)
        self.assertLessEqual(size(files[2:]), TAKEOVER_MAX_BYTES)
        self.assertLessEqual(size(files), 25500)  # 3.16.0: 25,495; 3.15.0: 25,816 (hard rules 3, 6 and 8, release 64); all a takeover reads of this skill (3.13.0: about 33 KB)

    def test_nothing_else_is_read_at_start(self):
        for core in ("worker.md", "cc-core.md"):  # noqa: takeover.md has no table
            rows = read_when_rows(os.path.join(SKILL_DIR, "references", core))
            self.assertGreater(len(rows), 5, core)
            for read, when in rows:
                self.assertNotIn("at start", when, (core, read))
        for read, when in read_when_rows(SKILL):
            self.assertNotIn("at start", when, read)

    def test_every_file_a_table_names_exists(self):
        refs = os.path.join(SKILL_DIR, "references")
        for path in (SKILL, os.path.join(refs, "worker.md"), os.path.join(refs, "cc-core.md")):
            for read, _ in read_when_rows(path):
                for name in re.findall(r"`([\w/.-]+\.(?:md|py))`", read):
                    found = [p for p in (os.path.join(SKILL_DIR, name), os.path.join(refs, name)) if os.path.isfile(p)]
                    self.assertTrue(found, (path, name))


if __name__ == "__main__":
    unittest.main()
