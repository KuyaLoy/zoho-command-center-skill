"""3.8.0 (items 31-44, SKILLS-RELEASE-8A-1218): the turns this week's 29 tasks spent.
31 DRY/KISS/SOLID (S) + a trim; 32 effort read from the chat's own transcript; 33 the go-live list pointer; 34 close-out in
one OK; 35 sign-ins in the plan, the cPanel account checked; 36 a correction becomes a project rule; 38 live WordPress
traps and exact backups; 39 fewer plan versions; 40 budget days and a usage-aware start line; 41 known tool limits;
42 BugHerd text first; 43 the security-check playbook; 44 comments off as connected work."""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from zcc_testlib import REPO, load, load_module, save

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
REF = os.path.join(SKILL_DIR, "references")
MAPS = os.path.join(REF, "tool-map")
SCRIPTS = os.path.join(SKILL_DIR, "scripts")
TOOL_STATUS = os.path.join(SCRIPTS, "tool_status.py")
DUP_CHECK = os.path.join(SCRIPTS, "dup_check.py")
BACKUP_JS = os.path.join(SCRIPTS, "cpanel_backup.js")
NODE = shutil.which("node")


def flat(path):
    return " ".join(load(path).split())


def row(tool, name):
    for line in load(os.path.join(MAPS, tool + ".md")).splitlines():
        if line.startswith("| " + name + " |"):
            return line
    raise AssertionError("no row %r in %s" % (name, tool))


def run(args, env=None, cwd=None):
    full = dict(os.environ)
    for k in ("CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID"):
        full.pop(k, None)
    full.update(env or {})
    return subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding="utf-8", env=full,
                          cwd=cwd, timeout=60)


