"""The pre-QA evidence gate (3.5.0), any tool with Python 3, read-only: it checks a task's checks.md the way the fresh
reader would, so QA passes are not spent on evidence lines.
The done-gate hook (3.12.0) runs this same file, which the setup installs beside the hooks as zcc_checks.py
(zcc-managed: zoho-command-center setup).

    python checks.py <task-dir> [--json <file>] [--allow-fail]
    python checks.py --selftest          plants each fault in a temporary task folder and must catch it
    python checks.py run <task-dir> "<check>" [--timeout <s>] -- <command ...>
                                         3.9.0: runs the command (stdin closed, a time limit, 600 s by default) and
                                         writes its "Pass|Fail | <check> | ## <check>" line (by exit code) and its
                                         "## <check>" section (the command and its output; over 30 lines: head, tail
                                         and "full output: logs/<check>.log"); a re-run replaces both; exit 0 on Pass
    python checks.py add <task-dir> "<check>" Pass|Fail|"not checked" "<evidence>"
                                         a line with a file (a screenshot) or a reason as its evidence

Run it before you call the fresh reader and before report.md; the reader runs it again instead of re-reading the
evidence by eye. It checks:
  - every list line is "Pass|Fail|not checked | <line> | <evidence>"; the evidence names a "## <check>" section that
    holds a code block with a command and its output (2+ lines), or a file (screenshot, log) that exists;
  - a "full output: <path>" or "logs/<file>" a section names exists;
  - a count on a Pass line ("5/5", "5 of 5") is whole and both numbers stand in its section's output;
  - every check the brief's "Checks required:" line names has a list line;
  - an open Fail line (fixed and re-run, or reported: --allow-fail at the report);
  - stale: a file a section names changed after checks.md was last written (a warning: re-run that check);
  - QA passes so far (qa/qa-<n>.md) against the 1/2/3 pass ladder (a warning over 3: the lead decides);
  - length: plan.md over its size's length (the brief's "Size S|M|L": 8, 25, 45 lines) or brief.md over 12 lines
    below the lead's quoted words (a warning: keep detail in notes.md); 3.9.0: over 30 list lines for S or M.
Prints one line per problem, then "checks.py: OK ..." (exit 0) or "checks.py: FAIL ..." (exit 1); exit 2 when it
cannot run (no folder, no checks.md).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

# "Pass | line | ## check", "| Pass | line | ## a, ## b |" (a table row) or "Pass | line: see \"## check\"".
LIST_LINE = re.compile(r"^\s*\|?\s*(Pass|Fail|not checked)\s*\|(.+)$", re.I)
# "Phase 2/3", "step 1 of 4" are labels, not counts.
LABEL = re.compile(r"(?:phase|step|pass|part|item|items|qa|tab|round)\s*$", re.I)
SECTION = re.compile(r"^##+\s+(.+?)\s*$", re.M)
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
COUNT = re.compile(r"(?<![\w/.:-])(\d+)\s*(?:/|\bof\b)\s*(\d+)(?![\w/.:-])")
# Only a list, heading, bold or quote mark may stand before it (3.12.0 QA M3: a "Checks required:" quoted in a
# sentence is not the brief's list).
REQUIRED_LINE = re.compile(r"^[\s>*_#+\u2022-]*Checks required\s*:\s*(.+)$", re.M | re.I)
PATHISH = re.compile(r"(?:full output:\s*)?((?:[\w.-]+/)*[\w.-]+\.(?:log|txt|json|png|jpe?g|webp|md|csv|tsv|html|xml|diff|patch))\b")
MAX_PASSES = 3
# The task's own documents change all the time: they are never evidence that went stale.
OWN_FILES = ("checks.md", "notes.md", "report.md", "checkpoint.md", "plan.md", "brief.md")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def flat(text):
    return " ".join(re.sub(r"[`*]", "", text).split()).lower()


def section_heads(text):
    """The "## " headings outside code fences (a command's output may print "## main...origin", 3.9.0 QA F-4)."""
    fences = [m.span() for m in FENCE.finditer(text)]
    return [h for h in SECTION.finditer(text) if not any(a <= h.start() < b for a, b in fences)]


def sections(text):
    """{flattened heading: body} for every "## " section."""
    out, heads = {}, section_heads(text)
    for i, h in enumerate(heads):
        body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        out[flat(h.group(1))] = out.get(flat(h.group(1)), "") + body
    return out


def has_output(body):
    return any(len([ln for ln in b.splitlines() if ln.strip()]) >= 2 for b in FENCE.findall(body))


def find_section(evidence, secs):
    """The section an evidence cell names: "## home 200", "## speed (3.1 s on mobile)", or a heading's start."""
    m = re.search(r"##+\s*(.+)$", evidence)
    if not m:
        return None, None
    want = flat(re.sub(r"\s*\([^()]*\)\s*$", "", m.group(1)))
    for name, body in secs.items():
        if name == want or name.startswith(want) or want.startswith(name):
            return name, body
    return want, None


def resolve(path, task_dir):
    for base in (task_dir, os.path.dirname(os.path.dirname(task_dir)), os.getcwd()):
        cand = os.path.normpath(os.path.join(base, path))
        if os.path.exists(cand):
            return cand
    return None


def counts(text):
    return [(a, b) for m in COUNT.finditer(text) for a, b in [m.groups()] if not LABEL.search(text[:m.start()])]


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", flat(text)) if len(w) > 2 or w.isdigit()} - {"the", "and", "n"}


def covers(line, name):
    """A list line covers a required check when it has most of its words ("N of N" placeholders left out)."""
    need = words(name)
    return bool(need) and len(need & words(line)) >= max(1, round(0.6 * len(need)))


def inside(path, folder):
    return os.path.normcase(os.path.abspath(path)).startswith(os.path.normcase(os.path.abspath(folder)) + os.sep)


def required(task_dir):
    p = os.path.join(task_dir, "brief.md")
    if not os.path.isfile(p):
        return []
    names = []
    for m in REQUIRED_LINE.finditer(read(p)):
        for n in re.split(r"[,;]", m.group(1)):
            n = n.strip().strip("`*.").strip()
            if n and not n.startswith("<"):
                names.append(n)
    return names


PLAN_LINES = {"S": 8, "M": 25, "L": 45}
LIST_MAX = 30  # 3.9.0 (lean rule 2): checks.md list lines for an S or M task
BRIEF_LINES = 12
SIZE = re.compile(r"\bSize[:\s]+\**([SML])\b")


def length_warnings(task_dir):
    """Warnings for a plan.md or brief.md over its length (blank lines and the lead's quoted words not counted)."""
    brief, plan = os.path.join(task_dir, "brief.md"), os.path.join(task_dir, "plan.md")
    warnings = []
    btext = read(brief) if os.path.isfile(brief) else ""
    blines = [ln for ln in btext.splitlines() if ln.strip() and not ln.lstrip().startswith(">")]
    if len(blines) > BRIEF_LINES:
        warnings.append("length: brief.md has %d lines, over about %d: keep detail in notes.md" % (len(blines), BRIEF_LINES))
    m = SIZE.search("\n".join(blines))  # never from the lead's quoted words
    if m and os.path.isfile(plan):
        n = len([ln for ln in read(plan).splitlines() if ln.strip()])
        if n > PLAN_LINES[m.group(1)]:
            warnings.append("length: plan.md has %d lines, over %d for size %s: keep detail in notes.md" %
                            (n, PLAN_LINES[m.group(1)], m.group(1)))
    checks = os.path.join(task_dir, "checks.md")
    if m and m.group(1) in "SM" and os.path.isfile(checks):
        n = len([ln for ln in read(checks).splitlines() if LIST_LINE.match(ln)])
        if n > LIST_MAX:
            warnings.append("length: checks.md has %d list lines, over %d for size %s: one line per script check"
                            % (n, LIST_MAX, m.group(1)))
    return warnings


def check(task_dir, allow_fail=False):
    """(problems, warnings, stats)."""
    path = os.path.join(task_dir, "checks.md")
    text = read(path)
    secs = sections(text)
    mtime = os.path.getmtime(path)
    problems, warnings = [], []
    stats = {"lines": 0, "pass": 0, "fail": 0, "not checked": 0}
    listed = []
    for n, line in enumerate(text.splitlines(), 1):
        m = LIST_LINE.match(line)
        if not m:
            continue
        state, rest = m.group(1).lower(), m.group(2)
        cellz = [c.strip() for c in rest.strip().strip("|").split("|")]
        what = cellz[0]
        stats["lines"] += 1
        stats[state] += 1
        listed.append(flat(rest))
        where = "checks.md:%d (%s)" % (n, what[:50])
        if state == "not checked":
            continue
        if state == "fail" and not allow_fail:
            problems.append("%s: open Fail: fix it and run it again, or report it as Fail (--allow-fail)" % where)
        bodies, files = [], [p for p in PATHISH.findall(rest) if resolve(p, task_dir)]
        for ref in re.findall(r"##+\s*([^|,\"]+)", rest):
            name, body = find_section("## " + ref.strip(), secs)
            if body is None:
                problems.append("%s: no section \"## %s\" in checks.md" % (where, name))
            elif not has_output(body):
                problems.append("%s: section \"## %s\" has no code block with a command and its output" %
                                (where, name))
            else:
                bodies.append(body)
        if not bodies and not files and not re.search(r"##", rest):
            problems.append("%s: evidence names no \"## <check>\" section and no file that exists" % where)
        for body in bodies:
            named = set(re.findall(r"full output:\s*(\S+)", body))
            for ref in PATHISH.findall(body):
                real = resolve(ref, task_dir)
                if real is None:
                    if ref in named or ref.startswith(("logs/", "qa/", "tasks/")):
                        problems.append("%s: section names %s, which does not exist" % (where, ref))
                elif real not in files:
                    files.append(real)
        evidence = "\n".join(bodies)
        for f in files:
            real = resolve(f, task_dir) or f
            if not os.path.isfile(real):
                continue
            if os.path.getmtime(real) > mtime + 1 and inside(real, task_dir) and \
                    os.path.basename(real) not in OWN_FILES:
                warnings.append("%s: stale: %s changed after checks.md was written: run the check again" %
                                (where, os.path.relpath(real, task_dir)))
            if os.path.getsize(real) < 2000000 and not real.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                body = read(real)
                rows = len([ln for ln in body.splitlines() if ln.strip()])
                evidence += "\n%s\n(%d rows)" % (body, rows)  # a table or log of N rows proves "N/N"
        if state == "pass":
            for a, b in counts(what):
                if int(a) < int(b):
                    problems.append("%s: Pass with a partial count %s/%s" % (where, a, b))
                elif evidence and not (re.search(r"\b%s\b" % a, evidence) and re.search(r"\b%s\b" % b, evidence)):
                    problems.append("%s: count %s/%s is not in its evidence" % (where, a, b))
    for name in required(task_dir):
        if not any(covers(what, name) for what in listed):
            problems.append("brief.md Checks required: \"%s\" has no line in checks.md" % name)
    qa = os.path.join(task_dir, "qa")
    passes = len([f for f in os.listdir(qa) if re.match(r"qa-\d+\.md$", f)]) if os.path.isdir(qa) else 0
    stats["qa passes"] = passes
    if passes > MAX_PASSES:
        warnings.append("QA passes: %d, over the %d-pass ladder: the lead decides what is left" % (passes, MAX_PASSES))
    warnings += length_warnings(task_dir)
    return problems, warnings, stats


def report(task_dir, allow_fail=False, json_path=None):
    if not os.path.isdir(task_dir):
        print("checks.py: cannot run: no folder %s" % task_dir)
        return 2
    if not os.path.isfile(os.path.join(task_dir, "checks.md")):
        print("checks.py: cannot run: no checks.md in %s" % task_dir)
        return 2
    problems, warnings, s = check(task_dir, allow_fail)
    for p in problems:
        print("FAIL " + p)
    for w in warnings:
        print("WARN " + w)
    summary = "%d lines (%d pass, %d fail, %d not checked), %d problem(s), %d warning(s), QA passes %d" % (
        s["lines"], s["pass"], s["fail"], s["not checked"], len(problems), len(warnings), s["qa passes"])
    if json_path:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"problems": problems, "warnings": warnings, "stats": s}, f, indent=1)
    ok = not problems and s["lines"] > 0
    print("checks.py: %s %s" % ("OK" if ok else "FAIL", summary if s["lines"] else "no check lines in checks.md"))
    return 0 if ok else 1


