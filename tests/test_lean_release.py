"""3.4.0, item 18 (slim the skill): dated history left the rule text for the CHANGELOG, duplicates were merged, and
every rule still says what it said. classic.md is exempt (Classic only; it stays as it is)."""
import glob
import os
import re
import unittest

from zcc_testlib import CC_MAX_BYTES, REPO, SKILL_MAX_BYTES, SKILL_MAX_LINES, load

SKILL_DIR = os.path.join(REPO, "skills", "zoho-command-center")
LEAN_FILES = ["SKILL.md"] + sorted(
    os.path.relpath(p, SKILL_DIR).replace(os.sep, "/")
    for p in glob.glob(os.path.join(SKILL_DIR, "references", "**", "*.md"), recursive=True)
    if os.path.basename(p) != "classic.md")

# A dated tag: "learned 18 Nov 2026", "11 Dec 2026", "2026-11-27", "(the lead, 11 Dec ...)" or "(the lead's rule, 27 Nov
# ...)". "(the lead, Command Center or the client)" names who a chat waits on: it is a rule, not a tag.
DATED = re.compile(r"[Ll]earned \d|\b\d{1,2} (?:Nov|Dec) 2026|2026-1\d-\d\d|\(the lead(?:'s [a-z]+)?, \d")
# Not a tag: the board format's sample row carries a sample "Updated" time.
SAMPLE_ROW = "| ABC1-T8 Metadata | Zoho: Ready For Development |"

