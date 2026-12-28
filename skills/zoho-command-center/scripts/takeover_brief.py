"""Draft the takeover brief (takeover.md) from a project's own files, in at most 10 lines.

    python <this skill's folder>/scripts/takeover_brief.py <project folder> [--full]

--full (3.14.0): everything a takeover reads, in one call: the draft, the old chat's full id, whether the summary is
stale, old project rules this skill has replaced, each open task's last stop, the open board (board.py show --open),
ai-handoff-summary.md and the usage (tool_status.py usage).

Reads handoff.md (title, Mode and holder lines, "## Changes Made"), the "## Task chats" board from board.md (3.0.0;
handoff.md for an older or Classic layout), the newest files in eod/ and ai-handoff-summary.md ("## Next action").
Writes nothing. The brief is a draft from the files only, so the open tasks are marked "from the files, not
re-checked": a takeover reads no Zoho page (takeover.md, steps 1 and 3; option 1 re-checks them,
and each task tab re-reads its Zoho task when it starts). Anything the files do not say is "unverified".
A standing close-out OK under the project rules (3.0.3) adds one line: drafts are still shown first (hard rule 6).

3.12.1 (item 54), the same in every tool (plain Python, no tool call), still writing nothing:
- "Old Command Center:" from the holder line (read before takeover.md, step 2 overwrites it): its tool and the one step
  that archives it there, for when this Command Center runs in another tool.
- "Board files:" when the folder is a web root (index.php or index.html): "blocked" or "served, not blocked", from the
  folder's .htaccess and, run from the command line, one HEAD request per file where http://<folder>.test answers (the
  answer wins). takeover.md, step 3 lists option 2 (block them) only on "served, not blocked". No web root: no line.
"""
import datetime
import fnmatch
import glob
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

MAX_LINES = 10
WIDTH = 118
STANDING_OK = re.compile(r"\b(standing|blanket)\b.*\bOK\b|\bcomment and close\b|\bclose-?out OK\b", re.I)
STANDING_LINE = "Standing close-out OK in the project rules: drafts are still shown first (hard rule 6)."


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def section(text, name):
    m = re.search(r"^## " + re.escape(name) + r"\b.*$", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def bullets(text):
    out, cur = [], None
    for line in text.splitlines():
        if re.match(r"^\s*[-*] ", line):
            if cur:
                out.append(cur)
            cur = re.sub(r"^\s*[-*] ", "", line).strip()
        elif cur is not None and line.startswith("  ") and line.strip():
            cur += " " + line.strip()
        elif not line.strip() and cur:
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def short(text, width=WIDTH):
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 3].rstrip() + "..."


def board_rows(handoff):
    rows = []
    for line in section(handoff, "Task chats").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7 or set(cells[0]) <= set("-: ") or cells[0].lower() == "task":
            continue
        rows.append(cells)
    return rows


def is_open(row):
    """The phase closes a row only when it starts with DONE or ARCHIVED (board.py's match: "PART DONE" stays open)."""
    return not (re.match(r"[^\w]*(DONE|ARCHIVED)\b", row[5].strip(), re.I)
                or re.search(r"\b(DONE|ARCHIVED)\b", row[1], re.I))


def clock(text):
    """The "HH:MM" an entry starts with ("09:19 ...", also "08:5x"); "" when it has none."""
    m = re.match(r"\d{2}:\d[\dx]", text)
    return m.group(0) if m else ""


def last_jobs(project, handoff):
    """(date, text) of the newest finished or stopped jobs: eod/ lines first, then handoff.md's Changes Made."""
    jobs = []
    for path in sorted(glob.glob(os.path.join(project, "eod", "*.md"))):
        date = os.path.splitext(os.path.basename(path))[0]
        for b in bullets(read(path)):
            jobs.append((date, b))
    changes = []
    for b in bullets(section(handoff, "Changes Made")):
        m = re.match(r"^(\d{4}-\d{2}-\d{2})\b[\s:,-]*(.*)$", b)
        if m:
            changes.append((m.group(1), m.group(2)))
    if changes and changes[0][0] >= changes[-1][0]:  # written newest first: turn it, so the newest comes last as in eod/
        changes.reverse()
    dated = jobs + changes
    dated.sort(key=lambda j: (j[0], clock(j[1])))  # stable: the day, then the entry's clock time, then file order
    seen, out = set(), []
    for date, text in reversed(dated):
        key = text.lower()[:60]
        if key in seen:
            continue
        seen.add(key)
        out.append((date, text))
        if len(out) == 2:
            break
    return out


