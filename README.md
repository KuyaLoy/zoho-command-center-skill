# zoho-command-center

A skill (packaged as a Claude Code plugin, in the open Agent Skills format) for running Zoho Projects tasks, and any
other task, the way a PM or tech lead would. It runs the same way in the Claude desktop app, Claude Code (IDE or
terminal), Codex, Antigravity and T3 Code:

- **The files remember, the chats work** (3.0.0, Lean Command Center). Each project keeps its memory in files:
  `ai-handoff-summary.md`, the board (`board.md`: your open requests and one row per task) and one `tasks/<ID>/`
  folder per task. No chat has to stay open long or hold everything.
- **One Command Center chat per project is the front desk.** It takes each task in (a Zoho link, or the requester's
  message you paste), asks you everything only you know in one numbered list (live or local, access but never a
  password, the build skill, deadline, anything unclear), then writes the brief and offers the task's tab one way,
  never two: in the Claude app one button ([Open it]) that opens it as a normal top-level chat in the project folder;
  in other tools one start line you paste into a new chat. The tab names itself "<TASK-ID> <short title>". It keeps the
  board and answers "where is everything". It is never woken by the task tabs and holds nothing only in its chat, so
  you can clear it any time: it starts again from the summary and the board.
- **One task tab does the whole task.** You talk to it directly: its plan (with numbered options), your go, the
  build, its tests and QA, go live, then the Zoho comment and any client email (shown to you first, posted or sent
  only after your "OK post" in that tab), the status changes (development at your go, review after the comment), its
  browser tabs closed and its board line. A client reply on the same task goes back to the same tab.
- **Effort and plans that fit the task:** Command Center always runs at high (it decides; it tells you if it is
  not). Task chats and subagents run at medium, at high for live, Zoho, client-document or hard-to-undo work, an L
  task after your go, QA and review; large tasks, and unclear or risky normal ones, plan at max (and "use max" raises
  any part you name); small tasks get a 5-line plan,
  normal ones about 20 lines, large or risky ones (go-lives, migrations, database work) about 40 lines, with no hour
  estimates.
- **Task tabs** do only the task: short plans, sensible defaults and obvious fixes decided themselves and listed in
  the report, questions only for blockers. Until your go on the plan they only read and plan (no download, local
  copy or install); a local copy counts as outdated, so the plan pulls a fresh one from live after your go; a site
  copy goes in the project folder itself (`<folder>.test`). They log in `tasks/<TASK-ID>/` and record every stop on the
  board (`board.md`) and their own EOD lines. One go covers the whole plan.
  Unrelated problems are only listed, except a hacked site or malware, which is fixed with the task and reported.
- **QA before every Zoho post, inside the tab:** the task tab tests its own work (each check with its command and
  result in `checks.md`). M and L tasks end with a fresh reader: a read-only subagent with no history that reads only
  the brief, the plan, the diff and the checks, proves every check and re-runs the risky and weak ones itself
  (screenshots after loaders and reveals; speed against the baseline), sized to the task (a page on an existing
  template: 1440 and 390, about 15 calls), and lists what it finds, with logged decisions and wording calls as
  decisions for you, not findings; the tab fixes it and one new fresh reader re-checks those findings only (a third
  pass only for errors that would reach the client): 0, or a list for you. S tasks use their own checks list (a fresh
  reader too when they touch live or a form). Tools without subagents get a short QA thread you open with one line.
- **Gates you control:** nothing changes before your go, and no Zoho comment is posted before you OK the exact text,
  tags and Request Review values. The Zoho status moves to development at your go, so the team sees the work, and
  to review only after QA finds nothing and the approved comment is posted. No cPanel: the
  plan works through a Duplicator package, WP-CLI or a snippet, with the backup and rollback named first.
