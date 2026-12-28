"""The project board (board.md at the project root), any tool with Python 3. Added in 3.0.0 (Lean Command Center).

    python board.py migrate <project> [--dry-run]   move "## Open requests" and "## Task chats" out of handoff.md
    python board.py show <project>                  open requests and every row not ARCHIVED, compact
    python board.py show <project> --open           only what is open: requests not DONE, DROPPED or ANSWERED, and
                                                    rows not DONE or ARCHIVED (3.1.0: Command Center reads this one; lines cut at 200)
    python board.py set <project> <TASK-ID> --set "Phase=PLAN READY" --set "Waiting on=lead go" --set "Next=go"
    python board.py set <project> <TASK-ID> --row "| <TASK-ID> ... |"   add the row, or replace it whole
    python board.py archive <project> <TASK-ID>     move the row to handoff-archive.md "## Task chats (archived)"
    python board.py archive <project> --done [--dry-run]   move every DONE, DROPPED or ANSWERED open request to
                                                    "## Open requests (archived)" and every DONE row as above
    python board.py archive <project> --done --review   also every IN REVIEW row (3.5.0; a task back from review
                                                    is picked up again from the archive line)
    python board.py stop <project> <TASK-ID> <TYPE> "<why>" --next "<step>" --waiting "<who>" [--decisions "<..>"]
                                                    one call per stop (3.5.0): sets Phase, Waiting on and Next on the
                                                    row, appends "- <clock time> <TYPE>: <why>" under "## Stops" in
                                                    tasks/<TASK-ID>/notes.md, prints the stop report line
    python board.py eod <project> "<TASK-ID> <title>: <what> [verified: how]"   one line in eod/<today>.md
    python board.py rule <project> <TASK-ID> "<rule, with the lead's words in quotes>"   3.8.0: one dated RULE line
                                                    in "## Open requests" (once); Command Center copies it verbatim
                                                    under the project rules in handoff.md, then sets it DONE

A task chat changes only its own row and adds its own EOD and RULE lines; Command Center owns the rest of the file. "Updated"
is set from the clock on every set. An open request is a "- " line in "## Open requests" with its indented lines; its
state is the first word after its last "Status:". One that ends with "Status: OPENED <TASK-ID>" (more ids: joined by
"," or "and", nothing else after them) gets "Status: DONE (...)" when the last of them turns DONE (3.14.0). A lock file (board.md.lock) keeps two chats from writing at once.
Prints one line: "OK ..." or "FAIL ..." (exit 1, nothing written); show prints the board part.
"""
import datetime
import os
import re
import sys
import time

BOARD = "board.md"
HANDOFF = "handoff.md"
ARCHIVE = "handoff-archive.md"
NEW_COLUMNS = ["Next", "Updated"]
HEADER = ("| Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes "
          "| Next | Updated |")
INTRO = ("Task chats change only their own row (board.py set); Command Center owns the rest. Read with "
         "`board.py show`.")


class Fail(Exception):
    pass


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


class Lock:
    def __init__(self, root):
        self.path = os.path.join(root, BOARD + ".lock")

    def __enter__(self):
        for _ in range(100):
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.path) > 30:
                        os.remove(self.path)  # left by a chat that died mid-write
                        continue
                except OSError:
                    pass
                time.sleep(0.1)
        raise Fail("board.md is locked by another chat (board.md.lock); try again")

    def __exit__(self, *exc):
        try:
            os.remove(self.path)
        except OSError:
            pass


def find_section(text, name):
    """(start of heading line, end of section) or None. A section runs to the next "## " heading."""
    m = re.search(r"^## +" + re.escape(name) + r" *$", text, re.M)
    if not m:
        return None
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return m.start(), (m.end() + nxt.start()) if nxt else len(text)


def cells(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in re.split(r"(?<!\\)\|", s[1:-1])]


def is_rule(line):
    c = cells(line)
    return c is not None and all(re.fullmatch(r":?-{3,}:?", x) for x in c)


def row_line(values):
    return "| " + " | ".join(values) + " |"


def task_of(line):
    c = cells(line)
    if not c or is_rule(line) or c[0] == "Task":
        return None
    return c[0].split()[0] if c[0] else None


def widen(line, n):
    """Add n empty cells to a table line (a rule line gets rule cells)."""
    if is_rule(line):
        return line.rstrip() + " --- |" * n
    if task_of(line) is None and cells(line) and cells(line)[0] == "Task":
        return line.rstrip() + "".join(" %s |" % c for c in NEW_COLUMNS[-n:])
    return line.rstrip() + "  |" * n


