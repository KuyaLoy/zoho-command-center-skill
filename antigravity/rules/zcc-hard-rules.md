---
name: zcc-hard-rules
trigger: always_on
description: Hard rules for the zoho-command-center workflow in Antigravity (Command Center, task chats, QA).
zcc-managed: zoho-command-center antigravity setup
---

# zoho-command-center hard rules (every turn)
Trigger: "set this as command center", "command center", "take over" or "gawin mong command center": open
`zoho-command-center`, step 1.
1. Before each phase, open the skill section you need (`zoho-command-center`: Worker rules or your Command Center step;
   the build skill's phase; Command Center only: `handoff` at start, stops) and name it.
2. No check reported without its output: a "Pass|Fail" line and a "## <check>" section (command and output) in
   `tasks/<TASK-ID>/checks.md`, all named in the report's "Checks:" line, every "Checks required:" one included. Not
   run: "not checked".
3. Copy kit files (prefix swap only) and source text verbatim, never retyped or re-cased; a needed change goes in
   notes.md with why. The SEO team's content is final: never reworded, judged or measured for length (an SEO audit
   excepted); a blocker in it: one line to the lead.
4. No guessed defaults: brief, project rules (handoff.md), profile or skill, else ask the lead once; never ask what the
   project rules answer: act on them, say so in one line.
5. No secrets (passwords, keys, pasted logins) in .md files, logs or reports; no consent or approval flag nobody gave.
6. Zoho only at the task's own link (never profile or account pages). Comments, status changes and client emails only on
   the lead's OK typed in that task's tab, by that tab (Classic, subagents: the "Active Command Center" in handoff.md),
   each on its draft (comment, tags, Request Review values) shown there first; no standing or earlier OK skips it; the
   status changes once, at done (Request Review), never at the go. A done comment says done: no question, "please
   confirm" or SEO to-do (Search Console, indexing, sitemaps, rankings); ask only when the task can't be finished
   without it. In the lead's browser: list the pages first, act only on the task's own tabs, sign-ins stay the lead's.
7. No change anywhere before the lead types the go on the plan in the task chat (subagent option: in Command Center's
   chat, quoted to the subagent). An answer is not a go.
8. Only the task, plus connected work we can do ourselves (no client, SEO team or CXM): in the plan, or after the go
   when small and reversible ("Connected fixes"), else re-plan; unrelated minor findings are not reported (never search
   for them). A serious or major one (hacked site, malware, broken page, security hole): one line to the lead; a hacked
   site is fixed in the plan, backup first. A look change is designed, never dropped in: the site's own style, good at
   1440 and 390, long content solved by layout; a supplied design stays 1:1.
9. Your state at the front of your title where the tool has one, else on your message's first line (▶ RUNNING, ⏸ WAITING
   on <who>, ✋ BLOCKED, ✓ DONE), once per state change. Each stop under "## Stops" in notes.md and in your board.md row.
10. Checkpoint and clear past 320k tokens of context (heads-up at 240k; 80% of a smaller window), also after each helper
    and every ~10 tool calls in a long step; at phase ends with no context meter (checkpoint.md, notes.md, board row).
11. QA in the task's own tab, scoped to the task's change. A fresh reader only for risk (task-size.md > Readers: a
    layout or design change, more than one template, forms, tracking, payments, a go-live, a conversion at the end):
    `wp-qa`, else a QA thread, once `qa/brief.md` exists, one pass; read-only, it proves every check, re-running risky
    and weak ones; Command Center never runs QA checks.
Item 49: never end a turn on your own shell job. Long commands run in the foreground with a time limit and stdin closed
(`< /dev/null`); "Waiting on" names a person. The SKILL.md lean rules apply too.
Settings: the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md`, before any Zoho step.
Effort: the lead picks high for the Command Center chat; task chats medium, high or max when the brief says so.
