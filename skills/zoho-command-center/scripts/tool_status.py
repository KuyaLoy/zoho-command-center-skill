"""This computer's AI tool state, any tool with Python 3. Added in 3.8.0 (items 32 and 40).

    python tool_status.py effort [--home DIR] [--cwd DIR]   this chat's effort, read from its own transcript
    python tool_status.py usage [--home DIR] [--now EPOCH]  the Claude CLI seat, and the Codex account and its usage
    python tool_status.py --selftest

effort: Claude reads the session file named by CLAUDE_CODE_SESSION_ID (~/.claude/projects/*/<id>.jsonl, the last
"effort"); Codex reads the rollout named by CODEX_THREAD_ID (~/.codex/sessions/**/rollout-*<id>.jsonl, the last
turn_context "effort"). With neither set, the newest transcript of either tool for this folder, marked unverified.
Exit 2 when nothing is readable: then ask the lead.
usage: ~/.claude.json oauthAccount seatTier and organizationType (the seat this computer's Claude CLI and T3 use; the
Claude app's own usage is get_usage there; the $20 seat, team_standard or a claude_pro login, prints "budget day: yes
(seat)" and its usage at claude.ai > Settings > Usage, 3.12.2); Codex: the newest token_count rate_limits (plan_type,
5-hour and weekly used_percent, resets_at) with the time it was read. The company Codex account is shared: read it
again before each start line. Only those fields are read out: never an email, a name, an id, a key or a token.
"""
import datetime
import glob
import json
import os
import re
import sys
import tempfile

# the $20 Claude seats (3.12.2, item 55): a Command Center on one of them is a budget day (task-size.md > Budget days)
BUDGET_SEATS = ("team_standard",)
BUDGET_ORGS = ("claude_pro",)


def lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                try:
                    yield json.loads(ln)
                except ValueError:
                    continue
    except OSError:
        return


def norm(path):
    return os.path.normcase(os.path.normpath(path or "")).rstrip("\\/")


def last_effort(path, codex):
    found = None
    for o in lines(path):
        if not isinstance(o, dict):
            continue
        if codex:
            p = o.get("payload")
            if o.get("type") == "turn_context" and isinstance(p, dict) and isinstance(p.get("effort"), str):
                found = p["effort"]
        elif isinstance(o.get("effort"), str):
            found = o["effort"]
    return found


def claude_files(home):
    return glob.glob(os.path.join(home, ".claude", "projects", "*", "*.jsonl"))


def codex_files(home):
    return glob.glob(os.path.join(home, ".codex", "sessions", "**", "rollout-*.jsonl"), recursive=True)


def first_cwd(path, codex):
    for o in lines(path):
        if not isinstance(o, dict):
            continue
        cwd = (o.get("payload") or {}).get("cwd") if codex else o.get("cwd")
        if isinstance(cwd, str):
            return cwd
    return None


def effort(home, cwd, env):
    """(line, exit code)."""
    sid = env.get("CLAUDE_CODE_SESSION_ID")
    if sid:
        for path in claude_files(home):
            if os.path.basename(path) == sid + ".jsonl":
                level = last_effort(path, False)
                if level:
                    return "effort: %s (Claude transcript, session %s)" % (level, sid[:8]), 0
    tid = env.get("CODEX_THREAD_ID")
    if tid:
        for path in codex_files(home):
            if os.path.basename(path).endswith(tid + ".jsonl"):
                level = last_effort(path, True)
                if level:
                    return "effort: %s (Codex rollout, thread %s)" % (level, tid[:8]), 0
    here = norm(cwd)
    mine = [(os.path.getmtime(p), p, False) for p in claude_files(home) if norm(first_cwd(p, False)) == here]
    mine += [(os.path.getmtime(p), p, True) for p in codex_files(home) if norm(first_cwd(p, True)) == here]
    for _, path, codex in sorted(mine, reverse=True):
        level = last_effort(path, codex)
        if level:
            return ("effort: %s (%s, newest for this folder; unverified: may be another chat)"
                    % (level, "Codex rollout" if codex else "Claude transcript")), 0
    return "effort: not readable (no transcript of this chat found): ask the lead", 2


def clock(epoch):
    return datetime.datetime.fromtimestamp(epoch).strftime("%Y-%m-%d %H:%M")


def window(name, w, now):
    if not isinstance(w, dict) or not isinstance(w.get("used_percent"), (int, float)):
        return None
    used, resets = w["used_percent"], w.get("resets_at")
    if isinstance(resets, (int, float)) and resets <= now:
        return "%s window reset since %s (%d%% used before)" % (name, clock(resets), round(used))
    text = "%s %d%% used (%d%% left)" % (name, round(used), round(100 - used))
    return text + (", resets %s" % clock(resets) if isinstance(resets, (int, float)) else "")