- **Context watch and pacing:** each task tab warns you itself: a heads-up at 60% context, and at 80% it stops at a safe
  point, saves a checkpoint and carries on in the same tab, long before auto-compact (Claude app: no new-tab paste line;
  first "Copy this first, then click Clear and continue here." and the continue line in a code block, then one [Clear
  and continue here] button that clears the tab; paste the line, or type just `continue`, and it resumes; tools without
  a clear: the exact line for one new tab, "Continue task <ID>: read tasks/<ID>/checkpoint.md, then carry on."; the
  board row's Next cell holds the same line; never a chat under a chat). Heavy reading, research and QA run as the tab's
  own subagents, so it rarely gets there. Tools without a meter warn at every phase end (approximate). Command Center
  at 80% brings its files up to date and resets in its own chat on your click ([Clear and continue here]); a hook
  gives every chat its 60% and 80% lines (Claude, Codex).
  "take over" in a new chat moves it to any tool or model: it reads one short file and the output of one
  command (the summary, the open board, each open task's last stop, the old chat's id; no Zoho page reads; each task tab re-reads its task),
  gives a short brief (your tasks: what was done last; tasks now assigned to someone else: closed for us) with numbered
  options (re-check Zoho, files and site, web-block the board files), moves an old board to board.md itself (backup
  first), archives the old Command Center once by itself (refused: one
  [Archive old Command Center] button in the Claude app, else one line with its link) and waits for your command. "take
  over and archive old" also works. In the Claude app, the new Command Center opens from one button too, never a button
  and a paste line together. At most 2 tabs work at once; a heads-up at 80% of the 5-hour usage limit, a stop and save
  at 95% (and at 95% of the weekly limit, unless a project says "don't stop").
- **Builds** run in one task chat with a conversion skill (figma-to-wordpress or convert-to-wordpress);
  `references/builds.md` is kept only for builds already running with builder and QA chats.
- **Quiet close-out:** one short Zoho comment (greeting, links, "Done:" one line per item, the CC line), then the
  status moves to review; the tab closes its browser tabs and tells you in one line. Command Center later archives
  finished, idle tabs where the tool allows, and says nothing when it can't (an old Command Center right after a
  takeover; refused: one line with its link); a reviewer's or the client's reply later goes back to the same tab.

It came out of daily use on more than 20 client projects; the rules carry the lessons learned there. Prefer the
2.13 way (Command Center reviews and posts in Zoho, a separate QA chat, every stop wakes Command Center, the board in
`handoff.md`)? Put `Mode: Command Center (classic)` in the project's rules.

## Requirements

- The **Claude desktop app, Code tab**: the full workflow, with buttons, artifacts and a context meter; each task tab
  opens from one button as its own top-level chat (not nested under or linked to Command Center).
- **Antigravity**: Antigravity mode, with the setup below (Use it in Antigravity): you open each task chat as a
  conversation with the start line.
- **Codex**: Codex mode, with the setup below (Use it in Codex): task chats are sessions or threads you open with
  the start line (`$zoho-command-center` in front).
- **T3 Code**: runs those tools as its providers (Use it in T3 Code below).
- **Claude Code in an IDE or terminal**, and other AI tools that read Agent Skills (Cursor, OpenCode, Cline and
  others): start-line mode. Each task keeps its folder, you open task chats with one line, and stops go on the board
  and into the task's notes. The tool map (`references/tool-map.md`, one file per tool) lists each action and what
  to do there.

**The start line** (every tool but the Claude app, or there when you ask for it) comes as "Open a new chat at
<medium|high|max> and paste:" (a plan at max adds "After the go: set <high|medium>"). Open a new chat in the project
folder at that effort and paste it (in Codex start it with `$zoho-command-center `, in Antigravity with
`/zoho-command-center `):

```
<ID> <short title>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.
```
- **Claude in Chrome**, for reading Zoho tasks and posting comments.
- A **Zoho Projects** portal.

## Install

In a Claude Code chat:

```
/plugin marketplace add KuyaLoy/zoho-command-center-skill
/plugin install zoho-command-center@zoho-command-center
```

Then turn on automatic updates (once): `/plugin` > Marketplaces > zoho-command-center > Enable auto-update. Or add
this to `~/.claude/settings.json`:

