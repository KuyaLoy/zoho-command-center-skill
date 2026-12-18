"""Minutes and tokens per part of a task tab, from its Claude transcripts (3.9.0, SKILLS-OVERHAUL-51). Read-only.

    python task_times.py <main.jsonl> [<main2.jsonl> ...] [--tz +4] [--part <label>=<HH:MM|YYYY-MM-DD HH:MM> ...]

Each main transcript brings its subagents (<folder>/<session id>/subagents/*.jsonl). A part runs from its start to the
next part's start (the last one to the last event); no --part: one part, "all". Per part: wall minutes, active
minutes (gaps between the main chat's events, each capped at 10 min), API calls and cache-read millions (cr_M) of the
main chat and of its subagents. Use it to compare a task's split (plan, build, QA, fixes, close-out) with its budget
(task-size.md > Budgets) and with an earlier task of its type.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

GAP_CAP = 600  # seconds: a longer gap counts as 10 min of activity (the lead away, a wait)
TS = re.compile(r'"timestamp":"(\d{4}-\d\d-\d\dT[\d:.]+)Z?"')


def events(path, tz):
    """(local time, message id or None, cache-read tokens) for every timestamped line."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            t = d.get("timestamp") if isinstance(d, dict) else None
            if not t:
                continue
            when = dt.datetime.fromisoformat(t.replace("Z", "")) + tz
            m = d.get("message") if d.get("type") == "assistant" else None
            usage = (m or {}).get("usage") if isinstance(m, dict) else None
            mid = (m or {}).get("id") if usage else None
            out.append((when, mid, (usage or {}).get("cache_read_input_tokens") or 0))
    return out


def parts_of(specs, first):
    parts = []
    for spec in specs:
        label, _, when = spec.partition("=")
        when = when.strip()
        start = dt.datetime.fromisoformat(when) if len(when) > 5 else \
            dt.datetime.combine(first.date(), dt.time.fromisoformat(when))
        parts.append((start, label.strip()))
    return sorted(parts) or [(first, "all")]


def tally(evs, start, end):
    inside = sorted((e for e in evs if e[0] >= start and (end is None or e[0] < end)), key=lambda e: e[0])
    seen, cr = set(), 0
    for _, mid, tokens in inside:
        if mid and mid not in seen:
            seen.add(mid)
            cr += tokens
    stamps = [e[0] for e in inside]
    active = sum(min((b - a).total_seconds(), GAP_CAP) for a, b in zip(stamps, stamps[1:])) / 60
    return len(seen), cr, active


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    hours = 0.0
    specs, mains = [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--tz" and i + 1 < len(argv):
            hours, i = float(argv[i + 1]), i + 2
        elif argv[i] == "--part" and i + 1 < len(argv):
            specs.append(argv[i + 1])
            i += 2
        else:
            mains.append(argv[i])
            i += 1
    tz = dt.timedelta(hours=hours)
    main_evs, sub_evs, subs = [], [], []
    for path in mains:
        main_evs += events(path, tz)
        sid = os.path.splitext(os.path.basename(path))[0]
        for sub in sorted(glob.glob(os.path.join(os.path.dirname(path), sid, "subagents", "*.jsonl"))):
            subs.append(sub)
            sub_evs += events(sub, tz)
    if not main_evs:
        print("task_times.py: no timestamped events in %s" % ", ".join(mains))
        return 2
    main_evs.sort(key=lambda e: e[0])
    first, last = main_evs[0][0], main_evs[-1][0]
    parts = parts_of(specs, first)
    print("| part | start | end | wall min | active min | calls | cr_M | sub calls | sub cr_M |")
    print("|---|---|---|---|---|---|---|---|---|")
    total = [0, 0, 0.0, 0, 0]
    for n, (start, label) in enumerate(parts):
        end = parts[n + 1][0] if n + 1 < len(parts) else None
        stop = end or last
        calls, cr, active = tally(main_evs, start, end)
        scalls, scr, _ = tally(sub_evs, start, end)
        wall = int((stop - start).total_seconds() // 60)
        total = [total[0] + calls, total[1] + cr, total[2] + active, total[3] + scalls, total[4] + scr]
        print("| %s | %s | %s | %d | %d | %d | %.1f | %d | %.1f |" % (
            label, start.strftime("%H:%M"), stop.strftime("%H:%M"), wall, round(active), calls, cr / 1e6, scalls,
            scr / 1e6))
    print("| total | %s | %s | %d | %d | %d | %.1f | %d | %.1f |" % (
        parts[0][0].strftime("%H:%M"), last.strftime("%H:%M"), int((last - parts[0][0]).total_seconds() // 60),
        round(total[2]), total[0], total[1] / 1e6, total[3], total[4] / 1e6))
    print("subagents: %d transcript(s)" % len(subs))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
