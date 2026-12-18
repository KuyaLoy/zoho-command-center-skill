"""Stop hook (zcc-managed: zoho-command-center setup), 3.9.0: the idle gate (item 49).

A turn that ends "waiting on" the chat's own run, script, command or background job is sent back once: nothing wakes a
chat when its own job hangs (a conversion: wp-cli waited on stdin, the turn ended "waiting on the background seodiff run").
"Waiting on" a person, a subagent or a session passes. Once per stop (stop_hook_active); any error: no decision.
Codex and Antigravity get the same check inside zcc_evidence_gate.py.

    python zcc_idle_gate.py --tool claude
"""
import os
import sys
if hasattr(sys.stdout, "reconfigure"):  # Windows consoles print cp1252 when piped
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zcc_hooklib as lib  # noqa: E402

if __name__ == "__main__":
    lib.run(lib.idle_answer, tool=lib.tool_arg() if "--tool" in sys.argv else "claude", kind="gate")
