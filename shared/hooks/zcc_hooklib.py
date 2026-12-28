"""Shared code for the zoho-command-center hooks (zcc-managed: zoho-command-center setup).

Each hook script runs as `python <script> --tool antigravity|codex`, reads the event as JSON on stdin and prints the
answer in that tool's format. Any error inside a hook means "no decision": a hook must never break the session.
"""
import importlib.util
import json
import os
import re
import sys
import tempfile
if hasattr(sys.stdout, "reconfigure"):  # Windows consoles print cp1252 when piped
    sys.stdout.reconfigure(encoding="utf-8")

SUMMARY_LIMIT = 1500  # characters of the summary a session start injects (2.9.3: usage)

# ---------------------------------------------------------------- input and output


def tool_arg(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--tool" in argv and argv.index("--tool") + 1 < len(argv):
        return argv[argv.index("--tool") + 1]
    return "antigravity"


def read_payload():
    # UTF-8 bytes, whatever the console's code page (3.12.0 QA M1: Windows read them as cp1252, so a dash arrived as
    # "\u00e2\u20ac\u201d" and a "\u2713 DONE:" line was missed).
    stream = getattr(sys.stdin, "buffer", None)
    raw = stream.read().decode("utf-8-sig", "replace") if stream is not None else sys.stdin.read()
    try:
        data = json.loads(raw or "{}")
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def emit(obj):
    if obj is not None:  # ASCII JSON (3.12.0): no reader's code page can turn a dash into mojibake
        print(json.dumps(obj, ensure_ascii=True))


def workspace_dirs(payload):
    dirs = list(payload.get("workspacePaths") or [])
    if payload.get("cwd"):
        dirs.append(payload["cwd"])
    return [d for d in dirs if isinstance(d, str) and d]


# ---------------------------------------------------------------- session start


def find_summary(payload):
    for base in workspace_dirs(payload):
        p = os.path.join(base, "ai-handoff-summary.md")
        if os.path.isfile(p):
            return p
    return None


def summary_essentials(text):
    """Only what a new chat needs first: the Status line, "## Now", "## Next action" and any "Waiting on" line."""
    keep, section = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            if section in ("now", "next action"):
                keep.append(line)
            continue
        if section in ("now", "next action"):
            if line.strip():
                keep.append(line)
        elif re.match(r"^\W*(status|waiting on)\b", line, re.I):
            keep.append(line)
    out = "\n".join(keep)
    if len(out) > SUMMARY_LIMIT:
        out = out[:SUMMARY_LIMIT].rsplit("\n", 1)[0] + "\n[cut: read the file for the rest]"
    return out


def session_start_message(payload):
    path = find_summary(payload)
    if not path:
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        text = summary_essentials(f.read())
    return ("zoho-command-center: open the skill section your role needs (SKILL.md, Files). Handoff essentials "
            "below; full summary: %s (open it only when you need more).\n\n%s" % (path, text))


def session_start_answer(tool, msg):
    if msg is None:
        return {"injectSteps": []} if tool == "antigravity" else None
    if tool == "codex":
        return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": msg}}
    return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}


# ---------------------------------------------------------------- secrets in .md files

PLACEHOLDER = re.compile(
    r"^(<[^>]*>|\*+|x{3,}|\.{3}|redacted|hidden|none|null|changeme|example|your[_-]?\w*|\$\{?\w+\}?)$", re.I)
ASSIGNED = re.compile(
    r"(?i)\b(pass(word|wd)?|pwd|api[_-]?key|secret|token|auth[_-]?key|private[_-]?key|client[_-]?secret|"
    r"write[_-]?key|access[_-]?key)\b\s*[:=]\s*[`'\"]?([^\s`'\"<>]{6,})")
RAW = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),               # AWS access key id
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),      # GitHub tokens
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),           # API secret keys
    re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}\b"),     # Slack tokens
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}"),  # bearer tokens
]
MD_PATH = re.compile(r"[^\s'\"<>|;&]+\.(?:md|markdown)\b", re.I)


