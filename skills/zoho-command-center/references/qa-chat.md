# QA: the fresh check at the end (and the QA thread)

One chat does everything per task, no separate QA or tester: the task tab tests its own work and ends with a fresh
reader, a read-only check with no history. Classic keeps the separate QA chat (`classic.md`). QA 0 before every Zoho
post stays (close-out.md).

## The task chat's part

- **When:** the work is done, every check has its line in checks.md (command and result), and the evidence gate
  passes: `python <this skill's folder>/scripts/checks.py tasks/<TASK-ID>` prints "checks.py: OK" (fix each FAIL line
  first; it is not a QA pass). Run it again before report.md (`--allow-fail` when a Fail line is reported as Fail).
- **S:** its own checks list: every check Pass with its evidence is QA 0. A fresh reader too when the task touches a
  live site or a lead form.
- **M and L: a fresh reader** (a background subagent with a read-only prompt and no history): first write
  `tasks/<TASK-ID>/qa/brief.md` from the template below (hard rule 11), then start it with that brief: Claude app and
  Claude Code, `Agent`; Codex, `spawn_agent` with `zcc-reviewer`; Antigravity, `invoke_subagent` with `wp-qa`; any
  other tool (e.g. Muse Code, with no tool map of its own): a read-only subagent where it has one, else the QA
  thread below, with the same rules. L: on
  the main model at high (no cheaper model). It reads only brief.md, plan.md, the diff and checks.md, plus the result
  itself (the site, staging or live, the files). L: the reader may be split by area into 2 or 3 read-only readers
  running in parallel, one list each, merged into one qa-<pass>.md.
- **Scope lock** ("the goal is our task"): before pass 1, qa/brief.md lists the exact pages, files or posts the task
  changed or named, plus the shared parts those changes touch (a header, a template). The fresh reader checks only that
  list and reports nothing outside it, but for at most 3 one-liners it happened to see (never searched for): they go
  under "Findings (not touched)" in report.md, never into a fix pass (connected work the tab takes in apart:
  how-we-talk.md > Connected work) and never into an option that grows the task. No "A
  or B" option that adds scope: take the in-scope path yourself and list the rest as a follow-up for the lead. A fix
  pass may not add pages to the list.
- **QA size**: qa/brief.md names one, and it sets the widths and the budget.
  - **S or a page on an existing template** (content on a template that already passed QA; no layout, template, CSS,
    header or footer change): about 15 tool calls, 1440 and 390, one regression page.
  - **M or a layout change** (a layout, template, CSS, header or footer): 1440, 768 and 390, about 40 tool calls.
  - **L or a go-live:** the full run, about 80 tool calls.
- **The loop: pass 1, then only what needs it (at most 3)**: pass 1 always runs, and it is the only full sweep. Pass 1
  finds 0: QA 0, no pass
  2. Otherwise it returns one list; write it verbatim to `qa/qa-<pass>.md`; fix every finding in one pass inside the
  plan and its go, update checks.md and report.md. Pass 2 only then: a new fresh reader re-checks only pass 1's
  findings and what their fixes touched. Pass 2 finds 0: QA 0. Pass 3 only when pass 2 still finds real errors that
  would reach the client (wrong text, a broken link, a form, the layout): fix them, and pass 3 re-checks only those
  items; never a third pass for wording or judgment items. Then stop: what is left goes to the lead here in one list,
  each with the fix you propose; the lead's word decides (fix them and check them yourself in checks.md, with no
  further reader, or accept them as they are). Every pass after pass 1 reads only what it re-checks (fewer tokens).
  Board phase "QA" meanwhile; it runs in this tab's slot.
- **In the background**: while the fresh reader runs, draft report.md and the close-out drafts
  (`references/close-out.md`) in the task folder. Show and post nothing before QA 0 (or the lead's word on the pass 2
  list); a finding updates the drafts.
- **Decisions for the lead**: the reader's "Decisions for the lead" lines (The fresh reader, below) are never fix items:
  one line each in the OK message (close-out.md), where the lead confirms or overrules them; an overrule is a fix inside
  the plan, checked by you.
