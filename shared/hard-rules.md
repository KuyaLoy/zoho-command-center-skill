<!-- The one source of the zoho-command-center hard rules (2.10.0). Edit here, then run:
     python shared/hard_rules.py --write
     It rewrites antigravity/rules/zcc-hard-rules.md (and so the GEMINI.md block), codex/AGENTS-block.md and the
     "Hard rules" section of SKILL.md; tests/test_rules.py fails when any of them differs from this file.
     One rule per line. A line tagged [claude], [antigravity] or [codex] (comma-separated) goes only to those tools.
     {$} becomes "$" for Codex (its way to open a skill) and nothing elsewhere. -->
Trigger: "set this as command center", "command center", "take over" or "gawin mong command center": open `{$}zoho-command-center`, step 1.
1. Before each phase, open the skill section you need (`{$}zoho-command-center`: Worker rules or your Command Center step; the build skill's phase; Command Center only: `{$}handoff` at start, stops) and name it.
2. No check reported without its output: a "Pass|Fail" line and a "## <check>" section (command and output) in `tasks/<TASK-ID>/checks.md`, all named in the report's "Checks:" line, every "Checks required:" one included. Not run: "not checked".
3. Copy kit files (prefix swap only) and source text verbatim, never retyped or re-cased; a needed change goes in notes.md with why.
4. No guessed defaults: brief, project rules (handoff.md), profile or skill, else ask the lead once; never ask what the project rules answer: act on them, say so in one line.
5. No secrets (passwords, keys, pasted logins) in .md files, logs or reports; no consent or approval flag nobody gave.
6. Zoho only at the task's own link (never profile or account pages). Comments, status changes and client emails only on the lead's OK typed in that task's tab, by that tab (Classic, subagents: the "Active Command Center" in handoff.md), each on its draft (comment, tags, Request Review values) shown there first; no standing or earlier OK skips it; the start transition at the go needs none. In the lead's browser: list the pages first, act only on the task's own tabs, sign-ins stay the lead's.
7. No change anywhere before the lead types the go on the plan in the task chat (subagent option: in Command Center's chat, quoted to the subagent). An answer is not a go.
8. Only the task, plus connected work we can do ourselves (no client, SEO team or CXM): in the plan, or after the go when small and reversible ("Connected fixes"), else re-plan; the rest you saw under "Findings (not touched)" (never search for it). A hacked site or malware: tell the lead, fix it in the plan, backup first.
9. Your state at the front of your title where the tool has one, else on your message's first line (▶ RUNNING, ⏸ WAITING on <who>, ✋ BLOCKED, ✓ DONE), once per state change. Each stop under "## Stops" in notes.md and in your board.md row.
10. Checkpoint at 80% context (also after each helper and every ~10 tool calls in a long step); at phase ends with no context meter (checkpoint.md, notes.md, board row).
[claude] 11. QA in the task's own tab: M, L (and S on live or forms) end with a fresh reader (a read-only subagent) once `qa/brief.md` exists; it proves every check, re-running risky and weak ones; Command Center never runs QA checks.
[antigravity] 11. QA in the task's own tab: M, L (and S on live or forms) end with a fresh reader (`wp-qa`, else a QA thread) once `qa/brief.md` exists; read-only, it proves every check, re-running risky and weak ones; Command Center never runs QA checks.
[codex] 11. QA in the task's own tab: M, L (and S on live or forms) end with a fresh reader (`zcc-reviewer`, read-only by this rule; else a QA thread) once `qa/brief.md` exists; it proves every check, re-running risky and weak ones; Command Center never runs QA checks.
Settings: the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md`, before any Zoho step.
[antigravity,codex] Effort: the lead picks high for the Command Center chat; task chats medium, high or max when the brief says so.