def find_secret(text):
    for m in ASSIGNED.finditer(text):
        if not PLACEHOLDER.match(m.group(3)):
            return m.group(1)
    for rx in RAW:
        if rx.search(text):
            return "a key or token"
    return None


def strings(value):
    """Every string inside a tool call's arguments (Antigravity may send them JSON-encoded)."""
    if isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, str):
        s = value
        if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
            try:
                s = json.loads(s)
            except ValueError:
                pass
        if isinstance(s, str):
            yield s


def md_writes(tool, payload):
    """(markdown path, text written to it) pairs for this tool call."""
    if tool == "codex":
        name = payload.get("tool_name") or ""
        tin = payload.get("tool_input") or {}
        cmd = tin.get("command") if isinstance(tin, dict) else tin
        if isinstance(cmd, list):
            cmd = " ".join(str(c) for c in cmd)
        if not isinstance(cmd, str):
            return []
        if "apply_patch" in name or "*** Begin Patch" in cmd:
            out, path, added = [], None, []
            for line in cmd.splitlines():
                m = re.match(r"\*\*\* (?:Add|Update) File: (.+)$", line)
                if m or line.startswith("*** End Patch"):
                    if path and re.search(r"\.(md|markdown)$", path, re.I):
                        out.append((path, "\n".join(added)))
                    path, added = (m.group(1).strip() if m else None), []
                elif path and line.startswith("+"):
                    added.append(line[1:])
            if path and re.search(r"\.(md|markdown)$", path, re.I):
                out.append((path, "\n".join(added)))
            return out
        # a shell command that writes into a .md file (redirect, tee, Out-File, Set-Content, Add-Content)
        # 3.5.0: only a redirect whose target is a .md file counts ("2>&1", "->" or "a > b" in a test do not)
        # a quoted target may hold spaces ("C:/Users/First Last/.../notes.md")
        m = re.search(r"(?<![-=<>])>>?\s*(?:\"([^\"]+\.(?:md|markdown))\"|'([^']+\.(?:md|markdown))'"
                      r"|([^\s'\"<>|;&]+\.(?:md|markdown))\b)", cmd, re.I)
        if m:
            return [(next(g for g in m.groups() if g), cmd)]
        if re.search(r"\btee\b|Out-File|Set-Content|Add-Content", cmd, re.I):
            paths = MD_PATH.findall(cmd)
            return [(paths[0], cmd)] if paths else []
        return []
    args = (payload.get("toolCall") or {}).get("args") or {}
    values = list(strings(args))
    targets = [v.strip() for v in values if re.search(r"\.(md|markdown)$", v.strip(), re.I) and len(v) < 1000]
    if not targets:
        return []
    return [(targets[0], "\n".join(v for v in values if v.strip() not in targets))]


def secrets_answer(tool, payload):
    for path, text in md_writes(tool, payload):
        kind = find_secret(text)
        if kind:
            reason = ("Blocked by the zoho-command-center secrets guard: this write puts %s into %s. Never write "
                      "secrets into .md files: name where the value is kept instead (for example \"in wp-config.php\" "
                      "or \"in the password manager\")." % (kind, path))
            if tool == "codex":
                return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                               "permissionDecisionReason": reason}}
            return {"decision": "deny", "reason": reason}
    if tool != "antigravity":
        return None  # Codex: no output is "no decision", and its own permission settings apply
    # Antigravity needs a decision on every call: an empty answer counts as deny (learned 25 Nov 2026: every
    # write was blocked). Clean: allow inside the conversation's workspace, ask outside it or when unsure.
    targets = write_targets(payload)
    if not targets:
        return {"decision": "ask", "reason": "zcc secrets guard: no target path in this write, so the lead decides."}
    outside = [t for t in targets if not inside_workspace(t, payload)]
    if outside:
        return {"decision": "ask", "reason": "zcc secrets guard: this write goes outside the workspace (%s)."
                % outside[0]}
    return {"decision": "allow"}


def write_targets(payload):
    """The file paths an Antigravity write or edit names (keys with "path" or "file" in them)."""
    args = (payload.get("toolCall") or {}).get("args") or {}
    out = []
    if isinstance(args, dict):
        for key, value in args.items():
            if re.search(r"path|file", str(key), re.I):
                out += [v.strip() for v in strings(value) if v.strip()]
    return out


