"""Each task's active minutes and cache-read tokens against its type's budget (3.9.0, SKILLS-OVERHAUL-51). Read-only.

    python budget.py --projects <Claude projects folder> [--since YYYY-MM-DD]   sweep the transcripts, then compare
    python budget.py --csv <tasks.csv>                                          compare an earlier sweep's tasks.csv

A task's type comes from its ID and chat titles (conversion, landing, tracking, BugHerd, location, SEO, content);
its budget is task-size.md > Budgets (the M size of each type). One line per task: "OK" or "OVER" (minutes or cr_M).
Run it weekly on new tasks: the proof that the lean rules hold.
"""
import csv
import datetime as dt
import glob
import json
import os
import re
import sys

# type: (active minutes, cache-read millions); task-size.md > Budgets, the M size of each type
BUDGETS = {
    "conversion": (180, 200),
    "landing": (150, 110),
    "tracking": (45, 35),
    "bugherd": (40, 30),
    "location": (45, 40),
    "seo": (40, 45),
    "content": (25, 25),
}
TYPES = [  # first match wins
    ("tracking", r"tracking|gtm|ga4|pixel|conversion event"),
    ("conversion", r"conversion|convert|figma[ -]to|to wordpress|rebuild"),
    ("landing", r"landing"),
    ("bugherd", r"bugherd|bug ?fix|bugs"),
    ("location", r"location|suburb"),
    ("seo", r"\bseo\b|meta|schema|redirect|sitemap"),
    ("content", r"content|blog|post|page|copy|text|faq"),
]
TZ = dt.timedelta(hours=4)
TS = re.compile(r'"timestamp":"(\d{4}-\d\d-\d\dT[\d:.]+)Z"')
MID = re.compile(r'"id":"(msg_[A-Za-z0-9]+)"')
CR = re.compile(r'"cache_read_input_tokens":(\d+)')
TASK = re.compile(r"\b([A-Z][A-Z0-9]{1,5}-T\d+|[A-Z]{2,}[A-Z0-9]*-[A-Z0-9]+(?:-[A-Z0-9]+)*)\b")


def kind(text):
    low = text.lower()
    for name, rx in TYPES:
        if re.search(rx, low):
            return name
    return "other"


def scan(path):
    """(active minutes, calls, cache-read tokens) of one transcript; regexes only, so GB-sized files stay fast."""
    seen, stamps, cr = set(), [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            ts = TS.findall(line)
            if ts:
                stamps.append(dt.datetime.fromisoformat(ts[-1]))
            if '"type":"assistant"' in line and '"usage":{' in line:
                m, c = MID.search(line), CR.search(line)
                if m and m.group(1) not in seen:
                    seen.add(m.group(1))
                    cr += int(c.group(1)) if c else 0
    stamps.sort()
    active = sum(min((b - a).total_seconds(), 600) for a, b in zip(stamps, stamps[1:])) / 60
    return active, len(seen), cr


def sweep(projects, since):
    tasks = {}
    for f in sorted(glob.glob(os.path.join(projects, "*", "*.jsonl"))):
        if dt.datetime.fromtimestamp(os.path.getmtime(f)) < since:
            continue
        sid = os.path.basename(f)[:-6]
        title = ""
        tp = os.path.join(os.path.dirname(f), sid, "custom-title.json")
        if os.path.exists(tp):
            try:
                with open(tp, encoding="utf-8") as fh:
                    title = json.load(fh).get("customTitle", "")
            except (OSError, ValueError):
                pass
        m = TASK.search(title)
        if not m:
            continue  # Command Center and untitled chats have no task budget
        active, calls, cr = scan(f)
        for sub in glob.glob(os.path.join(os.path.dirname(f), sid, "subagents", "*.jsonl")):
            _, c2, cr2 = scan(sub)
            calls, cr = calls + c2, cr + cr2
        project = os.path.basename(os.path.dirname(f))
        t = tasks.setdefault((project, m.group(1)), dict(project=project, task=m.group(1), chats=0, active_min=0,
                                                          calls=0, cr_M=0.0, titles=""))
        t["chats"] += 1
        t["active_min"] += int(active)
        t["calls"] += calls
        t["cr_M"] = round(t["cr_M"] + cr / 1e6, 1)
        t["titles"] = (t["titles"] + " | " + title[:60]).strip(" |")
    return list(tasks.values())


def main(argv):
    if "--csv" in argv and argv.index("--csv") + 1 < len(argv):
        with open(argv[argv.index("--csv") + 1], encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    elif "--projects" in argv and argv.index("--projects") + 1 < len(argv):
        since = dt.datetime.fromisoformat(argv[argv.index("--since") + 1]) if "--since" in argv else \
            dt.datetime.now() - dt.timedelta(days=7)
        rows = sweep(argv[argv.index("--projects") + 1], since)
    else:
        print(__doc__.strip())
        return 2
    over = 0
    for r in rows:
        task = r.get("task") or "?"
        if task in ("?", "CC"):
            continue
        k = kind("%s %s" % (task, r.get("titles", "")))
        mins, cr = float(r.get("active_min") or 0), float(r.get("cr_M") or 0)
        if k not in BUDGETS:
            print("%s %s active %d min, cr %.1f M: no budget for this type" % (task, k, mins, cr))
            continue
        bm, bc = BUDGETS[k]
        state = "OK" if mins <= bm and cr <= bc else "OVER"
        over += state == "OVER"
        print("%s %s active %d/%d min, cr %.1f/%d M %s" % (task, k, mins, bm, cr, bc, state))
    print("budget.py: %d task(s), %d over budget" % (len([r for r in rows if r.get("task") not in ("?", "CC")]), over))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
