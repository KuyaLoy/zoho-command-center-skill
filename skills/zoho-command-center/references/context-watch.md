# Context watch (task chat)

The task tab watches its own context and usage and warns the lead itself (Classic: `classic.md`). Never a chat under a
chat: one task, one tab; the tab continues in itself.

## The window (Claude)

- **400k is the max and the default** (item 52): Claude chats (the app and Claude Code) run with
  an auto-compact window of 400k for every task, L tasks and long builds included (every turn re-reads the whole
  chat, so a bigger window only costs more). Room for a big task comes from the clear at 320k, never from a bigger
  window.
- Command Center's first turn and a task tab's first reply read `contextWindow` from `get_usage` (tool map: The
  context window). A chat cannot set it itself: the setting is per model, for every chat on it. Above 400k: one line,
  "Context window is <n>k: run /autocompact 400000 (skill rule: 400k max)"; the hook already counts it as 400k.
  Smaller: the thresholds are 60% and 80% of it. Not set for the chat's model: the hook counts 250k and warns early;
  "run /autocompact 400000" for that model. Other tools: their own setting, unchanged.

## Context watch (task chat)

Why: a task chat that ran to 100% auto-compacted mid-work, lost track and broke a website. So the tab stops early, at a
safe point, from a checkpoint on disk, and carries on from it. Auto-compact starts at the tool's auto-compact point
(`get_usage`'s `autoCompactsAtPercent`; about 92% at 400k); the 320k stop always comes first.

Thresholds (lean rule 8, 3.11.0: 60% and 80% of the window, a window over 400k counted as 400k; every call re-reads
the whole chat, so the stop is never at 400k itself). Read your context before each step of the plan and after any big
step (tool map); inside one long step too, after each helper or subagent returns and about every 10 tool calls, so
320k is caught mid-step, where your helpers first reach a safe point:
- **Under 240k:** keep working. Never checkpoint earlier "to have room for the next step".
- **240k:** one heads-up line to the lead, then keep working: "Context <n>k: I checkpoint and clear past 320k."
- **320k** (the lead's limit): stop at the next safe point (a phase end where possible), write the checkpoint (below)
  and continue as "One task, one tab" says. Never run into auto-compact; no subagent works past 250k (its long output
  goes to `logs/`).
**The hook** (`zcc_context_watch`; Claude: the plugin or `claude/install.py`; Codex: its installer; Antigravity has no
meter, so none): after each tool call and each message of the lead it reads the tokens from the chat's transcript and
shows the 240k line and the 320k stop itself, once each, re-armed after a clear. Its 240k line is the heads-up
(Codex: the chat also says it); act on its 320k line at once. It fails open (no line, never a blocked turn), so the
reads above stay.
A safe point = no half-done edit, upload, import, migration or deploy; files saved; the site in a working state; and
no subagent the tab started is still working (a fresh start knows nothing of them).

**One task, one tab** (no continuation tab the chat starts and detaches). The order:
1. **Stay under 320k:** heavy reading, research, long build steps and every QA pass run as this tab's own subagents
   (inside the tab, no sidebar row), each returning a short answer; output over about 50 lines goes to `logs/`
   (Worker rules: Lean tool output).
2. **At 320k, clear and continue in the same tab** (Claude app and Claude Code): write the checkpoint (below), then in
   the Claude app, with no new-tab paste line, say "⚠ Context 320k: checkpoint saved. Copy this first, then click Clear
   and continue here.", then the continue line in its own code block (it gets a copy button), "Continue task <ID>: read
   tasks/<ID>/checkpoint.md, then carry on.", and only after it one button, [Clear and continue here]. **The line comes
   before the button** (a line said after the click is cleared with the chat before the lead can copy it). The click is
   the lead's ask: call `clear_session` ("self") (tool map: Continue after a 320k checkpoint), with nothing new to copy.
   **Never without the click** (item 52): the tool's own contract says "Call it only when the user
   asks", so a tab never clears itself, even where the app would not ask (bypass mode); the button stays.
   The clear happens when the turn ends: the same sidebar row, title, folder and settings, and the old chat stays
   reachable through "Resume previous session". The lead pastes that line in the same tab, or types a bare `continue`
   (The continuing chat), and it resumes from checkpoint.md. Claude Code in an IDE or terminal: the same line in a code
   block; the lead types `/clear` in the same chat, then the line.
3. **Only if the clear is refused or the tool has none:** the paste line below, which the lead uses to open one new
   top-level tab "<TASK-ID> (2)" himself. Never a side session, nested tab or chat started by a chat for a
   continuation. A later continuation stays in that tab the same way, never a "(3)" under a "(2)".

**No meter** (Antigravity, T3 Code, sometimes Claude Code in an IDE): warn at every phase end and whenever the chat is
clearly long (many big outputs, a long build phase), and say it is approximate: "Context: no meter here, about <n>%
(approximate)". A phase end is always a checkpoint there.

**The checkpoint** (checkpoint.md is the one start file):
- Write `tasks/<TASK-ID>/checkpoint.md`, self-contained and at most about 60 lines: task ID and scope; the lead's go
  and instructions (quoted); done so far (with its checks.md line); current state of files/site/DB (paths, URLs,
  backups); the exact next step; open questions; anything not yet verified; and "Read next:" the exact skill sections
  and task-file sections the next step needs (e.g. "qa-chat.md > The fresh reader; plan.md steps 5 to 7"). Update it
  at every phase end and at 320k. First let your subagents reach a safe point (list their unfinished work). Facts
  only: unsure means "unverified".
- **Real times in the checkpoint**: run `date` when you write it and use that time; every time in it comes from the
  clock or a file's own timestamp, never estimated, rounded or marked "~" (Shared rules: Real times only).
- Bring `notes.md` and your board row (Phase CHECKPOINT, Next: the continue line itself, "Continue task <ID>: read
  tasks/<ID>/checkpoint.md, then carry on.", so the lead can copy it from the board too) up to date, then continue as
  "One task, one tab" says (no new work after it). The paste line, where step 3 needs it: `⚠ Context 320k: checkpoint
  saved. Open a new tab and paste: Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on.` (In Codex the
  pasted part starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `.) In every tool the part
  to paste also stands alone in its own code block, so it copies in one click.
- **A bare `continue`** (Claude app): a tab whose first message after a clear is only `continue` (any case, with or
  without a full stop) reads its own title with `get_session` ("self"), takes the task ID from it (the title is "<state>
  | <TASK-ID> <short title>"; a continue tab "<TASK-ID> (2)") and opens `tasks/<ID>/checkpoint.md`, then goes on as the
  continuing chat below. No task ID in the title in a Command Center project: you are Command Center, so Catch up
  (cc-core.md, Full at 320k). No checkpoint.md for the ID, or no `get_session` (other tools): ask in one line,
  "Which task ID do I continue?", and wait.
- **The continuing chat** (its first message is a continue line or a bare `continue`, after a clear or in a new tab):
  load the zoho-command-center skill (Worker rules), read checkpoint.md and only the skill and task-file sections it
  names (notes.md and report.md never whole), re-run only the last finished step's check (output to `logs/`) and report
  any difference, then carry on from the next step. The lead's go quoted in notes.md still covers the plan. On its first
  reply it reads its real effort (above the brief's: worker.md > Still above, the visible line and button again) and logs `get_usage`'s percent in notes.md (its own reads stay small: a new Claude chat's base is about 25% of
  400k before its reads, the light start about 30%). A new tab also names itself "<TASK-ID> (2)" (tool map: Rename your
  own chat) and puts its tool and id in the board row's Chat cell.

## Usage (5-hour and weekly limits)

- **80% of the 5-hour limit:** one heads-up line to the lead ("5-hour usage <n>%: I stop and save at 95%").
- **95% of the 5-hour or the weekly limit:** stop at the next safe point, save the same way (checkpoint.md, notes.md,
  the board row PAUSED with the reset time), and tell the lead in one line; carry on when he says so after the reset.
  A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%.
- No usage meter in the tool: ask the lead for the level at the start and before heavy runs (a build, a full check).
