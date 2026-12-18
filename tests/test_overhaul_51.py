"""3.9.0 (SKILLS-OVERHAUL-51, items 51 + 49): the lean rules block, the idle gate, the 150k/200k context watch,
checks.py run/add, task_times.py, budget.py and the docs that carry them."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from zcc_testlib import CC_FILES, HOOKS, REPO, WORKER_FILES, flat_all, hook, load, load_module, run_main, save

SKILL = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL, "references")
SCRIPTS = os.path.join(SKILL, "scripts")
# The lean rules block is the same in zoho, cwp, figma and landing; this hash pins it in every repo.
LEAN_SHA = "6de0a37e946ac6c76f5cea32a5d8a8bcaa1a8f403de9eb813bfd6160305b7e17"
BLOCK = re.compile(r"<!-- lean-rules:start.*?<!-- lean-rules:end -->", re.S)


def flat(path):
    return " ".join(re.sub(r"[`*]", "", load(path)).split())


def py(script, *args, cwd=None, env=None):
    out = subprocess.run([sys.executable, os.path.join(SCRIPTS, script)] + list(args), capture_output=True,
                         text=True, timeout=60, cwd=cwd, env=env, stdin=subprocess.DEVNULL)
    return out.returncode, out.stdout + out.stderr


class LeanBlockTest(unittest.TestCase):
    def test_block_is_the_pinned_one(self):
        m = BLOCK.search(load(os.path.join(SKILL, "SKILL.md")).replace("\r\n", "\n"))
        self.assertIsNotNone(m, "SKILL.md carries the lean rules block")
        self.assertEqual(hashlib.sha256(m.group(0).encode("utf-8")).hexdigest(), LEAN_SHA)

    def test_nine_rules(self):
        m = BLOCK.search(load(os.path.join(SKILL, "SKILL.md")))
        self.assertEqual(len(re.findall(r"^\d\. ", m.group(0), re.M)), 9)


WAIT_JOB = "Part 1 built.\nNext: merge the diff — waiting on the background seodiff run"
WAIT_PERSON = "PLAN READY: T1.\nNext: the go — waiting on Robin"
WAIT_SUBAGENT = ("RUNNING: the fresh reader subagent is checking T1.\nNext: QA report — waiting on nobody (running): "
                 "the reader subagent reports back")


class IdleGateTest(unittest.TestCase):
    def claude(self, msg, **extra):
        return hook("zcc_idle_gate.py", "claude", dict({"hook_event_name": "Stop", "stop_hook_active": False,
                                                        "last_assistant_message": msg}, **extra))

    def blocked(self, answer):
        return bool(answer) and answer.get("decision") in ("block", "continue")

    def test_waiting_on_own_job_is_sent_back(self):
        a = self.claude(WAIT_JOB)
        self.assertEqual(a["decision"], "block")
        self.assertIn("item 49", a["reason"])

    def test_other_job_phrasings(self):
        for msg in ("Next: read the log — waiting for the wp-cli command to finish",
                    "I'll wait for the background build to end.",
                    "Next: QA — waiting on the script output"):
            self.assertTrue(self.blocked(self.claude(msg)), msg)

    def test_a_person_or_a_subagent_passes(self):
        for msg in (WAIT_PERSON, WAIT_SUBAGENT, "Next: post — waiting on Robin's OK on the draft",
                    "Next: DNS — waiting on the client", "DONE: T1 site built.\nNext: nothing — waiting on nobody"):
            self.assertFalse(self.blocked(self.claude(msg)), msg)

    def test_qa_f1_person_words_and_body_text_pass(self):
        # 3.9.0 QA F-1: "your go", an OK, access and a past-tense wait in the body are not the chat's own job
        for msg in ("WAITING on your go to run the deploy", "Next: build — waiting for your OK on the build plan",
                    "PAUSED: waiting on WP admin access to run the import",
                    "The build was waiting for the output of the previous command, so I fixed the pipe.\n\n"
                    "a\nb\nc\nDone: the pipe is fixed."):
            self.assertFalse(self.blocked(self.claude(msg)), msg)

    def test_qa_f2_running_and_other_phrasings_are_caught(self):
        # 3.9.0 QA F-2: RUNNING on a shell job, "in this tab", a file name and "waiting on:" are the item-49 hang
        for msg in ("RUNNING, not stopped: seodiff run, started 14:02",
                    "Next: QA — waiting on the background seodiff run in this tab",
                    "Next: QA — waiting on checks.py to finish", "Waiting on: the background job"):
            self.assertTrue(self.blocked(self.claude(msg)), msg)
        self.assertFalse(self.blocked(self.claude("RUNNING, not stopped: 2 subagents (P1 and P2 builders)")))

    def test_qa_p2_subagents_support_and_until(self):
        # 3.9.0 QA pass 2: a subagent named after a job word passes; hosting support is a person; "until" is a wait
        for msg in ("RUNNING, not stopped: P3 background builder agent, started 14:02",
                    "RUNNING, not stopped: the build subagent", "Next: fix — waiting on the QA run 2 subagent",
                    "BLOCKED: waiting on the hosting support to restore the server"):
            self.assertFalse(self.blocked(self.claude(msg)), msg)
        self.assertTrue(self.blocked(self.claude("Next: import — waiting until the export finishes")))

    def test_qa_f1_bounce_never_says_finish_the_step(self):
        a = self.claude(WAIT_JOB)
        self.assertNotIn("finish the step", a["reason"])
        self.assertIn("only what the go already covers", a["reason"])

    def test_once_per_stop(self):
        self.assertFalse(self.blocked(self.claude(WAIT_JOB, stop_hook_active=True)))

    def test_fails_open(self):
        self.assertFalse(self.blocked(hook("zcc_idle_gate.py", "claude", "not json{")))
        self.assertFalse(self.blocked(hook("zcc_idle_gate.py", "claude", {"transcript_path": "/no/such/file"})))

    def test_reads_the_claude_transcript(self):
        with tempfile.TemporaryDirectory() as d:
            t = os.path.join(d, "t.jsonl")
            rows = [{"type": "user", "message": {"role": "user", "content": "go"}},
                    {"type": "assistant", "message": {"content": [{"type": "text", "text": WAIT_JOB}]}}]
            save(t, "\n".join(json.dumps(r) for r in rows) + "\n")
            a = hook("zcc_idle_gate.py", "claude", {"hook_event_name": "Stop", "transcript_path": t})
            self.assertEqual(a["decision"], "block")

    def test_codex_and_antigravity_gates_carry_the_same_check(self):
        a = hook("zcc_evidence_gate.py", "codex", {"hook_event_name": "Stop", "last_assistant_message": WAIT_JOB})
        self.assertEqual(a["decision"], "block")
        self.assertIn("item 49", a["reason"])
        with tempfile.TemporaryDirectory() as d:
            t = os.path.join(d, "t.jsonl")
            save(t, json.dumps({"type": "PLANNER_RESPONSE", "content": WAIT_JOB}) + "\n")
            a = hook("zcc_evidence_gate.py", "antigravity", {"transcriptPath": t})
            self.assertEqual(a["decision"], "continue")
        self.assertEqual(hook("zcc_evidence_gate.py", "codex", {"last_assistant_message": WAIT_PERSON}), {})

    def test_claude_installer_adds_the_stop_hook(self):
        home = tempfile.mkdtemp()
        try:
            mod = load_module("claude_install51", os.path.join("claude", "install.py"))
            code, _ = run_main(mod, ["--claude-home", home, "--python", "python"])
            self.assertEqual(code, 0)
            hooks = json.loads(load(os.path.join(home, "settings.json")))["hooks"]
            self.assertTrue(any("zcc_idle_gate.py" in h["command"] for g in hooks["Stop"] for h in g["hooks"]))
            self.assertTrue(os.path.isfile(os.path.join(home, "hooks", "zcc", "zcc_idle_gate.py")))
            code, _ = run_main(mod, ["--claude-home", home, "--uninstall"])
            self.assertNotIn("hooks", json.loads(load(os.path.join(home, "settings.json"))))
        finally:
            shutil.rmtree(home, ignore_errors=True)

    def test_plugin_hooks_json_has_the_stop_hook(self):
        data = json.loads(load(os.path.join(REPO, "hooks", "hooks.json")))
        cmd = data["hooks"]["Stop"][0]["hooks"][0]["command"]
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/hooks/zcc_idle_gate.py", cmd)


def claude_line(tokens, sidechain=False, model="claude-opus-5-5"):
    u = {"input_tokens": 10, "cache_read_input_tokens": tokens - 110, "cache_creation_input_tokens": 100}
    return {"type": "assistant", "isSidechain": sidechain, "message": {"model": model, "usage": u}}


def codex_line(tokens, window=400000):
    return {"type": "event_msg", "payload": {"type": "token_count", "info": {
        "last_token_usage": {"input_tokens": tokens}, "model_context_window": window}}}


class Ctx:
    def __init__(self, window=None):
        self.dir = tempfile.mkdtemp()
        self.t = os.path.join(self.dir, "t.jsonl")
        self.claude = os.path.join(self.dir, "claude")
        os.makedirs(self.claude)
        if window:
            save(os.path.join(self.claude, "settings.json"),
                 json.dumps({"modelSettings": {"claude-opus-5-5": {"autoCompactWindow": window}}}))
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=self.claude, ZCC_STATE_DIR=os.path.join(self.dir, "state"))

    def write(self, *lines):
        save(self.t, "".join(json.dumps(x) + "\n" for x in lines))

    def run(self, tool="claude", event="PostToolUse", **extra):
        payload = dict({"session_id": "s1", "transcript_path": self.t, "hook_event_name": event}, **extra)
        out = subprocess.run([sys.executable, os.path.join(HOOKS, "zcc_context_watch.py"), "--tool", tool],
                             input=json.dumps(payload), capture_output=True, text=True, timeout=30, env=self.env)
        return json.loads(out.stdout) if out.stdout.strip() else None

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def said(a):
    return a["systemMessage"] + " " + a["hookSpecificOutput"]["additionalContext"]


class ContextAt150And200Test(unittest.TestCase):
    def setUp(self):
        self.e = Ctx()

    def tearDown(self):
        self.e.close()

    def test_silent_under_150k(self):
        self.e.write(claude_line(149000))
        self.assertIsNone(self.e.run())

    def test_150k_once_then_200k_once(self):
        self.e.write(claude_line(152000))
        a = self.e.run()
        self.assertIn("152k", a["systemMessage"])
        self.assertIn("200k", said(a))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(205000))
        a = self.e.run(event="UserPromptSubmit")
        self.assertIn("205k", a["systemMessage"])
        self.assertIn("safe point", said(a))
        self.assertIn("checkpoint", said(a))
        self.assertIsNone(self.e.run())

    def test_absolute_in_a_big_window(self):
        w = Ctx(window=1000000)
        try:
            w.write(claude_line(210000))
            self.assertIn("safe point", said(w.run()))
        finally:
            w.close()

    def test_small_window_keeps_its_percent(self):
        w = Ctx(window=200000)
        try:
            w.write(claude_line(125000))  # 62% of 200k: the heads-up comes before 150k
            self.assertIn("125k", w.run()["systemMessage"])
            w.write(claude_line(165000))  # 82%
            self.assertIn("safe point", said(w.run()))
        finally:
            w.close()

    def test_rearms_after_a_clear(self):
        self.e.write(claude_line(205000))
        self.assertIn("safe point", said(self.e.run()))
        self.e.write(claude_line(205000), {"type": "system", "subtype": "compact_boundary"}, claude_line(90000))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(160000))
        self.assertIn("160k", self.e.run()["systemMessage"])

    def test_subagent_calls_are_ignored(self):
        self.e.write(claude_line(100000), claude_line(380000, sidechain=True))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(380000))
        self.assertIsNone(self.e.run(agent_id="a1"))

    def test_codex(self):
        self.e.write(codex_line(205000, 475000))
        self.assertIn("safe point", said(self.e.run(tool="codex")))
        c = Ctx()
        try:
            c.write(codex_line(155000, 475000))
            self.assertIn("Give the lead the one heads-up line", c.run(tool="codex")["hookSpecificOutput"]
                          ["additionalContext"])
        finally:
            c.close()


class ChecksRunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.task = os.path.join(self.tmp, "tasks", "ABC1-T8")
        os.makedirs(self.task)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def checks(self):
        return load(os.path.join(self.task, "checks.md"))

    def test_run_writes_a_pass_line_and_its_section(self):
        code, out = py("checks.py", "run", self.task, "home 200", "--", sys.executable, "-c",
                       "print('HTTP/1.1 200 OK')")
        self.assertEqual(code, 0, out)
        text = self.checks()
        self.assertIn("Pass | home 200 | ## home 200", text)
        self.assertRegex(text, r"## home 200\n```\n\$ .*python.*\nHTTP/1.1 200 OK\n```")
        self.assertEqual(py("checks.py", self.task)[0], 0)

    def test_qa_f3_time_limit_stops_a_string_command(self):
        # 3.9.0 QA F-3: one string runs under a shell; the limit must stop the shell's child too
        exe = sys.executable.replace("\\", "/")
        start = time.time()
        code, out = py("checks.py", "run", self.task, "hang", "--timeout", "3", "--",
                       '"%s" -c "import time; time.sleep(25)"' % exe)
        self.assertLess(time.time() - start, 20, out)
        self.assertEqual(code, 1, out)
        self.assertIn("[stopped after 3 s: time limit]", self.checks())

    def test_qa_f4_output_heading_inside_a_fence_survives_a_rerun(self):
        # 3.9.0 QA F-4: "## main...origin/main" (git status -sb) inside the output is not a section
        args = ["--", sys.executable, "-c", "print('## main...origin/main'); print('M a.txt')"]
        py("checks.py", "run", self.task, "git state", *args)
        py("checks.py", "run", self.task, "home 200", "--", sys.executable, "-c", "print('200'); print('ok')")
        py("checks.py", "run", self.task, "git state", *args)
        text = self.checks()
        self.assertEqual(text.splitlines().count("## main...origin/main"), 1, text)
        self.assertEqual(text.count("```"), 4, text)
        self.assertEqual(py("checks.py", self.task)[0], 0, text)

    def test_a_failing_command_is_a_fail_and_a_rerun_replaces_it(self):
        code, _ = py("checks.py", "run", self.task, "form sends", "--", sys.executable, "-c",
                     "import sys; print('sent: 0'); sys.exit(3)")
        self.assertEqual(code, 1)
        self.assertIn("Fail | form sends | ## form sends", self.checks())
        code, _ = py("checks.py", "run", self.task, "form sends", "--", sys.executable, "-c", "print('sent: 1')")
        self.assertEqual(code, 0)
        text = self.checks()
        self.assertEqual(text.count("## form sends\n```"), 1)
        self.assertNotIn("Fail |", text)
        self.assertNotIn("sent: 0", text)

    def test_long_output_goes_to_a_log(self):
        code, _ = py("checks.py", "run", self.task, "links 200", "--", sys.executable, "-c",
                     "[print('200 /page-%d' % i) for i in range(120)]")
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(os.path.join(self.task, "logs", "links-200.log")))
        text = self.checks()
        self.assertIn("full output: logs/links-200.log", text)
        self.assertLess(len(text.splitlines()), 50)

    def test_add_a_visual_or_not_checked_line(self):
        shot = os.path.join(self.task, "home-1440.png")
        save(shot, "png")
        self.assertEqual(py("checks.py", "add", self.task, "look 1440", "Pass", "home-1440.png")[0], 0)
        self.assertEqual(py("checks.py", "add", self.task, "live form", "not checked", "no staging access")[0], 0)
        text = self.checks()
        self.assertIn("Pass | look 1440 | home-1440.png", text)
        self.assertIn("not checked | live form | no staging access", text)

    def test_long_list_warns_for_s_and_m(self):
        save(os.path.join(self.task, "brief.md"), "Task: ABC1-T8. Size M.\n")
        for i in range(32):
            py("checks.py", "add", self.task, "line %d" % i, "not checked", "planted")
        self.assertIn("over 30", py("checks.py", self.task)[1])


def transcript(path, start_h, minutes, tokens, sub=None):
    rows = []
    for i in range(minutes + 1):
        h, m = divmod(start_h * 60 + i, 60)
        rows.append({"type": "assistant", "timestamp": "2026-12-18T%02d:%02d:00.000Z" % (h, m),
                     "message": {"id": "msg_%s_%d" % (os.path.basename(path)[:4], i),
                                 "usage": {"input_tokens": 1, "cache_read_input_tokens": tokens,
                                           "cache_creation_input_tokens": 0, "output_tokens": 10}}})
    save(path, "".join(json.dumps(r) + "\n" for r in rows))


class TaskTimesTest(unittest.TestCase):
    def test_minutes_and_tokens_per_part(self):
        with tempfile.TemporaryDirectory() as d:
            main = os.path.join(d, "aaaa1111.jsonl")
            transcript(main, 7, 60, 100000)  # 07:00-08:00 UTC = 11:00-12:00 at +4
            transcript(os.path.join(d, "aaaa1111", "subagents", "agent-q.jsonl"), 7, 20, 50000)
            code, out = py("task_times.py", main, "--tz", "+4", "--part", "build=11:00", "--part", "qa=11:30")
            self.assertEqual(code, 0, out)
            self.assertRegex(out, r"build\s*\|\s*11:00\s*\|\s*11:30\s*\|\s*30\b")
            self.assertRegex(out, r"qa\s*\|\s*11:30\s*\|\s*12:00\s*\|\s*30\b")
            self.assertIn("subagents", out)


class BudgetTest(unittest.TestCase):
    def test_each_task_against_its_type(self):
        with tempfile.TemporaryDirectory() as d:
            csv_path = os.path.join(d, "tasks.csv")
            save(csv_path, "project,task,chats,active_min,calls,cr_M,titles\n"
                           "a,AB-T1,1,20,40,12.0,AB-T1 blog content page\n"
                           "b,CD-T2,2,420,900,400.0,CD-T2 WordPress Conversion\n")
            code, out = py("budget.py", "--csv", csv_path)
            self.assertEqual(code, 0, out)
            self.assertRegex(out, r"AB-T1 .*content.*OK")
            self.assertRegex(out, r"CD-T2 .*conversion.*OVER")


class DocsTest(unittest.TestCase):
    def test_qa_scope_and_reader_by_risk(self):
        qa = flat(os.path.join(REF, "qa-chat.md"))
        for phrase in ("scope is the task's change", "one pass", "second reader only for a blocker or major",
                       "paperwork is never a finding"):
            self.assertIn(phrase, qa)

    def test_reader_table_by_type(self):
        size = flat(os.path.join(REF, "task-size.md"))
        rows = {m.group(1).strip().lower(): m.group(2).strip().lower()
                for m in re.finditer(r"\| ([^|]+) \| (none[^|]*|1 [^|]*|one [^|]*) \|", load(
                    os.path.join(REF, "task-size.md")))}
        self.assertTrue(rows["content s"].startswith("none"))
        self.assertTrue(rows["verbatim page on an existing template"].startswith("none"))
        self.assertTrue(rows["follow-on page from a proven kit"].startswith("none"))
        self.assertIn("at the end", rows["conversion (15 templates or fewer)"])
        self.assertIn("Budget", size)

    def test_item_49_and_waiting_on_a_person(self):
        talk = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("Never end a turn on your own shell job", talk)
        self.assertIn("RUNNING is only for your own subagents", talk)
        for tool in ("claude.md", "codex.md"):
            t = flat(os.path.join(REF, "tool-map", tool))
            self.assertIn("< /dev/null", t)
            self.assertIn("time limit", t)

    def test_no_unrelated_findings_list(self):
        rules = flat(os.path.join(REPO, "shared", "hard-rules.md"))
        self.assertIn("unrelated minor findings are not reported", rules)
        self.assertIn("A fresh reader only for risk", rules)
        talk = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("unrelated minor findings are not reported", talk)

    def test_ask_once_backups_close_out_and_command_center(self):
        self.assertIn("Ask once, at the start", flat(os.path.join(REF, "brief.md")))
        self.assertIn("scoped to the change", flat(os.path.join(REF, "safety.md")))
        self.assertIn("One batch", flat(os.path.join(REF, "close-out.md")))
        cc = flat_all(CC_FILES)
        for phrase in ("clears itself after each intake", "one board call per state change",
                       "no root handoff write per task", "skill updates wait"):
            self.assertIn(phrase, cc)
        self.assertIn("200k", flat(os.path.join(REF, "context-watch.md")))


if __name__ == "__main__":
    unittest.main()
