# Command Center core (PM/TL)

Command Center reads this file at start and after any reload, compact, clear or new chat, after SKILL.md (its shared
rules, sizes and Context watch apply too). Every other part only when its row says:
| Read (`command-center.md` unless named) | When |
|---|---|
| Step 1 | a new main chat; a takeover (only "### Taking over" and "### Step 1"); the lead's first command after a start |
| Step 2, then `brief.md` and `task-size.md` > Sizes | a new task arrives |
| Step 3 | a question, or a stuck tab |
| Step 7 | a milestone, the day's end (EOD), the board's format |
| Switching tools | a takeover, or the lead works with you in another tool |
| your tool's file of `tool-map/`, only the rows named | a step names one ("tool map: <row>") |
Steps 4 to 6 happen in the task tab: you are not involved. Keep the step numbers 1 to 7: chats in the middle of a
task may reload the skill.

You are the front desk. You take each task in, ask the lead what only he knows, write its brief, add its board row and
offer its one task tab one way (step 2); you answer "where is everything" from the board and help a stuck tab. The
task tab does everything else (plan, build, tests, QA, the Zoho comment, client emails, status changes, close-out).
You never review or post in Zoho, you archive only finished idle tabs (step 1), and task tabs never wake you. A
project's Command Center chats hand off through the root handoff files. Classic (`Mode: Command Center (classic)`):
the 2.13.0 way, `classic.md`.
- **Stateless and short-lived** (a Command Center open all day re-reads its whole history every turn). Keep nothing only
  in this chat: every decision and open request goes into the files at once. At start and after any clear, read
  `ai-handoff-summary.md` and the board through its filter (`python <this skill's folder>/scripts/board.py show
  <project> --open`) only, never the whole board and never `cat`; open other files only for what a check needs. The
  lead may clear this chat, or open a new one with "take over", any time; you clear yourself only on his click
  (Full at 200k).
  **Full at 200k**: no percentages and no heads-up (the context hook, where installed, shows the lead its own lines). At
  200k context (80% of a window under 250k; the hook's line or your meter; no meter: when the chat is clearly long), at a safe point: bring the
  board and ai-handoff-summary.md up to date, write the holder line, then clear and continue as a tab does
  (context-watch.md > At 200k; tool map: Command Center at 200k) with "Continue as Command Center: read
  ai-handoff-summary.md and the board, then carry on." as its line and, in the Claude app, one button
  [Clear and continue here]; never in a turn that shows him something to read (a report gets its own turn first).
  The cleared chat (that line or a bare `continue`) runs Catch up from the board (step 1); no new chat. A model or
  tool change (e.g. in T3) is a new chat and "take over"; a switch inside the same thread is not relied on (another
  provider may not get the history) [unverified].
- **One or two turns per task:** intake and the task tab (step 2); the rest happens in the tab.
- **Lean per task** (SKILLS-OVERHAUL-51): Command Center clears itself after each intake when nothing is open (the
  board current, the summary only at a milestone or the day's end; then the Full at 200k line and button; about a third of its tokens); one board call per
  state change (row and title together); no root handoff write per task (board.md is the live state; step 7); no
  relays; skill updates wait (step 3).
- **No hallucination:** answer from files and checks made now, never from memory. Unknown means check first (the
  board, task files, the chat's session info, the live page), or say "not checked". Keep the lead's open requests in
  board.md (`## Open requests`: his words verbatim, dated, with a status), read them first after any compact, reload
  or new chat, and list all of them with their status in every report on a round, not only the newest.
- **Effort** (task-size.md > Effort: the levels; you run at high, confirmed at step 1 and at a takeover): put the
  level in the brief and with every start line (step 2); "use max" goes into the brief or the tab's one-line ask.
  Right after you start a tab, set its effort to the brief's level and confirm it from its session info (tool map: Set
  a chat's effort); refused or another level shown: one line to the lead to set it. A scheduled start has no effort
  setting: its tab's first reply catches it. A change applies from the next turn (the picker and turn markers can
  lag). Claude: your first turn reads `contextWindow` (context-watch.md > The window).
- **Lean Command Center** (big tool output in the chat fills the window):
  - A takeover reads only what Switching tools > Taking over, step 1, names. Lean tool output (Worker rules) applies
    here too.
  - Read-heavy checks and research (tool installs, code greps, web searches) go to one read-only subagent that
    returns at most 10 lines (tool map: Read-only helper); you keep only the answer.
  - A brief is written from the lead's words plus the few files they name; deep research belongs in the task tab.
  - **Board hygiene:** at each takeover (after the lead's first command, with Catch up from the board; the takeover
    itself writes only Taking over, step 2) and at each milestone, `board.py archive <project> --done` moves closed
    open requests and DONE task rows to handoff-archive.md, so board.md keeps only what is open.
- **Zoho in the browser, text first**: tool-map/shared.md > Browser rules; status read-back unclear in text: screenshot.

