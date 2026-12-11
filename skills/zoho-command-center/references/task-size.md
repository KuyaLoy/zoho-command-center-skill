# Task size: effort, usage pacing and builds

Moved unchanged from SKILL.md in 2.11.0 to keep the skill light; SKILL.md says when to open each part.

## Effort

- **Effort by need** (the lead's rule, 27 Nov 2026; replaces "high by default" of 19 Nov: task chats paid for high
  when they did not need it). The size table in SKILL.md shows it; the brief states it ("effort <level>").
  - **Command Center: high, always** (mandatory: it decides). At step 1 and at a takeover it confirms its own effort
    from its session info; not high: it tells the lead in one line to set it (a chat cannot raise its own). In
    Antigravity, Codex and T3 Code the lead picks high for the Command Center chat.
  - **Task chats and subagents: medium by default.** By difficulty, not by task type (3.2.0, the lead, 11 Dec 2026:
    "pag blog services or etc na complicated high to max is ok sabi ko nga if yung madali medium is ok"; replaces
    3.1.0's list of task types). Easy or minor = medium: a minor SEO fix, one blog post, a text edit, a check, an
    investigation. Complicated = high, max when really needed, whatever the type: blog + service pages, several pages,
    several systems. The brief and the plan name the level and why (easy or minor, or complicated) in one line. High
    also for: any change to a live site, Zoho or a client document, anything hard to undo, an L task after its go, the
    fresh reader and review chats (judgement). Medium does well when the brief is exact (brief.md: exact scope, the
    files to read, known pitfalls), never by prompting it to "think hard".
  - **Escalate at a hard point, in one jump to max** (3.1.0, the lead, 11 Dec 2026: "we can still use high until max
    if needed"): a step that failed twice, a bug that survived a fix, or a plan that turned risky. One jump from
    medium to max, never one level at a time. Claude app: one line plus a button [Raise to max]; the click is the
    lead's ask, so the tab calls `set_session_effort` ("self", max; the tool allows a self change only on the
    user's ask, and it applies from its next request; tool map: Set a chat's effort). Other tools: one line asking
    the lead to set it. Once the hard point is solved, back to the work effort the same way.
  - **Max for a plan that needs deep judgement** (unchanged): every L plan, and an M plan that is unclear or risky (a
    new approach, several systems, data or SEO at scale, a conversion or build plan). At the go the chat goes to its
    work effort (high for an L task or live work, else medium) before the first work step; a re-plan after the go stays
    at that effort. "use max" from the lead still raises any part the lead names.
  - Antigravity has no effort per chat or subagent: they run on the lead's setting (high, for Command Center), and
    the brief's level says how deep to go. Codex's agent files set it (`zcc-task-worker` medium, `zcc-reviewer`
    high); a task needing high or max says so in its brief and runs as its own session at that level.

## Usage pacing and builds

- **Usage pacing** (learned 17 Nov 2026: four chats at once used 97% of the 5-hour limit; the stops were raised later,
  as 75% wasted a quarter of the window): at most 2 chats working at once (review chats count; a fresh reader runs in
  its tab's slot); more wait as QUEUED (Command Center says so at intake). Check the usage limits before starting or
  resuming any chat. Every working chat stops at its next safe point at 95% of the 5-hour limit and at 95% of the
  weekly limit (raised from 80%, the lead's rule, 19 Nov 2026: the last 20% of the week went unused); the tab saves
  and tells the lead (context-watch.md > Usage), after a heads-up at 80% of the 5-hour limit; he resumes it after the
  reset. A project the lead tells "don't stop" (quoted and dated in its handoff.md rules) runs on to 100%. Commit or
  save after every step, so a stop leaves a clean state.
- **Builds** (a whole site or design from Figma, HTML, Next.js or another stack; learned 18 Nov 2026: multi-chat builds
  cost far more usage than the work needed): one task chat builds it with the figma-to-wordpress or
  convert-to-wordpress skill. `references/builds.md` is retired: it is kept only for a build already running with
  builder and QA chats, and removed once that build ends.
