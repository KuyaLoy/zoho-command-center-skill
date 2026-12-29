# Task size: effort, usage pacing and builds

SKILL.md says when to open each part.

## Sizes

Command Center sizes every task when it arrives; the tab plans at the size's length (Worker rules > Plan by size).
Unsure between two sizes: take the larger. The lead can always say "make it L" or "use max".
| Size | When | Effort |
|---|---|---|
| S | one small, reversible change (a text, a setting, a redirect, one section), a check, an investigation, local-only work | medium (high for live work) |
| M | everything else: the usual task | medium (high for live work); max for the plan when it is unclear or risky |
| L | a go-live or launch, migration, DNS, database change or restore, bulk changes over many pages, live checkout, payments or tracking, anything hard to undo | high (max on "use max" or at a hard point) |
- **Chat or subagent**: command-center.md step 2; a fresh chat per new task or release.

## Effort

- **Effort by need.** The size table (Sizes) shows it; the brief states it ("effort <level>").
  - **Command Center: high, always** (mandatory: it decides). At step 1 and at a takeover it confirms its own effort
    from its session info; not high: it tells the lead in one line to set it (a chat raises its own only on the lead's
    ask; Claude: on the lead's click (tool map: Set a chat's effort)). In Antigravity, Codex and T3 Code the lead picks
    high for the Command Center chat.
  - **Task chats and subagents: medium by default.** By difficulty, not by task type. Easy or minor = medium: a minor
    SEO fix, one blog post, a text edit, a check, an investigation. Complicated = high, max when really needed, whatever
    the type: blog + service pages, several pages, several systems. The brief and the plan name the level and why (easy
    or minor, or complicated) in one line. High also for: any change to a live site, Zoho or a client document, anything
    hard to undo, an L task, the fresh reader and review chats (judgement). Medium does well when the brief
    is exact (brief.md: exact scope, the files to read, known pitfalls), never by prompting it to "think hard".
  - **Escalate at a hard point, in one jump to max**: a step that failed twice, a bug that survived a fix, or a plan
    that turned risky. One jump from medium to max, never one level at a time. Claude app: one line plus a button [Raise
    to max]; the click is the lead's ask, so the tab calls `set_session_effort` ("self", max; the tool allows a self
    change only on the user's ask, and it applies from its next request; tool map: Set a chat's effort). Other tools:
    one line asking the lead to set it. Once the hard point is solved, back to the work effort the same way.
  - **Max for a plan that needs deep judgement**: an M plan that is unclear or risky (a new approach, several systems,
    data or SEO at scale, a conversion or build plan). At the go the chat goes to its work effort (high for live work,
    else medium) before the first work step; a re-plan after the go stays at that effort. An L task runs at high from
    its plan to its close (one effort, no effort asks); "use max" from the lead or a hard point (above) raises it.
  - Antigravity has no effort per chat or subagent: they run on the lead's setting (high, for Command Center), and
    the brief's level says how deep to go. Codex's agent files set it (`zcc-task-worker` medium, `zcc-reviewer`
    high); a task needing high or max says so in its brief and runs as its own session at that level.

- **Thinking per model** (3.12.5): the same level per size for both options (benchmarks: Opus leads only at xhigh or
  max; at high and below Sol matches it and is cheaper and faster). Suggested: Codex - Sol for S and M, Claude - Opus
  for L ("1. Claude - Opus - high (suggested)" / "2. Codex - Sol - high"). Tune the levels here only. A live site, a
  hard-to-undo step or a hard point still raises either one (above).
  | Size | Codex - Sol | Claude - Opus | Another model the lead names |
  |---|---|---|---|
  | S | medium | medium | the lead says |
  | M | medium | medium | the lead says |
  | L | high | high | the lead says |

## Usage pacing and builds

