"""Shared code for the zoho-command-center hooks (zcc-managed: zoho-command-center setup).

Each hook script runs as `python <script> --tool antigravity|codex`, reads the event as JSON on stdin and prints the
answer in that tool's format. Any error inside a hook means "no decision": a hook must never break the session.
"""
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
    raw = sys.stdin.read()
    try:
        data = json.loads(raw or "{}")
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def emit(obj):
    if obj is not None:
        print(json.dumps(obj, ensure_ascii=False))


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
    if tool == "codex":
        return payload.get("last_assistant_message") or ""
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
REQUIRED_LINE = re.compile(r"^[\W_]*Checks required\s*:\s*(.+)$", re.M | re.I)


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
    reason = gate_problem(tool, payload)
    if reason is None:
        # Antigravity: any decision but "continue" lets the chat stop; say so explicitly (2.10.1).
        return {"decision": "stop"} if tool == "antigravity" else {}
    if tool == "codex":
        return {"decision": "block", "reason": reason}
    return {"decision": "continue", "reason": reason}


# ---------------------------------------------------------------- the context watch (3.7.0)

DEFAULT_WINDOW = 400000  # the skill's default auto-compact window (context-watch.md > The window)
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
    """The auto-compact window the lead set for this model (settings.json modelSettings), else the default."""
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


def context_percent(tool, payload):
    path = payload.get("transcript_path")
    if not path or not os.path.isfile(path):
        return None
    if tool == "codex":
        found = codex_context(path)
        return int(100 * found[0] / found[1]) if found and found[0] else None
    found = claude_context(path)
    return int(100 * found[0] / claude_window(found[1])) if found else None


def state_file(payload):
    folder = os.environ.get("ZCC_STATE_DIR") or os.path.join(tempfile.gettempdir(), "zcc-context")
    os.makedirs(folder, exist_ok=True)
    name = re.sub(r"[^\w.-]", "_", str(payload.get("session_id") or "unknown"))
    return os.path.join(folder, name + ".json")


def context_message(pct, level, event, tool="claude"):
    if level == 60:
        shown = "Context %d%% (zcc context watch): this chat stops and saves at 80%%." % pct
        told = ("zcc context watch: this chat's context is %d%%. The lead already saw the 60%% heads-up line, so "
                "do not repeat it; keep working." % pct)
        if tool == "codex":  # Codex may not show systemMessage to the lead [unverified]: the chat says it
            told = ("zcc context watch: this chat's context is %d%%. Give the lead the one heads-up line, \"Context "
                    "%d%%: I stop and save at 80%%.\", then keep working." % (pct, pct))
    else:
        shown = "\u26a0 Context %d%% (zcc context watch): this chat stops at the next safe point and saves." % pct
        told = ("zcc context watch: this chat's context is %d%%. Stop at the next safe point (no half-done edit, "
                "upload or deploy; your subagents finished) and save before any new work: a task tab follows "
                "context-watch.md (checkpoint, then One task, one tab); Command Center follows command-center.md, "
                "Full at 80%%." % pct)
    return {"systemMessage": shown, "hookSpecificOutput": {"hookEventName": event, "additionalContext": told}}


def context_answer(tool, payload):
    """60%: one line, once; 80% (70% after 10 points in one turn): stop and save, once; re-armed below 60%."""
    if payload.get("agent_id"):
        return None  # a subagent's tool call: the parent chat gets the line
    pct = context_percent(tool, payload)
    if pct is None:
        return None
    event = payload.get("hook_event_name") or "PostToolUse"
    path = state_file(payload)
    try:
        with open(path, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    level, turn = state.get("level") or 0, state.get("turn")
    if pct < 60:
        level = 0
    target = 80 if pct >= 80 or (pct >= 70 and turn is not None and pct - turn >= 10) else 60 if pct >= 60 else 0
    answer = context_message(pct, target, event, tool) if target > level else None
    level = max(level, target)
    if event == "UserPromptSubmit" or turn is None:
        turn = pct
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"level": level, "turn": turn}, f)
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