# ---------------------------------------------------------------- run and add (3.9.0, lean rule 2)

KEEP = 30  # output lines kept in a section; the rest goes to logs/<check>.log


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60] or "check"


def shown(cmd):
    if len(cmd) == 1:
        return cmd[0]
    return " ".join('"%s"' % c if re.search(r"[\s'\"|&;<>]", c) else c for c in cmd)


def write_entry(task_dir, name, state, evidence, section=None):
    """Put "<state> | <name> | <evidence>" in the list (replacing that check's line) and its section, if any."""
    path = os.path.join(task_dir, "checks.md")
    text = read(path).replace("\r\n", "\n") if os.path.isfile(path) else "# %s checks\n\n" % os.path.basename(task_dir)
    key = flat(name)
    lines = [ln for ln in text.splitlines()
             if not (LIST_LINE.match(ln) and flat(LIST_LINE.match(ln).group(2).strip().strip("|").split("|")[0]) == key)]
    text = "\n".join(lines) + "\n"
    heads = section_heads(text)
    for i, h in enumerate(heads):  # drop the check's old section
        if flat(h.group(1)) == key:
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            text = text[:h.start()] + text[end:]
            break
    entry = "%s | %s | %s" % (state, name, evidence)
    first = (section_heads(text) or [None])[0]
    head, tail = (text[:first.start()], text[first.start():]) if first else (text, "")
    head = head.rstrip("\n")
    last = head.splitlines()[-1] if head else ""
    head += ("\n" if LIST_LINE.match(last) or not head else "\n\n") + entry + "\n\n"
    text = head + tail.strip("\n") + ("\n" if tail.strip() else "")
    if section:
        text = text.rstrip("\n") + "\n\n" + section
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.lstrip("\n"))