- **Usage pacing**: at most 2 chats working at once (review chats count; a fresh reader runs in its tab's slot); more
  wait as QUEUED (Command Center says so at intake). Check the usage limits before starting or resuming any chat. Every
  working chat stops at its next safe point at 95% of the 5-hour limit and at 95% of the weekly limit; the tab saves and
  tells the lead (context-watch.md > Usage), after a heads-up at 80% of the 5-hour limit; he resumes it after the reset.
  A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%. Commit or save after
  every step, so a stop leaves a clean state.
- **Budget days** (the lead says "budget day" or "$20 day"; or Command Center runs on the $20 Claude seat:
  `tool_status.py usage` prints "budget day: yes (seat)" for the CLI seat team_standard, which T3 Code and the Claude
  CLI use, and Command Center says "$20 seat: budget-day routing" once in one line, no question; or the main Claude
  seat is past 80% of its 5-hour or weekly limit, and Command Center asks once in one line; the Claude app is its own
  seat): Opus runs Command Center at high; Codex is the suggested tool for task tabs; an Opus task tab is suggested only
  for an L task; at most 2 tabs working; a tab moves tool at 80% of its 5-hour window, from its checkpoint.md; Opus
  used up: Codex runs Command Center at high. Until the lead says "normal day" or the day ends. Before each start line
  Command Center reads `python <this skill's folder>/scripts/tool_status.py usage` (command-center.md step 2). Every
  start line comes as two numbered options (command-center.md step 2), the suggested one first, each with its
  thinking level from Effort > Thinking per model, and the lead picks, e.g. for an M task: "1. Codex - Sol - medium
  (suggested)" / "2. Claude - Opus - medium", then the same start line once. The same two-option form on a normal
  day, the suggested tool first. Models only from what the lead has (Claude Opus, Codex Sol, others such as Astra when
  the lead names them), never invented. No Codex that day: the lead picks option 2.
- **BugHerd**: cards are read as text first (tool map, shared.md > Browser rules). Visual-heavy cards (layout, design,
  a screenshot only) go to the stronger model, text and link cards to the cheaper one; the brief names it.
- **Builds** (a whole site or design from Figma, HTML, Next.js or another stack): one task chat builds it with the
  figma-to-wordpress or convert-to-wordpress skill. `references/builds.md` is retired: it is kept only for a build
  already running with builder and QA chats, and removed once that build ends.

## Readers

Who checks, by task type (lean rule 3). A task's own checks list (checks.md, script checks run while building) is
always its QA; a fresh reader is added only for risk, one pass, its fixes re-checked by scripts, a second reader only
for a blocker or major. The plan names the row it uses. A read-only helper or fresh reader may use a cheaper model
(not for an L task), never one that changes a live site.
| Task | Reader |
|---|---|
| Content S | none: the checks list |
| Content M (a new layout or more than one page) | 1 pass |
| Verbatim page on an existing template | none: the checks list (doc_check.py) |
| Follow-on page from a proven kit | none: the checks list |
| SEO S (meta, schema, links, redirects) | none: the checks list |
| SEO M pilot (a new design) | 1 pass, a re-check by scripts |
| SEO or location batch on a known template | 1 for the batch |
| Location pages at scale (one template) | 1 for a sample, a script over all pages |
| Landing page | 1 pass after the build (never per phase) |
| Tracking add-on | 1 pass (the form and its event) |
| BugHerd S (1-5 cards) | none, or 1 when a form or CSS changes |
| BugHerd M (6-20 cards) | 1 pass on the cards |
| Conversion (15 templates or fewer) | 1 at the end |
| Conversion (bigger) | 1 after wave 1, 1 at the end |
| Go-live, payments | 1 pass, full run |

## Budgets

Active minutes / cache-read millions (cr_M) per task, from the go to the Zoho draft (SKILLS-OVERHAUL-51; today's
median in brackets). Over budget twice in a row: the lead hears it in one line with why. `scripts/budget.py` compares
each task with its type, `scripts/task_times.py` splits one tab by part (plan, build, QA, fixes, close-out).
| Type | Budget | Today |
|---|---|---|
| Content S ; M | 15 / 15 ; 25 / 25 | 28.5 / 30.8 |
| SEO S ; M follow-on ; M pilot | 15 / 15 ; 40 / 45 ; 90 / 90 | - ; 54.5 / 63.7 ; 147 / 114 |
| SEO or location batch of N pages | 15 + 3-10 per page / 10 + 2.5-10 per page | 44 / 32.7 |
| Landing S ; M | 60 / 45 ; 150 / 110 | 269 / 189 |
| Tracking add-on | 45 / 35 | 118 / 99 |
| BugHerd S ; M | 20 / 20 ; 40 + 3 per card / 30 + 3 per card | 94 / 55 |
| Conversion (15 templates or fewer) | 150-180 / 200 | 395-418 / 330-532 |
| Conversion (bigger), per wave of 15 templates | 120 / 110; generated pages 60 / 30; final QA 100 / 60 | 2,578 / 1,840 |
| Command Center per task (all-in) | 25 calls, 4 M | 67 calls, 12.9 M |
| Task tab fixed overhead | first reply 4 calls; close-out 10 calls, 1.5 M | 11-12 + 24 calls |