def usage(home, now):
    out = []
    try:
        with open(os.path.join(home, ".claude.json"), encoding="utf-8") as f:
            account = json.load(f).get("oauthAccount") or {}
    except (OSError, ValueError, AttributeError):
        account = {}
    seat = account.get("seatTier")
    if isinstance(seat, str) and seat:
        org = account.get("organizationType")
        out.append("Claude CLI seat: %s%s" % (seat, " (%s)" % org if isinstance(org, str) and org else ""))
    elif account.get("organizationType") in BUDGET_ORGS:
        out.append("Claude CLI seat: %s" % account["organizationType"])
    else:
        out.append("Claude CLI seat: not found (~/.claude.json has no oauthAccount seatTier)")
    if seat in BUDGET_SEATS or account.get("organizationType") in BUDGET_ORGS:
        out[-1] += " = the $20 seat"
        out.append("Claude CLI seat usage: claude.ai > Settings > Usage, signed in to that account (the Claude app is "
                   "another seat)")
        out.append('budget day: yes (seat): a Command Center on this seat (T3 Code, Claude CLI) routes like a budget '
                   'day until the lead says "normal day"')
    else:
        out.append("Claude app usage: get_usage in the Claude app (not in a file)")
    best = None
    for path in sorted(codex_files(home), key=os.path.getmtime, reverse=True):
        for o in lines(path):
            p = o.get("payload") if isinstance(o, dict) else None
            if isinstance(p, dict) and p.get("type") == "token_count" and isinstance(p.get("rate_limits"), dict):
                best = (o.get("timestamp"), p["rate_limits"])
        if best:
            break
    if not best:
        out.append("Codex: no rollout with usage found (~/.codex/sessions)")
        return "\n".join(out)
    stamp, limits = best
    parts = [x for x in (window("5-hour", limits.get("primary"), now), window("weekly", limits.get("secondary"), now))
             if x]
    read = ""
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", str(stamp or ""))
    if m:
        at = datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
        age = max(0, now - at.timestamp()) / 3600
        read = "; read %s (%s ago)" % (clock(at.timestamp()), "%d h" % age if age >= 1 else "%d min" % (age * 60))
    plan = limits.get("plan_type") if isinstance(limits.get("plan_type"), str) else "unknown"
    out.append("Codex account: %s; %s%s" % (plan, "; ".join(parts) or "no usage numbers", read))
    return "\n".join(out)


def selftest():
    with tempfile.TemporaryDirectory() as home:
        os.makedirs(os.path.join(home, ".claude", "projects", "x"))
        with open(os.path.join(home, ".claude", "projects", "x", "abc.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"cwd": "/w", "effort": "high"}) + "\n" + json.dumps({"effort": "max"}) + "\n")
        with open(os.path.join(home, ".claude.json"), "w", encoding="utf-8") as f:
            json.dump({"oauthAccount": {"seatTier": "t1", "emailAddress": "e@x.test", "accessToken": "secret"}}, f)
        checks = [
            effort(home, "/w", {"CLAUDE_CODE_SESSION_ID": "abc"}) == ("effort: max (Claude transcript, session abc)",
                                                                     0),
            effort(home, "/elsewhere", {})[1] == 2,
            "Claude CLI seat: t1" in usage(home, 0),
            "e@x.test" not in usage(home, 0) and "secret" not in usage(home, 0),
            "budget day" not in usage(home, 0),
        ]
        with open(os.path.join(home, ".claude.json"), "w", encoding="utf-8") as f:
            json.dump({"oauthAccount": {"seatTier": "team_standard", "organizationType": "claude_team"}}, f)
        checks += ["budget day: yes (seat)" in usage(home, 0) and "Claude app usage" not in usage(home, 0)]
    print("selftest: %s (%d of %d)" % ("OK" if all(checks) else "FAIL", sum(checks), len(checks)))
    return 0 if all(checks) else 1


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if not argv or argv[0] not in ("effort", "usage"):
        print(__doc__.strip().split("\n\n")[0])
        return 2
    opts = {"--home": os.path.expanduser("~"), "--cwd": os.getcwd(), "--now": None}
    rest = argv[1:]
    while rest:
        if rest[0] not in opts or len(rest) < 2:
            print("unknown option %s" % rest[0])
            return 2
        opts[rest[0]], rest = rest[1], rest[2:]
    if argv[0] == "effort":
        line, code = effort(opts["--home"], opts["--cwd"], os.environ)
        print(line)
        return code
    print(usage(opts["--home"], float(opts["--now"]) if opts["--now"] else datetime.datetime.now().timestamp()))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