def kill_tree(proc):
    """Stop a command and every process it started (3.9.0 QA F-3: killing only cmd.exe or sh left the child holding
    the pipes, so the time limit did not hold)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        else:
            os.killpg(proc.pid, 9)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        proc.kill()
    except OSError:
        pass


def run_limited(cmd, shell, timeout):
    """(exit code, stdout + stderr) of a command with stdin closed and a time limit; 124 when the limit stopped it."""
    extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    try:
        proc = subprocess.Popen(cmd, shell=shell, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **extra)
    except OSError as e:
        return 127, str(e)
    try:
        out, err = proc.communicate(timeout=timeout)
        return proc.returncode, (out or "") + (err or "")
    except subprocess.TimeoutExpired:
        kill_tree(proc)
        try:
            out, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            out, err = "", ""
        return 124, (out or "") + (err or "") + "\n[stopped after %d s: time limit]" % timeout


def run_check(task_dir, name, cmd, timeout=600):
    if not os.path.isdir(task_dir):
        print("checks.py: cannot run: no folder %s" % task_dir)
        return 2
    code, output = run_limited(cmd if len(cmd) > 1 else cmd[0], len(cmd) == 1, timeout)
    lines = output.replace("\r\n", "\n").rstrip("\n").splitlines()
    if len(lines) > KEEP:
        log = os.path.join(task_dir, "logs", slug(name) + ".log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        half = KEEP // 2
        lines = lines[:half] + ["[... %d lines cut ...]" % (len(lines) - KEEP)] + lines[-half:] + \
            ["full output: logs/%s.log" % slug(name)]
    if code:
        lines.append("[exit %d]" % code)
    state = "Pass" if code == 0 else "Fail"
    section = "## %s\n```\n$ %s\n%s\n```\n" % (name, shown(cmd), "\n".join(lines) or "(no output)")
    write_entry(task_dir, name, state, "## " + name, section)
    print("%s | %s (exit %d)" % (state, name, code))
    return 0 if code == 0 else 1


def add_check(task_dir, name, state, evidence):
    states = {"pass": "Pass", "fail": "Fail", "not checked": "not checked"}
    if state.lower() not in states or not os.path.isdir(task_dir):
        print("checks.py: add needs a task folder and Pass, Fail or \"not checked\"")
        return 2
    write_entry(task_dir, name, states[state.lower()], evidence)
    print("%s | %s | %s" % (states[state.lower()], name, evidence))
    return 0


GOOD = """# T checks