def board_template(title):
    return "# Board: %s\n%s\n\n## Open requests\n\n## Task chats\n%s\n%s\n" % (
        title, INTRO, HEADER, row_line(["---"] * len(cells(HEADER))))


def project_title(handoff):
    m = re.search(r"^# +(.+)$", handoff or "", re.M)
    return re.sub(r"^(Handoff|handoff)\s*[:-]?\s*", "", m.group(1)).strip() if m else "project"


def migrate(root, dry):
    handoff = read(os.path.join(root, HANDOFF))
    if handoff is None:
        raise Fail("no handoff.md in %s" % root)
    board_path = os.path.join(root, BOARD)
    board = read(board_path)
    moved = {}
    for name in ("Open requests", "Task chats"):
        span = find_section(handoff, name)
        body = handoff[span[0]:span[1]].split("\n", 1)[1] if span else ""
        lines = [ln for ln in body.splitlines() if ln.strip() and not ln.startswith("Moved to board.md")]
        moved[name] = (span, lines)
    if not moved["Open requests"][1] and not moved["Task chats"][1]:
        if board is None:
            if not dry:
                write(board_path, board_template(project_title(handoff)))
            return "OK board.md created (nothing to move)" + (" (dry run)" if dry else "")
        return "OK nothing to move (board.md already holds the board)"
    if board is None:
        board = board_template(project_title(handoff))
    # Open requests: append lines not already in board.md, verbatim.
    span = find_section(board, "Open requests")
    have = set(board.splitlines())
    add = [ln for ln in moved["Open requests"][1] if ln not in have]
    if add:
        board = board[:span[1]].rstrip("\n") + "\n" + "\n".join(add) + "\n\n" + board[span[1]:].lstrip("\n")
    # Task chats: old rows widened to the new columns; other lines (notes) kept verbatim under the table.
    old = moved["Task chats"][1]
    width = None
    rows, other = [], []
    for ln in old:
        c = cells(ln)
        if c is not None and c and c[0] == "Task":
            width = len(c)
        elif c is not None and not is_rule(ln):
            rows.append(ln)
        elif c is None:
            other.append(ln)
    target = len(cells(HEADER))
    span = find_section(board, "Task chats")
    have_tasks = {task_of(ln) for ln in board[span[0]:span[1]].splitlines()}
    new_rows = []
    for ln in rows:
        if task_of(ln) in have_tasks and ln not in board:
            raise Fail("task %s is on both boards with different rows; merge it by hand" % task_of(ln))
        if ln in board:
            continue
        n = target - len(cells(ln))
        new_rows.append(widen(ln, n) if n > 0 else ln)
    body = board[span[0]:span[1]].rstrip("\n").split("\n")
    table_end = max(i for i, ln in enumerate(body) if cells(ln) is not None) + 1
    body = body[:table_end] + new_rows + body[table_end:] + [ln for ln in other if ln not in board]
    board = board[:span[0]] + "\n".join(body) + "\n\n" + board[span[1]:].lstrip("\n")
    board = board.rstrip("\n") + "\n"
    # Nothing lost: every moved line (or its widened form) must be in the new board.
    for ln in moved["Open requests"][1] + rows + other:
        if ln not in board and ln.rstrip() not in board:
            raise Fail("check failed, nothing written: a line would be lost: %s" % ln[:80])
    if width is not None and width + len(NEW_COLUMNS) != target and width != target:
        raise Fail("the old board has %d columns, expected %d; move it by hand" % (width, target - 2))
    stamp = now()
    new_handoff = handoff
    for name in ("Task chats", "Open requests"):
        sp = find_section(new_handoff, name)
        if sp:
            head = new_handoff[sp[0]:sp[1]].split("\n", 1)[0]
            new_handoff = (new_handoff[:sp[0]] + head + "\nMoved to board.md (%s).\n\n" % stamp
                           + new_handoff[sp[1]:].lstrip("\n"))
    summary = "OK moved %d open request lines and %d board rows to board.md" % (len(add), len(new_rows))
    if dry:
        return summary + " (dry run, nothing written)"
    # 3.6.2: always back up first (a takeover runs this unasked), tasks/ or not.
    os.makedirs(os.path.join(root, "tasks", "_migration"), exist_ok=True)
    write(os.path.join(root, "tasks", "_migration", "handoff-before-3.0.0.md"), handoff)
    summary += "; backup tasks/_migration/handoff-before-3.0.0.md"
    write(board_path, board)
    write(os.path.join(root, HANDOFF), new_handoff.rstrip("\n") + "\n")
    return summary