def inside_workspace(path, payload):
    roots = [d for d in (payload.get("workspacePaths") or []) if isinstance(d, str) and d]
    if not roots:
        return False
    base = payload.get("cwd") if isinstance(payload.get("cwd"), str) else roots[0]
    full = os.path.normcase(os.path.realpath(os.path.join(base, path)))
    for root in roots:
        r = os.path.normcase(os.path.realpath(root))
        if full == r or full.startswith(r.rstrip("\\/") + os.sep):
            return True
    return False


# ---------------------------------------------------------------- the evidence gate

REPORT = re.compile(r"^[\W_]*(DONE|PART DONE|READY FOR QA|QA 0|QA REPORT)\s*:\s*([A-Za-z0-9][\w.-]*)", re.M)
CHECKS_LINE = re.compile(r"^[\W_]*Checks?\s*:\s*(.+)$", re.M | re.I)
SECTION = re.compile(r"^##+\s+(.+?)\s*$", re.M)
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def last_message(tool, payload):
    if payload.get("last_assistant_message"):
        return payload["last_assistant_message"]
    if tool == "codex":
        return ""
    if tool == "claude":
        return claude_last_text(payload.get("transcript_path"))
    path = payload.get("transcriptPath")
    if not path or not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    for line in reversed(lines):
        try:
            step = json.loads(line)
        except ValueError:
            continue
        if isinstance(step, dict) and step.get("type") == "PLANNER_RESPONSE" and step.get("content"):
            return step["content"]
    return ""


def evidence(text):
    """{check name (lower): True when its section has a code block with a command and its output}."""
    found = {}
    heads = list(SECTION.finditer(text))
    for i, h in enumerate(heads):
        body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        ok = any(len([ln for ln in block.splitlines() if ln.strip()]) >= 2 for block in FENCE.findall(body))
        name = h.group(1).strip().strip("`*").lower()
        found[name] = found.get(name, False) or ok
    return found


def task_dir(payload, task_id):
    for base in workspace_dirs(payload):
        d = os.path.abspath(base)
        for _ in range(6):
            cand = os.path.join(d, "tasks", task_id)
            if os.path.isdir(cand):
                return cand
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    return None


def evidence_sources(folder):
    texts = []
    if folder:
        for rel in ("checks.md", os.path.join("qa", "checks.md")):
            p = os.path.join(folder, rel)
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as f:
                    texts.append(f.read())
        qa = os.path.join(folder, "qa")
        if os.path.isdir(qa):
            for name in sorted(os.listdir(qa)):
                if name.startswith("qa-") and name.endswith(".md"):
                    with open(os.path.join(qa, name), encoding="utf-8", errors="replace") as f:
                        texts.append(f.read())
    return texts


NOT_CHECKED = re.compile(r"\bnot checked\b|^(none|n/?a)$", re.I)
# Only a list, heading, bold or quote mark may stand before it (3.12.0 QA M3: a "Checks required:" quoted in a
# sentence is not the brief's list).
REQUIRED_LINE = re.compile(r"^[\s>*_#+\u2022-]*Checks required\s*:\s*(.+)$", re.M | re.I)


def split_names(text):
    return [n.strip().strip("`*.").strip() for n in re.split(r"[,;]", text) if n.strip().strip("`*.").strip()]


def required_checks(folder, kind):
    """The checks a task's brief (or, for a QA report, its QA brief) names in its "Checks required:" line."""
    if not folder:
        return []
    path = os.path.join(folder, "qa", "brief.md") if kind.startswith("QA") else os.path.join(folder, "brief.md")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    names = []
    for m in REQUIRED_LINE.finditer(text):
        names += [n for n in split_names(m.group(1)) if n.lower() not in {x.lower() for x in names}]
    return names


