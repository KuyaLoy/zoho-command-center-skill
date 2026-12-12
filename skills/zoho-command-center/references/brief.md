# The brief and the checks list

Open when you write a brief (Command Center step 2) or a checks list (Worker rules). Added in 2.12.0 (the lead's
rule, 27 Nov 2026: a long request sent on as it came costs tokens in every chat that reads it; simplify it first).

## The brief

Command Center rewrites each request, however long, as a brief of about 8 lines before it goes to a chat or a
subagent. The lead's words go once, quoted, at the top of `tasks/<TASK-ID>/brief.md` (a Zoho task: its link and
title); the brief follows them. Write it in this shape:

```markdown
> <the lead's words, verbatim, once>

Task: <TASK-ID> <title>. Size <S|M|L>, effort <medium|high|max for the plan> (<why>). Site or repo: <where>.
- Goal and why: <what and why, with the real numbers>. Scope: <exactly in, and out>. Read first: <files, pages>.
- From the comments: <date, author, "short quote"> each; the newest word wins. Or: Comments: none (read <time>).
- Quality bar: <what good looks like: the source doc, an example, the measure>. Pitfalls: <known traps, or none>.
- Tools and facts: <the build skill to load or none; links, docs; sign-ins the lead does; facts so far (re-check)>.
- Design skill: <hallmark | impeccable | unslop-anything | shadcn | one to install | none (the design is the spec)>
- Freedom: change the approach when reality differs; re-plan before acting on it.
- Checks required: <check>, <check>, <check>
- Where and access: <live, local or both; access: local site, WP admin, cPanel, SSH/WP-CLI each yes/no/unknown>.
  Goes to: <staging or live; branch or PR; who reviews>. No logins here.
- Goal in one line: <one sentence>. Load the zoho-command-center skill and follow its Worker rules.
```

- **Where and access** (the lead's intake, 27 Nov 2026; command-center.md step 2, from the lead's answers to the one
  list of questions): names what exists, never a password, key or login link. "cPanel: no" puts the plan in careful
  mode (safety.md > No cPanel).
- **From the comments** (3.0.5, the lead, 30 Nov 2026: often the real details are only in the Zoho comments): a
  Zoho task's brief always has this line, from reading the description and every comment, oldest to newest
  (command-center.md step 2). One short item per requirement or change found: its date, its author and a short quote,
  plus any file or link attached to it. A comment that changes or contradicts the description: the newest word wins,
  and the line says so ("replaces the description's ..."). No comments: "Comments: none (read <time>)". Other sources:
  leave it out.
- **Scope, read first, pitfalls** (3.1.0: medium effort does well when the work is well specified): the exact pages,
  files or posts in scope and what is out, the files to read before the plan, and the traps already known (a cache, a
  page builder, a staging difference). Short facts, never a copy of the source.
- **Design skill** (3.1.0, the lead, 11 Dec 2026: design work always uses a design skill): only for a task that
  designs or restyles a page; leave the line out otherwise. Which one: `helper-skills.md` > Design skill.
- **The build skill** (convert-to-wordpress, figma-to-wordpress or none) is named in "Tools and facts"; its
  checklists (installs, phases, QA, go-live) stay in that skill and the tab opens its phase before each phase (hard
  rule 1), never copied into the brief.
- **Never restate rules the worker already loads**: no change before the go, stop messages, the Context watch,
  Recommended additions, the hard rules. The Worker rules carry them; repeating them costs tokens in every turn.
- **Checks required** is one plain line of check names separated by commas, nothing after the last one (the evidence
  gate reads it). Each name is objective: a status, a number, a match ("home 200", "LCP under 2.5 s", "form email
  received"), never a judgement ("looks professional").
- **Add a line only when it applies:** the leads portal way (step 2, only when the settings name a portal); for a
  build or site change, the forms (plugin and where leads go), placeholders for missing content and the build
  skill's live checklist; several chats on the same site or repo: their own local ports and temp folders, the files
  they share, no whole-database restores, live uploads announced to each other.
- A follow-up or a QA brief uses the same shape; the QA brief's "Checks required:" line always names the visual check
  and the speed check (step 2); its widths and budget follow the QA size (qa-chat.md > QA size).

## The checks list (checks.md)

One list per task in `tasks/<TASK-ID>/checks.md`, one line per check, written as each check runs:

```markdown
Pass | home 200 | ## home 200
Fail | LCP under 2.5 s | ## speed (3.1 s on mobile)
```

- `Pass|Fail | line | evidence`: the line is a brief's check or a plan item; the evidence names its "## <check>"
  section below the list (the command and its output in a code block, hard rule 2) or a screenshot path for a visual
  check. No subjective lines.
- **Long output stays out** (Worker rules: Lean tool output, 27 Nov 2026): over about 50 lines, the code block holds
  the command, its result line and the failures, plus "full output: tasks/<TASK-ID>/logs/<name>.log"; the evidence
  gate reads that block as the check's output.
- A Fail is fixed and run again, or reported as Fail. Not run: "not checked". The report's "Checks:" line names them.
- These lines replace "verify your work" steps: the list is the check, and QA (a fresh reader) reads it.
- **Run them while you build**, after each section or page, not first at the end; a failing line is fixed on the spot.
- **Lessons from earlier tasks:** at the plan, copy the lines of `tasks/qa-lessons.md` (the project's, if any) that
  fit this task into checks.md.
- **Content from a source doc** (doc -> page, copy edits): check it with the shared checker, not a checks.py of your
  own: `python <this skill's folder>/scripts/doc_check.py <source doc> <URL or .html> [--links] [--json <file>]`
  (title, meta, H1, every heading, paragraph, list and FAQ verbatim, slug, cache header, internal links 200; exit 1
  on any miss; `--selftest` proves it catches planted faults). Its table goes in the check's section.
- **Evidence that can fail** (3.3.0, item 17: a real task's cache check was hard-coded to pass): the output shows the
  value it compares (the header, the count, the text), so the fresh reader can trust it without re-running it; a check
  that cannot fail, or strips what it compares, is weak evidence and gets re-run (qa-chat.md > The fresh reader).
