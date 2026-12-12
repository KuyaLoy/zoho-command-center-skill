"""3.5.0 (F3, the lower list): doc_check accepts a self-signed certificate on a local .test site only; the Codex
secrets guard counts a shell redirect only when its target is a .md file."""
import unittest

from zcc_testlib import load_module

doc_check = load_module("doc_check", "skills/zoho-command-center/scripts/doc_check.py")
hooklib = load_module("zcc_hooklib", "shared/hooks/zcc_hooklib.py")


def codex(cmd):
    return hooklib.md_writes("codex", {"tool_name": "shell", "tool_input": {"command": cmd}})


class LocalHttpsTest(unittest.TestCase):
    def test_local_hosts_only(self):
        for url in ("https://site.test/", "https://localhost:8443/x", "https://app.localhost/", "https://127.0.0.1/"):
            self.assertIsNotNone(doc_check.local_context(url), url)
        for url in ("https://example.com/", "https://test.example.com/", "https://site.test.example.com/"):
            self.assertIsNone(doc_check.local_context(url), url)


class RedirectGuardTest(unittest.TestCase):
    def test_redirect_into_md_counts(self):
        self.assertEqual(codex("echo hi > tasks/X/notes.md")[0][0], "tasks/X/notes.md")
        self.assertEqual(codex("echo hi >> 'report.md'")[0][0], "report.md")
        self.assertEqual(codex("Get-Content a | Out-File checks.md")[0][0], "checks.md")

    def test_quoted_path_with_a_space(self):
        self.assertEqual(codex('echo x >> "C:/Users/First Last/site/tasks/X/notes.md"')[0][0],
                         "C:/Users/First Last/site/tasks/X/notes.md")
        self.assertEqual(codex("echo x > 'my notes.md'")[0][0], "my notes.md")

    def test_other_gt_signs_do_not(self):
        for cmd in ("python run.py 2>&1 | tail -3; cat notes.md", "grep -n 'a -> b' plan.md",
                    "python -c \"print(1 > 0)\" && cat report.md", "echo x > out.txt; cat notes.md"):
            self.assertEqual(codex(cmd), [], cmd)


if __name__ == "__main__":
    unittest.main()