KEEP = (
    # SKILL.md: every rule edited or merged in 3.4.0 still says it
    ("SKILL.md", "Every other file in `references/` is named where a rule needs it"),
    ("SKILL.md", "**Always CC** (optional): one person tagged as CC only, on a last line \"CC: @<name>\", in every Zoho comment only; never in reports or chat replies to the lead."),
    ("SKILL.md", "**Lean plans**: keep to the size's length; no hour or time estimates; detail goes in notes.md."),
    ("SKILL.md", "S work that only reads or checks needs no go: do it and report."),
    ("SKILL.md", "**Chat or subagent**: command-center.md step 2; a fresh chat per new task or release."),
    ("SKILL.md", "your tab does the whole task, Zoho steps and client emails included, each on the lead's OK there"),
    ("SKILL.md", "`Mode: Command Center` is Lean: each task gets its own tab, which does everything."),
    ("SKILL.md", "**Real times only**: every time in notes, reports, EOD lines and messages comes from the clock (`date`), never estimated or rounded"),
    ("SKILL.md", "**How we talk: fast, without losing quality**."),
    ("SKILL.md", "Quality stays fixed: senior-level best practice, a backup before any change, never a skipped check; faster means fewer messages."),
    ("SKILL.md", "your title prefix (hard rule 9; a created chat starts as WAITING); a box only for a new decision"),
    ("SKILL.md", "**Ask the lead only for real decisions or blockers**: the plan go, the comment OK, a sign-in, missing information; ask the client only through the Zoho comment or reply draft."),
    ("SKILL.md", "**Lean and clean code, safe bulk scripts**: before writing code or a bulk script, open `references/code-quality.md`"),
    ("SKILL.md", "**Helper skills**: task, QA and build chats use them when installed, for the task only (no extra scope or steps)"),
    ("SKILL.md", "**Everything about a task happens in its task tab**: the lead talks to each tab directly (questions, plan, go, \"OK post\"; hard rules 6 and 7); Command Center never relays or reviews."),
    ("SKILL.md", "**Gos**: hard rule 7 (open `references/how-we-talk.md` > Gos and messages before you relay or take a go)."),
    ("SKILL.md", "**Don't complicate the task: do only what was assigned** (hard rule 8): no extra scope, tasks or questions."),
    ("SKILL.md", "**Only the task, straightforward** (open `references/how-we-talk.md` > Only the task when a question comes up): the task and its source verbatim; sensible defaults decided and listed."),
    ("SKILL.md", "\"Recommended additions\" at the plan, one line from what you already know, never a review of the five areas; anything that changes the work said at once."),
    ("SKILL.md", "Anything NOT connected to the task: don't act on it or ask anyone about it"),
    ("SKILL.md", "only what you saw while doing the task, never searched for (the lead's team decides those after submission, only ones we can fix ourselves)"),
    ("SKILL.md", "**Except a serious one** (a hacked site, malware, injected spam, a backdoor): hard rule 8, the lead told at once"),
    ("SKILL.md", "**No change before the go** (hard rule 7; open `references/how-we-talk.md` > No change before the go when an answer could look like a go): backups run after it."),
    ("SKILL.md", "**The project folder is the site**: a local copy goes in the project folder itself (`<folder>.test`), backups in `tasks/<TASK-ID>/backup/`"),
    ("SKILL.md", "Never type passwords or create accounts: the lead does all sign-ins (cPanel, WP admin) in Chrome (hard rules 5 and 6)."),
    ("SKILL.md", "**Deleting, live form tests, browser tabs, handoff files**: open `references/safety.md` before you delete anything, test a live form, close a tab or write handoff files, and follow it."),
    ("SKILL.md", "In `references/command-center.md`: steps 1 to 7, \"Switching tools\" and Command Center's Context watch part"),
    ("SKILL.md", "## Context watch: never let a task chat hit auto-compact"),
    ("SKILL.md", "No meter: warn at every phase end. Claude: 400k window; 500k or 1M as the plan names."),
    ("SKILL.md", "Investigate by reading only (hard rule 7)"),
    ("SKILL.md", "where the site goes (The project folder is the site)"),
    ("SKILL.md", "end your turn (S read-only work: Task size and effort)."),
    ("SKILL.md", "every change, local or live, only after the go (hard rule 7; relayed: only in the subagent option)"),
    ("SKILL.md", "**Cheaper checks, with proof**: the pass/fail list in `tasks/<TASK-ID>/checks.md` (`references/brief.md`) is the check"),
    ("SKILL.md", "**Lean tool output**: output over about 50 lines goes to a file in `tasks/<TASK-ID>/logs/`"),
    ("SKILL.md", "in `board.md` only your own row, with board.py."),
    ("SKILL.md", "**Stops go to the board** (Classic: every stop to Command Center, classic.md), never to Command Center:"),
    ("SKILL.md", "Every stop (No silent idle), the lead's own turns included: hard rule 9"),
    ("SKILL.md", "**Re-plan**: open `references/how-we-talk.md` > Re-plan when the lead answers with changes or reality differs."),
    ("SKILL.md", "**Close-out** (open `references/close-out.md` at QA 0 and follow it): the OK message, then on \"OK post\" the Zoho steps"),
    ("SKILL.md", "open `references/qa-chat.md` > The fresh reader and follow it."),
    # where a merged rule's full text lives (SKILL.md now points there)
    ("references/how-we-talk.md", "none is built without the lead's OK"),
    ("references/how-we-talk.md", "Anything else that changes the work (a risk, a blocker, a better way): one line as soon as it is known, never first at done"),
    ("references/how-we-talk.md", "an \"approved\" typed there approves only the briefs"),
    ("references/how-we-talk.md", "rewrites those plan.md steps in place"),
    ("references/how-we-talk.md", "Ask the lead only about real blockers"),
    ("references/how-we-talk.md", "Backups, live ones too, are plan steps run after the go."),
    ("references/safety.md", "only by explicit IDs, after a dry-run list, a count check and a"),
    ("references/safety.md", "never one an AI drives"),
    ("references/safety.md", "Command Center is their only writer once task chats exist"),
    ("references/close-out.md", "Request Review"),
    ("references/qa-chat.md", "**One consolidated list** per pass"),
    ("references/task-size.md", "a chat cannot raise its own"),
    ("references/task-size.md", "**Max for a plan that needs deep judgement**: every L plan"),
    ("references/code-quality.md", "the plan pulls a fresh copy from live after the go"),
    ("references/command-center.md", "a background subagent of yours for read-only work"),
    ("references/command-center.md", "Switching tools > Taking over"),
    ("references/command-center.md", "An old layout (the board still in handoff.md; not Classic): migrating is an option in the brief"),
    ("references/close-out.md", "the comment, the tags, the Request Review values and any email"),
    # references: every rule whose dated tag moved to the CHANGELOG, by its words after the edit
    ("references/brief.md", "or a checks list (Worker rules). Simplify a long request first: sent"),  # intro
    ("references/brief.md", "**Where and access** (command-center.md step 2, from the lead's"),  # Where and access
    ("references/brief.md", "**From the comments** (often the real details are only in the Zoho"),  # From the comments
    ("references/brief.md", "**Scope, read first, pitfalls**: the exact pages, files or posts in"),  # Scope, read first, pitfalls
    ("references/brief.md", "**Design skill** (design work always uses a design skill): only for a"),  # Design skill
    ("references/brief.md", "(Worker rules: Lean tool output): over about 50 lines, the code block"),  # Long output stays out
    ("references/brief.md", "**Evidence that can fail**: the output shows the value it compares"),  # Evidence that can fail
    ("references/builds.md", "**Retired**: new builds run in one task chat with the"),  # Retired
    ("references/builds.md", "file adds the build rules. ## Who is who - **Lead chat:** the task"),  # intro
    ("references/close-out.md", "The task tab closes its own task; Classic keeps this in Command"),  # intro
    ("references/close-out.md", "**QA 0 first, every size**: M and L after the fresh reader's 0"),  # QA 0 first, every size
    ("references/close-out.md", "on its list (pass 1, a pass 2 only for its fixes, a pass 3 only for"),  # QA 0 first, every size
    ("references/close-out.md", "**Re-check the task's Zoho comments** as text, only those newer than"),  # Re-check the task's Zoho comments
    ("references/close-out.md", "A WordPress go-live: convert-to-wordpress's Nova readiness check"),  # A WordPress go-live
    ("references/close-out.md", "only the lead can tell. ## The OK message (one message, in this tab)"),  # A WordPress go-live
    ("references/close-out.md", "**Draft first, always**: the lead says what to change before anything"),  # Draft first, always
    ("references/close-out.md", "**The comment**, short, in this shape and nothing more: the greeting"),  # The comment
    ("references/close-out.md", "a last line \"CC: @<name>\", in Zoho comments only. 3. **Request"),  # The tags (Always CC)
    ("references/close-out.md", "**Status follows the work**: the start transition was done at the go"),  # Status follows the work
    ("references/code-quality.md", "**Lean code**: before writing code, use what already exists (the"),  # Lean code
    ("references/code-quality.md", "**Clean code** (reusable, simple, best practice, no spaghetti; task,"),  # Clean code
    ("references/code-quality.md", "**Bulk scripts are safe to re-run**: items a script creates carry a"),  # Bulk scripts are safe to re-run
    ("references/code-quality.md", "**A local copy is outdated until shown otherwise** (the lead often"),  # A local copy is outdated until shown otherwise
    ("references/code-quality.md", "**The project folder is the site** (a copy in a sibling folder splits"),  # The project folder is the site
    ("references/context-watch.md", "warns the lead itself (Classic: `classic.md`). Never a chat under a"),  # intro
    ("references/context-watch.md", "**400k by default, 500k or 1M when the task needs it**: Claude chats (the app and Claude Code) run"),  # 400k, 500k at most
    ("references/context-watch.md", "\"to have room for the next step\". - **60%:** one heads-up line to the"),  # Under 60%
    ("references/context-watch.md", "**One task, one tab** (no continuation tab the chat starts and"),  # One task, one tab
    ("references/context-watch.md", "**The line comes before the button** (a line said after the click is"),  # The line comes before the button
    ("references/context-watch.md", "(checkpoint.md is the one start file): - Write"),  # The checkpoint
    ("references/context-watch.md", "**Real times in the checkpoint**: run `date` when you write it and"),  # Real times in the checkpoint
    ("references/context-watch.md", "**A bare `continue`** (Claude app): a tab whose first message after a"),  # A bare continue
    ("references/context-watch.md", "(its own reads stay small: a new Claude chat's base is about 25% of"),  # The continuing chat
    ("references/helper-skills.md", "Used by task, QA and build chats when installed; otherwise the"),  # intro
    ("references/helper-skills.md", "**1:1 guard**: impeccable, unslop-anything and hallmark never run on"),  # 1:1 guard
    ("references/helper-skills.md", "Design work uses a design skill, and one is installed when none"),  # Design skill
    ("references/helper-skills.md", "the same check as the skills audit (source and licence pinned to a"),  # Design skill > None fits
    ("references/leads-portal.md", "**What it is** (hosting mail sometimes fails, so the company keeps"),  # What it is
    ("references/qa-chat.md", "One chat does everything per task, no separate QA or tester: the task"),  # intro
    ("references/qa-chat.md", "**Scope lock** (\"the goal is our task\"): before pass 1, qa/brief.md"),  # Scope lock
    ("references/qa-chat.md", "**QA size**: qa/brief.md names one, and it sets the widths and the"),  # QA size
    ("references/qa-chat.md", "(at most 3)**: pass 1 always runs, and it is the only full sweep."),  # The loop
    ("references/qa-chat.md", "**In the background**: while the fresh reader runs, draft report.md"),  # In the background
    ("references/qa-chat.md", "**Decisions for the lead**: the reader's \"Decisions for the lead\""),  # Decisions for the lead
    ("references/qa-chat.md", "**Not checked**: report.md's \"not checked\" line also names any"),  # Not checked (task tab)
    ("references/qa-chat.md", "**Findings a script could catch**: each becomes a check line in this"),  # Findings a script could catch
    ("references/qa-chat.md", "**Read-only**: never fixes, posts or changes a status. Check every"),  # Read-only
    ("references/qa-chat.md", "**Proves every check itself, re-runs what can be wrong** (never a"),  # Proves every check itself
    ("references/qa-chat.md", "**Only the scope list**: the pages, files or posts in qa/brief.md's"),  # Only the scope list
    ("references/qa-chat.md", "**Risk tiers**: verify checks.md's evidence and re-run only the risky"),  # Risk tiers
    ("references/qa-chat.md", "**Budget per pass** (QA size): about 15 tool calls for S or a page on"),  # Budget per pass
    ("references/qa-chat.md", "**Responsive** (it should look right from desktop to phone, not every"),  # Responsive
    ("references/qa-chat.md", "1440 and 390 only. No pixel diff unless the brief or the lead says"),  # Responsive
    ("references/qa-chat.md", "what their fixes touched; anything new it notices goes under \"Seen"),  # One consolidated list
    ("references/qa-chat.md", "**Decisions for the lead, not findings**: a decision logged in"),  # Decisions for the lead, not findings
    ("references/qa-chat.md", "**Not checked**: the reply's \"Not checked\" line names what was not"),  # Not checked (fresh reader)
    ("references/qa-chat.md", "**Converges**: one full run, then the fixed items and the changed"),  # Converges
    ("references/qa-chat.md", "then the lead's list (The loop). - **A QA thread** (tools without"),  # Converges
    ("references/safety.md", "SKILL.md says when to open each part. ## Deleting records - Delete"),  # intro
    ("references/safety.md", "Tag scratch content with one marker. ## Live form tests, browser tabs"),  # Deleting records
    ("references/safety.md", "even for the lead's own clicks. Never get around a CAPTCHA. - Browser"),  # Live form tests
    ("references/safety.md", "(close-out.md). Tabs out of reach: name them. - Handoff files at the"),  # Browser tabs
    ("references/safety.md", "The board (`board.md`) is the one shared root file: each task tab"),  # Handoff files
    ("references/safety.md", "**No cPanel** (the brief's \"Where and access\" line says \"cPanel:"),  # No cPanel
    ("references/safety.md", "**Except a serious one**: a hacked site, malware, injected spam or a"),  # Except a serious one
    ("references/task-size.md", "SKILL.md says when to open each part. ## Effort - **Effort by need.**"),  # intro
    ("references/task-size.md", "**Effort by need.** The size table in SKILL.md shows it; the brief"),  # Effort by need
    ("references/task-size.md", "By difficulty, not by task type. Easy or minor = medium: a minor SEO"),  # Task chats and subagents: medium by default
    ("references/task-size.md", "**Escalate at a hard point, in one jump to max**: a step that failed"),  # Escalate at a hard point
    ("references/task-size.md", "**Max for a plan that needs deep judgement**: every L plan, and an M"),  # Max for a plan that needs deep judgement
    ("references/task-size.md", "**Usage pacing**: at most 2 chats working at once (review chats"),  # Usage pacing
    ("references/task-size.md", "weekly limit; the tab saves and tells the lead (context-watch.md >"),  # Usage pacing
    ("references/task-size.md", "another stack): one task chat builds it with the figma-to-wordpress"),  # Builds
    ("references/how-we-talk.md", "SKILL.md says when to open each part. ## Versions and waiting - **Use"),  # intro
    ("references/how-we-talk.md", "**Use the newest skill version**: Command Center on its first turn"),  # Use the newest skill version
    ("references/how-we-talk.md", "(Command Center, in tools that have one). One decision, the first"),  # The next-step box only for a new decision
    ("references/how-we-talk.md", "**One way per reply, never both**: a new chat to open (a task tab, a"),  # One way per reply, never both
    ("references/how-we-talk.md", "(context-watch.md \"At 80%\"); that is not a second way. ## Stops,"),  # One way per reply, never both
    ("references/how-we-talk.md", "**No silent idle**: a turn that stops without the work going on (plan"),  # No silent idle
    ("references/how-we-talk.md", "the recap opens with the stop reason. No FYIs or duplicates. Classic:"),  # No silent idle
    ("references/how-we-talk.md", "**Record each stop on the board**, whoever started the turn, never to"),  # Record each stop on the board
    ("references/how-we-talk.md", "(Classic: Command Center does it at \"GO: <TASK-ID>\"). Right after"),  # At the go, a Zoho task's own chat moves its status
    ("references/how-we-talk.md", "by the receiving chat's safety checks: then ask the lead in one line"),  # Gos and messages
    ("references/how-we-talk.md", "never a task's plan. - A message to a chat that is working is queued"),  # Gos and messages
    ("references/how-we-talk.md", "**Vocalise early**: a task that builds or changes a website names, at"),  # Vocalise early
    ("references/how-we-talk.md", "**Form attribution is the company standard**: the 11 labelled"),  # Form attribution is the company standard
    ("references/how-we-talk.md", "After the go too: an instruction from the lead that changes the"),  # Re-plan
    ("references/how-we-talk.md", "sends it nothing (Classic: classic.md). In any other tool, read your"),  # Your tool
    ("references/tool-map.md", "file**: - `tool-map/claude.md`: the Claude desktop app (Code tab,"),  # intro
    ("references/tool-map/claude.md", "never: every stop goes on the board (`board.py set`) and under \"##"),  # A task tab messages Command Center
    ("references/tool-map/claude.md", "Record a stop on the board (task chats) | `python <this skill's"),  # Record a stop on the board
    ("references/tool-map/claude.md", "the lead's list (qa-chat.md) | the tab writes each returned list to"),  # The QA loop
    ("references/tool-map/codex.md", "never: every stop goes on the board (`board.py set`) and under \"##"),  # A task tab messages Command Center
    ("references/tool-map/codex.md", "Record a stop on the board (task chats) | the same in the shell | the"),  # Record a stop on the board
    ("references/tool-map/codex.md", "the lead's list (qa-chat.md) | the tab writes each returned list to"),  # The QA loop
    ("references/tool-map/antigravity.md", "never: every stop goes on the board (`board.py set`) and under \"##"),  # A task tab messages Command Center
    ("references/tool-map/antigravity.md", "Record a stop on the board (task chats) | the same through"),  # Record a stop on the board
    ("references/tool-map/antigravity.md", "the lead's list (qa-chat.md) | | Stop a chat | the lead stops it | |"),  # The QA loop
    ("references/tool-map/t3.md", "never: every stop goes on the board (`board.py set`) and under \"##"),  # A task tab messages Command Center
    ("references/tool-map/t3.md", "Record a stop on the board (task chats) | the same where the tool"),  # Record a stop on the board
    ("references/tool-map/t3.md", "the lead's list (qa-chat.md); a QA thread writes qa-<pass>.md itself,"),  # The QA loop
    ("references/tool-map/claude.md", "[verified: the lead saw it in T3; the provider and the call are not"),  # Rename your own chat
    ("references/tool-map/t3.md", "[verified: the lead saw it in T3; the provider and the call are not"),  # Rename your own chat
    ("references/tool-map/claude.md", "The context window (Claude) | every chat runs with an auto-compact"),  # The context window
    ("references/tool-map/claude.md", "The same skills, plugins and `~/.claude/CLAUDE.md` as the desktop"),  # Claude Code in an IDE or terminal
    ("references/tool-map/antigravity.md", "Skills in Antigravity load only when the model judges them relevant,"),  # Antigravity mode
    ("references/tool-map/antigravity.md", "the only copy, and installs the `task-worker` and `wp-qa` agents and"),  # Setup, once per machine
    ("references/tool-map/antigravity.md", "with the start line (`/zoho-command-center ` in front), which the"),  # Task chats are conversations
    ("references/tool-map/antigravity.md", "never creates them. The brief names the build skill to open before"),  # Task chats are conversations
    ("references/tool-map/antigravity.md", "**Evidence gate**: a Stop hook sends a chat back once when its DONE,"),  # Evidence gate
    ("references/tool-map/codex.md", "the start line (`$zoho-command-center ` in front), with the skill"),  # Codex mode
    ("references/tool-map/codex.md", "never creates task threads (the lead uses the desktop app). Subagents"),  # Codex mode
    ("references/tool-map/shared.md", "**The start line**: in every tool but the Claude app (there one"),  # The start line
    ("references/tool-map/shared.md", "never both: command-center.md step 2), Command Center writes the"),  # The start line
    ("references/tool-map/shared.md", "Off by default: subagent plans, gos and results all flow into Command"),  # Subagent mode
    ("references/tool-map/shared.md", "**Report once per state change**: one RUNNING line when a subagent"),  # Report once per state change
    ("references/tool-map/shared.md", "Antigravity drives the lead's Chrome through the Chrome DevTools MCP,"),  # Browser rules
    ("references/tool-map/t3.md", "T3 Code is a desktop app that runs the real tools as its providers:"),  # T3 Code
    ("references/command-center.md", "You are the front desk. You take each task in, ask the lead what only"),  # intro (front desk)
    ("references/command-center.md", "**Stateless and short-lived** (a Command Center open all day re-reads"),  # Stateless and short-lived
    ("references/command-center.md", "**Full at 80%**: no percentages and no heads-up. At 80% context (no"),  # Full at 80%
    ("references/command-center.md", "Claude app (no paste line): \"Command Center is full: files are"),  # Full at 80%
    ("references/command-center.md", "**Effort** (task-size.md > Effort: who runs at which level): you run"),  # Effort
    ("references/command-center.md", "**Lean Command Center** (big tool output in the chat fills the"),  # Lean Command Center
    ("references/command-center.md", "A takeover reads only what Switching tools > Taking over, step 1,"),  # Lean Command Center
    ("references/command-center.md", "**Zoho in the browser, text first** (step 2, and the task tab's"),  # Zoho in the browser, text first
    ("references/command-center.md", "**Look first**: check the folder for handoff.md,"),  # 1. Look first
    ("references/command-center.md", "**The lead's phrase alone is enough** (no long prompt to set up or"),  # 1. The lead's phrase alone is enough
    ("references/command-center.md", "also asks for the old chat's archive; in Codex also"),  # 1. The lead's phrase alone is enough
    ("references/command-center.md", "drafts are still shown first (hard rule 6).\" Record any new one there"),  # 1. The takeover brief
    ("references/command-center.md", "Existing Command Center project: take over (Switching tools > Taking"),  # 1. Existing Command Center project
    ("references/command-center.md", "**Catch up from the board** (task tabs write their own rows and EOD"),  # 1. Catch up from the board
    ("references/command-center.md", "**Archive finished tabs quietly**: after the lead's first command at"),  # 1. Archive finished tabs quietly
    ("references/command-center.md", "**every comment, oldest to newest** (often the real details are only"),  # 2. Read it
    ("references/command-center.md", "**Ask once, then the brief**: before the brief, ask the lead"),  # 2. Ask once, then the brief
    ("references/command-center.md", "**Where and access**: decide live or local from his answers, and put"),  # 2. Where and access
    ("references/command-center.md", "**Where does it go? One task, one chat**: check the board (and its"),  # 2. Where does it go? One task, one chat
    ("references/command-center.md", "**Chat or subagent**: its own chat for work that needs the lead's go,"),  # 2. Chat or subagent
    ("references/command-center.md", "**All rules at the plan** (a rule that arrives mid-build reopens"),  # 2. All rules at the plan
    ("references/command-center.md", "**One way to open the tab, never two**: write the brief and the board"),  # 2. One way to open the tab, never two
    ("references/command-center.md", "from the brief (he opens task chats himself and they start at the"),  # 2. Every other tool
    ("references/command-center.md", "**Brief**: rewrite the request as a brief of about 8 lines in the"),  # 2. Brief
    ("references/command-center.md", "**QA is the task tab's**: it tests its own work and ends with a fresh"),  # 2. QA is the task tab's
    ("references/command-center.md", "**A question, or a stuck tab** (Classic: classic.md, steps 3 to 6)."),  # 3. A question, or a stuck tab
    ("references/command-center.md", "only for client-facing errors; QA 0, or the lead's word on the list"),  # 5. QA happens in the task tab
    ("references/command-center.md", "at the project root (Classic: handoff.md's `## Task chats`): `## Open"),  # 7. Command Center handoff
    ("references/command-center.md", "No complicated transfer; one person uses these chats, never two at"),  # Switching tools
    ("references/command-center.md", "**Read only, then wait for the lead's command**: 1. Read light and"),  # Switching tools > Taking over
    ("references/command-center.md", "Read light and read only: takeover_brief.py's draft,"),  # Switching tools > Taking over, step 1
    ("references/command-center.md", "Right after the brief, without asking: archive the old Command Center"),  # Switching tools > Taking over, step 3
    ("references/command-center.md", "archives the old chat too; never words he did not type. Try once."),  # Switching tools > Taking over, step 3
    ("references/command-center.md", "Refused or blocked (e.g. by auto mode): in the Claude app, one button"),  # Switching tools > Taking over, step 3
    ("references/tool-map/claude.md", "(qa-chat.md) | the tab writes each returned list to qa/qa-<pass>.md,"),  # The QA loop
    ("references/tool-map/codex.md", "(qa-chat.md) | the tab writes each returned list to qa/qa-<pass>.md,"),  # The QA loop
    ("references/tool-map/claude.md", "(context-watch.md: the line comes before the button, never after the"),  # Continue after an 80% checkpoint
    ("references/context-watch.md", "then carry on.\", so the lead can copy it from the board too) up to"),  # The checkpoint
    ("references/code-quality.md", "and by the review. - **Lean code**: before writing code, use what"),  # intro
    ("references/command-center.md", "Then set up or take over at once as Look first says (an existing"),  # 1. The lead's phrase alone is enough
    ("references/command-center.md", "No subagent. - **Claude desktop app (Lean):** the button. The"),  # 2. One way to open the tab, never two
    ("references/command-center.md", "The tab checks its own level against the brief and asks the lead to"),  # Effort
    ("references/command-center.md", "A local copy that exists counts as outdated until shown otherwise"),  # 2. Where and access
    ("references/command-center.md", "(close-out.md, after the lead's \"OK post\" there). You change nothing"),  # 6. The close-out happens in the task tab
    ("references/command-center.md", "Lean output applies here too: output over about 50 lines goes to a"),  # Lean Command Center
    ("references/command-center.md", "**Every other tool**: give the lead one line to paste into a new chat"),  # 2. Every other tool
    ("references/how-we-talk.md", "**Never end a turn waiting for another chat to go idle**. Check its"),  # x
    ("references/how-we-talk.md", "**RUNNING, not stopped**: a turn that ends while the chat's own work"),  # x
    ("references/how-we-talk.md", "**State at the front of the title**: a chat keeps its state as a"),  # x
    ("references/how-we-talk.md", "**No change before the go**. Before the lead's go on the plan, only"),  # x
    ("references/how-we-talk.md", "**Only the task, straightforward**. Follow the task and its source"),  # x
)