```json
"extraKnownMarketplaces": {
  "zoho-command-center": {
    "source": { "source": "github", "repo": "KuyaLoy/zoho-command-center-skill" },
    "autoUpdate": true
  }
}
```

Then set the context window once in Claude (400k is the skill's max and default for every task; the chat clears itself at 320k on the lead's click): `/autocompact 400000`

Without the plugin system, or for another AI tool: clone this repository once and link (or copy)
`skills/zoho-command-center/` into the tool's skills folder (`~/.claude/skills/`, `~/.agents/skills/`, or the folder
your tool documents). A clone updates with `git pull --ff-only`.

The context watch hook (one line at 60%, stop and save at 80%) comes with the plugin. A linked or copied skill in
Claude adds it once with `python <clone>/claude/install.py` (`--dry-run` first; it keeps your other hooks and backs up
`settings.json`); the Codex installer below adds it there.

## Check it works in another AI tool

Link the clone's `skills/zoho-command-center/` into the folder the tool reads skills from: `~/.agents/skills/` for
Codex and Cursor, `~/.gemini/config/skills/` for Antigravity. Link the
[handoff skill](https://github.com/KuyaLoy/handoff-skill) the same way, from its own clone, as its README says.

Then make a new empty folder outside any web root, open it in the tool, start an agent chat and paste this prompt:

```
Smoke test of the zoho-command-center skill in start-line mode. This folder is a new, empty project for a Command
Center. Load the zoho-command-center skill from your skills folder and follow it for a new main chat in an empty
folder (its first step), in its start-line mode, since you have no session tools. Do not open Zoho or any website. Then
stop. Report in at most 6 lines: the skill files you read (paths), the files you created, and a last line in the
skill's Next format.
```

It passes when the skill's SKILL.md and both reference files were read; handoff.md (with "Mode: Command Center"),
board.md (with "## Open requests", "## Task chats"), ai-handoff-summary.md, AGENTS.md and eod/<date>.md were created;
the summary checker says OK; the last line reads "Next: ... — waiting on <the lead>".

Tested: Codex CLI 0.146.0 on 2026-11-18 with gpt-5.6-sol: pass. If Codex says a model "is not supported when using
Codex with a ChatGPT account", run it with `-m` and a model your account supports.

## Use it in Antigravity

Antigravity opens a skill only when the model judges it relevant, so on its own a task chat there can skip the
skills. The `antigravity/` folder makes the rules mechanical:

- The hard rules written out (open the skill before each phase, no check reported without its output, copy kit
  files and source text exactly, no guessed defaults, no secrets in files and no consent set for anyone, Zoho only by
  the task link, plan first, state in the title, phase-end checkpoints) and your "Zoho Command Center settings" block
  (copied from `~/.claude/CLAUDE.md` at install, so chats need not read that file), as one marked block in
  `~/.gemini/GEMINI.md`, which Antigravity and T3 load always. That is the only copy: since 2.11.0 the install removes
  the old `config/rules/zcc-hard-rules.md` it put there. Re-run the install after you change your settings.
- `agents/task-worker.md` (the task chat in the subagent option, with its skills attached) and `agents/wp-qa.md`
  (the fresh reader a task conversation starts at the end). QA is read-only by
  its rules plus a sandboxed shell, not by its tool list alone: it has no file-editing tools, but its shell could
  still write. Both keep your current model.
- Three hooks (from `shared/hooks/`): the essentials of the project's `ai-handoff-summary.md` (Status, Now, Next action,
  Waiting on; about 1,500 characters) are injected at the start of each conversation, a write that puts a password, key
  or token into a .md file is denied, and the evidence gate (below) sends a report back once when a check it names has
  no command output in the task's `checks.md`.

Install from the clone (link the skills first, as "Where each skill goes" below shows). It needs Python 3, writes
only its own files into `~/.gemini/config/`, keeps every other rule, agent and hook, stops before any change if a
file at its paths is not its own, and is safe to run again after each `git pull`:

```powershell
python <clone>\antigravity\install.py --dry-run
python <clone>\antigravity\install.py
```