def load_board(root):
    text = read(os.path.join(root, BOARD))
    if text is None:
        raise Fail("no board.md in %s (Command Center runs: board.py migrate)" % root)
    span = find_section(text, "Task chats")
    if not span:
        raise Fail('no "## Task chats" section in board.md')
    lines = text[span[0]:span[1]].split("\n")
    header = next((i for i, ln in enumerate(lines) if (cells(ln) or [""])[0] == "Task"), None)
    if header is None:
        raise Fail("no board header row in board.md")
    return text, span, lines, header


def set_row(root, task, sets, row):
    for v in sets:
        if "=" not in v:
            raise Fail('--set needs "Column=value": %s' % v)
        if "|" in v.split("=", 1)[1]:
            raise Fail('a cell value cannot contain "|": %s' % v)
    with Lock(root):
        text, span, lines, h = load_board(root)
        names = cells(lines[h])
        idx = [i for i, ln in enumerate(lines) if task_of(ln) == task]
        old = lines[idx[0]] if idx else ""
        if row is not None:
            c = cells(row)
            if c is None or len(c) != len(names) or task_of(row) != task:
                raise Fail("--row needs %d cells and must start with %s" % (len(names), task))
            if "Updated" in names:
                c[names.index("Updated")] = now()
            new = row_line(c)
            if idx:
                lines[idx[0]] = new
                what = "row replaced"
            else:
                last = max(i for i, ln in enumerate(lines) if cells(ln) is not None)
                lines.insert(last + 1, new)
                what = "row added"
        else:
            if not idx:
                raise Fail("no row for %s on the board (add it with --row)" % task)
            c = cells(lines[idx[0]])
            c += [""] * (len(names) - len(c))
            for v in sets:
                k, val = v.split("=", 1)
                if k.strip() not in names:
                    raise Fail('no column "%s" on the board' % k.strip())
                c[names.index(k.strip())] = val.strip()
            if "Updated" in names:
                c[names.index("Updated")] = now()
            lines[idx[0]] = row_line(c)
            what = ", ".join(sets) or "touched"
        board = text[:span[0]] + "\n".join(lines) + text[span[1]:]
        closed = 0
        if is_phase(phase_of(names, row_line(c)), "DONE") and not (idx and is_phase(phase_of(names, old), "DONE")):
            board, closed = close_opened(root, board, task)
        write(os.path.join(root, BOARD), board)
    return "OK board %s: %s%s" % (task, what, "; %d open request(s) set DONE" % closed if closed else "")


def archive(root, task):
    with Lock(root):
        text, span, lines, h = load_board(root)
        idx = [i for i, ln in enumerate(lines) if task_of(ln) == task]
        if not idx:
            raise Fail("no row for %s on the board" % task)
        rows = [lines[i] for i in idx]
        apath = os.path.join(root, ARCHIVE)
        arch = read(apath) or "# Handoff archive\n"
        sp = find_section(arch, "Task chats (archived)")
        if not sp:
            arch = arch.rstrip("\n") + "\n\n## Task chats (archived)\n%s\n%s\n" % (
                lines[h], row_line(["---"] * len(cells(lines[h]))))
            sp = find_section(arch, "Task chats (archived)")
        part = arch[sp[0]:sp[1]].rstrip("\n") + "\n" + "\n".join(rows) + "\n\n"
        arch = arch[:sp[0]] + part + arch[sp[1]:].lstrip("\n")
        write(apath, arch.rstrip("\n") + "\n")
        keep = [ln for i, ln in enumerate(lines) if i not in idx]
        write(os.path.join(root, BOARD), text[:span[0]] + "\n".join(keep) + text[span[1]:])
    return "OK board %s: %d row(s) moved to handoff-archive.md" % (task, len(rows))


CLOSED_REQUESTS = ("DONE", "DROPPED", "ANSWERED")


def requests(text):
    """(section start, section lines, items) for "## Open requests"; an item is (line indexes, closed)."""
    span = find_section(text, "Open requests")
    if not span:
        return None
    lines = text[span[0]:span[1]].split("\n")
    items = []
    for i, ln in enumerate(lines[1:], 1):
        if ln.startswith("- "):
            items.append([i])
        elif items and items[-1][-1] == i - 1 and ln[:1] in (" ", "\t") and ln.strip():
            items[-1].append(i)
    out = []
    for idx in items:
        states = re.findall(r"Status:\W*([A-Za-z]+)", " ".join(lines[i] for i in idx))
        out.append((idx, bool(states) and states[-1].upper() in CLOSED_REQUESTS))
    return span, lines, out


