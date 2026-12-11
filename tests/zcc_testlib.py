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


TOOL_MAP = os.path.join(REPO, "skills", "zoho-command-center", "references", "tool-map")
TOOL_FILES = ("claude.md", "antigravity.md", "codex.md", "t3.md")


def _first_table(text):
    """{action: cells} of a tool file's first table (the action table), in order."""
    rows, on = {}, False
    for line in text.splitlines():
        if line.startswith("| Action |"):
            on = True
        if on and not line.startswith("|"):
            break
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