def gate_problem(tool, payload):
    """None when the stop may go ahead, else the reason to send the chat back."""
    # One push back per turn, so the gate can never loop. Antigravity's CLI leaves continuationActive false on the
    # second Stop of a turn (seen 25 Nov 2026), so its executionNum counts too.
    if payload.get("stop_hook_active") or payload.get("continuationActive") or (payload.get("executionNum") or 0) > 0:
        return None
    msg = last_message(tool, payload)
    m = REPORT.search(msg or "")
    if not m:
        return None
    kind, task_id = m.group(1), m.group(2)
    folder = task_dir(payload, task_id)
    where = os.path.join("tasks", task_id, "checks.md")
    cl = CHECKS_LINE.search(msg)
    if not cl:
        return ("Evidence gate (zoho-command-center): your %s for %s has no \"Checks:\" line. Name every check you ran "
                "in one line \"Checks: <check>, <check>\", with each one under \"## <check>\" in %s (a code block with "
                "the command and its output), then send the report again." % (kind, task_id, where))
    listed_all = split_names(cl.group(1))
    # A check reported as "not checked" is the honest answer hard rule 2 asks for: it is listed, it needs no output.
    names = [n for n in listed_all if not NOT_CHECKED.search(n)]
    required = required_checks(folder, kind)
    listed = {NOT_CHECKED.sub("", n).strip(" ():-").lower() for n in listed_all}
    left_out = [n for n in required if n.lower() not in listed]
    if left_out:
        brief = "tasks/%s/%sbrief.md" % (task_id, "qa/" if kind.startswith("QA") else "")
        return ("Evidence gate (zoho-command-center): your %s for %s leaves out checks that %s requires (its \"Checks "
                "required:\" line): %s. Run each one, put it under \"## <check>\" in %s with the command and its "
                "output, add it to your \"Checks:\" line, then send the report again; a check you could not run is "
                "named \"not checked\" with why." % (kind, task_id, brief, ", ".join(left_out), where))
    found = {}
    for text in evidence_sources(folder) + [msg]:
        for k, v in evidence(text).items():
            found[k] = found.get(k, False) or v
    missing = [n for n in names if not found.get(n.lower())]
    if not missing:
        return None
    return ("Evidence gate (zoho-command-center): your %s for %s names checks with no command output in %s: %s. Run "
            "each one now, paste the command and its output in a code block under \"## <check>\" there (long output: "
            "its result line, the failures and the log file's path), then send the report again. A check you did not "
            "run is reported as \"not checked\"." %
            (kind, task_id, where, ", ".join(missing)))


def gate_answer(tool, payload):
    # Every reason in one answer (3.12.0 QA M2): the chat is sent back once per turn, so a reason left out is lost.
    reasons = [r for r in (gate_problem(tool, payload), done_problem(tool, payload), idle_problem(tool, payload)) if r]
    reason = "\n\n".join(reasons) or None
    if reason is None:
        # Antigravity: any decision but "continue" lets the chat stop; say so explicitly (2.10.1).
        return {"decision": "stop"} if tool == "antigravity" else {}
    if tool == "codex":
        return {"decision": "block", "reason": reason}
    return {"decision": "continue", "reason": reason}


# ---------------------------------------------------------------- the idle gate (3.9.0, item 49)

# A wait ("waiting on/for[:] <target>") or a RUNNING stop line ("RUNNING, not stopped: <target>"); the target runs to the
# line's end, a ";" or a sentence end (a "." before a space), so file names like checks.py stay whole (3.9.0 QA F-2).
WAIT = re.compile(r"(?<!\bwas )(?<!\bwere )\bwait(?:ing)?\s+(?:on|for|till|until)\b\s*:?\s*((?:[^\n.;]|\.(?=\S)){0,160})", re.I)
RUNNING = re.compile(r"\bRUNNING\b[^:\n]{0,40}:\s*((?:[^\n.;]|\.(?=\S)){0,160})")
JOB = re.compile(r"\b(background|bg|shell|bash|command|cmd|script|process|job|run|build|output|wp-cli|npm|npx|"
                 r"composer|curl|seodiff|download|upload|deploy|export|import|log|server|watcher)\b"
                 r"|\b[\w-]+\.(?:py|sh|js|mjs|php|ps1)\b", re.I)
