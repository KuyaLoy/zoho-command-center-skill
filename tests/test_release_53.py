"""3.12.0 (SKILLS-RELEASE-53, item 53): the done-gate (finding 17: a DONE whose task fails checks.py is sent back once,
in Claude, Codex and Antigravity) and the idle gate's third false positive (an aside in parentheses, a dash)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_release_52 import QUOTE_1, QUOTE_2
from zcc_testlib import HOOKS, REPO, hook, load, load_module, run_main, save

TASK = "T53-1"
SECTION_A = "## lint clean\n\n```\n$ python a.py\nall 3 pass\n```\n"
SECTION_B = "## suite green\n\n```\n$ python b.py\n1 error\n```\n"
CLEAN = "Pass | lint clean | ## lint clean\nPass | suite green | ## suite green\n\n" + SECTION_A + SECTION_B
WITH_FAIL = "Pass | lint clean | ## lint clean\nFail | suite green | ## suite green\n\n" + SECTION_A + SECTION_B
DONE_MSG = "\u2713 DONE: %s built and released.\nChecks: lint clean, suite green\nNext: nothing \u2014 waiting on Robin" % TASK
SAMPLE_3 = ("Finding 17 is ready to plan.\n\n"
            "Next: your call on finding 17 (wait for the data or build it now), then the item 50 tab's plan "
            "\u2014 waiting on Robin")


class Project:
    """A temporary project folder with tasks/<TASK>/ (brief, report, checks)."""

    def __init__(self, checks=CLEAN, report="# %s report\n\nDONE: %s built.\n" % (TASK, TASK),
                 brief="Size M.\nChecks required: lint clean, suite green\n"):
        self.root = tempfile.mkdtemp()
        self.task = os.path.join(self.root, "tasks", TASK)
        os.makedirs(self.task)
        for name, text in (("checks.md", checks), ("report.md", report), ("brief.md", brief)):
            if text is not None:
                save(os.path.join(self.task, name), text)

    def payload(self, msg, **extra):
        return dict({"hook_event_name": "Stop", "stop_hook_active": False, "cwd": self.root,
                     "last_assistant_message": msg}, **extra)

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)


def blocked(answer):
    return bool(answer) and answer.get("decision") in ("block", "continue")


class DoneGateTest(unittest.TestCase):
    def claude(self, project, msg, **extra):
        return hook("zcc_done_gate.py", "claude", project.payload(msg, **extra))

    def test_blocks_a_done_with_a_fail(self):
        p = Project(checks=WITH_FAIL)
        try:
            a = self.claude(p, DONE_MSG)
            self.assertEqual(a["decision"], "block")
            self.assertIn("Done-gate", a["reason"])
            self.assertIn("open Fail", a["reason"])
            self.assertIn("checks.py", a["reason"])
        finally:
            p.close()

    def test_passes_a_clean_done(self):
        p = Project()
        try:
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_blocks_a_required_check_never_run(self):
        p = Project(checks="Pass | lint clean | ## lint clean\n\n" + SECTION_A)
        try:
            a = self.claude(p, DONE_MSG)
            self.assertEqual(a["decision"], "block")
            self.assertIn("suite green", a["reason"])
        finally:
            p.close()

    def test_no_checks_md_blocks_only_with_required_checks(self):
        p = Project(checks=None)
        try:
            self.assertEqual(self.claude(p, DONE_MSG)["decision"], "block")
        finally:
            p.close()
        p = Project(checks=None, brief="Size S.\n")
        try:
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_silent_on_other_turns(self):
        p = Project(checks=WITH_FAIL)
        try:
            for msg in ("PLAN READY: %s plan v1.\nNext: the go \u2014 waiting on Robin" % TASK,
                        "PART DONE: %s part 1.\nNext: part 2 \u2014 waiting on Robin" % TASK,
                        "QA REPORT: %s pass 1.\nChecks: lint clean, suite green" % TASK,
                        "Explained the gate.\n> DONE: %s built.\nNext: your call \u2014 waiting on Robin" % TASK,
                        'He wrote "DONE: %s built." in the old tab.\nNext: \u2014 waiting on Robin' % TASK,
                        "Example:\n```\nDONE: %s built.\n```\nNext: your call \u2014 waiting on Robin" % TASK,
                        "DONE: item 53 answered.\nNext: nothing \u2014 waiting on Robin",
                        ""):
                self.assertFalse(blocked(self.claude(p, msg)), msg)
            self.assertFalse(blocked(self.claude(p, DONE_MSG, stop_hook_active=True)))
        finally:
            p.close()

    def test_silent_when_report_md_is_not_done(self):
        for report in ("# report\n\nPART DONE: %s part 1.\n" % TASK, None):
            p = Project(checks=WITH_FAIL, report=report)
            try:
                self.assertFalse(blocked(self.claude(p, DONE_MSG)), report)
            finally:
                p.close()

    def test_not_checked_never_blocks(self):
        """CC guard 1 (2026-12-19): a check reported as "not checked" (hard rule 2) never blocks, required ones too."""
        p = Project(checks="Pass | lint clean | ## lint clean\nnot checked | suite green | no runner on this machine\n\n"
                    + SECTION_A)
        try:
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_raw_utf8_stdin(self):
        """QA M1: Claude sends raw UTF-8 bytes; a "\u2713 DONE:" line must still be read on a cp1252 console."""
        p = Project(checks=WITH_FAIL)
        try:
            raw = json.dumps(p.payload(DONE_MSG), ensure_ascii=False).encode("utf-8")
            env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
            out = subprocess.run([sys.executable, os.path.join(HOOKS, "zcc_done_gate.py"), "--tool", "claude"],
                                 input=raw, capture_output=True, timeout=30, env=env)
            self.assertEqual(json.loads(out.stdout)["decision"], "block")
            msg = "Next: merge \u2014 waiting on the background seodiff run \u2014 x"
            out = subprocess.run([sys.executable, os.path.join(HOOKS, "zcc_idle_gate.py"), "--tool", "claude"],
                                 input=json.dumps({"last_assistant_message": msg}, ensure_ascii=False).encode("utf-8"),
                                 capture_output=True, timeout=30, env=env)
            reason = json.loads(out.stdout)["reason"]
            self.assertNotIn("\u00e2\u20ac", reason)
            self.assertIn("the background seodiff run", reason)
        finally:
            p.close()

    def test_codex_gives_every_reason_at_once(self):
        """QA M2: no "Checks:" line AND a failing checks.py: both reasons in the one send-back."""
        p = Project(checks=WITH_FAIL)
        try:
            msg = "DONE: %s built.\nNext: nothing \u2014 waiting on Robin" % TASK
            reason = hook("zcc_evidence_gate.py", "codex", p.payload(msg))["reason"]
            self.assertIn("Evidence gate", reason)
            self.assertIn("Done-gate", reason)
        finally:
            p.close()

    def test_quoted_checks_required_is_not_a_list(self):
        """QA M3: a brief that mentions "Checks required:" in a sentence does not require those words."""
        brief = 'Size M.\n  blocks when checks.py shows a "Checks required:" check with no line.\n- Checks required: lint clean\n'
        p = Project(checks="Pass | lint clean | ## lint clean\n\n" + SECTION_A, brief=brief)
        try:
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_empty_checks_md_without_required_checks_passes(self):
        """QA m1: an empty checks.md blocks only through the brief's required checks."""
        p = Project(checks="# checks\n", brief="Size S.\n")
        try:
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_warnings_never_block(self):
        long_plan = "\n".join("line %d" % i for i in range(60))
        p = Project()
        try:
            save(os.path.join(p.task, "plan.md"), long_plan)  # a length warning only
            self.assertFalse(blocked(self.claude(p, DONE_MSG)))
        finally:
            p.close()

    def test_fails_open(self):
        self.assertFalse(blocked(hook("zcc_done_gate.py", "claude", "not json{")))
        self.assertFalse(blocked(hook("zcc_done_gate.py", "claude", {"transcript_path": "/no/such/file"})))

    def test_codex_and_antigravity_carry_the_same_gate(self):
        p = Project(checks=WITH_FAIL)
        try:
            a = hook("zcc_evidence_gate.py", "codex", p.payload(DONE_MSG))
            self.assertEqual(a["decision"], "block")
            self.assertIn("Done-gate", a["reason"])
            t = os.path.join(p.root, "t.jsonl")
            save(t, json.dumps({"type": "PLANNER_RESPONSE", "content": DONE_MSG}) + "\n")
            a = hook("zcc_evidence_gate.py", "antigravity", {"transcriptPath": t, "workspacePaths": [p.root]})
            self.assertEqual(a["decision"], "continue")
            self.assertIn("Done-gate", a["reason"])
        finally:
            p.close()
        p = Project()
        try:
            self.assertEqual(hook("zcc_evidence_gate.py", "codex", p.payload(DONE_MSG)), {})
        finally:
            p.close()

    def test_installers_copy_checks_py_and_wire_stop(self):
        home = tempfile.mkdtemp()
        try:
            mod = load_module("claude_install53", os.path.join("claude", "install.py"))
            code, _ = run_main(mod, ["--claude-home", home, "--python", "python"])
            self.assertEqual(code, 0)
            stop = json.loads(load(os.path.join(home, "settings.json")))["hooks"]["Stop"]
            cmds = " ".join(h["command"] for g in stop for h in g["hooks"])
            self.assertIn("zcc_done_gate.py", cmds)
            self.assertIn("zcc_idle_gate.py", cmds)
            for f in ("zcc_done_gate.py", "zcc_checks.py"):
                self.assertTrue(os.path.isfile(os.path.join(home, "hooks", "zcc", f)), f)
            self.assertEqual(load(os.path.join(home, "hooks", "zcc", "zcc_checks.py")),
                             load(os.path.join(REPO, "skills", "zoho-command-center", "scripts", "checks.py")))
            code, _ = run_main(mod, ["--claude-home", home, "--uninstall"])
            self.assertFalse(os.path.exists(os.path.join(home, "hooks", "zcc", "zcc_checks.py")))
        finally:
            shutil.rmtree(home, ignore_errors=True)
        for rel in (("codex", "install.py"), ("antigravity", "install.py")):
            files = load_module("inst53_" + rel[0], os.path.join(*rel)).FILES
            self.assertIn("hooks/zcc/zcc_checks.py", files.values(), rel)

    def test_installed_copy_runs_the_gate(self):
        """The gate in hooks/zcc/ (no repo beside it) finds zcc_checks.py next to itself."""
        home = tempfile.mkdtemp()
        p = Project(checks=WITH_FAIL)
        try:
            mod = load_module("claude_install53b", os.path.join("claude", "install.py"))
            run_main(mod, ["--claude-home", home, "--python", "python"])
            out = subprocess.run([sys.executable, os.path.join(home, "hooks", "zcc", "zcc_done_gate.py"), "--tool",
                                  "claude"], input=json.dumps(p.payload(DONE_MSG)), capture_output=True, text=True,
                                 timeout=30)
            self.assertEqual(json.loads(out.stdout)["decision"], "block")
        finally:
            p.close()
            shutil.rmtree(home, ignore_errors=True)

    def test_plugin_hooks_json_runs_the_done_gate(self):
        data = json.loads(load(os.path.join(REPO, "hooks", "hooks.json")))
        cmds = " ".join(h["command"] for g in data["hooks"]["Stop"] for h in g["hooks"])
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/hooks/zcc_done_gate.py", cmds)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/hooks/zcc_idle_gate.py", cmds)


