"""Helpers for the setup tests (python -m unittest discover -s tests, from the repo root)."""
import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(REPO, "shared", "hooks")
PY = '"%s"' % sys.executable


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_main(mod, argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = mod.main(argv)
    return code, out.getvalue()


def hook(script, tool, payload):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    out = subprocess.run([sys.executable, os.path.join(HOOKS, script), "--tool", tool], input=raw,
                         capture_output=True, text=True, timeout=30)
    return json.loads(out.stdout) if out.stdout.strip() else None


def load(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def save(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def frontmatter(path):
    m = re.match(r"---\n(.*?)\n---\n", load(path), re.S)
    return dict(line.split(": ", 1) for line in m.group(1).splitlines())


# 3.4.0 (item 18, slim the skill): one cap for SKILL.md, its size after the slim plus about 1% headroom.
# 3.7.0: SKILL.md +10 (the context hook named in Context watch, item 29); command-center.md +195 (Full at 200k resets
# in the same chat, item 29).
# 3.7.1: SKILL.md +15 (First reply reads the real effort, item 30); command-center.md +70 (Command Center sets the
# tab's effort right after the start, item 30).
# 3.9.0 (SKILLS-OVERHAUL-51): + the lean rules block (2.6 KB, the same in every skill); wave 2 slims the core.
SKILL_MAX_BYTES = 23000  # 3.9.0: from 19885 (3.8.0) with the lean rules block
SKILL_MAX_LINES = 235  # 3.9.0: from 205 (3.8.0)
# command-center.md after the slim (29,513 bytes before it), plus about 1% headroom.
CC_MAX_BYTES = 25200  # 3.9.0: + the lean-per-task line (SKILLS-OVERHAUL-51); wave 2 slims the core. Was 24485: 3.8.0: the KISS/DRY trim (item 31), lowered from 27380 with items 36, 40, 42 added

# A dated history tag in rule text, as 3.4.0 moved them to CHANGELOG.md: a whole parenthesis that starts with one
# ("(learned 18 Nov 2026: ...)", "(the lead's rule, 27 Nov 2026)", "(10 and 11 Nov 2026)", "(3.1.0, the lead, 11 Dec
# 2026: ...)"), or the dated part at the end of a parenthesis that keeps its rule ("(Antigravity and Codex, the lead's
# rule, 24 Nov 2026)" -> "(Antigravity and Codex)"). Use it on whitespace-collapsed text.
_DATE = r"\d{1,2}(?:(?:, | and )\d{1,2})* (?:Nov|Dec) 2026"
HISTORY_TAG = re.compile(
    r"\s?\((?:learned |added |Learned |the lead(?:'s [a-z]+)?, |\d\.\d+\.\d+[;,] [^()]*?|(?=\d{1,2}[ ,]))[^()]*?"
    + _DATE + r"[^()]*\)"
    + r"|[;,] (?:learned |added |the lead(?:'s [a-z]+)?, )?" + _DATE + r"[^();]*(?=\))")

TOOL_MAP = os.path.join(REPO, "skills", "zoho-command-center", "references", "tool-map")
TOOL_FILES = ("claude.md", "antigravity.md", "codex.md", "t3.md")


def _first_table(text):
    """{action: cells} of a tool file's action tables (3.5.0: "Every chat", "Task chats", "Command Center"), in order."""
    rows, on = {}, False
    for line in text.splitlines():
        if line.startswith("| Action |"):
            on = True
        if on and not line.startswith("|"):
            on = False
            continue
        if on and not line.startswith("|---"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
            rows.setdefault(cells[0], cells)
    return rows


def tool_map_text():
    """3.1.0 split the tool map into one file per tool. For the older tests: the six-column table rebuilt from the
    tool files (Action, Claude app, Antigravity, Codex terminal, Codex desktop, Claude Code / T3 / other tools),
    first, then the index and every tool file as they are."""
    tables = {n: _first_table(load(os.path.join(TOOL_MAP, n))) for n in TOOL_FILES}
    actions = list(tables["claude.md"])
    for n in TOOL_FILES[1:]:
        actions += [a for a in tables[n] if a not in actions]
    lines = []
    for a in actions:
        cl, ag, cx, t3 = (tables[n].get(a, [a, "", ""]) for n in TOOL_FILES)
        lines.append("| " + " | ".join([a, cl[1], ag[1], cx[1], cx[2], t3[1]]) + " |")
    files = [os.path.join(os.path.dirname(TOOL_MAP), "tool-map.md")] + [
        os.path.join(TOOL_MAP, n) for n in TOOL_FILES + ("shared.md",)]
    return "\n".join(lines) + "\n\n" + "\n\n".join(load(f) for f in files)
