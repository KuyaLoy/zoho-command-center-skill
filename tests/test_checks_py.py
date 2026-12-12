"""3.5.0 (F1): checks.py, the pre-QA evidence gate. Its selftest plants every fault it knows and must catch each; a
clean task folder passes; it never writes into the task folder."""
import os
import subprocess
import sys
import tempfile
import unittest

from zcc_testlib import REPO, save

SCRIPT = os.path.join(REPO, "skills", "zoho-command-center", "scripts", "checks.py")


def run(*args):
    return subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True, timeout=60,
                          encoding="utf-8")


class ChecksPyTest(unittest.TestCase):
    def test_selftest_catches_every_fault(self):
        out = run("--selftest")
        self.assertEqual(out.returncode, 0, out.stdout[-600:])
        self.assertNotIn("MISS", out.stdout)

    def test_clean_folder_passes_and_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            task = os.path.join(tmp, "tasks", "ABC1-T8")
            save(os.path.join(task, "checks.md"),
                 "Pass | home 200 | ## home 200\n\n## home 200\n```\n$ curl -sI https://example.test/\nHTTP/1.1 200 OK\n```\n")
            before = sorted(os.listdir(task))
            out = run(task)
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn("checks.py: OK 1 lines", out.stdout)
            self.assertEqual(sorted(os.listdir(task)), before)

    def test_a_claim_without_output_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            task = os.path.join(tmp, "ABC1-T8")
            save(os.path.join(task, "checks.md"), "Pass | home 200 | ## home 200\n\n## home 200\nIt was fine.\n")
            out = run(task)
            self.assertEqual(out.returncode, 1)
            self.assertIn("no code block", out.stdout)

    def test_cannot_run_is_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(tmp).returncode, 2)


if __name__ == "__main__":
    unittest.main()
