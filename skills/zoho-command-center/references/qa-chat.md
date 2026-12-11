# QA: the fresh check at the end (and the QA thread)

3.0.0 (the lead, 27 Nov 2026: "one chat does everything per task, no separate QA or tester"): the task tab tests its
own work and ends with a fresh reader, a read-only check with no history. Classic keeps the separate QA chat
(`classic.md`). QA 0 before every Zoho post stays (close-out.md).

## The task chat's part

- **When:** the work is done and every check has its line in checks.md (command and result).
- **S:** its own checks list: every check Pass with its evidence is QA 0. A fresh reader too when the task touches a
  live site or a lead form.
- **M and L: a fresh reader** (a background subagent with a read-only prompt and no history): first write
  `tasks/<TASK-ID>/qa/brief.md` from the template below (hard rule 11), then start it with that brief: Claude app and
  Claude Code, `Agent`; Codex, `spawn_agent` with `zcc-reviewer`; Antigravity, `invoke_subagent` with `wp-qa`. L: on
  the main model at high (no cheaper model). It reads only brief.md, plan.md, the diff and checks.md, plus the result
  itself (the site, staging or live, the files). L: the reader may be split by area into 2 or 3 read-only readers
  running in parallel, one list each, merged into one qa-<pass>.md.
- **Scope lock** (3.1.0, the lead, 11 Dec 2026: "the goal is our task"; a QA run grew from one task into every page
  and offered an option to read 300 more): before pass 1, qa/brief.md lists the exact pages, files or posts the task
  changed or named, plus the shared parts those changes touch (a header, a template). The fresh reader checks only
  that list. Anything found outside it goes under "Findings (not touched)" in report.md, never into a fix pass and
  never into an option that grows the task. No "A or B" option that adds scope: take the in-scope path yourself and
  list the rest as a follow-up for the lead. A fix pass may not add pages to the list.
- **The loop:** it returns one list; write it verbatim to `qa/qa-<pass>.md`; fix every item in one pass inside the
  plan and its go, update checks.md and report.md; then a new fresh reader re-checks the fixed items and what they
  touch only (pass n+1), until it finds 0. Board phase "QA" meanwhile; it runs in this tab's slot.
- An item you dispute, or one that needs more than the plan: re-plan (PLAN READY in this tab, naming it and why); the
  lead decides here. After 3 passes without 0: stop, board row BLOCKED ("QA STUCK"), tell the lead here.
- **Findings a script could catch** (3.1.0): each becomes a check line in this task's checks.md, and report.md lists
  it under "add to the skill's checks", so the next release adds it.
- **No subagents** (T3, Codex or Antigravity in an IDE): give the lead one line for a short QA thread in the project
  folder, which names itself "<TASK-ID> QA" (Codex: `$zoho-command-center ` in front, Antigravity:
  `/zoho-command-center `): `QA for <ID>. Load the zoho-command-center skill (QA thread rules). Read
  tasks/<ID>/qa/brief.md and follow it.` The thread writes qa-<pass>.md; the lead tells this tab "fix qa/qa-<n>.md";
  on your FIXED line the lead tells the thread "re-check". It closes at QA 0.
- QA 0: go to the close-out (`references/close-out.md`).

## The QA brief (template)

Your brief.md stays the scope, so the check is never narrower than the task:

```markdown
QA for <TASK-ID> <title>, pass <n> (<full run | re-check of: items>).
- Scope: tasks/<TASK-ID>/brief.md (the task verbatim and its source doc) and plan.md; the result: <URLs, folders>.
- Read: the diff (<how: git diff, file list>) and tasks/<TASK-ID>/checks.md; report.md for what is claimed done.
- Scope list (locked before pass 1; check only these): <pages, files or posts changed or named; shared parts touched>.
- Budget: about <40 (M) | 80 (L)> tool calls; over it, list what is not checked and stop.
- Checks required: visual (1440, 768 and 390: one DOM script per page and width, then one scaled-down screenshot per
  page and width, after the loading state and one scroll),
  speed (the same measure on the source or preview as the baseline; LCP above 2.5 s or clearly worse: a finding),
  <every check of the brief's "Checks required:" line>
Read-only: change nothing, post nothing. Return one list: item, where, expected, found (or "0 findings").
Load the zoho-command-center skill and follow its fresh reader rules.
```

## The fresh reader (and a QA thread)

- **Read-only** (learned 18 Nov 2026: QA found 3 issues after a comment was already posted): never fixes, posts or
  changes a status. Check every item of the source doc against the real result (the site, staging or live, and the
  files) and the claims in report.md and checks.md; also links, forms, mobile and console errors where the task
  touches them, with the cheapest reliable check (SKILL.md "Cheaper checks"). A full run also reads every file the task
  added or changed (`build/`, snippets, theme files) against Clean code and security (escaping, sanitising, nonces,
  capabilities), each finding listed like any other.
- **Runs every check itself** (the checks of its risk tier, below; never a claim taken on trust; learned 24 Nov
  2026: screenshots of the top of each page and a preloader, and an LCP of 4 to 5 s, went in as "0 defects"):
  visual, after the loading state has finished and one scroll has triggered the reveals (Responsive, below); speed, the same measure on the source or preview as the baseline, and an LCP above
  2.5 s, or clearly worse than the baseline, is a finding. Command Center never runs QA checks.
- **Only the scope list** (3.1.0): the pages, files or posts in qa/brief.md's scope list, nothing else. Outside it:
  "Findings (not touched)", one line each, never a fix item.
- **Risk tiers** (3.1.0): verify checks.md's evidence and re-run only the risky lines (live, forms, payments,
  tracking, SEO tags) plus a small sample of the rest; L or live work gets the full run.
- **Budget per pass** (3.1.0): about 40 tool calls for M, 80 for L. Over it: report what is not checked instead of
  going on.
- **Cheapest proof first:** deterministic checks (curl, wp-cli, scripts, DOM queries) before a browser; the browser
  only for visual, logged-in and form checks, its steps batched.
- **Responsive** (3.1.0, the lead, 11 Dec 2026: it should look right from desktop to phone, not every pixel): three
  widths, 1440, 768 and 390. Per page and width one DOM script run, its output to `logs/`: no horizontal scroll,
  nothing cut off or overlapping, text at least about 14 px on the phone, tap targets about 44 px, images not
  stretched, the menu opens and closes, no console errors. Then one scaled-down screenshot per page per width, read
  once for "does it look right". Re-checks look again only at changed pages. No pixel diff unless the brief or the
  lead says pixel-perfect.
- **One consolidated list** per pass (item, where, expected, found); a 0 pass says so in one line ("QA 0: <TASK-ID>
  pass <n>"). A re-check covers the fixed items and what they touch.
- **Converges** (learned 20 Nov 2026: 4 full runs over about 4 hours; the last ones found only minor items in code
  already reviewed): one full run, then the fixed items and the changed code only; blockers and majors fixed at once.
- **A QA thread** (tools without subagents) follows the same rules, writes its own list to
  `tasks/<TASK-ID>/qa/qa-<pass>.md`, keeps its notes in `tasks/<TASK-ID>/qa/`, and closes at QA 0.