class IdleGateSample3Test(unittest.TestCase):
    def claude(self, msg):
        return hook("zcc_idle_gate.py", "claude", {"hook_event_name": "Stop", "stop_hook_active": False,
                                                   "last_assistant_message": msg})

    def test_sample_3_and_the_two_earlier_samples_pass(self):
        for msg in (SAMPLE_3, QUOTE_1, QUOTE_2):
            self.assertFalse(blocked(self.claude(msg)), msg)
            self.assertEqual(hook("zcc_evidence_gate.py", "codex", {"last_assistant_message": msg}), {})

    def test_an_aside_or_a_dash_ends_the_wait(self):
        for msg in ("Next: wait on the data \u2014 the build runs after Robin's OK",
                    "Next: wait for the data, then build it \u2014 waiting on Robin",
                    "Next: wait for the decision - the deploy script is ready - waiting on Robin"):
            self.assertFalse(blocked(self.claude(msg)), msg)

    def test_a_real_wait_still_blocks(self):
        for msg in ("Part 1 built.\nNext: merge the diff \u2014 waiting on the background seodiff run",
                    "Next: merge \u2014 waiting on the background seodiff run (started 14:02)",
                    "Next: QA \u2014 waiting for the wp-cli command \u2014 then Robin",
                    "RUNNING, not stopped: seodiff run, started 14:02",
                    "\u23f8 WAITING on the wp-cli command",
                    "Next: read the log (waiting on the background npm build)",  # QA M4
                    "Waiting on \u2014 the background build",  # QA m2
                    "Next: merge \u2014 waiting on the background build or Robin"):
            self.assertTrue(blocked(self.claude(msg)), msg)

    def test_hook_output_is_ascii(self):
        """3.12.0: the JSON is ASCII (\\u2014), so no reader's code page shows a dash as mojibake."""
        msg = "Next: merge \u2014 waiting on the background seodiff run on caf\u00e9.test"
        out = subprocess.run([sys.executable, os.path.join(HOOKS, "zcc_idle_gate.py"), "--tool", "claude"],
                             input=json.dumps({"last_assistant_message": msg}).encode(), capture_output=True,
                             timeout=30)
        out.stdout.decode("ascii")  # raises on any non-ASCII byte
        self.assertEqual(json.loads(out.stdout)["decision"], "block")


class Release53DocsTest(unittest.TestCase):
    def test_version_and_docs(self):
        skill = os.path.join(REPO, "skills", "zoho-command-center")
        self.assertIn("Version: 3.12.0", load(os.path.join(skill, "SKILL.md")))
        self.assertEqual(json.loads(load(os.path.join(REPO, ".claude-plugin", "plugin.json")))["version"], "3.12.0")
        self.assertIn("## [3.12.0]", load(os.path.join(REPO, "CHANGELOG.md")))
        self.assertIn("done-gate hook", load(os.path.join(skill, "references", "brief.md")))
        for tool in ("claude", "codex", "antigravity"):
            self.assertIn("done-gate", load(os.path.join(skill, "references", "tool-map", tool + ".md")), tool)


if __name__ == "__main__":
    unittest.main()
