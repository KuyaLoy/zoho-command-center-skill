# Context watch (task chat)

The task tab watches its own context and usage and warns the lead itself (3.0.0, the lead's rule, 27 Nov 2026;
replaces the 17 Nov thresholds of 50% and 75% with a reset by Command Center, which Classic keeps: `classic.md`).
3.1.0 (the lead, 11 Dec 2026: "never use chat under chat"): one task, one tab; the tab continues in itself.

## The window (Claude)

- **400k, 500k at most** (3.1.0, the lead, 11 Dec 2026: "add it in skill for claude to use 400 or 500k"): Claude
  chats (the app and Claude Code) run with an auto-compact window of 400k; an L task may use 500k when its plan
  expects a long build. Every turn re-reads the whole chat, so a lighter chat costs less per turn.
- Command Center's first turn and a task tab's first reply read `contextWindow` from `get_usage` (tool map: The
  context window). Above 500,000: one line to the lead, "Context window is <n>k: run /autocompact 400000 (skill rule:
  400-500k)". A chat cannot set it itself. Other tools: their own setting, unchanged.

## Context watch (task chat)

Why: a task chat that ran to 100% auto-compacted mid-work, lost track and broke a website. So the tab stops early, at a
safe point, from a checkpoint on disk, and carries on from it. Auto-compact starts at the tool's auto-compact point
(`get_usage`'s `autoCompactsAtPercent`; 92% at 400k); the 80% stop always comes first.

Thresholds (the tab's context %; read it before each step of the plan and after any big step, tool map):
- **Under 60%:** keep working. Never checkpoint earlier "to have room for the next step" (learned 17 Nov 2026).
- **60%:** one heads-up line to the lead, then keep working: "Context <n>%: I stop and save at 80%."
- **80%** (the lead's limit): stop at the next safe point, write the checkpoint (below) and continue as "One task,
  one tab" says. Never work on past 85%.
- **Fast growth** (10% or more in one turn, e.g. with subagents): from 70%, stop at the next safe point.
A safe point = no half-done edit, upload, import, migration or deploy; files saved; the site in a working state; and
no subagent the tab started is still working (a fresh start knows nothing of them).

**One task, one tab** (3.1.0; replaces the 3.0.4 continuation tab the chat started and detached). The order:
1. **Stay under 80%:** heavy reading, research, long build steps and every QA pass run as this tab's own subagents
   (inside the tab, no sidebar row), each returning a short answer; output over about 50 lines goes to `logs/`
   (Worker rules: Lean tool output).
2. **At 80%, clear and continue in the same tab** (Claude app and Claude Code): write the checkpoint (below), then in
   the Claude app, with no paste line, say "⚠ Context 80%: checkpoint saved." and give one button, [Clear and continue
   here]. The click is the lead's ask: first say the line he will type next, "Continue task <ID>: read
   tasks/<ID>/checkpoint.md, then carry on.", then call `clear_session` ("self") (tool map: Continue after an 80%
   checkpoint). The clear happens when the turn ends: the same sidebar row, title, folder and settings, and the old
   chat stays reachable through "Resume previous session". The lead types that line in the same tab and it resumes
   from checkpoint.md. Claude Code in an IDE or terminal: give that line; the lead types `/clear` in the same chat,
   then the line.
3. **Only if the clear is refused or the tool has none:** the paste line below, which the lead uses to open one new
   top-level tab "<TASK-ID> (2)" himself. Never a side session, nested tab or chat started by a chat for a
   continuation. A later continuation stays in that tab the same way, never a "(3)" under a "(2)".

**No meter** (Antigravity, T3 Code, sometimes Claude Code in an IDE): warn at every phase end and whenever the chat is
clearly long (many big outputs, a long build phase), and say it is approximate: "Context: no meter here, about <n>%
(approximate)". A phase end is always a checkpoint there.

**The checkpoint** (checkpoint.md is the one start file, 3.1.0):
- Write `tasks/<TASK-ID>/checkpoint.md`, self-contained and at most about 60 lines: task ID and scope; the lead's go
  and instructions (quoted); done so far (with its checks.md line); current state of files/site/DB (paths, URLs,
  backups); the exact next step; open questions; anything not yet verified; and "Read next:" the exact skill sections
  and task-file sections the next step needs (e.g. "qa-chat.md > The fresh reader; plan.md steps 5 to 7"). Update it
  at every phase end and at 80%. First let your subagents reach a safe point (list their unfinished work). Facts
  only: unsure means "unverified".
- Bring `notes.md` and your board row (Phase CHECKPOINT, Next "continue from checkpoint.md") up to date, then
  continue as "One task, one tab" says (no new work after it). The paste line, where step 3 needs it:
  `⚠ Context 80%: checkpoint saved. Open a new tab and paste: Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on.`
  (In Codex the pasted part starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `.)
- **The continuing chat** (its first message is a continue line, after a clear or in a new tab): load the
  zoho-command-center skill (Worker rules), read checkpoint.md and only the skill and task-file sections it names
  (notes.md and report.md never whole), re-run only the last finished step's check (output to `logs/`) and report any
  difference, then carry on from the next step. The lead's go quoted in notes.md still covers the plan. On its first
  reply it logs `get_usage`'s percent in notes.md (its own reads stay small: on 11 Dec 2026 a new Claude chat's
  base was about 25% of 400k before its reads, and the light start about 30%). A new tab also names itself
  "<TASK-ID> (2)" (tool map: Rename your own chat) and puts its tool and id in the board row's Chat cell.

## Usage (5-hour and weekly limits)

- **80% of the 5-hour limit:** one heads-up line to the lead ("5-hour usage <n>%: I stop and save at 95%").
- **95% of the 5-hour or the weekly limit:** stop at the next safe point, save the same way (checkpoint.md, notes.md,
  the board row PAUSED with the reset time), and tell the lead in one line; carry on when he says so after the reset.
  A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%.
- No usage meter in the tool: ask the lead for the level at the start and before heavy runs (a build, a full check).