PERSON = re.compile(r"\b(lead|lead's|robin|robin's|client|client's|cxm|you|your|yours|user|team|designer|developer|"
                    r"manager|command center|reader|helper|subagents?|subagent's|agents?|sessions?|tab|chat|"
                    r"approval|go|ok|okay|answer|reply|review|decision|feedback|input|access|sign-?in|support|provider|"
                    r"registrar|nobody)\b", re.I)
# A target that names a subagent is never the chat's own shell job ("P3 background builder agent", QA P2-1).
SUBAGENT = re.compile(r"\b(sub-?agents?|agents?|readers?|helpers?|subagent's)\b", re.I)
STATE_LINE = re.compile(r"^\W*(?:waiting|running|parked|blocked|paused|stopped)\b", re.I)
# "Next:", "**Next**:", "Next step:", also inside a stop report ("<TYPE>: <ID> <why>. Next: <step> — waiting on <who>").
NEXT_AT = re.compile(r"\bnext(?:\s+step)?\**\s*:", re.I)
# Quoted text is never the turn's own wait (3.11.0, item 52: an explanation that quoted "waiting on" was blocked);
# code spans stay, they name the job (`python seodiff.py`).
QUOTED = re.compile(r"\"[^\"\n]*\"|\u201c[^\u201d\n]*\u201d")
# A wait's target ends at a dash, a closing parenthesis, a comma or an "or" (3.12.0, item 53: "Next: your call (wait
# for the data or build it now), then ... \u2014 waiting on Robin" was blocked for "build", the other choice).
TARGET_END = re.compile(r"\s*[\u2014\u2013),]|\s-{1,2}\s|\s+or\s+", re.I)


def own_job(target):
    """True when a wait's target is the chat's own job: a job word comes before any person word (3.9.0 QA F-1/F-2:
    "your go to run the deploy" is a person; "the background seodiff run in this tab" is a job)."""
    if SUBAGENT.search(target):
        return False
    job, person = JOB.search(target), PERSON.search(target)
    return bool(job) and (person is None or job.start() < person.start())


def stop_lines(msg):
    """The lines a stop is judged on, the turn's own (3.11.0, item 52): each line that starts with a state (WAITING,
    RUNNING, PAUSED ...), the text from the turn's last "Next:" on, and its last line (with no "Next:" at all,
    its last two lines); quoted text removed. A wait that the body only explains or quotes passes (two Command Center
    turns on 2026-12-19 were blocked for a quote in the body)."""
    lines = [QUOTED.sub('""', ln) for ln in msg.splitlines() if ln.strip()]
    if not lines:
        return []
    keep = [ln for ln in lines if STATE_LINE.match(ln)]
    nexts = [ln for ln in lines if NEXT_AT.search(ln)]
    if nexts:
        keep.append(nexts[-1][list(NEXT_AT.finditer(nexts[-1]))[-1].start():])
        keep += lines[-1:]
    else:
        keep += lines[-2:]
    return list(dict.fromkeys(keep))


def claude_last_text(path):
    """The text of the main chat's last answer in a Claude transcript."""
    if not path or not os.path.isfile(path):
        return ""
    text = ""
    for d in json_lines(path):
        m = d.get("message")
        if d.get("type") != "assistant" or d.get("isSidechain") or not isinstance(m, dict):
            continue
        parts = [c.get("text") or "" for c in m.get("content") or [] if isinstance(c, dict) and c.get("type") == "text"]
        if any(p.strip() for p in parts):
            text = "\n".join(parts)
    return text