def phase_of(names, line):
    c = cells(line)
    i = names.index("Phase") if "Phase" in names else None
    return c[i] if i is not None and i < len(c) else ""


def is_phase(phase, *words):
    """A phase is closed when it starts with one of the words, after any state symbol ("DONE", "\u2713 DONE",
    "DONE 12 Dec"); "PART DONE" or "NOT DONE YET" stay open."""
    return bool(re.match(r"[^\w]*(%s)\b" % "|".join(words), phase.strip(), re.I))


# the whole text after "Status: OPENED": task ids joined by "," or "and", nothing else (other words: never closed here)
OPENED = re.compile(r"Status:\W*OPENED\s+([\w-]+(?:(?:\s*,\s*|\s+and\s+)[\w-]+)*)\s*\.?\s*$")


def done_tasks(text):
    """{task ID: True when every row it has is DONE}, from board.md's or handoff-archive.md's text."""
    ids, names = {}, None
    for line in (text or "").split("\n"):
        c = cells(line)
        if c and c[0] == "Task":
            names = c
        elif names and task_of(line):
            ids[task_of(line)] = is_phase(phase_of(names, line), "DONE") and ids.get(task_of(line), True)
    return ids


def close_opened(root, board, task):
    """(board text, how many) after `task` turned DONE: its "Status: OPENED <TASK-ID>" requests are set DONE when every
    other task they name is DONE too."""
    req = requests(board)
    ids = done_tasks(read(os.path.join(root, ARCHIVE)))
    ids.update(done_tasks(board))  # the board's rows win over archived ones (a task that came back)
    lines, n = (req[1], 0) if req else ([], 0)
    for idx, shut in (req[2] if req else []):
        m = None if shut else OPENED.search(" ".join(lines[i].strip() for i in idx))
        named = re.split(r"\s*,\s*|\s+and\s+", m.group(1)) if m else []
        if task in named and all(ids.get(t) for t in named):
            lines[idx[-1]] = "%s Status: DONE (%s, %s)" % (lines[idx[-1]].rstrip(), ", ".join(named), now())
            n += 1
    return (board[:req[0][0]] + "\n".join(lines) + board[req[0][1]:], n) if n else (board, 0)


def archive_done(root, dry, review=False):
    """Move closed open requests and DONE rows (and IN REVIEW rows with review) to handoff-archive.md; board.md keeps
    only what is open."""
    words = ("DONE", "IN REVIEW") if review else ("DONE",)
    with Lock(root):
        text, span, lines, h = load_board(root)
        names = cells(lines[h])
        done = [i for i, ln in enumerate(lines) if task_of(ln) and is_phase(phase_of(names, ln), *words)]
        keep = [ln for i, ln in enumerate(lines) if i not in done]
        board = text[:span[0]] + "\n".join(keep) + text[span[1]:]
        req = requests(board)
        closed = [idx for idx, c in (req[2] if req else []) if c]
        what = "%d open request(s) and %d row(s)" % (len(closed), len(done))
        if dry or not (closed or done):
            return "OK board: %s to move%s" % (what, " (dry run, nothing written)" if dry else "")
        apath = os.path.join(root, ARCHIVE)
        arch = read(apath) or "# Handoff archive\n"
        moves = []
        if done:
            moves.append(("Task chats (archived)", "%s\n%s\n" % (lines[h], row_line(["---"] * len(names))),
                          [lines[i] for i in done]))
        if closed:
            moves.append(("Open requests (archived)", "", [req[1][i] for idx in closed for i in idx]))
            gone = {i for idx in closed for i in idx}
            sec = "\n".join(ln for i, ln in enumerate(req[1]) if i not in gone)
            board = board[:req[0][0]] + sec + board[req[0][1]:]
        for name, head, add in moves:
            sp = find_section(arch, name)
            if not sp:
                arch = arch.rstrip("\n") + "\n\n## %s\n%s" % (name, head)
                sp = find_section(arch, name)
            arch = arch[:sp[0]] + arch[sp[0]:sp[1]].rstrip("\n") + "\n" + "\n".join(add) + "\n\n" + \
                arch[sp[1]:].lstrip("\n")
            for ln in add:  # nothing lost: every moved line is in the archive
                if ln not in arch:
                    raise Fail("check failed, nothing written: a line would be lost: %s" % ln[:80])
        write(apath, arch.rstrip("\n") + "\n")
        write(os.path.join(root, BOARD), board)
    return "OK board: %s moved to handoff-archive.md" % what


