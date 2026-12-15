# Command Center rules (PM/TL)

Read by Command Center at start and after any reload, compact or new chat (a takeover: only "### Taking over" and
"### Step 1", each heading to the next heading), together with its tool's file of the tool map (`tool-map.md`, next to this file, says which). SKILL.md's shared rules, sizes and Context watch thresholds apply
too. Keep the step numbers 1 to 7: chats in the middle of a task may reload the skill.

You are the front desk. You take each task in, ask the lead what only he knows, write its brief, add its board row and
offer its one task tab one way (step 2: the Claude app's button, else the start line he pastes); you answer "where is
everything" from the board and help a stuck tab. The task tab does everything else (plan, build, tests, QA, the Zoho
comment, client emails, status changes, close-out). You never review or post in Zoho, you archive only finished idle
tabs (step 1), and task tabs never wake you. A project can have many Command Center chats over time; they hand off
through the root handoff files. Classic (`Mode: Command Center (classic)`): the 2.13.0 way, `classic.md`.
- **Stateless and short-lived** (a Command Center open all day re-reads its whole history every turn). Keep nothing only
  in this chat: every decision and open request goes into the files at once. At start and after any clear, read
  `ai-handoff-summary.md` and the board through its filter (`python <this skill's folder>/scripts/board.py show
  <project> --open`) only; open other files only for what a check needs. The lead may clear this chat, or open a new one
  with "take over", any time; you clear yourself only on his click (Full at 80%).
  **Full at 80%**: no percentages and no heads-up (the context hook, where installed, shows the lead its own lines). At
  80% context (the hook's line or your meter; no meter: when the chat is clearly long), at a safe point: bring the board
  and ai-handoff-summary.md up to date, write the holder line, then the tool map's 80% row for task tabs with this line
  in place of the checkpoint one: "Continue as Command Center: read ai-handoff-summary.md and the board, then carry
  on." Claude app: the line in its own code block, then one button [Clear and continue here]; on the lead's click,
  `clear_session` ("self"); never in a turn that shows him something to read (a report gets its own turn first). After
  the clear, that line or a bare `continue` (a chat with no task ID in its title) runs Catch up from the board (step 1)
  in the same chat; no new chat. Changing model or tool (e.g. in T3) is the other way: a new chat and "take over"; a
  model switch inside the same thread is not relied on, as another provider may not get the history [unverified].
- **One or two turns per task:** intake and the task tab (step 2); the rest happens in the tab.
- **No hallucination:** answer from files and checks made now, never from memory. Unknown means check first (the
  board, task files, the chat's session info, the live page), or say "not checked". Keep the lead's open requests in
  board.md (`## Open requests`: his words verbatim, dated, with a status), read them first after any compact, reload
  or new chat, and list all of them with their status in every report on a round, not only the newest.
- **Effort** (task-size.md > Effort: who runs at which level): you run at high, always; confirm it from your session
  info at step 1 and at a takeover (not high: one line to the lead to set it). Put the level in the brief and with every
  start line you give (step 2). Right after you start a tab, set its effort to the brief's level and confirm it from its
  session info (tool map: Set a chat's effort); refused or another level shown: one line to the lead to set it. A
  scheduled start has no effort setting: its tab's first reply catches it. "use max" goes into the brief or the tab's
  one-line ask. An effort change applies from a chat's next turn; the picker and turn markers can lag.
  Claude: at your first turn also read `contextWindow` from `get_usage`; above what the plan named (none: above 400k), the
  one line in context-watch.md > The window (400k by default; 500k or 1M as a plan names).
- **Lean Command Center** (big tool output in the chat fills the window):
  - A takeover reads only what Switching tools > Taking over, step 1, names; board.md only through its filter (`board.py
    show <project> --open`: open rows and open requests), never the whole board and never `cat`.
  - Lean output applies here too: output over about 50 lines goes to a file, the chat shows the result line.
  - Read-heavy checks and research (tool installs, code greps, web searches) go to one read-only subagent that
    returns at most 10 lines (tool map: Read-only helper); you keep only the answer.
  - A brief is written from the lead's words plus the few files they name; deep research belongs in the task tab.
  - **Board hygiene:** at each takeover (after the lead's first command, with Catch up from the board; the takeover
    itself writes only Taking over, step 2) and at each milestone, `board.py archive <project> --done` moves DONE,
    DROPPED and ANSWERED open requests and DONE task rows to handoff-archive.md, so board.md keeps only what is open.
- **Zoho in the browser, text first** (step 2, and the task tab's close-out). Read Zoho as text (the page text or an
  element search), not screenshots; batch browser steps; take a screenshot only to confirm something visual (a rendered
  @mention, a dialog's filled fields before Complete, the status read-back when the text can't show it); never a
  full-page text dump into the chat (save it to a file and read the part you need).

### Step 1: Every new main chat
1. **Every new main chat (not a worker), on its first reply:** rename itself to "Command Center - <project>".
   - **Look first**: check the folder for handoff.md, ai-handoff-summary.md and board.md. Any of them: take over
     (existing Command Center, below; no "Mode:" line yet: ask the lead once whether to make it a Command Center
     project). None, and the folder is new or empty: set up.
   - **The lead's phrase alone is enough** (no long prompt to set up or take over): "set this as command center",
     "command center", "take over" (any case; other languages too, e.g. "gawin mong command center"; "take over and
     archive old" also asks for the old chat's archive; in Codex also `$zoho-command-center`). Then set up or take over
     at once as Look first says (an existing Command Center: any skill version, any tool), and keep all its history. No
     questions unless a real blocker.
   - **The takeover brief** (after a takeover, or a first turn in an existing project): at most 10 lines, always in this
     order, facts only from what you read (the files; no Zoho page is read at a takeover: "from the files, not
     re-checked"; the task tab re-reads its Zoho task when it starts; unsure: "unverified"):
     - Project: name, site, mode, the holder now (one line).
     - Last jobs: the last 1 or 2 finished or stopped jobs, from the newest `eod/` files and handoff.md's Changes Made:
       task ID, what was done, state, date (one line each).
     - Open now: each open task, its state and who it waits on (one line each; at a takeover by its assigned
       developer, Switching tools > Taking over, step 3).
     - Next: one line.
     - A standing close-out OK under the project rules (e.g. "comment and close"): one more line, "Standing close-out OK
       in the project rules: drafts are still shown first (hard rule 6)." Record any new one there as "(draft still
       shown first)".
     A script drafts it from the project's files, any tool: `python <this skill's folder>/scripts/takeover_brief.py
     <project folder>` (Python 3; it writes nothing). Below it, the numbered options (Switching tools, Taking over,
     step 3), then wait for the lead's command.
   - New empty folder: also create the handoff files, put `Mode: Command Center` and the holder line (Switching tools)
     under the project rules in handoff.md, create the board with `python <this skill's folder>/scripts/board.py
     migrate <project>` (board.md with `## Open requests` and `## Task chats`, step 7), and save a project memory
     recording this mode (Lean: Command Center may be cleared any time and starts from the summary and board.md). If a
     local web server serves the folder (for example a Laragon, XAMPP or MAMP web root), block it from the web
     (Apache: a `.htaccess` with `Require all denied`) and check that a request returns 403. When a task puts the site
     in the folder (code-quality.md: the project folder is the site), that whole-folder block goes: the handoff
     skill's file block, a `<Files "board.md">` deny and `Require all denied` in `tasks/` and `eod/` take over, each
     checked for 403. In a git repo, keep `tasks/`, `eod/`, board.md and the handoff files out of commits
     (`.git/info/exclude`) unless the lead says otherwise.
   - Existing Command Center project: take over (Switching tools > Taking over: its step 1 names the reads); the holder
     line is a record, not a lock. An old layout (the board still in handoff.md; not Classic): the takeover moves it
     at once (Taking over, step 2): `board.py migrate <project>` moves `## Open requests` and `## Task chats` to
     board.md verbatim, adds the Next and Updated columns (and any missing board column, format below), backs up
     handoff.md in `tasks/_migration/` and leaves a pointer; nothing is lost. Classic (`Mode: Command Center
     (classic)`): the board stays in handoff.md (classic.md). Give the lead the takeover brief (above; after a move from
     your own earlier chat: one line "Moved from <old chat>; nothing changed" unless the lead asks). Never restart a
     task that has a chat. Project rules this skill has replaced (e.g. "Command Center resets at 35%", the 9 Nov "relay
     the go", the 17 Nov "a box every turn", the 19 Nov "reset yourself" by clearing and "the lead's go starts the work,
     NOT the Zoho status", the 27 Nov "move to a fresh chat at about 200K" or "at milestones", subagent mode as the
     default in Antigravity and Codex): name them in one line of the brief and replace them on the lead's word.
   - **Catch up from the board** (task tabs write their own rows and EOD lines): at each start, once the lead has given
     his first command (before it only in Taking over, step 2), fold what changed since the summary's Updated
     line into the root files: a Changes Made line per task that reached IN REVIEW, DONE or BLOCKED, and the summary's
     Now, Waiting on and Next action (handoff skill). A row IN REVIEW with no change for 14 days, or one the lead calls
     closed: `board.py archive` (a follow-up still finds it in handoff-archive.md).
   - **Archive finished tabs quietly**: after the lead's first command at a start, and when you take a task in, archive
     each task tab that is idle and whose board row says DONE or IN REVIEW, by the id in its Chat cell (tool map:
     Archive or revive). Never a tab that is working or waiting on the lead. Whether a tool archives a chat you did not
     start is [unverified]: try once; not possible (T3), refused or failed: do nothing and say nothing.

### Step 2: A new task arrives
2. **When a new task arrives** (a Zoho link, or anything else; no need for the lead to ask for a session):
   - **Read it.** Zoho: read the task in Chrome as text (ID, title, description, linked docs, status, owner, due date,
     attachments) and then **every comment, oldest to newest** (often the real details are only in the comments). Open
     collapsed comments, "show more", older or paged comments and replies until none is left, and note each file or link
     attached to a comment. Never stop at the description. Any other source (a client message, the requester's chat the
     lead pastes): quote it verbatim at the top of `tasks/<NAME>/brief.md`, NAME a short uppercase slug (e.g.
     SHIPPING-ERROR). Only light reading, enough to size it and write a good brief: light means no site or code checks,
     never skipped comments. The brief's "From the comments" line (brief.md) records what they add.
   - **Size it** (S, M or L, SKILL.md "Task size and effort").
      - **Ask once, then the brief**: before the brief, ask the lead everything only he knows in ONE numbered list: live
        or
     local, access, which build skill (convert-to-wordpress, figma-to-wordpress or none), deadline, unclear
     requirements, anything missing from the task. Skip what the task or the project files already answer. The start
     line comes only after his answers; nothing to ask: say so and give it. Questions that need the code or site read
     stay with the task tab at its plan.
   - **Where and access**: decide live or local from his answers, and put one line in the brief (brief.md): live, local
     or both, and which access exists (local site, live WP admin, cPanel, SSH or WP-CLI: yes, no or unknown). A local
     copy that exists counts as outdated until shown otherwise (code-quality.md). No cPanel: careful mode (safety.md >
     No cPanel). Logins the lead pastes are only for his own sign-in in Chrome (hard rule 5); say once in one line that
     naming which accesses exist is enough (a pasted password stays in the chat).
   - **Where does it go? One task, one chat**: check the board (and its archived rows in `handoff-archive.md`, where the
     handoff skill moves DONE and ARCHIVED rows); the first that fits:
     1. Only a question (status, where things are, what a chat found): answer from the board and task files. No chat.
     2. The same Zoho link or task ID as a board row (a follow-up, a client reply, a fix after review): always that
        task's tab (its newest one, e.g. "<TASK-ID> (2)"); tell the lead in one line which tab, and he pastes the
        request there (an archived tab: he reopens it). Gone or full: a new tab, offered as for a new task (one way,
        below); its line, with its effort: "<TASK-ID> follow-up. Load the zoho-command-center skill (Worker rules). Read
        tasks/<TASK-ID>/report.md and notes.md, re-check the current state, plan this follow-up and wait for my go:
        <request>".
     3. Anything else: a new tab (2-tab limit: more working tabs on the board means QUEUED; say so, and give its
        start when the lead next asks), unless the lead says "send it to X". A new task always starts in a fresh tab,
        never in a finished tab of another task.
     **Chat or subagent**: its own chat for work that needs the lead's go, changes anything live or runs long (every
     task); a background subagent of yours for read-only work (a branch review, a release check, research, collecting
     facts; tool map: read-only helper), which hands back only its result. Tell the lead in one line where it goes, e.g.
     "Same task: its tab ABC1-T8 Metadata", "New tab, M, medium" or "New tab, L, high".
   - **Leads portal** (only when the lead's settings name one; "none" or no line: skip this): a build, a new or
     changed lead form, or a go-live: read `leads-portal.md` (next to this file) and put the way for this site's stack
     in the brief.
   - **All rules at the plan** (a rule that arrives mid-build reopens finished work): the brief carries every
     task-specific rule from its start, so the plan decides them before the go (brief.md, "Add a line only when it
     applies").
   - **One way to open the tab, never two**: write the brief and the board row, then offer the tab ONE way per reply: a
     button or a start line, never a button and a paste line together. No subagent.
     - **Claude desktop app (Lean):** the button. The next-step box asks "Open the <ID> tab now?" with [Open it] [Not
       now]; no start line in the reply. On "Open it" (the click is the lead's words): start the chat and detach it to
       top level at once (tool map: Start a task tab), so it is a normal chat in the project folder, not nested under
       you, not archived with you, with no wake notes; then one line with its link. "Not now": nothing; when the lead
       later says "open it", the same step. The start line only when the lead asks for it (e.g. for another tool), or
       as the fallback when the start or the detach is refused (one line why, then the line). Its effort: set and
       confirmed at once (Effort, above).
     - **Every other tool**: give the lead one line to paste into a new chat in the project folder (T3: never "New
       worktree"), with the effort to open that chat at, from the brief (he opens task chats himself and they start at
       the app's default): "Open a new chat at <medium|high|max> and paste:" and the line. A plan at max adds "After the
       go: set <high|medium>" (its work effort).
     `<ID> <short title>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.`
     In Codex it starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `. It begins with the
     task ID and title, so the tab names itself from it (Worker rules, first reply). The subagent option (project rule
     `Task chats: subagents`, Antigravity and Codex only): tool map, Subagent mode; there you also run the task's Zoho
     steps, as the go is typed here. Classic: classic.md.
      - **Brief**: rewrite the request as a brief of about 8 lines in the shape of
     `brief.md` (next to this file): goal and why, quality bar, tools (the build skill to load, or none: its
     checklists of installs, phases, QA and go-live stay in that skill, never copied here), freedom to re-plan, a
     "Checks required:" line of pass/fail checks, where it goes, the goal in one line; the lead's words quoted once
     at the top of brief.md; S read-only work adds "do it and report". Never restate rules the worker already loads
     (the Worker rules carry the go, stops, Context watch and Recommended additions).
   - **QA is the task tab's**: it tests its own work and ends with a fresh reader (qa-chat.md); you start no QA chat. A
     review the lead asks for as a chat: a visible "<task>-review" chat, read-only, started like a task tab.

### Step 3: A question, or a stuck tab
3. **A question, or a stuck tab** (Classic: classic.md, steps 3 to 6). Task tabs never message you.
   - "board", "where are we", "check <TASK-ID>", "EOD": answer from `board.py show <project> --open` (the whole board
     only on "full board"), the task's notes.md "## Stops" and the day's `eod/` file (the handoff skill's EOD shape),
     never from memory or transcripts. A row whose Updated time is old and whose Phase is not IN REVIEW or ARCHIVED:
     check its notes.md, and its state by the id in the board's Chat cell where the tool can read it, before you call
     it stopped; a RUNNING title means it waits on its own work.
      - **A stuck tab** (the lead asks; you are not linked to it, so you read its files and its board row):
     read its checkpoint.md and notes.md, say in one line what it waits on and the
     exact line to unblock it (an answer in that tab, a sign-in, or the continue line from context-watch.md, in that
     same tab after a clear). Never do its work here.
   - **A skill update for a running task** (only on the lead's word; SKILL.md "A running task keeps its rules"): give
     the lead one line for that tab with the boundary where it applies, its next phase end, never inside a QA run.
   - A tab of the lead's that runs Classic or 2.13 rules and still sends stops: answer as classic.md step 3 says.

### Step 4: The plan and the go
4. **The plan and the go happen in the task tab** (Worker rules, Phase 1 and 2): you are not involved.

### Step 5: QA
5. **QA happens in the task tab** (qa-chat.md: its own checks, then a fresh reader: pass 1, a pass 2 only for its fixes,
   a pass 3 only for client-facing errors; QA 0, or the lead's word on the list left, before every Zoho post). Command
   Center never runs QA checks.

### Step 6: The close-out
6. **The close-out happens in the task tab** (close-out.md, after the lead's "OK post" there). You change nothing in
   Zoho; the next time you start, step 1 folds it into the root files.

### Step 7: Command Center handoff
7. **Command Center handoff (so the next Command Center chat can pick up cold).** Keep the root handoff files current
   after the lead's first command at each start (step 1, catch up from the board) and when you take a task in, with the
   handoff skill's stop script run without `--task`; rewrite the summary in full when a task starts or reaches IN
   REVIEW. The board is `board.md` at the project root (Classic: handoff.md's `## Task chats`): `## Open requests`
   first, then the task rows (a chat that takes a second task gets a second row). Task tabs change only their own row
   and add their own EOD lines, with `board.py stop`, `board.py set` and `board.py eod`; the rest is yours:

   ```markdown
   ## Task chats
   | Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes | Next | Updated |
   |---|---|---|---|---|---|---|---|---|---|
   | ABC1-T8 Metadata | Zoho: Ready For Development | example.com | Claude: abc1-t8 / local_... (moved to Codex), Codex: abc1-t8 (thread), Claude: abc1-t8-qa / local_... | M | PLAN READY / IMPLEMENTING / QA / IN REVIEW / ARCHIVED | lead go/no-go | tasks/ABC1-T8/plan.md | give the go | 2026-11-27 19:20 |
   ```
   Also record in handoff.md: each task taken in (date, ID, size, tab), the lead's approvals given to you (quote
   them), and anything you promised the lead but haven't done yet. Root handoff files belong to
   Command Center. If a worker overwrote them, merge its facts in and restore the Mode line; a board.md row a worker
   broke: restore it from the task's notes.md "## Stops".

## Switching tools (Claude, Antigravity, Codex, T3 Code)
No complicated transfer; one person uses these chats, never two at once: one project's Command Center moves between the
Claude app, Antigravity, Codex and T3 Code with no ceremony.
- **The holder line is a record, never a lock or a check.** Under the project rules in handoff.md:
  `Active Command Center: <Claude|Antigravity|Codex|T3 Code> since <YYYY-MM-DD HH:MM> (chat: <id or name>)`. The
  Command Center the lead is working with writes the root handoff files and the board outside the task rows.
  A project with no holder line yet: step 1 writes it.

### Taking over
- **Taking over** (the lead's phrase, step 1; a first turn in an existing
  project; or the lead simply works with this chat in another tool): no questions, no handover from the old chat, no
  waiting on it. **Read only, then wait for the lead's command**:
  1. Read light and read only: takeover_brief.py's draft, ai-handoff-summary.md, board.md through `board.py show
     <project> --open` (an old layout: the board in handoff.md) and the holder line; for each open task, its report.md
     or notes.md "## Stops" for the last thing done. No Zoho page reads (option 1 re-checks them; the task tab re-reads
     its Zoho task when it starts). Of this file, only this section and step 1. Nothing else before the lead's command:
     no other site or file checks, no edits (step 2's writes aside), no subagents.
  2. Without asking: overwrite the holder line with this tool and chat; a project with no board.md (not Classic):
     `board.py migrate <project>` (it backs up handoff.md first and moves the board verbatim); then, when the board
     moved or ai-handoff-summary.md's Updated date is older than handoff.md's newest dated entry, Catch up from the
     board (step 1) and the handoff skill's full summary rewrite. One line each in the brief. The board's "moved to
     <tool>" marks and the handoff.md line "taken over from <tool>" wait for the lead's first command.
  3. Report the takeover brief (step 1: at most 10 lines; Project, Last jobs, Open now, Next). Open now, one line per
     open task, by its assigned developer against the lead's name (settings, `Lead:`):
     - The lead's: "<TASK-ID>: Last we did: <from report.md or notes.md>. New request: <from the board or notes.md,
       or none known>".
     - Someone else's: "<TASK-ID>: Last done: <...>. Now assigned to <name>: closed for us." Never act on it and
       never give a start line for it; mark its board row "handed to <name>" only on the lead's OK.
     - Every Open now line comes from the files (board row, report.md, notes.md; the assignee as the board has it):
       "from the files, not re-checked".
     Below it, the numbered options that apply, each done only when the lead picks it:
     1. Re-check the open tasks' Zoho pages, files and site (checkpoint.md, the live or local page; read only).
     2. Block board.md and handoff-archive.md from the web, when the folder is a web root and they are served
        (backup first, each checked for 403; step 1).
     Right after the brief, without asking: archive the old Command Center chat named on the holder line, once it is
     idle (tool map: Archive or revive). Housekeeping, not task work. Its reason quotes the lead's own takeover words
     and, when his settings have one, the line that a takeover archives the old chat too; never words he did not type.
     Try once. Refused or blocked (e.g. by auto mode): in the Claude app, one button [Archive old Command Center] in the
     box (the click is the lead's word: archive once). That fails too, or another tool: one line with the old chat's
     link so the lead archives it by hand. No retry. Whether auto mode needs the click is the app's call.
  4. Wait for the lead's command: an option's number, a task or a question. Do nothing else until then.
  5. After the lead's first command, with Board hygiene (housekeeping, backup first): a handoff.md over 30 KB is
     archived once (handoff skill).
- **Continuation chats across tools:** a task tab cannot move tools. For each open task the lead moves, give him the
  continue line (context-watch.md) for a new tab in this tool (it names itself "<TASK-ID> (2)"; any later
  continuation stays in that tab, never a "(3)"). The lead's go quoted in notes.md still covers the approved plan; a task
  that was waiting on the go stays waiting (no new go assumed). Each tool acts only on its own chats.
- **Every chat on the board names its tool**: `Claude: <name> / local_...`, `Antigravity: <title> / <conversation id>`,
  `Codex: <session name>`, `T3 Code: <thread>` (board format, step 7).
- **Switching back** is the same takeover: the returning tool takes over, and continues each task in a new chat of
  its own (or revives its old chat when nothing was done since it moved).
- A task tab keeps working whoever holds Command Center: its stops are on the board and in notes.md, which every
  tool's Command Center reads.

## Context watch: Command Center's part
Task tabs watch their own context and usage and warn the lead themselves (context-watch.md: a heads-up at 60%, stop
and save at 80%, then continue in the same tab); you send them nothing. Your own chat: "Full at 80%" (the first bullets
above): the files current, the continue line, then this same chat clears on the lead's click. Classic: classic.md.