- **Not checked**: report.md's "not checked" line also names any assumption the result rests on (e.g. "a live file
  judged from the page output"); no extra reading and no list of files read.
- An item you dispute, or one that needs more than the plan: re-plan (PLAN READY in this tab, naming it and why); the
  lead decides here. Items left after the last pass: board row WAITING ("QA list for the lead"), the list in this tab.
- **Findings a script could catch**: each becomes a check line in this task's checks.md, and report.md lists it under
  "add to the skill's checks", so the next release adds it.
- **Lessons for the next task:** at the close-out, add one line per pass-1 finding type to the project's
  `tasks/qa-lessons.md` (`<type>: <the check that catches it> (<TASK-ID>)`; a type already there gets the task ID
  added); a task returned from review adds `returned: <why> (<TASK-ID>)` there too. The next task's plan copies the
  fitting lines into its checks.md (brief.md > The checks list).
- **No subagents** (T3, Codex or Antigravity in an IDE): give the lead one line for a short QA thread in the project
  folder, which names itself "<TASK-ID> QA" (Codex: `$zoho-command-center ` in front, Antigravity:
  `/zoho-command-center `): `QA for <ID>. Load the zoho-command-center skill (QA thread rules). Read
  tasks/<ID>/qa/brief.md and follow it.` The thread writes qa-<pass>.md; the lead tells this tab "fix qa/qa-<n>.md";
  on your FIXED line the lead tells the thread "re-check". It closes at QA 0.
- QA 0: go to the close-out (`references/close-out.md`).

## The QA brief (template)

Your brief.md stays the scope, so the check is never narrower than the task:

```markdown
QA for <TASK-ID> <title>, pass <1: full run | 2: re-check of pass 1's findings: items | 3: client-facing
errors left after pass 2: items>.
- QA size: <S or a page on an existing template | layout | L or a go-live> (qa-chat.md > QA size).
- Scope: tasks/<TASK-ID>/brief.md (the task verbatim and its source doc) and plan.md; the result: <URLs, folders>.
- Read: the diff (<how: git diff, file list>), tasks/<TASK-ID>/checks.md and notes.md (decisions logged before pass 1);
  report.md for what is claimed done.
- Scope list (locked before pass 1; check only these): <pages, files or posts changed or named; shared parts touched>.
- Budget: about <15 (S or a page on an existing template) | 40 (M or a layout change) | 80 (L)> tool calls; over it,
  list what is not checked and stop.
- Scope of findings: report only what breaks a check, the plan, the source or a hard rule. Task-file wording, code
  comments, style and Info-level items go in one Notes line, not as findings. Pass 2 and later re-check only the fixed
  items plus `scripts/checks.py` (zoho-command-center) where the task has a task folder; a one-off script that already
  ran gets no QA pass.
- Checks required: visual (<1440 and 390 | 1440, 768 and 390>: one DOM script per page and width, then one scaled-down
  screenshot per page and width, after the loading state and one scroll),
  speed (the same measure on the source or preview as the baseline; LCP above 2.5 s or clearly worse: a finding),
  <every check of the brief's "Checks required:" line>
Run `python <the zoho-command-center skill folder>/scripts/checks.py tasks/<TASK-ID>` first: its FAIL lines are
findings; it proves the evidence, so do not re-read it by eye. Prove every checks.md line; re-run only the risky, weak, visual and speed lines and a sample (fresh reader rules).
Read-only: change nothing, post nothing. Return: Findings (item, where, expected, found, or "0 findings"); Decisions
for the lead; Verified from checks.md (not re-run); Seen after pass 1 (passes 2 and 3); Not checked (with assumptions).
Load the zoho-command-center skill and follow its fresh reader rules.
```

## The fresh reader (and a QA thread)

- **Read-only**: never fixes, posts or changes a status. Check every item of the source doc against the real result (the
  site, staging or live, and the files) and the claims in report.md and checks.md; also links, forms, mobile and console
  errors where the task touches them, with the cheapest reliable check (SKILL.md "Cheaper checks"). A full run also
  reads every file the task added or changed (`build/`, snippets, theme files) against Clean code and security
  (escaping, sanitising, nonces, capabilities), each finding listed like any other.