def tz_label():
    off = datetime.datetime.now().astimezone().utcoffset()
    mins = int(off.total_seconds() // 60) if off else 0
    sign = "+" if mins >= 0 else "-"
    h, m = divmod(abs(mins), 60)
    return "UTC%s%d%s" % (sign, h, (":%02d" % m) if m else "")


def eod(root, line):
    """Append one EOD line (the handoff skill's eod.md format) to eod/<today>.md, under "## Log"."""
    if not line.strip() or "\n" in line:
        raise Fail("eod needs one line: \"<TASK-ID> <title>: <what> [verified: how]\"")
    if "[verified" not in line and "[unverified" not in line:
        raise Fail("an EOD line ends with [verified: how] or [unverified: why]")
    stamp = datetime.datetime.now()
    folder = os.path.join(root, "eod")
    path = os.path.join(folder, stamp.strftime("%Y-%m-%d") + ".md")
    entry = "- %s %s" % (stamp.strftime("%H:%M"), line.strip())
    with Lock(root):
        os.makedirs(folder, exist_ok=True)
        text = read(path)
        if text is None:
            title = project_title(read(os.path.join(root, HANDOFF)))
            text = "# EOD %s: %s\nTimezone: %s\n\n## Log\n" % (stamp.strftime("%Y-%m-%d"), title, tz_label())
        span = find_section(text, "Log")
        if not span:
            text = text.rstrip("\n") + "\n\n## Log\n"
            span = find_section(text, "Log")
        part = text[span[0]:span[1]].rstrip("\n") + "\n" + entry + "\n"
        rest = text[span[1]:]
        text = text[:span[0]] + part + (("\n" + rest.lstrip("\n")) if rest.strip() else "")
        write(path, text)
    return "OK eod %s: %s" % (os.path.basename(path), entry)


OPEN_WIDTH = 200


def show(root, only_open=False):
    text, span, lines, h = load_board(root)
    out = []
    names = cells(lines[h])
    req = requests(text)
    if req and only_open:
        items = [idx for idx, c in req[2] if not c]
        out.append("Open requests: %d open of %d" % (len(items), len(req[2])))
        out += [req[1][i] for idx in items for i in idx]
    elif req:
        body = [ln for ln in req[1][1:] if ln.strip()]
        out.append("Open requests: %d" % len(body))
        out += body
    rows = [ln for ln in lines if task_of(ln)]
    shut = ("DONE", "ARCHIVED") if only_open else ("ARCHIVED",)
    open_rows = [ln for ln in rows if not is_phase(phase_of(names, ln), *shut)]
    out.append("Board: %d open of %d rows" % (len(open_rows), len(rows)))
    out.append(lines[h])
    out += open_rows
    if only_open:  # a filter for reading: one short line each; the full text stays in board.md
        out = [ln if len(ln) <= OPEN_WIDTH else ln[:OPEN_WIDTH - 15] + " ... (board.md)" for ln in out]
    return "\n".join(out)


def stop(root, task, kind, why, opts):
    """One call per stop: the board row, the notes.md Stops line with the clock time, and the report line."""
    known = {"--next": "Next", "--waiting": "Waiting on", "--decisions": "Decisions"}
    vals, i = {}, 0
    while i < len(opts):
        if opts[i] in known and i + 1 < len(opts):
            vals[known[opts[i]]] = opts[i + 1].strip()
        else:
            raise Fail("unknown option %s" % opts[i])
        i += 2
    if not vals.get("Next") or not vals.get("Waiting on"):
        raise Fail("stop needs --next and --waiting")
    kind, why = kind.strip().upper(), " ".join(why.split()).rstrip(".")
    ok = set_row(root, task, ["Phase=%s" % kind, "Waiting on=%s" % vals["Waiting on"], "Next=%s" % vals["Next"]],
                 None)
    notes = os.path.join(root, "tasks", task, "notes.md")
    text = read(notes) or "# %s notes\n" % task
    line = "- %s %s: %s. Next: %s \u2014 waiting on %s" % (now(), kind, why, vals["Next"], vals["Waiting on"])
    sp = find_section(text, "Stops")
    if sp:
        # right after the stop lines that follow the heading, never after other text the section runs into
        m = re.compile(r"^## +Stops *\n(?:- .*\n)*", re.M).search(text, sp[0])
        end = m.end() if m else len(text)
        text = text[:end] + ("" if text[:end].endswith("\n") else "\n") + line + "\n" + text[end:]
    else:
        # no Stops section yet: it goes at the top, under the title line when there is one
        head, sep, rest = text.partition("\n") if text.startswith("# ") else ("", "", text)
        text = (head + sep + "\n" if head else "") + "## Stops\n" + line + "\n\n" + rest.lstrip("\n")
    os.makedirs(os.path.dirname(notes), exist_ok=True)
    write(notes, text)
    report = "%s: %s %s. Decisions: %s. Next: %s \u2014 waiting on %s" % (
        kind, task, why, vals.get("Decisions") or "none", vals["Next"], vals["Waiting on"])
    return ok + "; notes.md Stops line added\n" + report


def rule(root, task, text):
    """A task tab hands a project rule to Command Center: one dated line in "## Open requests", added once."""
    text = " ".join(text.split()).rstrip(".")
    if not text:
        raise Fail("rule needs one line of text")
    if not re.search(r'"[^"]+"|\u201c[^\u201d]+\u201d', text):
        raise Fail("a rule quotes the lead's words: <rule> (the lead: \"<his words>\")")
    with Lock(root):
        board = read(os.path.join(root, BOARD))
        if board is None:
            raise Fail("no board.md in %s" % root)
        if text in board:
            return "OK rule %s: already in Open requests" % task
        entry = ("- %s %s: project rule to add: %s. Status: RULE (Command Center copies it under the project rules in "
                 "handoff.md, then DONE)" % (now(), task, text))
        span = find_section(board, "Open requests")
        if span:
            head = board.index("\n", span[0]) + 1
            board = board[:head] + entry + "\n" + board[head:]
        else:
            board = board.rstrip("\n") + "\n\n## Open requests\n" + entry + "\n"
        write(os.path.join(root, BOARD), board)
    return "OK rule %s: added to Open requests for Command Center to move into the project rules" % task


def main(argv):
    if len(argv) < 2 or argv[0] not in ("migrate", "show", "set", "archive", "eod", "stop", "rule"):
        raise Fail("usage: board.py migrate|show|set|archive|eod|stop|rule <project> ... (see the docstring)")
    if argv[0] in ("show", "archive") and argv[1] in ("--open", "--done") and len(argv) > 2:
        argv = [argv[0], argv[2], argv[1]] + argv[3:]  # "show --open <project>" works too
    cmd, root, rest = argv[0], argv[1], argv[2:]
    if not os.path.isdir(root):
        raise Fail("no folder %s" % root)
    if cmd == "migrate":
        return migrate(root, "--dry-run" in rest)
    if cmd == "show":
        if [r for r in rest if r != "--open"]:
            raise Fail("show takes only --open")
        return show(root, "--open" in rest)
    if cmd == "eod":
        if len(rest) != 1:
            raise Fail("eod needs one quoted line")
        return eod(root, rest[0])
    if not rest:
        raise Fail("%s needs a TASK-ID" % cmd)
    task, opts = rest[0], rest[1:]
    if cmd == "archive" and task == "--done":
        if [o for o in opts if o not in ("--dry-run", "--review")]:
            raise Fail("archive --done takes only --dry-run and --review")
        return archive_done(root, "--dry-run" in opts, "--review" in opts)
    if cmd == "rule":
        if len(opts) != 1:
            raise Fail('rule needs one quoted line: "<rule> (the lead: \\"<his words>\\")"')
        return rule(root, task, opts[0])
    if cmd == "stop":
        if len(opts) < 2:
            raise Fail('stop needs <TYPE> "<why>" --next "<step>" --waiting "<who>"')
        return stop(root, task, opts[0], opts[1], opts[2:])
    if cmd == "archive":
        return archive(root, task)
    sets, row, i = [], None, 0
    while i < len(opts):
        if opts[i] == "--set" and i + 1 < len(opts):
            sets.append(opts[i + 1])
        elif opts[i] == "--row" and i + 1 < len(opts):
            row = opts[i + 1]
        else:
            raise Fail("unknown option %s" % opts[i])
        i += 2
    if not sets and row is None:
        raise Fail("set needs --set or --row")
    return set_row(root, task, sets, row)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(main(sys.argv[1:]))
    except Fail as e:
        print("FAIL %s" % e)
        sys.exit(1)
