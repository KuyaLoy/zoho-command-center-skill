"""3.7.0 (item 29): the context watch is a hook, and Command Center resets in its own chat on the lead's click."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from zcc_testlib import HOOKS, REPO, load, load_module, run_main

REF = os.path.join(REPO, "skills", "zoho-command-center", "references")
SCRIPT = os.path.join(HOOKS, "zcc_context_watch.py")


def flat(path):
    return " ".join(load(path).split())


def claude_line(tokens, sidechain=False, model="claude-opus-5-5"):
    u = {"input_tokens": 10, "cache_read_input_tokens": tokens - 110, "cache_creation_input_tokens": 100,
         "output_tokens": 50}
    return {"type": "assistant", "isSidechain": sidechain, "message": {"model": model, "usage": u}}


def codex_line(tokens, window=400000):
    return {"type": "event_msg", "payload": {"type": "token_count", "info": {
        "last_token_usage": {"input_tokens": tokens, "cached_input_tokens": tokens - 5},
        "model_context_window": window}}}


class Env:
    """A temp folder with a transcript, a Claude settings.json and a state folder."""

    def __init__(self, window=None):
        self.dir = tempfile.mkdtemp()
        self.transcript = os.path.join(self.dir, "t.jsonl")
        self.claude = os.path.join(self.dir, "claude")
        os.makedirs(self.claude)
        if window:
            with open(os.path.join(self.claude, "settings.json"), "w", encoding="utf-8") as f:
                json.dump({"modelSettings": {"claude-opus-5-5": {"autoCompactWindow": window}}}, f)
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=self.claude, ZCC_STATE_DIR=os.path.join(self.dir, "state"))

    def write(self, *lines):
        with open(self.transcript, "w", encoding="utf-8") as f:
            for line in lines:
                f.write((line if isinstance(line, str) else json.dumps(line)) + "\n")

    def run(self, tool="claude", event="PostToolUse", session="s1", **extra):
        payload = dict({"session_id": session, "transcript_path": self.transcript, "hook_event_name": event}, **extra)
        out = subprocess.run([sys.executable, SCRIPT, "--tool", tool], input=json.dumps(payload), capture_output=True,
                             text=True, timeout=30, env=self.env)
        self.code = out.returncode
        return json.loads(out.stdout) if out.stdout.strip() else None

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class ContextHookTest(unittest.TestCase):
    def setUp(self):
        self.e = Env()

    def tearDown(self):
        self.e.close()

    def text(self, answer):
        return answer["systemMessage"] + " " + answer["hookSpecificOutput"]["additionalContext"]

    def test_silent_under_60(self):
        self.e.write(claude_line(200000))
        self.assertIsNone(self.e.run())
        self.assertEqual(self.e.code, 0)

    def test_60_once_then_80_once(self):
        self.e.write(claude_line(245000))
        a = self.e.run()
        self.assertIn("61%", a["systemMessage"])
        self.assertEqual(a["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIsNone(self.e.run())  # once per threshold
        self.e.write(claude_line(250000), claude_line(322000))
        a = self.e.run(event="UserPromptSubmit")
        self.assertIn("80%", a["systemMessage"])
        self.assertIn("safe point", self.text(a))
        self.assertEqual(a["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertIsNone(self.e.run())

    def test_rearms_after_a_clear_or_compact(self):
        self.e.write(claude_line(330000))
        self.assertIn("82%", self.e.run()["systemMessage"])
        self.e.write(claude_line(330000), {"type": "system", "subtype": "compact_boundary"})
        self.assertIsNone(self.e.run())  # usage before a compact boundary no longer counts
        self.e.write(claude_line(90000))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(250000))
        self.assertIn("62%", self.e.run()["systemMessage"])

    def test_fast_growth_stops_from_70(self):
        self.e.write(claude_line(240000))
        self.e.run(event="UserPromptSubmit")  # 60%: the turn starts here
        self.e.write(claude_line(290000))  # 72%, 12 points in one turn
        self.assertIn("safe point", self.text(self.e.run()))

    def test_sidechain_and_subagent_calls_are_ignored(self):
        self.e.write(claude_line(100000), claude_line(380000, sidechain=True))
        self.assertIsNone(self.e.run())
        self.e.write(claude_line(380000))
        self.assertIsNone(self.e.run(agent_id="a1"))

    def test_window_from_claude_settings(self):
        w = Env(window=1000000)
        try:
            w.write(claude_line(650000))
            self.assertIn("65%", w.run()["systemMessage"])
        finally:
            w.close()

    def test_codex_reads_its_rollout(self):
        self.e.write(codex_line(100000, 475000), codex_line(390000, 475000))
        a = self.e.run(tool="codex")
        self.assertIn("82%", a["systemMessage"])
        c = Env()
        try:  # Codex may not show systemMessage: at 60% the chat is told to say the line itself
            c.write(codex_line(300000, 475000))
            told = c.run(tool="codex")["hookSpecificOutput"]["additionalContext"]
            self.assertIn("Give the lead the one heads-up line", told)
        finally:
            c.close()

    def test_claude_installer_stops_on_broken_settings_before_copying(self):
        home = tempfile.mkdtemp()
        try:
            with open(os.path.join(home, "settings.json"), "w", encoding="utf-8") as f:
                f.write("{broken")
            mod = load_module("claude_install2", os.path.join("claude", "install.py"))
            code, out = run_main(mod, ["--claude-home", home, "--python", "python"])
            self.assertEqual(code, 2)
            self.assertFalse(os.path.exists(os.path.join(home, "hooks")))
        finally:
            shutil.rmtree(home, ignore_errors=True)

    def test_fails_open(self):
        self.e.write("not json", "{}")
        self.assertIsNone(self.e.run())
        self.assertEqual(self.e.code, 0)
        out = subprocess.run([sys.executable, SCRIPT, "--tool", "claude"], input="garbage", capture_output=True,
                             text=True, timeout=30, env=self.e.env)
        self.assertEqual((out.returncode, out.stdout.strip()), (0, ""))


class InstallersTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def test_claude_installer_keeps_other_hooks_backs_up_and_uninstalls(self):
        mod = load_module("claude_install", os.path.join("claude", "install.py"))
        path = os.path.join(self.home, "settings.json")
        other = {"model": "opus", "hooks": {"PostToolUse": [{"matcher": "", "hooks": [{"type": "command",
                                                                                        "command": "other"}]}]}}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(other, f)
        code, out = run_main(mod, ["--claude-home", self.home, "--python", "python", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(load(path)), other)  # a dry run changes nothing
        run_main(mod, ["--claude-home", self.home, "--python", "python"])
        data = json.loads(load(path))
        self.assertEqual(data["model"], "opus")
        cmds = [h["command"] for e in ("PostToolUse", "UserPromptSubmit") for g in data["hooks"][e] for h in g["hooks"]]
        self.assertIn("other", cmds)
        self.assertTrue(any("zcc_context_watch.py" in c and "--tool claude" in c for c in cmds))
        self.assertTrue(os.path.isfile(path + ".bak"))
        self.assertTrue(os.path.isfile(os.path.join(self.home, "hooks", "zcc", "zcc_context_watch.py")))
        run_main(mod, ["--claude-home", self.home, "--python", "python"])  # again: no duplicate
        again = json.loads(load(path))
        self.assertEqual(again, data)
        run_main(mod, ["--claude-home", self.home, "--uninstall"])
        self.assertEqual(json.loads(load(path))["hooks"], other["hooks"])

    def test_codex_installs_the_watch(self):
        mod = load_module("codex_install", os.path.join("codex", "install.py"))
        run_main(mod, ["--codex-home", self.home, "--python", "python", "--claude-md", os.path.join(self.home, "x")])
        hooks = json.loads(load(os.path.join(self.home, "hooks.json")))["hooks"]
        for event in ("PostToolUse", "UserPromptSubmit"):
            self.assertTrue(any("zcc_context_watch.py" in h["command"] for g in hooks[event] for h in g["hooks"]))

    def test_plugin_hooks_file(self):
        data = json.loads(load(os.path.join(REPO, "hooks", "hooks.json")))
        for event in ("PostToolUse", "UserPromptSubmit"):
            cmd = data["hooks"][event][0]["hooks"][0]["command"]
            self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/hooks/zcc_context_watch.py", cmd)


class SameChatResetTest(unittest.TestCase):
    def test_version(self):
        self.assertIn("Version: 3.7.0", load(os.path.join(REPO, "skills", "zoho-command-center", "SKILL.md")))
        self.assertIn('"version": "3.7.0"', load(os.path.join(REPO, ".claude-plugin", "plugin.json")))

    def test_command_center_clears_itself_on_the_lead_click(self):
        cc = flat(os.path.join(REF, "command-center.md"))
        for words in ("[Clear and continue here]", "Continue as Command Center: read ai-handoff-summary.md and the "
                      "board, then carry on.", "never in a turn that shows him something to read"):
            self.assertIn(words, cc)
        for path in [os.path.join(REF, "command-center.md"), os.path.join(REPO, "README.md"),
                     os.path.join(REPO, "skills", "zoho-command-center", "SKILL.md")] + \
                [os.path.join(REF, "tool-map", n) for n in os.listdir(os.path.join(REF, "tool-map"))]:
            text = flat(path)
            for words in ("never clear yourself", "Open new Command Center", "Command Center is full"):
                self.assertNotIn(words, text, path)

    def test_the_hook_is_named(self):
        self.assertIn("zcc_context_watch", flat(os.path.join(REF, "context-watch.md")))
        skill = flat(os.path.join(REPO, "skills", "zoho-command-center", "SKILL.md"))
        self.assertIn("A hook (Claude, Codex) gives the 60% and 80% lines", skill)


if __name__ == "__main__":
    unittest.main()