`--uninstall` removes only what it installed. Then open the project in Antigravity and start the main conversation
with `/zoho-command-center`: for each task it gives you the start line, which you paste into a new conversation
(`/zoho-command-center ` in front). Subagents only with the project rule `Task chats: subagents` (below). The
`references/tool-map/antigravity.md` lists every action there.

### Antigravity and your Chrome

The Antigravity app drives only its own browser pane (its own cookies, so none of your sign-ins). To let it work in
your Chrome, as Claude and Codex do, add the Chrome DevTools MCP server once (opt-in; it adds only that one entry to
`~/.gemini/config/mcp_config.json` and leaves your other servers alone):

```powershell
python <clone>\antigravity\install.py --with-chrome
```

Then in Chrome (version 144 or later) open `chrome://inspect/#remote-debugging`, turn on "Allow remote debugging for
this browser instance", and start a new Antigravity conversation. The agent can see every tab of that Chrome, so use a
work-only Chrome profile for it. It follows the Browser rules in `references/tool-map/shared.md`: it lists the
pages first, works only in the task's own tabs, and leaves every sign-in and password to you. `--uninstall
--with-chrome` removes the entry again.

## Use it in Codex

Codex also opens a skill by itself only when it judges it relevant. The `codex/` folder sets the same rules up there:

- `AGENTS-block.md`: the hard rules, added with your "Zoho Command Center settings" block (copied from
  `~/.claude/CLAUDE.md` at install) as a marked block to `~/.codex/AGENTS.md` (the rest of that file stays).
- `agents/zcc-task-worker.toml` and `agents/zcc-reviewer.toml`: the `zcc-task-worker` subagent that does each task
  (subagent option) and the `zcc-reviewer` fresh reader a task session starts at the end (read-only by its rule: a
  subagent keeps the parent's sandbox).
- The same three hooks, in `~/.codex/hooks.json`, plus the context watch (`zcc_context_watch.py`, after each tool
  call and each message: one line at 60%, stop and save at 80%).

```powershell
python <clone>\codex\install.py --dry-run
python <clone>\codex\install.py
```

Then run `codex`, open `/hooks` and trust the three "zcc:" hooks and the two `zcc_context_watch.py` ones: Codex runs a
hook only after you trust it, and asks again when it changes. `--uninstall` removes only what it installed. Start the
main session in the project with
`$zoho-command-center`: for each task it gives you the start line, which you paste into a new session or thread
(`$zoho-command-center ` in front); subagents only with the project rule `Task chats: subagents` (below). A
sandboxed read-only QA only on your word (`codex exec -s read-only ... -o tasks/<TASK-ID>/qa/qa-<n>.md`). The Codex
tool map file `references/tool-map/codex.md` lists every action there.

In the **Codex desktop app**, you open each task thread with the start line and it names itself (`set_thread_title`).
Command Center titles its own thread "Command Center - <project>". Each task's plan is shown and approved in its own
thread, with choices; an "approved" in Command Center approves only the briefs. Pick high for the Command Center
thread; task threads run at the brief's effort (medium, or high for an L task or live or irreversible work, and the
chat says so).

## Subagent option (Antigravity and Codex)

Before 3.0.0, task work in Antigravity and Codex ran as subagents of the one Command Center, so every plan, go and
result flowed through Command Center's chat, which then re-read them on every turn. 3.0.0 makes task chats the default
everywhere (you open them with the start line). Subagents stay available with the project rule `Task chats:
subagents`: Command Center briefs each task and starts it as a subagent (`task-worker` / `zcc-task-worker`), shows you
its plan with choices, quotes your go to it and does the task's Zoho steps at done (comment, Request
Review); QA is its own subagent (`wp-qa` / `zcc-reviewer`). The 11 hard rules are the same in every tool, from one
source (`shared/hard-rules.md`, written into all copies by `python shared/hard_rules.py --write`).

## Use it in T3 Code

T3 Code runs Claude, Codex and Antigravity themselves, so each follows its own setup above, with these limits:

- **Antigravity in T3** uses a private profile: it loads `~/.gemini/GEMINI.md` but not `config/rules`, the hooks or
  the custom agents. The Antigravity install therefore writes the hard rules (and your settings) as a marked block
  into `~/.gemini/GEMINI.md` (your own text there stays; `--uninstall` removes only the block). Inside T3 the rules
  carry it; the hooks and agents work only in Antigravity itself.
- **Codex in T3** runs only hooks you already trusted in Codex: after each install or update, open `codex` and trust
  the "zcc:" hooks in `/hooks` before using T3.
- **Claude in T3** loads your `~/.claude/CLAUDE.md`, skills and plugins as usual.
- One T3 thread per task, opened with the start line (with the provider's prefix), run in the project checkout,
  never "New worktree" (a T3 worktree has no local handoff files or task folders). Rename the thread for its status
  prefix. Stay on T3's stable release. T3 shows no buttons or artifacts: plans and the OK message are chat text with
  numbered options.

## Use it in Claude Code (IDE or terminal)

The same plugin, skills and `~/.claude/CLAUDE.md` as the desktop app, but no session tools, so Command Center gives
you the start line for each task: open a new chat (VS Code: a new chat tab; terminal: a new `claude` in the project
folder, or `/clear` first) and paste it. `/context` shows a chat's context, `/usage` the limits.

Its actions are in `references/tool-map/claude.md`; T3 Code's, with the per-provider table, in
`references/tool-map/t3.md`.

## Keep usage low (every tool)

A new chat loads only what it needs: the session-start hook injects the summary's essentials, not the whole file; each
role opens only its own sections (SKILL.md "Files"); Command Center starts from the summary and the board only, and
when it is full it says so and a new chat takes over; task chats record their stops on the board instead of waking
Command Center; the always-on rules are about 2.7 KB. Set high for the Command Center chat (in Antigravity, Codex and
T3 Code you pick it); task chats run at the brief's effort (the Codex subagent files: the task worker at medium, the
reviewer at high). Long tool output goes to a file in the task folder and the chat shows only the result line and the
failures. On a small plan keep one task chat at a time, and run heavy visual QA in a tool with a larger plan.

## The evidence gate and the hook self-test

Every DONE, PART DONE, READY FOR QA and QA report lists its checks in a "Checks:" line, and each check is a
"## <check>" section of `tasks/<TASK-ID>/checks.md` with a code block holding the command and its output. The Stop
hook sends a report back once (Antigravity: continue; Codex: block) when a named check has no output there; it never
loops.

The done-gate (3.12.0, Claude, Codex and Antigravity): a turn that reports "DONE: <TASK-ID>" while
`tasks/<TASK-ID>/report.md` says DONE runs `scripts/checks.py` on that task folder. Any FAIL line (an open Fail, missing
evidence, a "Checks required:" check with no line) sends the chat back once with those lines; warnings never block and
every other turn passes. Claude runs it as its own Stop hook (`zcc_done_gate.py`), Codex and Antigravity inside the
evidence gate; the installers copy `checks.py` beside the hooks as `zcc_checks.py`.

Hooks are a second line; the always-on rules are the first. A forum report says some Antigravity hooks never fire on
Windows 11, so check them on your machine before relying on them:

```powershell
python <clone>\shared\hook_selftest.py install --tool antigravity
python <clone>\shared\hook_selftest.py report
python <clone>\shared\hook_selftest.py remove --tool antigravity --clear-log
```

`install` adds a log-only hook and says what to do in the tool (one message that runs a command); `report` shows
whether SessionStart, PreToolUse and Stop fired; `remove` takes it out. Use `--tool codex` for Codex (trust the
"zcc-selftest" hooks in `/hooks` first). Tests for all of this: `python -m unittest discover -s tests`.

## Team setup: everything a teammate installs

Four skills work together. Everything below comes from each one's own README: follow that README where this is
short.

| Skill | Repository (README) | Must have, per its README |
|---|---|---|
| zoho-command-center | [this repo](https://github.com/KuyaLoy/zoho-command-center-skill) | the Claude desktop app (Code tab), or Claude Code, Codex, Antigravity or T3 Code in start-line mode; Python 3 for the board script; Claude in Chrome; a Zoho Projects portal |
| handoff | [handoff-skill](https://github.com/KuyaLoy/handoff-skill) | its stop and checker scripts are plain sh and awk ("chats without a shell make the same edits by hand") |
| convert-to-wordpress | [convert-wordpress-skill](https://github.com/KuyaLoy/convert-wordpress-skill) | Python 3.9+; a local WordPress app (Local, Laragon, Herd, MAMP, XAMPP, WampServer, DDEV, wp-env, or PHP 8.1 to 8.4 with MySQL or MariaDB); Node.js 18+ with Playwright and Chromium; Composer for PHPCS; WP-CLI optional |
| figma-to-wordpress | [figma-to-wordpress-skill](https://github.com/KuyaLoy/figma-to-wordpress-skill) | a Figma MCP server connected; Python 3 and Node.js 18+; `npm i -D playwright pixelmatch pngjs` and `npx playwright install chromium`; for WordPress builds a local web stack and convert-to-wordpress |

**Where each skill goes.** Claude Code: zoho-command-center, handoff and figma-to-wordpress install as plugins
(`/plugin marketplace add KuyaLoy/<repo>`, then `/plugin install`, then turn on auto-update once, as each README
shows); convert-to-wordpress is cloned into `~/.claude/skills/convert-to-wordpress`. Other tools: clone each repo once
and link its skill folder into the tool's skills folder (handoff's README: "link (don't copy)", so one `git pull`
updates every tool):

| Tool | Skills folder | Link on Windows (handoff's README) |
|---|---|---|
| Codex | `~/.agents/skills` | `New-Item -ItemType Junction -Path <folder>\<skill> -Target <clone>\skills\<skill>` |
| Antigravity | `~/.gemini/config/skills` | the same; macOS and Linux: `ln -s <clone>/skills/<skill> <folder>/<skill>` |
| Cursor | `~/.cursor/skills` or `~/.agents/skills` (also reads `~/.claude/skills`) | the same |

convert-to-wordpress has no `skills/` folder: the clone itself is the skill and its folder must be named
`convert-to-wordpress`. It updates with `scripts/update.py` (or `git pull`); the other clones with
`git pull --ff-only`.

**What you fill in yourself.** convert-to-wordpress: copy `profile.example.json` to `profile.local.json` (never
committed) with your defaults: your name, the Bcc list for lead emails, your task tracker, your local stack, your
host, the path to your ACF PRO zip if you use it, and `level`. Its README: the skill never types passwords, licence
or API keys; the one exception is your default local admin password, read from that private profile for local sites
only. Command Center: the settings block below (Set it up).
handoff: its README's "Make it load every session" block in `~/.claude/CLAUDE.md` (recommended).

**Recommended extras (the helper skills in `references/helper-skills.md`).** Free and open source; the skill uses
them when installed:
[addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) (web-quality-audit, performance,
core-web-vitals, accessibility, seo, best-practices) and
[WordPress/agent-skills](https://github.com/WordPress/agent-skills) (only wp-plugin-development, wp-performance,
wp-wpcli-and-ops, wp-phpstan). Clone each once and link its skills like ours, into `~/.claude/skills` (Claude
Code), `~/.agents/skills` (Codex, Cursor) and `~/.gemini/config/skills` (Antigravity):

```powershell
git clone https://github.com/addyosmani/web-quality-skills <repos>\web-quality-skills
git clone https://github.com/WordPress/agent-skills <repos>\wordpress-agent-skills
foreach ($s in "web-quality-audit","performance","core-web-vitals","accessibility","seo","best-practices") {
  New-Item -ItemType Junction -Path <folder>\$s -Target <repos>\web-quality-skills\skills\$s }
