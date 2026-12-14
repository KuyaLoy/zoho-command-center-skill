"""Context watch hook (zcc-managed: zoho-command-center setup), 3.7.0.

After each tool call and each message of the lead, it reads the chat's context % from the transcript: one line at
60%, "stop at the next safe point and save" at 80% (70% after 10 points in one turn), each once, re-armed below 60%.
Claude: the last answer's usage against the auto-compact window in settings.json (default 400k); Codex: the rollout's
last token_count. Any error: no output (logged in the temp folder's zcc-context/errors.log), never a blocked turn.

    python zcc_context_watch.py --tool claude|codex
"""
import os
import sys
if hasattr(sys.stdout, "reconfigure"):  # Windows consoles print cp1252 when piped
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zcc_hooklib as lib  # noqa: E402

if __name__ == "__main__":
    lib.run(lib.context_answer, kind="context")