- **Proves every check itself, re-runs what can be wrong** (never a claim taken on trust). First it runs
  `scripts/checks.py tasks/<TASK-ID>` (this skill): each FAIL line is a finding; it proves that each line's "## <check>"
  section holds the command and its output, counts, required checks and stale evidence, so the reader does not
  re-read that by eye. Then it reads whether each output says what its line claims. Weak evidence: no output, a check that cannot fail (a hard-coded pass, a compare that strips what it
  compares), output that does not match the line. Then it re-runs: the risky lines (Risk tiers), every weak line, visual
  (after the loading state has finished and one scroll has triggered the reveals; Responsive, below), speed (the same
  measure on the source or preview as the baseline; an LCP above 2.5 s, or clearly worse than the baseline, is a
  finding), and one or two strong lines of its own choosing as a sample. A sample that does not reproduce is a finding,
  and then it re-runs every line. Strong lines it did not re-run go under "Verified from checks.md". Command Center
  never runs QA checks.
- **Only the scope list**: the pages, files or posts in qa/brief.md's scope list, nothing else. Outside it: nothing
  searched for; at most 3 one-liners you happened to see, as "Findings (not touched)", never a fix item.
- **Risk tiers**: verify checks.md's evidence and re-run only the risky lines (the live status of each URL in scope,
  forms, payments, tracking, SEO tags) plus a small sample of the rest; L or a go-live gets the full run.
- **Budget per pass** (QA size): about 15 tool calls for S or a page on an existing template, 40 for M or a layout
  change, 80 for L. Over it: report what is not checked instead of going on.
- **Cheapest proof first:** deterministic checks (curl, wp-cli, scripts, DOM queries) before a browser; the browser
  only for visual, logged-in and form checks, its steps batched.
- **Responsive** (it should look right from desktop to phone, not every pixel): three widths, 1440, 768 and 390. Per
  page and width one DOM script run (where the build skill ships `scripts/responsive.mjs`, figma-to-wordpress and
  convert-to-wordpress, one call for every page and width instead), its output to `logs/`: no horizontal scroll,
  nothing cut off or overlapping, text at least about 14 px on the phone, tap targets at least 24x24 px (a fail below;
  under 44 px only a look note), images not stretched, the menu opens and closes, no console errors. Then one
  scaled-down screenshot per page per width, read once for "does it look right". Re-checks look again only at changed
  pages. QA size S or a page on an existing template: 1440 and 390 only. No pixel diff unless the brief or the lead
  says pixel-perfect.
- **Scope of findings:** only what breaks a check, the plan, the source or a hard rule is a finding. Task-file wording,
  code comments, style and Info-level items go in one Notes line. A one-off script that already ran gets no QA pass.
- **One consolidated list** per pass (item, where, expected, found); a 0 pass says so in one line ("QA 0: <TASK-ID> pass
  <n>"). Pass 2 (and a pass 3) checks only the previous pass's findings and what their fixes touched; anything new it
  notices goes under "Seen after pass 1", one line each for the lead, never a finding or a new pass (something serious,
  such as a broken page or a security hole, is still named first in that list).
- **Decisions for the lead, not findings**: a decision logged in notes.md or plan.md ("Defaults chosen") before pass 1
  started, and a wording, tone or other judgment item that breaks no rule, check or source line, go under "Decisions for
  the lead", one line each (what, where it is logged, what the source says). Still a finding: a decision that breaks a
  hard rule, security, a form or the page; one logged after pass 1 started; a source text not copied verbatim with no
  logged decision.
- **Not checked**: the reply's "Not checked" line names what was not run and any assumption the result rests on; no list
  of the files read.
- **Converges**: one full run, then the fixed items and the changed code only; blockers and majors fixed at once; pass
  1, a pass 2 only for its fixes, a pass 3 only for client-facing errors, then the lead's list (The loop).
- **A QA thread** (tools without subagents) follows the same rules, writes its own list to
  `tasks/<TASK-ID>/qa/qa-<pass>.md`, keeps its notes in `tasks/<TASK-ID>/qa/`, and closes at QA 0 or after the last
  pass (The loop).
