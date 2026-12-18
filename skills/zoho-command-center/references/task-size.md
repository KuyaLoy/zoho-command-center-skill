# Task size: effort, usage pacing and builds

SKILL.md says when to open each part.

## Effort

- **Effort by need.** The size table in SKILL.md shows it; the brief states it ("effort <level>").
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

## Usage pacing and builds

- **Usage pacing**: at most 2 chats working at once (review chats count; a fresh reader runs in its tab's slot); more
  wait as QUEUED (Command Center says so at intake). Check the usage limits before starting or resuming any chat. Every
  working chat stops at its next safe point at 95% of the 5-hour limit and at 95% of the weekly limit; the tab saves and
  tells the lead (context-watch.md > Usage), after a heads-up at 80% of the 5-hour limit; he resumes it after the reset.
  A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%. Commit or save after
  every step, so a stop leaves a clean state.
- **Budget days** (the lead says "budget day" or "$20 day"; or the main Claude seat is past 80% of its 5-hour or weekly
  limit, and Command Center asks once in one line): Opus runs Command Center at high; task tabs open in Codex (S and M
  at medium, L at high); an Opus task tab only for an L task, at high; at most 2 tabs working; a tab moves tool at 80%
  of its 5-hour window, from its checkpoint.md; Opus used up: Codex runs Command Center at high. Until the lead says
  "normal day" or the day ends. Before each start line Command Center reads `python <this skill's
  folder>/scripts/tool_status.py usage` (command-center.md step 2).
- **BugHerd**: cards are read as text first (tool map, shared.md > Browser rules). Visual-heavy cards (layout, design,
  a screenshot only) go to the stronger model, text and link cards to the cheaper one; the brief names it.
- **Builds** (a whole site or design from Figma, HTML, Next.js or another stack): one task chat builds it with the
  figma-to-wordpress or convert-to-wordpress skill. `references/builds.md` is retired: it is kept only for a build
  already running with builder and QA chats, and removed once that build ends.
