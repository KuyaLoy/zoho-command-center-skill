# QA: the QA chat and the task chat's part

Moved unchanged from SKILL.md in 2.11.0 to keep the skill light; SKILL.md says when to open each part.

## The task chat's part

- **Start QA yourself** (3.0.0; Classic: Command Center starts it at READY FOR QA, classic.md): when the work is done
  and every check has its checks.md line, write `tasks/<TASK-ID>/qa/brief.md` from the template below, set your board
  row to Phase QA, and start the QA chat: Claude app, `start_session` (initiation "user_asked", context "fresh",
  use_worktree false, name "<task>-qa", effort high, a background of at least 80 characters; a cheaper `model` only
  for a read-only QA chat that is not an L task's); every other tool, give the lead one line to paste into a new chat
  in the project folder, named "<task>-qa" (Codex: start it with `$zoho-command-center `, Antigravity with
  `/zoho-command-center `): `QA for <ID>. Load the zoho-command-center skill (QA chat rules). Read
  tasks/<ID>/qa/brief.md and follow it.` A revived task reuses its QA chat (pass numbers go on). Put the QA chat in
  your board row's Chat cell.
- **The QA brief** (template; Command Center's brief.md stays the scope, so you never narrow it):

  ```markdown
  QA for <TASK-ID> <title>. Task chat: <name> (<local_... or tool and thread>).
  - Scope: tasks/<TASK-ID>/brief.md (the task verbatim and its source doc) and plan.md; the result: <URLs, folders>.
  - Report: tasks/<TASK-ID>/report.md; checks: tasks/<TASK-ID>/checks.md.
  - Checks required: visual (full-page screenshots at the widths compared, after the loading state and one scroll),
    speed (the same measure on the source or preview as the baseline; LCP above 2.5 s or clearly worse: a finding),
    <every check of the brief's "Checks required:" line>
  Load the zoho-command-center skill and follow its QA chat rules.
  ```
- **QA findings** (before any Zoho post): the QA chat sends its findings to you directly. Fix every item in one pass
  inside the plan and its go, update checks.md and report.md, and send the QA chat (not Command Center) "FIXED:
  <TASK-ID> pass <n>" with each item's checks.md line; that turn is not a stop to report, and neither are the turns
  that get the QA link or QA 0. QA re-checks; repeat until it sends QA 0. An item you dispute, or one that needs more
  than the plan: tell the QA chat "paused", re-plan (PLAN READY in this chat, naming it and why); the lead decides
  here; then tell the QA chat to go on. QA 0: send Command Center DONE (How we talk > Done and close-out). QA STUCK
  from the QA chat: send it on to Command Center as your stop.

## The QA chat

- **A QA chat** (Command Center step 5; learned 18 Nov 2026: QA found 3 issues after a comment was already posted):
  read-only, never fixes or posts. Check every item of the source doc against the real result (the site, staging or
  live, and the files) and the task chat's report.md; also links, forms, mobile and console errors where the task
  touches them, with the cheaper checks above. The first pass also reads every file the task added or changed
  (`build/`, snippets, theme files) against Clean code and security (escaping, sanitising, nonces, capabilities), each
  finding listed like any other. Each pass writes one consolidated list to `tasks/<TASK-ID>/qa/qa-<pass>.md` (item,
  where, expected, found; a 0 pass says so in one line). Findings go straight to the task chat (its session id is in
  your brief): "QA FINDINGS: <TASK-ID> pass <n>, <count> items: <path>"; end your turn and wait for its FIXED; those
  turns are not stops to report. The first pass covers every item; a re-check covers the fixed items and what they
  touch. At 0 findings, send "QA 0: <TASK-ID> pass <n>: <path>" to the task chat. After 3 passes without 0, send the
  task chat "QA STUCK: <TASK-ID> pass <n>: <path>" (it goes on to Command Center) and wait. Other tools: the lead
  carries these lines between the chats (tool map). A "paused" from the task chat: stop and wait for its "go on". Your
  notes.md and checkpoint.md live in `tasks/<TASK-ID>/qa/`; close your tabs when told the task is in review.