foreach ($s in "wp-plugin-development","wp-performance","wp-wpcli-and-ops","wp-phpstan") {
  New-Item -ItemType Junction -Path <folder>\$s -Target <repos>\wordpress-agent-skills\skills\$s }
```

Chrome DevTools MCP for Claude Code, with both privacy flags (no usage statistics, no CrUX field-data lookups);
on Windows put `cmd /c` before `npx`. Other tools: the same command in their MCP settings.

```
claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --no-usage-statistics --no-performance-crux
```

**Check each one loads.**
- zoho-command-center: the test in "Check it works in another AI tool" above.
- handoff: in a project folder it creates `handoff.md` and `ai-handoff-summary.md` the first time it works there.
- convert-to-wordpress: `python3 scripts/doctor.py` (Windows: `py -3`) checks your computer and lists what is missing.
- figma-to-wordpress: "Build this Figma design in WordPress: <Figma link>" makes it ask its intake questions once.

## Set it up (once)

Add this to your `~/.claude/CLAUDE.md` and fill in your values. The first block tells Claude when to load the skill;
the second gives the skill your details.

```markdown
## Zoho Command Center mode
- At session start, load the zoho-command-center skill and follow it when the project folder is empty (a new
  project) or when handoff.md has `Mode: Command Center` under the project rules.