def flat(text):
    return " ".join(text.split())


def rule_history():
    text = load(os.path.join(REPO, "CHANGELOG.md"))
    m = re.search(r"^## Rule history \(moved from the skill text in 3\.4\.0\)\n(.*?)(?=^## )", text, re.M | re.S)
    return text, m


class NoDatedTagTest(unittest.TestCase):  # (a)
    def test_lean_files_hold_no_dated_tag(self):
        for rel in LEAN_FILES:
            for n, line in enumerate(load(os.path.join(SKILL_DIR, rel)).splitlines(), 1):
                if SAMPLE_ROW in line:
                    continue
                self.assertIsNone(DATED.search(line), "%s:%d: %s" % (rel, n, line[:100]))

    def test_classic_is_unchanged_and_exempt(self):
        self.assertNotIn("references/classic.md", LEAN_FILES)
        self.assertTrue(DATED.search(load(os.path.join(SKILL_DIR, "references", "classic.md"))))


class RuleHistoryTest(unittest.TestCase):  # (b)
    def test_section_sits_before_the_version_entries(self):
        text, m = rule_history()
        self.assertIsNotNone(m)
        self.assertLess(m.start(), text.index("## [Unreleased]"))

    def test_every_line_names_an_existing_file(self):
        _, m = rule_history()
        lines = [l for l in m.group(1).splitlines() if l.startswith("- ")]
        self.assertGreaterEqual(len(lines), 150)
        for line in lines:
            path = line[2:].split(" > ", 1)[0]
            self.assertTrue(os.path.isfile(os.path.join(SKILL_DIR, path)), line[:100])
            self.assertIn(": ", line.split(" > ", 1)[1], line[:100])

    def test_tags_kept_verbatim(self):
        _, m = rule_history()
        for words in ('SKILL.md > Worker rules > Cheaper checks, with proof: (learned 19 and 24 Nov 2026: 80 to 200 '
                      'calls per task chat; checks never run)',
                      "references/command-center.md > Zoho in the browser, text first: learned 19 Nov 2026: a "
                      "Command Center made 165 calls with 36 screenshots on one task",
                      "references/context-watch.md > 400k, 500k at most: (3.1.0, the lead, 11 Dec 2026: \"add it in "
                      "skill for claude to use 400 or 500k\")"):
            self.assertIn(words, m.group(1))


