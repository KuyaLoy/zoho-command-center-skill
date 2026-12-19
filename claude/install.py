"""Install the zoho-command-center context watch, idle gate and done-gate hooks into Claude (~/.claude, or
$CLAUDE_CONFIG_DIR). 3.9.0; the done-gate 3.12.0.

    python claude/install.py --dry-run     show what would change, change nothing
    python claude/install.py               install or update (safe to run again)
    python claude/install.py --uninstall   remove only what this script installed

For a skill linked or copied into ~/.claude/skills. The plugin install needs none of this: the plugin's
hooks/hooks.json brings the same hooks. What it installs (each piece marked "zcc-managed" or "zcc:"):
    hooks/zcc/zcc_hooklib.py, hooks/zcc/zcc_context_watch.py, hooks/zcc/zcc_idle_gate.py,
    hooks/zcc/zcc_done_gate.py and hooks/zcc/zcc_checks.py (the skill's checks.py)
    groups in settings.json: PostToolUse and UserPromptSubmit running zcc_context_watch.py (240k heads-up, 320k
    checkpoint), Stop running zcc_idle_gate.py (item 49: never end a turn waiting on your own job) and
    zcc_done_gate.py (finding 17: no DONE while checks.py fails)
It keeps every other setting and hook, writes settings.json.bak first and never touches a file it did not install.
"""
import argparse
import os
import sys
if hasattr(sys.stdout, "reconfigure"):  # Windows consoles print cp1252 when piped
    sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "shared"))
import setup_lib as lib  # noqa: E402

SCRIPT = "zcc_context_watch.py"
IDLE = "zcc_idle_gate.py"
DONE = "zcc_done_gate.py"
FILES = {os.path.join(lib.HOOKS, f): "hooks/zcc/" + f for f in ("zcc_hooklib.py", SCRIPT, IDLE, DONE)}
FILES[lib.CHECKS] = lib.CHECKS_AS
EVENTS = {"PostToolUse": [SCRIPT], "UserPromptSubmit": [SCRIPT], "Stop": [IDLE, DONE]}


def group(py, home, script=SCRIPT):
    path = os.path.join(home, "hooks", "zcc", script)
    return {"matcher": "", "hooks": [{"type": "command", "command": '%s "%s" --tool claude' % (py, path),
                                      "timeout": 5 if script == SCRIPT else 10}]}  # no statusMessage: it would flash


def is_ours(g):
    return isinstance(g, dict) and any(str(h.get("statusMessage", "")).startswith("zcc:") or
                                       any(s in str(h.get("command", "")) for s in (SCRIPT, IDLE, DONE))
                                       for h in g.get("hooks", []) if isinstance(h, dict))


def merged(settings, py, home):
    data = dict(settings)
    events = dict(data.get("hooks") or {})
    for event in list(events):
        events[event] = [g for g in events[event] if not is_ours(g)]
        if not events[event]:
            del events[event]
    if py is not None:
        for event, scripts in EVENTS.items():
            for script in scripts:
                events.setdefault(event, []).append(group(py, home, script))
    if events:
        data["hooks"] = events
    else:
        data.pop("hooks", None)
    return data


def apply(home, dry, py):
    path = os.path.join(home, "settings.json")
    try:
        settings = lib.load_json(path)
    except ValueError as e:
        print("STOPPED, nothing changed: %s (%s)" % (os.path.normpath(path), e))
        return 2
    new = merged(settings, py, home)
    state = "unchanged" if new == settings else "update" if settings else "add"
    print("%-9s %s (%s)" % (state, os.path.normpath(path),
                            "remove the zcc hook groups" if py is None else "PostToolUse, UserPromptSubmit "
                            "(context watch) and Stop (idle gate, done-gate) groups; hooks run with: %s" % py))
    if state != "unchanged":
        lib.save_json(path, new, dry)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Install the zoho-command-center context watch into Claude.")
    ap.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    ap.add_argument("--uninstall", action="store_true", help="remove only what this script installed")
    ap.add_argument("--claude-home", default=os.environ.get("CLAUDE_CONFIG_DIR") or
                    os.path.join(os.path.expanduser("~"), ".claude"), help="Claude home (default ~/.claude); for tests")
    ap.add_argument("--python", help="command the hook runs Python with (default: found on this machine)")
    a = ap.parse_args(argv)
    if a.uninstall:
        lib.remove_files([os.path.join(a.claude_home, d) for d in FILES.values()], a.dry_run)
        code = apply(a.claude_home, a.dry_run, None)
    else:
        try:  # a broken settings.json stops it before any file is copied
            lib.load_json(os.path.join(a.claude_home, "settings.json"))
        except ValueError as e:
            path = os.path.normpath(os.path.join(a.claude_home, "settings.json"))
            print("STOPPED, nothing changed: %s (%s)" % (path, e))
            return 2
        plan, conflicts = lib.plan_files([(s, os.path.join(a.claude_home, d)) for s, d in FILES.items()])
        if conflicts:
            return lib.stopped(conflicts)
        lib.apply_files(plan, a.dry_run)
        code = apply(a.claude_home, a.dry_run, a.python or lib.python_command())
    print("Dry run: nothing changed." if a.dry_run else "Done. New chats pick the hook up; a running chat after "
          "/hooks or a restart.")
    return code


if __name__ == "__main__":
    sys.exit(main())