def idle_problem(tool, payload):
    """None when the stop may go ahead; else why the chat must not end its turn waiting on its own job (item 49).

    A turn that ends "waiting on" a run, script, command or background job never wakes up when that job hangs, so the
    chat is sent back once to read the job's output itself. A person, a subagent or a session is a fair wait."""
    if payload.get("stop_hook_active") or payload.get("continuationActive") or (payload.get("executionNum") or 0) > 0:
        return None
    msg = last_message(tool, payload) or ""
    for line in stop_lines(msg):
        for m in list(WAIT.finditer(line)) + list(RUNNING.finditer(line)):
            target = TARGET_END.split(m.group(1).lstrip(" :\u2014\u2013-"), 1)[0]
            if own_job(target):
                return ("Idle gate (zoho-command-center, item 49): this turn ends waiting on \"%s\", your own job. "
                        "Nothing wakes this chat if it hangs. Read its output now (a long command runs in the "
                        "foreground with a time limit and `< /dev/null`) and stop it if it shows no new output for 2 "
                        "minutes. Do only what the go already covers; then end the turn with \"Waiting on\" naming a "
                        "person (RUNNING is only for your own subagents)." % target.strip())
    return None


def idle_answer(tool, payload):
    return stop_answer(tool, idle_problem(tool, payload))


def stop_answer(tool, reason):
    """A Stop hook's answer: send the chat back once (Antigravity: continue; Claude, Codex: block), or let it stop."""
    if reason is None:
        return {"decision": "stop"} if tool == "antigravity" else {}
    if tool == "antigravity":
        return {"decision": "continue", "reason": reason}
    return {"decision": "block", "reason": reason}


# ---------------------------------------------------------------- the done-gate (3.12.0, finding 17)

# A line that starts "DONE:" (a state mark, bold or a heading mark before it is fine); quoted ("> ", "\"") and fenced
# text never counts. PART DONE never matches.
DONE_AT = re.compile(r"^[\s#*_~\u2713\u2714\u2705\u2611\ufe0f]*DONE\s*:\s*(.*)$")
TOKEN = re.compile(r"[A-Za-z0-9][\w.-]*")
FAILS_SHOWN = 8


def done_line(text):
    """The rest of the message's first "DONE:" line, or None."""
    for ln in FENCE.sub("", text or "").splitlines():
        m = DONE_AT.match(ln)
        if m:
            return m.group(1)
    return None


def report_says_done(folder):
    """True when report.md's first line under its heading starts "DONE:"."""
    path = os.path.join(folder, "report.md")
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            if ln.strip() and not ln.lstrip().startswith("#"):
                return bool(DONE_AT.match(ln.rstrip("\n")))
    return False


def load_checks():
    """checks.py, one source: the installed copy beside this file (zcc_checks.py), else the skill's own (plugin, repo)."""
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, "zcc_checks.py"),
                 os.path.join(here, "..", "..", "skills", "zoho-command-center", "scripts", "checks.py")):
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location("zcc_checks", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    return None


def done_problem(tool, payload):
    """None when the stop may go ahead; else why a DONE must go back (finding 17). Only a turn that reports "DONE:
    <TASK-ID>" while tasks/<TASK-ID>/report.md says DONE is judged: checks.py's FAIL lines (an open Fail, missing
    evidence, a "Checks required:" check with no line) send it back once; its warnings never do."""
    if payload.get("stop_hook_active") or payload.get("continuationActive") or (payload.get("executionNum") or 0) > 0:
        return None
    line = done_line(last_message(tool, payload))
    if line is None:
        return None
    task_id = folder = None
    for token in TOKEN.findall(line)[:6]:
        folder = task_dir(payload, token)
        if folder:
            task_id = token
            break
    if not folder or not report_says_done(folder):
        return None
    checks = load_checks()
    if checks is None:
        return None
    if os.path.isfile(os.path.join(folder, "checks.md")):
        problems = checks.check(folder)[0]  # an empty checks.md blocks only through the brief's required checks
    else:
        required = checks.required(folder)
        problems = ["no checks.md, but brief.md \"Checks required:\" names: %s" % ", ".join(required)] if required else []
    if not problems:
        return None
    shown = problems[:FAILS_SHOWN] + (["... and %d more" % (len(problems) - FAILS_SHOWN)]
                                      if len(problems) > FAILS_SHOWN else [])
    return ("Done-gate (zoho-command-center, finding 17): report.md for %s says DONE, but checks.py fails:\n%s\n"
            "Fix each one (a Fail: fix it, then run that check again with `checks.py run`; a check you could not run: "
            "\"not checked\" with why), run `python checks.py tasks/%s` until it says OK, then send the DONE again. A "
            "check that stays Fail is reported as PART DONE or BLOCKED, never DONE." %
            (task_id, "\n".join("- " + p for p in shown), task_id))


def done_answer(tool, payload):
    return stop_answer(tool, done_problem(tool, payload))


# ---------------------------------------------------------------- the context watch (3.7.0; 240k/320k in 3.11.0)

DEFAULT_WINDOW = 400000  # the skill's window, the max and the default (context-watch.md > The window; 3.11.0)
TAIL_BYTES = 8 * 1024 * 1024  # only the transcript's end is read


def tail_lines(path):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - TAIL_BYTES))
        data = f.read()
    lines = data.decode("utf-8", errors="replace").splitlines()
    return lines[1:] if size > TAIL_BYTES else lines