- If the opening brief names a task and says you are its task chat, you are a worker: follow the Worker rules only.

## Zoho Command Center settings (read by the zoho-command-center skill)
- Lead: <your name> (approves plans, gos and Zoho comments)
- Zoho portal: https://projects.zoho.com/portal/<your-portal>
- Reply language: English
- Always CC: @<name> (optional: CC only, last line "CC: @<name>" in Zoho comments only; reports and chat replies to
  you have none)
- Leads portal: <admin URL> or none (optional: only when you name a portal does every live site with a lead form
  send its leads there; "none" or no line: no portal step)
```

Don't want every empty folder to become a Command Center? Drop "when the project folder is empty" and start one by
saying "set this folder up as a Command Center".

Then open a new chat.

## Use

1. Open the project folder in a new chat and say "set this as command center". It looks for handoff.md,
   ai-handoff-summary.md and board.md first: any of them means it takes over that project; none means it sets up a
   new one and renames itself "Command Center - <folder>".
2. Paste a task: a Zoho task link, or the requester's message. Command Center sizes it (S, M or L), decides live or
   local, asks you everything it needs in one numbered list (access: local site, WP admin, cPanel, SSH or WP-CLI; you
   sign in yourself, so no passwords are needed; the build skill; deadline; anything unclear), then writes the brief,
   adds the board row and offers the tab one way: in the Claude app click [Open it] (no paste line); elsewhere it
   gives you the start line with its effort, and you open a new chat in the project folder at that effort and paste
   it. The tab names itself.
   Say "send it to X" to override.
3. Talk to the task tab directly: read its plan (in the chat, with numbered options), answer its questions, say
   **go** there. At the go it moves the Zoho task to development.
4. The tab builds and tests, and an M or L task ends with a fresh reader that proves every check and re-runs the risky
   and weak ones; 0 findings is QA 0, else one re-check of those fixes (a third only for errors that would reach
   the client), then QA 0 or a short list for you. Then the tab shows you the short Zoho comment draft with the tags, the status steps and any
   client email; say **OK post** there, and it posts, moves the status to review, closes its browser tabs and updates
   its board line. Other tasks: it gives you a reply or report draft to send. At 80% context it saves and shows the
   continue line to copy first (Claude app: then one [Clear and continue here] button for the same tab, no new-tab
   paste line; Claude Code: `/clear` in the same chat, then the line; tools without a clear: the line opens a new
   tab). Back in Command Center: "board" for where everything is, "EOD" for the day's summary, a new task for a new
   tab; at 80% it saves and shows [Clear and continue here]: click it, then paste its line.

## Update

With auto-update on (see Install), Claude Code updates the skill by itself: a few minutes after the first message of
a chat it checks this repository and installs a new version when the version number changed. It says "Plugin
updated"; run `/reload-plugins` or open a new chat to use it. Auto-update is off by default for marketplaces that
are not Anthropic's. To update by hand:

```
/plugin marketplace update zoho-command-center
/plugin update zoho-command-center@zoho-command-center
```

Then open a new chat. A git clone updates with `git pull --ff-only`. A manual copy updates by copying the new
`skills/zoho-command-center/` over the old one. Every release is a
[GitHub Release](https://github.com/KuyaLoy/zoho-command-center-skill/releases) (Watch > Custom > Releases emails
you each one); what changed is in [CHANGELOG.md](CHANGELOG.md).

A release reaches every Command Center the next time it is used: on its first turn it compares the "Version:" line
of the installed SKILL.md with the one it has loaded and reloads the skills when the installed one is newer. Reload
messages to every chat are not needed (each one costs an idle chat a full cache rewrite).

Turn automatic updates off: `/plugin` > Marketplaces > zoho-command-center > Disable auto-update, or
`"autoUpdate": false` in the settings snippet above.

## Uninstall

```
/plugin uninstall zoho-command-center@zoho-command-center
/plugin marketplace remove zoho-command-center
```

Then remove the two blocks from your `~/.claude/CLAUDE.md`.

## Safety

The skill never types passwords or creates accounts (you sign in), never changes a live site, CMS, hosting, Zoho or
client document before your go, never posts in Zoho without your OK on the exact text, never copies a login you
paste into a file, and keeps its planning files (`handoff.md`, `board.md`, `tasks/`, `eod/`) off the web and out of
git.

## Layout

```
.claude-plugin/plugin.json         the plugin
.claude-plugin/marketplace.json    this repo as a one-plugin marketplace
skills/zoho-command-center/SKILL.md the router (Files: Read | When), the shared rules, the lean and hard rules
skills/zoho-command-center/references/worker.md  the task chat (Worker) rules, read at a task chat's start
skills/zoho-command-center/references/cc-core.md  Command Center's core, read at its start
skills/zoho-command-center/references/takeover.md  a takeover: one file, one command
skills/zoho-command-center/references/command-center.md  Command Center's steps 1 to 7, each read when it comes
skills/zoho-command-center/references/tool-map.md  the index: each tool reads only its own file in tool-map/
skills/zoho-command-center/references/tool-map/   claude.md, codex.md, antigravity.md, t3.md, shared.md
skills/zoho-command-center/references/classic.md  Classic mode: the 2.13.0 parts, for projects that keep them
skills/zoho-command-center/scripts/board.py  the board (board.md): migrate, show (--open), set a row, stop (one call
                                   per stop), archive (--done, --review)
