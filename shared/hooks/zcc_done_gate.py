"""Stop hook (zcc-managed: zoho-command-center setup), 3.12.0: the done-gate (finding 17).

A turn that reports "DONE: <TASK-ID>" while tasks/<TASK-ID>/report.md says DONE is checked with checks.py (the
skill's script, imported, never copied by hand): a FAIL line (an open Fail, missing evidence, a "Checks required:"
check with no line) sends the chat back once with those lines. Every other turn passes; warnings never block; once
per stop (stop_hook_active); any error: no decision. Codex and Antigravity get the same check inside
zcc_evidence_gate.py.

    python zcc_done_gate.py --tool claude
"""
import os
import sys
if hasattr(sys.stdout, "reconfigure"):  # Windows consoles print cp1252 when piped
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zcc_hooklib as lib  # noqa: E402

if __name__ == "__main__":
    lib.run(lib.done_answer, tool=lib.tool_arg() if "--tool" in sys.argv else "claude", kind="gate")