def json_lines(path):
    for line in tail_lines(path):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict):
            yield d


def claude_context(path):
    """(context tokens, model) from the last main-chain answer, as Claude counts them; None after a compact."""
    found = None
    for d in json_lines(path):
        if d.get("type") == "system" and d.get("subtype") == "compact_boundary":
            found = None
            continue
        m = d.get("message")
        if d.get("type") != "assistant" or d.get("isSidechain") or not isinstance(m, dict):
            continue
        u = m.get("usage") or {}
        tokens = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens",
                                              "cache_creation_input_tokens"))
        if tokens and m.get("model") != "<synthetic>":
            found = (tokens, m.get("model"))
    return found


def claude_window(model):
    """The auto-compact window the lead set for this model (settings.json modelSettings); "auto" or not set: 400k (3.13.0:
    a smaller guess gave the one stop line far too early, and none at 320k)."""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    try:
        with open(os.path.join(home, "settings.json"), encoding="utf-8") as f:
            per_model = (json.load(f).get("modelSettings") or {}).get(model) or {}
        return int(per_model.get("autoCompactWindow") or DEFAULT_WINDOW)
    except (OSError, ValueError, TypeError, AttributeError):
        return DEFAULT_WINDOW


def codex_context(path):
    """(context tokens, window) from the rollout's last token_count event."""
    found = None
    for d in json_lines(path):
        p = d.get("payload") if isinstance(d.get("payload"), dict) else {}
        info = p.get("info") if p.get("type") == "token_count" else None
        if isinstance(info, dict) and info.get("last_token_usage"):
            found = (info["last_token_usage"].get("input_tokens") or 0,
                     info.get("model_context_window") or DEFAULT_WINDOW)
    return found


HEADS_UP, CHECKPOINT = 0.6, 0.8  # 3.11.0 (item 52): 60% and 80% of the window, capped at 400k (240k and 320k)
REPEAT = 20000  # 3.13.0: past the stop, its line comes again every 20k until the chat clears


def context_tokens(tool, payload):
    """(context tokens, window) of the main chat, or None."""
    path = payload.get("transcript_path")
    if not path or not os.path.isfile(path):
        return None
    if tool == "codex":
        found = codex_context(path)
        return found if found and found[0] else None
    found = claude_context(path)
    return (found[0], claude_window(found[1])) if found else None


def context_percent(tool, payload):
    found = context_tokens(tool, payload)
    return int(100 * found[0] / found[1]) if found else None


def thresholds(window):
    """Heads-up and checkpoint in tokens: 60% and 80% of the window, a window over 400k counted as 400k."""
    window = min(window or DEFAULT_WINDOW, DEFAULT_WINDOW)
    return int(HEADS_UP * window), int(CHECKPOINT * window)


def state_file(payload):
    folder = os.environ.get("ZCC_STATE_DIR") or os.path.join(tempfile.gettempdir(), "zcc-context")
    os.makedirs(folder, exist_ok=True)
    name = re.sub(r"[^\w.-]", "_", str(payload.get("session_id") or "unknown"))
    return os.path.join(folder, name + ".json")