Pass | home 200 | ## home 200
Pass | links 5/5 | ## links
| Pass | Phase 2/3 build, two sections | ## home 200, ## links |
Pass | home again: see "## home 200"
not checked | live form | needs the lead's sign-in

## home 200
```
$ curl -sI https://example.test/ | head -1
HTTP/1.1 200 OK
```
## links
```
$ python linkcheck.py
5/5 links 200
```
"""

FAULTS = {
    "missing section": ("Pass | speed | ## speed\n", "no section"),
    "no output": ("Pass | empty | ## empty\n\n## empty\nI ran it.\n", "no code block"),
    "partial count": ("Pass | pages 4/5 | ## pages\n\n## pages\n```\n$ x\n4/5\n```\n", "partial count"),
    "count not shown": ("Pass | pages 9/9 | ## pages\n\n## pages\n```\n$ x\nall good\n```\n", "not in its evidence"),
    "no evidence": ("Pass | no evidence cell\n", "names no"),
    "open fail": ("Fail | LCP | ## lcp\n\n## lcp\n```\n$ x\n3.1 s\n```\n", "open Fail"),
    "missing log": ("Pass | big | ## big\n\n## big\n```\n$ x\nfull output: logs/big.log\n```\n", "does not exist"),
}


def selftest():
    caught, total = 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        task = os.path.join(tmp, "tasks", "ABC1-T8")
        os.makedirs(os.path.join(task, "qa"))
        with open(os.path.join(task, "checks.md"), "w", encoding="utf-8") as f:
            f.write(GOOD)
        problems, warnings, _ = check(task)
        total += 1
        caught += not problems and not warnings
        print("%s clean checks.md passes %s" % ("ok  " if not problems else "MISS", problems[:1]))
        for name, (extra, expect) in FAULTS.items():
            with open(os.path.join(task, "checks.md"), "w", encoding="utf-8") as f:
                f.write(GOOD.replace("\n\n## home 200", "\n" + extra.split("\n\n")[0] + "\n\n## home 200", 1) +
                        ("\n" + extra.split("\n\n", 1)[1] if "\n\n" in extra else ""))
            problems, _, _ = check(task)
            hit = any(expect in p for p in problems)
            total += 1
            caught += hit
            print("%s %s" % ("ok  " if hit else "MISS", name))
        with open(os.path.join(task, "checks.md"), "w", encoding="utf-8") as f:
            f.write(GOOD)
        with open(os.path.join(task, "brief.md"), "w", encoding="utf-8") as f:
            f.write("- Checks required: home 200, sitemap\n")
        problems, _, _ = check(task)
        total += 1
        hit = any("sitemap" in p for p in problems) and not any("home 200" in p for p in problems)
        caught += hit
        print("%s required check missing" % ("ok  " if hit else "MISS"))
        os.remove(os.path.join(task, "brief.md"))
        for i in range(1, 5):
            open(os.path.join(task, "qa", "qa-%d.md" % i), "w").close()
        _, warnings, _ = check(task)
        total += 1
        hit = any("ladder" in w for w in warnings)
        caught += hit
        print("%s over the 3-pass ladder" % ("ok  " if hit else "MISS"))
        os.makedirs(os.path.join(task, "logs"))
        log = os.path.join(task, "logs", "links.log")
        with open(log, "w") as f:
            f.write("x")
        with open(os.path.join(task, "checks.md"), "w", encoding="utf-8") as f:
            f.write(GOOD.replace("5/5 links 200\n", "5/5 links 200\nfull output: logs/links.log\n"))
        later = time.time() + 60
        os.utime(log, (later, later))
        _, warnings, _ = check(task)
        total += 1
        hit = any("stale" in w for w in warnings)
        caught += hit
        print("%s stale evidence" % ("ok  " if hit else "MISS"))
        with open(os.path.join(task, "brief.md"), "w", encoding="utf-8") as f:
            f.write("> the lead's words\nTask: ABC1-T8. Size M.\n")
        with open(os.path.join(task, "plan.md"), "w", encoding="utf-8") as f:
            f.write("".join("step %d\n" % i for i in range(30)))
        _, warnings, _ = check(task)
        total += 1
        hit = any("plan.md has 30 lines, over 25" in w for w in warnings)
        caught += hit
        print("%s plan over its size's length" % ("ok  " if hit else "MISS"))
    print("selftest: %d of %d caught" % (caught, total))
    return 0 if caught == total else 1


def main(argv):
    if argv[:1] == ["run"] and "--" in argv and len(argv) > argv.index("--") + 1 and argv.index("--") >= 3:
        i = argv.index("--")
        opts = argv[3:i]
        limit = int(opts[opts.index("--timeout") + 1]) if "--timeout" in opts else 600
        return run_check(os.path.abspath(argv[1]), argv[2], argv[i + 1:], limit)
    if argv[:1] == ["add"] and len(argv) == 5:
        return add_check(os.path.abspath(argv[1]), argv[2], argv[3], argv[4])
    if argv[:1] in (["run"], ["add"]):
        print(__doc__.strip())
        return 2
    if "--selftest" in argv:
        return selftest()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    json_path = argv[argv.index("--json") + 1] if "--json" in argv and argv.index("--json") + 1 < len(argv) else None
    return report(os.path.abspath(argv[0]), "--allow-fail" in argv, json_path)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