class KeepTest(unittest.TestCase):  # (c)
    def test_every_edited_or_merged_rule_still_says_it(self):
        texts = {}
        for rel, words in KEEP:
            if rel not in texts:
                texts[rel] = flat(load(os.path.join(SKILL_DIR, rel)))
            self.assertIn(flat(words), texts[rel], rel)

    def test_hard_rules_block_untouched(self):
        skill = load(os.path.join(SKILL_DIR, "SKILL.md"))
        for n in range(1, 12):
            self.assertRegex(skill, r"\n%d\. " % n)


class CapsTest(unittest.TestCase):  # (d)
    def test_skill_md(self):
        path = os.path.join(SKILL_DIR, "SKILL.md")
        text = load(path)
        self.assertLessEqual(os.path.getsize(path), SKILL_MAX_BYTES)
        self.assertLessEqual(len(text.splitlines()), SKILL_MAX_LINES)
        self.assertLessEqual(SKILL_MAX_BYTES, 20050)  # 21,691 before item 18
        body = text.split("\n---\n", 1)[1]
        for line in body.splitlines():
            if not line.startswith("|"):
                self.assertLessEqual(len(line), 120, line[:60])

    def test_command_center_md(self):
        self.assertLessEqual(os.path.getsize(os.path.join(SKILL_DIR, "references", "command-center.md")), CC_MAX_BYTES)
        self.assertLessEqual(CC_MAX_BYTES, 26800)  # 29,513 before item 18: at least 10% smaller


if __name__ == "__main__":
    unittest.main()