def standing_ok(handoff):
    """True when a rule under the project rules records a standing or blanket close-out OK (3.0.3)."""
    rules = section(handoff, "Project rules") or section(handoff, "Project Rules")
    return any(STANDING_OK.search(b) for b in bullets(rules))


BOARD_FILES = ("board.md", "handoff-archive.md")
DENY = re.compile(r"^\s*(Require\s+all\s+denied|Deny\s+from\s+all)\b", re.I)
# the tool named on the holder line -> (its name, the one step there that archives the old Command Center)
OLD_CC_STEPS = (
    (re.compile(r"\bT3\b", re.I), "T3 Code", "archive the thread in T3 Code"),
    (re.compile(r"\bcodex\b", re.I), "Codex", "archive the chat in Codex"),
    (re.compile(r"\b(?i:antigravity)\b|\bAG\b"), "Antigravity", "archive the conversation in Antigravity"),
    (re.compile(r"\bclaude\b", re.I), "Claude", "archive it in the Claude app"),
)


def old_cc_line(holder):
    """The old Command Center's tool and the step that archives it there (from the holder line, before step 2)."""
    if not holder:
        return None
    chat = (re.search(r"\((?:chat|thread|conversation|session):\s*([^)]+)\)", holder)
            or re.search(r"\b(local_[\w-]+)", holder))
    chat = chat.group(1).strip() if chat else "chat unverified"
    for pattern, tool, step in OLD_CC_STEPS:
        if pattern.search(holder):
            chat = re.sub(r"^(claude|codex|antigravity|t3 code|t3)\s*:\s*", "", chat, flags=re.I)
            return "Old Command Center in %s; from another tool: %s (%s)" % (tool, step, chat)
    return "Old Command Center: %s (tool unverified): the lead archives it in its own tool." % holder.strip()


def htaccess_denies(text, name):
    """True when the .htaccess denies `name` (Files, FilesMatch, a folder-wide rule, RedirectMatch 403)."""
    stack = []  # open containers: ("files", match function) or ("other", None)
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        opened = re.match(r"^<(\w+)\s*(.*?)>$", line)
        if opened:
            kind, arg = opened.group(1).lower(), opened.group(2).strip().strip('"\'')
            if kind == "files":
                if arg.startswith("~"):
                    pat = arg[1:].strip().strip('"\'')
                    stack.append(("files", lambda n, p=pat: bool(re.search(p, n))))
                else:
                    stack.append(("files", lambda n, p=arg: fnmatch.fnmatchcase(n, p)))
            elif kind == "filesmatch":
                stack.append(("files", lambda n, p=arg: bool(re.search(p, n))))
            elif kind in ("ifmodule", "ifdefine", "ifversion", "requireall", "requireany"):
                stack.append(("pass", None))
            else:
                stack.append(("other", None))
            continue
        if line.startswith("</"):
            if stack:
                stack.pop()
            continue
        redirect = re.match(r"^RedirectMatch\s+(?:403|404|410|gone)\s+(\S+)", line, re.I)
        if redirect and not any(k == "other" for k, _ in stack):
            try:
                if re.search(redirect.group(1).strip('"\''), "/" + name):
                    return True
            except re.error:
                pass
            continue
        if DENY.match(line):
            if any(k == "other" for k, _ in stack):
                continue
            files = [f for k, f in stack if k == "files"]
            try:
                if not files or all(f(name) for f in files):
                    return True
            except re.error:
                continue
    return False