skills/zoho-command-center/scripts/draft_check.py  warns about asks, SEO to-dos and length remarks in a comment draft
skills/zoho-command-center/scripts/checks.py  the pre-QA evidence gate for tasks/<TASK-ID>/checks.md (--selftest)
skills/zoho-command-center/references/leads-portal.md  the leads portal, only when the settings name one: way, proof
skills/zoho-command-center/references/helper-skills.md  the helper skills: which one for what
skills/zoho-command-center/references/builds.md  retired: builds already running with builder and QA chats
antigravity/install.py             installs the Antigravity setup (rules, agents, hooks) into ~/.gemini/config
antigravity/rules, agents          the files it installs
codex/install.py                   installs the Codex setup (AGENTS.md block, agents, hooks) into ~/.codex
codex/AGENTS-block.md, agents      the files it installs
shared/hooks/                      the hooks the installers copy (handoff brief, secrets guard, evidence gate,
                                   idle gate, done-gate, context watch)
shared/hook_selftest.py            shows whether hooks fire on this machine
tests/                             tests for the setups and hooks (run by the check workflow)
CHANGELOG.md                       what changed in each version
AGENTS.md                          rules for changing the skill
```

## Licence

MIT. See [LICENSE](LICENSE). Zoho and Zoho Projects are trademarks of Zoho Corporation; this project is not
affiliated with Zoho.
