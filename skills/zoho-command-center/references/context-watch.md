# Context watch (task chat)

The task tab watches its own context and usage and warns the lead itself (3.0.0, the lead's rule, 27 Nov 2026;
replaces the 17 Nov thresholds of 50% and 75% with a reset by Command Center, which Classic keeps: `classic.md`).

## Context watch (task chat)

Why: a task chat that ran to 100% auto-compacted mid-work, lost track and broke a website. So the tab stops early, at a
safe point, from a checkpoint on disk, and the lead carries on in a new tab. Auto-compact starts at about 97%.

Thresholds (the tab's context %; read it before each step of the plan and after any big step, tool map):
- **Under 60%:** keep working. Never checkpoint earlier "to have room for the next step" (learned 17 Nov 2026).
- **60%:** one heads-up line to the lead, then keep working: "Context <n>%: I stop and save at 80%."
- **80%** (the lead's limit): stop at the next safe point, write the checkpoint (below) and give the lead the exact
  line. Never work on past 85%.
- **Fast growth** (10% or more in one turn, e.g. with subagents): from 70%, stop at the next safe point.
A safe point = no half-done edit, upload, import, migration or deploy; files saved; the site in a working state; and
no subagent the tab started is still working (a new tab knows nothing of them).

**No meter** (Antigravity, T3 Code, sometimes Claude Code in an IDE): warn at every phase end and whenever the chat is
clearly long (many big outputs, a long build phase), and say it is approximate: "Context: no meter here, about <n>%
(approximate)". A phase end is always a checkpoint there.

**The checkpoint:**
- Write `tasks/<TASK-ID>/checkpoint.md`: task ID and scope; the lead's go and instructions (quoted); done so far (with
  its checks.md line); current state of files/site/DB (paths, URLs, backups); the exact next step; open questions;
  anything not yet verified. First let your subagents reach a safe point (list their unfinished work). Facts only:
  unsure means "unverified".
- Bring `notes.md` and your board row (Phase CHECKPOINT, Next "continue in a new tab") up to date, then give the lead
  this line, exactly, and end your turn (no new work after it):
  `⚠ Context 80%: checkpoint saved. Open a new tab and paste: Continue task <ID>: read tasks/<ID>/checkpoint.md and notes.md, then carry on.`
  (In Codex the pasted part starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `.)
  **Claude desktop app** (3.0.4: one way per reply, never a button and a paste line together): instead of that line,
  say "⚠ Context 80%: checkpoint saved." and give one button, [Open continuation tab]. On the click, start the new
  tab with the pasted part ("Continue task <ID>: ...") as its first message and detach it to top level at once (tool
  map: Continue in a new tab), give one line with its link and stop. Refused: the line above instead.
- The new tab (its first message is that line): load the zoho-command-center skill (Worker rules), read checkpoint.md,
  notes.md and plan.md, re-check the real current state against checkpoint.md and report any difference, then carry on
  from the next step. The lead's go quoted in notes.md still covers the plan. On its first reply it names itself
  "<TASK-ID> (2)" (then (3); tool map: Rename your own chat) and puts its tool and id in the board row's Chat cell.

## Usage (5-hour and weekly limits)

- **80% of the 5-hour limit:** one heads-up line to the lead ("5-hour usage <n>%: I stop and save at 95%").
- **95% of the 5-hour or the weekly limit:** stop at the next safe point, save the same way (checkpoint.md, notes.md,
  the board row PAUSED with the reset time), and tell the lead in one line; carry on when he says so after the reset.
  A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%.
- No usage meter in the tool: ask the lead for the level at the start and before heavy runs (a build, a full check).