def head_status(url):
    """The HTTP status of a HEAD request (no proxy, 3 s), or None when the site does not answer."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(urllib.request.Request(url, method="HEAD"), timeout=3) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, OSError, ValueError):
        return None


def board_files_line(project, http=False):
    """'Board files: ...' for a web root (index.php or index.html), else None. Read only."""
    if not any(os.path.isfile(os.path.join(project, f)) for f in ("index.php", "index.html")):
        return None
    text = read(os.path.join(project, ".htaccess"))
    open_files = [n for n in BOARD_FILES if not htaccess_denies(text, n)]
    if http:
        base = "http://%s.test/" % os.path.basename(os.path.abspath(project)).lower()
        codes = {n: head_status(base + n) for n in BOARD_FILES if os.path.isfile(os.path.join(project, n))}
        if codes and all(c is not None for c in codes.values()):
            shown = ", ".join("%s %s" % (n, c) for n, c in codes.items())
            if any(c == 200 for c in codes.values()):
                return short("Board files: served, not blocked (HEAD %s: %s)" % (base, shown))
            if all(c in (401, 403, 404, 410) for c in codes.values()):
                return short("Board files: blocked (HEAD %s: %s)" % (base, shown))
    if open_files:
        return short("Board files: served, not blocked (.htaccess has no deny for %s)" % ", ".join(open_files))
    return "Board files: blocked (.htaccess)"


def brief(project, http=False):
    handoff = read(os.path.join(project, "handoff.md"))
    summary = read(os.path.join(project, "ai-handoff-summary.md"))
    title = re.search(r"^# (?:Handoff:\s*)?(.+)$", handoff, re.M)
    name = title.group(1).strip() if title else os.path.basename(os.path.abspath(project))
    mode = re.search(r"Mode:\s*([^\n]+)", handoff)
    holder = re.search(r"Active Command Center:\s*([^\n]+)", handoff)
    board = read(os.path.join(project, "board.md"))
    rows = board_rows(board) or board_rows(handoff)
    site = rows[-1][2] if rows else "unverified"
    lines = [short("Project: %s; site %s; mode %s; holder %s" % (
        name, site, mode.group(1).strip() if mode else "unverified",
        holder.group(1).strip() if holder else "none yet (write it)"))]
    if standing_ok(handoff):
        lines.append(STANDING_LINE)
    for extra in (old_cc_line(holder.group(1) if holder else None), board_files_line(project, http)):
        if extra:
            lines.append(short(extra))
    lines.append("Last jobs:")
    jobs = last_jobs(project, handoff)
    lines += [short("- %s %s" % j) for j in jobs] or ["- unverified (no eod/ files or Changes Made)"]
    open_rows = [r for r in rows if is_open(r)]
    lines.append("Open now (from the files, not re-checked):")
    room = MAX_LINES - len(lines) - 1
    shown = open_rows[:room - 1] if len(open_rows) > room else open_rows
    lines += [short("- %s: %s; waiting on %s" % (r[0], r[5] or "unverified", r[6] or "unverified")) for r in shown]
    if len(open_rows) > len(shown):
        lines.append("- and %d more on the board" % (len(open_rows) - len(shown)))
    if not open_rows:
        lines.append("- none on the board")
    nxt = bullets(section(summary, "Next action")) or bullets(section(handoff, "Next Steps"))[-1:]
    lines.append(short("Next: " + (nxt[0] if nxt else "unverified")))
    return lines[:MAX_LINES]


HERE = os.path.dirname(os.path.abspath(__file__))
SUMMARY_LINES = 70  # the handoff skill caps the summary at 60
# project rules older versions wrote and this skill has replaced (words in the rule -> what replaced it)
OLD_RULES = (
    (re.compile(r"\bresets? at 35%", re.I), "resets at 35%"),
    (re.compile(r"\brelay(?:s|ed)? the go\b", re.I), "relay the go"),
    (re.compile(r"\bbox every turn\b", re.I), "a box every turn"),
    (re.compile(r"\breset yourself\b", re.I), "reset yourself"),
    (re.compile(r"\bgo starts the work, NOT the Zoho status\b", re.I), "the go starts the work, not the Zoho status"),
    (re.compile(r"\bfresh chat at (?:about 200k|milestones)\b", re.I), "move to a fresh chat at about 200K"),
    (re.compile(r"\bsubagent mode\b.*\bdefault\b|\bdefault\b.*\bsubagent mode\b", re.I), "subagent mode as the default"),
)
STAMP = r"(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?"


def old_rules(handoff):
    found = []
    for rule in bullets(section(handoff, "Project rules") or section(handoff, "Project Rules")):
        for pattern, name in OLD_RULES:
            m = pattern.search(rule)
            if m and name not in found and not re.search(r"\b(never|not|no longer|don't)\b", rule[:m.start()], re.I):
                found.append(name)
    return found


def summary_state(summary, handoff):
    """'current', or 'stale (why)': the summary's Updated time against handoff.md's newest dated entry."""
    if not summary:
        return "stale (no ai-handoff-summary.md)"
    updated = re.search(r"^Updated:\s*" + STAMP, summary, re.M)
    if not updated:
        return "stale (no Updated line)"
    text = section(handoff, "Current State") + section(handoff, "Changes Made") + section(handoff, "Failed Attempts")
    entries = re.findall(r"^\s*(?:[-*]|#{3,})\s*\**" + STAMP, text, re.M)
    today = datetime.date.today().isoformat()  # a later date is a deadline, not an entry
    newest = max([e for e in entries if e[0] <= today] or [("", "")])
    if newest[0] > updated.group(1) or (newest[0] == updated.group(1) and newest[1] > (updated.group(2) or "99")):
        return "stale (summary %s, handoff.md's newest entry %s)" % (
            " ".join(x for x in updated.groups() if x), " ".join(x for x in newest if x))
    return "current (%s)" % " ".join(x for x in updated.groups() if x)


def last_stop(project, task, row):
    """The newest line under "## Stops" in the task's notes.md, else report.md's first line."""
    names = [task] + re.findall(r"tasks/([\w.-]+)/", " ".join(row))
    for name in names:
        folder = os.path.join(project, "tasks", name)
        stops = re.search(r"^## +Stops *\n\n?((?:- .*(?:\n|$))+)", read(os.path.join(folder, "notes.md")), re.M)
        if stops:  # only the lines right under the heading, as board.py stop writes them
            return stops.group(1).strip().splitlines()[-1][2:]
        report = read(os.path.join(folder, "report.md")).strip()
        if report:
            return "report.md: " + report.splitlines()[0]
    return "no notes.md Stops or report.md"


def script(*args):
    """The output of another script of this skill, or one line that says it failed (never a stopped takeover)."""
    try:
        done = subprocess.run([sys.executable, os.path.join(HERE, args[0])] + list(args[1:]), capture_output=True,
                              timeout=30, stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        text = (done.stdout + done.stderr).decode("utf-8", "replace").strip()
        return text or "%s printed nothing" % args[0]
    except (OSError, subprocess.SubprocessError) as e:
        return "%s did not run: %s" % (args[0], type(e).__name__)


def full(project, http=True):
    """All a takeover reads, as text (takeover.md, step 1)."""
    handoff = read(os.path.join(project, "handoff.md"))
    summary = read(os.path.join(project, "ai-handoff-summary.md"))
    board = read(os.path.join(project, "board.md"))
    holder = re.search(r"Active Command Center:\s*([^\n]+)", handoff)
    named = holder and re.search(r"\((?:chat|thread|conversation|session):\s*([^)]+)", holder.group(1))
    chat = holder and (re.search(r"\blocal_[\w-]+", named.group(1) if named else holder.group(1))
                       or re.search(r"\((?:chat|thread|conversation|session):\s*([^),]+)", holder.group(1)))
    out = ["== Brief (draft)"] + brief(project, http=http) + ["", "== Takeover"]
    out.append("Old chat: %s" % (chat.group(chat.lastindex or 0).strip() if chat else "none on the holder line"))
    if holder:
        out.append("Holder line: handoff.md line %d" % (handoff.count("\n", 0, holder.start()) + 1))
    else:
        out.append("Holder line: none: add it under the project rules in handoff.md")
    mode = re.search(r"Mode:\s*Command Center", handoff)
    if not mode:
        out.append("Mode: none: ask the lead once whether to make it a Command Center project, before any write")
    out.append("Summary: " + summary_state(summary, handoff))
    classic = re.search(r"Mode:\s*Command Center \(classic\)", handoff, re.I)
    if not board and mode:
        out.append("Board: in handoff.md (Classic)" if classic else "Board: none (run board.py migrate)")
    rules = old_rules(handoff)
    if rules:
        out.append("Old rules: " + "; ".join(rules))
    out.append("Last stop of each open task:")
    stops = []
    for r in board_rows(board) or board_rows(handoff):
        if is_open(r):
            task = r[0].split()[0]
            stops.append("- %s: %s" % (task, short(last_stop(project, task, r), 300)))
    out += stops or ["- no open task"]
    if board:
        out += ["", "== Board (board.py show --open)", script("board.py", "show", project, "--open")]
    lines = summary.strip().splitlines()
    out += ["", "== ai-handoff-summary.md"] + lines[:SUMMARY_LINES]
    if len(lines) > SUMMARY_LINES:
        out.append("... (%d more lines: over the 60-line cap)" % (len(lines) - SUMMARY_LINES))
    out += ["", "== Usage (tool_status.py usage)", script("tool_status.py", "usage")]
    return "\n".join(out)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    whole = "--full" in argv
    argv = [a for a in argv if a != "--full"]
    project = argv[0] if argv else "."
    if not any(os.path.isfile(os.path.join(project, f)) for f in ("handoff.md", "ai-handoff-summary.md", "board.md")):
        print("No handoff.md in %s: not an existing Command Center (set it up instead)." % project)
        return 1
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    print(full(project) if whole else "\n".join(brief(project, http=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