def context_message(tokens, level, event, tool="claude", stop_at=int(CHECKPOINT * DEFAULT_WINDOW)):
    k, at = "%dk" % (tokens // 1000), "%dk" % (stop_at // 1000)
    if level == 1:
        shown = "Context %s (zcc context watch): this chat checkpoints and clears past %s." % (k, at)
        told = ("zcc context watch: this chat's context is %s. The lead already saw the heads-up line, so do not "
                "repeat it; keep working. While work remains, offer the clear with the next answer the lead gives anyway "
                "(context-watch.md, 240k); past %s checkpoint at the next safe point." % (k, at))
        if tool == "codex":  # Codex may not show systemMessage to the lead [unverified]: the chat says it
            told = ("zcc context watch: this chat's context is %s. Give the lead the one heads-up line, \"Context %s: "
                    "I checkpoint and clear past %s.\", then keep working." % (k, k, at))
    else:
        shown = "\u26a0 Context %s (zcc context watch): this chat stops at the next safe point, checkpoints and clears." % k
        told = ("zcc context watch: this chat's context is %s (past %s). Stop at the next safe point (no half-done "
                "edit, upload or deploy; your subagents finished), write the checkpoint and clear before any new work: "
                "a task tab follows context-watch.md (checkpoint, then clear in this same tab); Command Center follows "
                "cc-core.md, Full at 320k." % (k, at))
    return {"systemMessage": shown, "hookSpecificOutput": {"hookEventName": event, "additionalContext": told}}


def context_answer(tool, payload):
    """240k: one line, once; 320k: checkpoint and clear, again every REPEAT (60% and 80% of a smaller window)."""
    if payload.get("agent_id"):
        return None  # a subagent's tool call: the parent chat gets the line
    found = context_tokens(tool, payload)
    if found is None:
        return None
    tokens, window = found
    heads_up, stop_at = thresholds(window)
    event = payload.get("hook_event_name") or "PostToolUse"
    path = state_file(payload)
    try:
        with open(path, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    level, said_at = state.get("level") or 0, state.get("at") or 0
    if level > 2 or tokens < heads_up:  # level > 2: an old state file; below the heads-up: re-armed
        level = 0
    level = min(level, 1) if tokens < stop_at else level  # back under the stop: it speaks again at the next crossing
    target = 2 if tokens >= stop_at else 1 if tokens >= heads_up else 0
    again = target == level == 2 and tokens >= said_at + REPEAT
    answer = context_message(tokens, target, event, tool, stop_at) if target > level or again else None
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"level": max(level, target), "at": tokens if answer else said_at}, f)
    return answer


def log_error(where):
    """A failing hook says nothing in the chat; it leaves one line here instead."""
    try:
        folder = os.environ.get("ZCC_STATE_DIR") or os.path.join(tempfile.gettempdir(), "zcc-context")
        os.makedirs(folder, exist_ok=True)
        import traceback
        with open(os.path.join(folder, "errors.log"), "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (where, traceback.format_exc().strip().splitlines()[-1]))
    except OSError:
        pass


# ---------------------------------------------------------------- runner


ON_ERROR = {  # what Antigravity gets when a hook itself fails: never a silent deny, never a block
    "secrets": {"decision": "ask", "reason": "zcc secrets guard error: the lead decides this write."},
    "gate": {"decision": "stop"},
    "session": {"injectSteps": []},
    "context": None,
}


def log_line(argv, tool, answer):
    """With --log <file> (smoke tests), append what the hook answered."""
    if "--log" in argv and argv.index("--log") + 1 < len(argv):
        with open(argv[argv.index("--log") + 1], "a", encoding="utf-8") as f:
            f.write("%s\t%s\n" % (tool, json.dumps(answer)))


def run(answer_fn, tool=None, kind="secrets"):
    tool = tool or tool_arg()
    try:
        answer = answer_fn(tool, read_payload())
    except Exception:  # never break or silently block the session on the hook's own error
        if kind == "context":
            log_error(tool)
        answer = ON_ERROR[kind] if tool == "antigravity" else ({} if kind == "gate" else None)
    emit(answer)
    try:
        log_line(sys.argv[1:], tool, answer)
    except OSError:
        pass