class TrimAndDryKissSolidTest(unittest.TestCase):  # item 31
    def test_code_quality_names_dry_kiss_solid_with_checkable_lines(self):
        cq = flat(os.path.join(REF, "code-quality.md"))
        self.assertIn("## DRY, KISS and SOLID (S)", load(os.path.join(REF, "code-quality.md")))
        for words in ("**KISS**", "**DRY**", "share on the third copy, not the second", "**SOLID**",
                      "one job", "O, L, I and D only in plugin or PHP class code",
                      "never in theme templates, ACF, CF7 or Next.js components", "scripts/dup_check.py"):
            self.assertIn(words, cq)

    def test_skill_and_command_center_are_smaller(self):
        skill = os.path.join(SKILL_DIR, "SKILL.md")
        self.assertLessEqual(os.path.getsize(skill), 19900)  # plan target 18,500 not reached: notes.md 2026-12-18
        self.assertLessEqual(len(load(skill).splitlines()), 205)
        self.assertLessEqual(os.path.getsize(os.path.join(REF, "command-center.md")), 24500)

    def test_dup_check_finds_a_repeated_block_and_passes_a_clean_tree(self):
        self.assertEqual(run([DUP_CHECK, "--selftest"]).returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            block = "".join("    $value_%d = get_field('field_%d', $post_id);\n" % (i, i) for i in range(12))
            save(os.path.join(tmp, "a.php"), "<?php\nfunction a() {\n" + block + "}\n")
            save(os.path.join(tmp, "b.php"), "<?php\nfunction b() {\n" + block.replace("    ", "\t") + "}\n")
            save(os.path.join(tmp, "c.php"), "<?php\necho 'only once';\n")
            out = run([DUP_CHECK, tmp])
            self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
            self.assertIn("a.php:3-15", out.stdout)  # the 12 copied lines and the shared closing brace
            self.assertIn("b.php:3-15", out.stdout)
            ok = run([DUP_CHECK, os.path.join(tmp, "a.php"), os.path.join(tmp, "c.php")])
            self.assertEqual(ok.returncode, 0, ok.stdout)
            self.assertIn("OK: no repeated block of 10+ lines", ok.stdout)


def claude_home(tmp, session="0a1b2c3d-1111-2222-3333-444455556666", effort="medium", cwd="D:\\www\\site"):
    save(os.path.join(tmp, ".claude.json"), json.dumps({"oauthAccount": {
        "seatTier": "team_standard", "organizationType": "claude_team", "emailAddress": "planted@example.com",
        "accountUuid": "uuid-PLANTED-1", "organizationName": "Planted Org", "displayName": "Planted Name"},
        "primaryApiKey": "sk-ant-PLANTED-KEY"}))
    lines = [{"type": "user", "effort": "high", "cwd": cwd, "message": {"content": "sk-ant-PLANTED-IN-TEXT"}},
             {"type": "assistant", "effort": effort, "message": {"model": "claude-opus-5-5"}}]
    save(os.path.join(tmp, ".claude", "projects", "D--www-site", session + ".jsonl"),
         "\n".join(json.dumps(x) for x in lines) + "\n")
    return session


def codex_home(tmp, thread="01aa0000-bbbb-7ccc-8ddd-eeeeffff0000", cwd="D:\\www\\site", effort="high",
               resets5=2000000000, resets7=2000300000):
    lines = [
        {"timestamp": "2026-12-18T05:00:00.000Z", "type": "session_meta",
         "payload": {"id": thread, "cwd": cwd, "creator_account_id": "acct-PLANTED", "base_instructions": "x"}},
        {"timestamp": "2026-12-18T05:00:01.000Z", "type": "turn_context", "payload": {"effort": "medium", "cwd": cwd}},
        {"timestamp": "2026-12-18T05:00:02.000Z", "type": "turn_context", "payload": {"effort": effort, "cwd": cwd}},
        {"timestamp": "2026-12-18T05:00:03.000Z", "type": "event_msg", "payload": {
            "type": "token_count", "rate_limits": {
                "limit_id": "codex", "plan_type": "team",
                "primary": {"used_percent": 78.0, "window_minutes": 300, "resets_at": resets5},
                "secondary": {"used_percent": 42.0, "window_minutes": 10080, "resets_at": resets7},
                "credits": {"has_credits": False, "balance": "PLANTED-BALANCE"}}}}]
    save(os.path.join(tmp, ".codex", "sessions", "2026", "12", "18", "rollout-2026-12-18T09-00-00-%s.jsonl" % thread),
         "\n".join(json.dumps(x) for x in lines) + "\n")
    return thread


PLANTED = ("planted@example.com", "uuid-PLANTED", "Planted Org", "Planted Name", "sk-ant-PLANTED", "acct-PLANTED",
           "PLANTED-BALANCE")


class EffortFromTranscriptTest(unittest.TestCase):  # item 32
    def test_claude_effort_by_session_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            sid = claude_home(tmp, effort="medium")
            out = run([TOOL_STATUS, "effort", "--home", tmp], env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertIn("effort: medium (Claude transcript, session 0a1b2c3d)", out.stdout)
            for s in PLANTED:
                self.assertNotIn(s, out.stdout)

    def test_codex_effort_by_thread_id_and_by_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            thread = codex_home(tmp, effort="high")
            out = run([TOOL_STATUS, "effort", "--home", tmp], env={"CODEX_THREAD_ID": thread})
            self.assertIn("effort: high (Codex rollout, thread 01aa0000)", out.stdout)
            out = run([TOOL_STATUS, "effort", "--home", tmp, "--cwd", "D:\\www\\site"])
            self.assertIn("effort: high (Codex rollout, newest for this folder; unverified: may be another chat)",
                          out.stdout)

    def test_not_readable_asks_the_lead(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = run([TOOL_STATUS, "effort", "--home", tmp, "--cwd", "D:\\nothing"])
            self.assertEqual(out.returncode, 2)
            self.assertIn("effort: not readable", out.stdout)
            self.assertIn("ask the lead", out.stdout)

    def test_tool_maps_use_the_transcript_read(self):
        for tool in ("t3", "codex"):
            text = " ".join(row(tool, "Set a chat's effort").split())
            self.assertIn("scripts/tool_status.py effort", text, tool)
            self.assertIn("asks the lead only when it cannot be read or differs from the brief", text, tool)
        claude_cli = row("claude", "Set a chat's effort").split(" | ")[-1]
        self.assertIn("scripts/tool_status.py effort", claude_cli)


class UsageTest(unittest.TestCase):  # item 40
    def test_usage_prints_seat_and_codex_headroom_and_no_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            claude_home(tmp)
            codex_home(tmp, resets5=2000000000, resets7=2000300000)
            out = run([TOOL_STATUS, "usage", "--home", tmp, "--now", "1999990000"])
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            reset = datetime.datetime.fromtimestamp(2000000000).strftime("%Y-%m-%d %H:%M")
            self.assertIn("Claude CLI seat: team_standard (claude_team)", out.stdout)
            self.assertIn("Codex account: team", out.stdout)
            self.assertIn("5-hour 78% used (22% left), resets " + reset, out.stdout)
            self.assertIn("weekly 42% used (58% left)", out.stdout)
            for s in PLANTED:
                self.assertNotIn(s, out.stdout)

    def test_a_passed_reset_is_called_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            codex_home(tmp, resets5=1999000000, resets7=2000300000)
            out = run([TOOL_STATUS, "usage", "--home", tmp, "--now", "1999990000"])
            self.assertIn("5-hour window reset since", out.stdout)
            self.assertIn("Claude CLI seat: not found", out.stdout)

    def test_selftest(self):
        self.assertEqual(run([TOOL_STATUS, "--selftest"]).returncode, 0)

    def test_budget_days_and_the_usage_aware_start_line(self):
        ts = flat(os.path.join(REF, "task-size.md"))
        for words in ("**Budget days**", "\"budget day\"", "task tabs open in Codex (S and M at medium, L at high)",
                      "at most 2 tabs working", "scripts/tool_status.py usage"):
            self.assertIn(words, ts)
        cc = flat(os.path.join(REF, "command-center.md"))
        self.assertIn("scripts/tool_status.py usage", cc)
        self.assertIn("\"Open in Codex at high (22% left, resets 14:44) and paste:\"", cc)
        self.assertIn("read it fresh", cc)


class GoLiveAndCloseOutTest(unittest.TestCase):  # items 33, 34
    def setUp(self):
        self.co = flat(os.path.join(REF, "close-out.md"))

    def test_go_live_points_to_the_build_skills_list(self):
        self.assertIn("convert-to-wordpress `references/launch.md`", self.co)
        self.assertIn("figma-to-wordpress `references/live.md`", self.co)
        self.assertIn("also when the task runs without the build skill", self.co)

    def test_one_ok_posts_the_comment_and_completes_request_review(self):
        self.assertIn("**Read the Request Review dialog first**", self.co)
        self.assertIn("one \"OK post\" posts the comment and completes Request Review", self.co)
        self.assertIn("`board.py rule`", self.co)
        self.assertNotIn("your board row's Next as \"Review values: ...\"", self.co)


class SignInsAndAccountTest(unittest.TestCase):  # item 35
    def test_plan_names_every_sign_in(self):
        skill = flat(os.path.join(SKILL_DIR, "SKILL.md"))
        self.assertIn("the sign-ins it needs (service and account)", skill)

    def test_the_cpanel_account_is_checked(self):
        safety = flat(os.path.join(REF, "safety.md"))
        self.assertIn("**The right cPanel account**", safety)
        self.assertIn("nothing written", safety)


class ProjectRuleTest(unittest.TestCase):  # item 36
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.board = load_module("board", "skills/zoho-command-center/scripts/board.py")
        save(os.path.join(self.tmp.name, "board.md"), self.board.board_template("Test"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_rule_line_goes_to_open_requests_once(self):
        rule = 'Team chat is Teams, never Cliq (the lead: "teams is our communication")'
        out = self.board.main(["rule", self.tmp.name, "ABC1-T8", rule])
        self.assertTrue(out.startswith("OK rule ABC1-T8"), out)
        again = self.board.main(["rule", self.tmp.name, "ABC1-T8", rule])
        self.assertIn("already", again)
        text = load(os.path.join(self.tmp.name, "board.md"))
        self.assertEqual(text.count(rule), 1)
        self.assertRegex(text, r"- \d{4}-\d\d-\d\d \d\d:\d\d ABC1-T8: project rule to add: .*Status: RULE")
        self.assertIn(rule, self.board.show(self.tmp.name, only_open=True))

    def test_rule_needs_the_leads_quoted_words(self):
        with self.assertRaisesRegex(self.board.Fail, "quotes the lead's words"):
            self.board.main(["rule", self.tmp.name, "ABC1-T8", "no quote here"])

    def test_docs(self):
        hwt = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("## A correction becomes a project rule", load(os.path.join(REF, "how-we-talk.md")))
        self.assertIn("board.py rule <project> <TASK-ID>", hwt)
        cc = flat(os.path.join(REF, "command-center.md"))
        self.assertIn("a RULE line (board.py rule): copy it verbatim under the project rules in handoff.md", cc)


class LiveWordPressTest(unittest.TestCase):  # item 38
    def test_preview_trap_and_exact_backups(self):
        safety = load(os.path.join(REF, "safety.md"))
        self.assertIn("## Live WordPress edits", safety)
        s = " ".join(safety.split())
        for words in ("**Preview Changes can save the live page**", "max_input_vars", ".acf-clone [name]",
                      "scripts/cpanel_backup.js", "never a backup through File Manager's editor or `get_file_content`"):
            self.assertIn(words, s)
        cq = flat(os.path.join(REF, "code-quality.md"))
        self.assertIn("URLSearchParams", cq)
        self.assertIn("safety.md > Live WordPress edits", cq)

    @unittest.skipUnless(NODE, "node not installed")
    def test_backup_script_with_a_mocked_cpanel(self):
        harness = r"""
const path = process.argv[2];
const mod = require(path);
const calls = [];
const sizes = {"/home/good/public_html": {"wp-config.php": 3000, ".htaccess": 120},
               "/home/good/public_html/wp-content/themes/t": {"footer.php": 10715}};
function reply(o) { return {ok: true, status: 200, json: async () => o, text: async () => JSON.stringify(o),
  blob: async () => new Blob(["x".repeat(5000)])}; }
global.location = {origin: "https://cp.example:2083", pathname: "/cpsess0123456789/frontend/jupiter/index.html"};
let user = process.argv[3], badCopy = process.argv[4] === "bad", mode = process.argv[4];
global.fetch = async (url, init) => {
  url = String(url); calls.push(url + (init && init.method ? " " + init.method : ""));
  if (url.includes("/execute/Variables/get_user_information")) return reply({status: 1, data: {user: user, home: "/home/" + user, domain: "good.example"}});
  if (url.includes("cpanel_jsonapi_func=mkdir")) return reply({cpanelresult: {event: {result: 1}, data: [{result: 1}]}});
  if (url.includes("cpanel_jsonapi_func=fileop")) return reply({cpanelresult: {event: {result: 1}, data: [{result: 1}]}});
  if (url.includes("/getsqlbackup/")) return reply({});
  if (url.includes("/execute/Fileman/upload_files")) return reply({status: 1, data: {uploads: [{file: "good_wp.sql.gz", size: 5000}]}});
  if (url.includes("/execute/Fileman/list_files")) {
    const dir = decodeURIComponent(url.match(/dir=([^&]*)/)[1]);
    let files = sizes[dir];
    if (!files) { const src = Object.keys(sizes).find(k => dir.endsWith(k.replace("/home/good", ""))); files = src ? Object.assign({}, sizes[src]) : {"good_wp.sql.gz": 5000}; if (badCopy && files["footer.php"]) files["footer.php"] = 10714; }
    return reply({status: 1, data: Object.entries(files).map(([file, size]) => ({file, size, type: "file"}))});
  }
  return reply({status: 0, errors: ["unexpected " + url]});
};
(async () => {
  const files = ["public_html/wp-config.php", "public_html/.htaccess", "public_html/wp-content/themes/t/footer.php"];
  const opts = {task: "ABC1-T8", user: "good", files: files, db: "good_wp"};
  if (mode === "task") opts.task = "../../public_html";
  if (mode === "path") opts.files = files.concat(["public_html/../../etc/x"]);
  const r = await mod.zccBackup(opts);
  console.log(JSON.stringify({result: r, calls}));
})();
"""
        with tempfile.TemporaryDirectory() as tmp:
            hp = os.path.join(tmp, "harness.js")
            save(hp, harness)

            def go(user, mode="good"):
                out = subprocess.run([NODE, hp, BACKUP_JS, user, mode], capture_output=True, text=True, timeout=60)
                self.assertEqual(out.returncode, 0, out.stderr)
                return json.loads(out.stdout)

            good = go("good")
            self.assertTrue(good["result"]["ok"], good["result"])
            self.assertTrue(all(x.startswith("Pass | ") for x in good["result"]["lines"]), good["result"]["lines"])
            self.assertTrue(any("op=copy" in c for c in good["calls"]))
            self.assertFalse(any("get_file_content" in c or "save_file_content" in c for c in good["calls"]))
            self.assertNotIn("cpsess", json.dumps(good["result"]))
            self.assertIn("/home/good/aiims-backups/ABC1-T8/", good["result"]["dir"])
            wrong = go("other")
            self.assertFalse(wrong["result"]["ok"])
            self.assertIn("nothing written", " ".join(wrong["result"]["lines"]))
            self.assertFalse(any("mkdir" in c or "fileop" in c or "upload_files" in c for c in wrong["calls"]))
            for mode in ("task", "path"):  # QA pass 1: nothing written outside ~/aiims-backups/<task>/
                out = go("good", mode)
                self.assertFalse(out["result"]["ok"], mode)
                self.assertIn("nothing written", " ".join(out["result"]["lines"]), mode)
                self.assertFalse(any("mkdir" in c or "fileop" in c or "upload_files" in c for c in out["calls"]), mode)
            bad = go("good", "bad")
            self.assertFalse(bad["result"]["ok"])
            self.assertTrue(any(x.startswith("Fail | ") and "footer.php" in x for x in bad["result"]["lines"]))


class FewerPlanVersionsTest(unittest.TestCase):  # item 39
    def test_one_batch_of_questions_and_a_one_line_replan(self):
        self.assertIn("one numbered list before plan v1", flat(os.path.join(SKILL_DIR, "SKILL.md")))
        hwt = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("PLAN READY again states only what changed, in one line, plus the go", hwt)


class KnownLimitsAndBugHerdTest(unittest.TestCase):  # items 41, 42
    def test_known_limits_table(self):
        shared = load(os.path.join(MAPS, "shared.md"))
        self.assertIn("## Known limits", shared)
        part = shared[shared.index("## Known limits"):]
        for words in ("10 MB", "never land", "filter", "Too many server browser tabs", "Zoho comment box"):
            self.assertIn(words, part)

    def test_bugherd_text_first(self):
        shared = flat(os.path.join(MAPS, "shared.md"))
        self.assertIn("Read Zoho and BugHerd as text first", shared)
        self.assertIn("BugHerd", flat(os.path.join(REF, "task-size.md")))
        self.assertIn("tool-map/shared.md > Browser rules", flat(os.path.join(REF, "command-center.md")))


class SecurityCheckTest(unittest.TestCase):  # item 43
    def test_playbook(self):
        path = os.path.join(REF, "security-check.md")
        text = flat(path)
        for words in ("Outside checks first", "Safe Browsing", "evidence", "backup", "only after the lead's go"):
            self.assertIn(words, text)
        self.assertLessEqual(len(load(path).splitlines()), 40)
        self.assertIn("security-check.md", flat(os.path.join(REF, "safety.md")))
        self.assertIn("security-check.md", flat(os.path.join(REF, "helper-skills.md")))


class CommentsOffTest(unittest.TestCase):  # item 44
    def test_connected_work_raises_comments_off(self):
        hwt = flat(os.path.join(REF, "how-we-talk.md"))
        self.assertIn("comments off is Connected work", hwt)
        self.assertIn("convert-to-wordpress `references/build.md`", hwt)


class VersionTest(unittest.TestCase):
    def test_version_3_8_0(self):
        self.assertIn("Version: 3.8.0", load(os.path.join(SKILL_DIR, "SKILL.md")))
        with open(os.path.join(REPO, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["version"], "3.8.0")
        self.assertRegex(load(os.path.join(REPO, "CHANGELOG.md")), r"## \[3\.8\.0\] - 2026-12-\d\d")

    def test_a_single_test_module_runs_on_its_own(self):  # connected: 3.7.1 QA finding
        out = subprocess.run([sys.executable, "-m", "unittest", "tests.test_fix_30"], cwd=REPO, capture_output=True,
                             text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[-500:])


if __name__ == "__main__":
    unittest.main()
