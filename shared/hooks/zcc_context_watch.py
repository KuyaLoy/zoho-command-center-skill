"""Context watch hook (zcc-managed: zoho-command-center setup), 3.7.0.

After each tool call and each message of the lead, it reads the chat's context from the transcript (3.11.0): one line at
240k tokens, "stop at the next safe point, checkpoint and clear" at 320k (60% and 80% of the window, capped at 400k),
the stop again every 20k (3.13.0), re-armed below the heads-up.
Claude: the last answer's usage against the auto-compact window in settings.json ("auto" or none: 400k); Codex: the rollout's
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
