# Safety: records, live edits, live forms, browser tabs and handoff files

SKILL.md says when to open each part.

## Deleting records

- Delete pages, menus, media, options or records only by explicit IDs, after a dry-run list, a count check and a
  database backup, never by a filter. Tag scratch content with one marker.

## Live WordPress edits

- **Preview Changes can save the live page**: an edit screen with big ACF fields (flexible content, clones) can post
  more inputs than PHP's `max_input_vars`, and the cut request saves the page instead of previewing it. Before Preview
  or Update on a live page, count the form's inputs (`document.querySelectorAll('#post [name]').length`) against
  `max_input_vars` (cPanel > MultiPHP INI Editor); over it: disable the clone templates' inputs first (`.acf-clone
  [name]`, `.clones [name]`), or make the change locally or through WP-CLI and push it.
- **Backups scoped to the change** (lean rule 7): a post export and its revision ID for a page edit, a copy of each
  file the task changes; a database dump only for global or bulk work (options, search-replace, many posts). A
  full-site backup is never a step of an S or M task.
- **Backups are exact copies**: before any live file or database change, run `scripts/cpanel_backup.js` in the lead's
  cPanel tab (it checks the account, copies on the server to `~/aiims-backups/<TASK-ID>/<time>/`, compares sizes and
  returns only a Pass/Fail table for checks.md) or, with SSH, `cp -a` plus `sha256sum` of both; never a backup through
  File Manager's editor or `get_file_content` (they can change the file).
- **The right cPanel account**: the plan names it; before each cPanel action, read the account the page is in (user and
  main domain; the backup script does it for backups) and compare it with the plan's; another account: stop, nothing
  written, one line to the lead.

## Live form tests, browser tabs and handoff files

- Live form tests (sites with reCAPTCHA or other bot checks): submit them in a browser with no AI control (the tool map
  names it), never one an AI drives (an extension or an MCP): it gets scored as a bot and the form fails at the spam
  check, even for the lead's own clicks. Never get around a CAPTCHA.
- Browser tabs: never close a tab you opened for a task (Zoho task, WorkDrive, WP admin, cPanel, pages you checked)
  while the task is open, whatever the browser tools' default. At the close-out the task tab closes the tabs it opened,
  without asking (close-out.md). Tabs out of reach: name them.
- Handoff files at the project root (`handoff.md`, `ai-handoff-summary.md`) follow the user's handoff rules. Without
  such rules: `handoff.md` is the full log (Goal, Current State, Task chats, Changes Made, Failed Attempts, Next Steps;
  dated entries) and `ai-handoff-summary.md` is a short brief of at most 60 lines for the next chat. No secrets in
  either. Command Center is their only writer once task chats exist; workers log in their own task folder. The board
  (`board.md`) is the one shared root file: each task tab changes only its own row (`board.py stop` at a stop, else
  `board.py set`) and adds its own EOD lines (`board.py eod`).

## No cPanel: careful mode

- **No cPanel** (the brief's "Where and access" line says "cPanel: no"): there is no host panel to restore from, so
  every live step is planned with its own way back. The plan uses a Duplicator package (pull or push), WP-CLI or a code
  snippet, names the backup before any live change (a Duplicator package, or a WP-CLI database export plus the files it
  will touch, saved in `tasks/<TASK-ID>/backup/`), names the rollback for each live step, and runs that work at high
  effort. A snippet is added only by the way the plan names (a snippets plugin or a must-use plugin file), tested
  locally first, and removed when its job is done.
- Logins: the lead signs in himself in Chrome; logins he pastes are never typed by the AI and never copied into a
  file (hard rule 5). SSH or WP-CLI on live only where the lead set up the access himself.

## A serious finding

- **Except a serious one**: a hacked site, malware, injected spam or a backdoor. Tell the lead in one line when you find
  it and add the fix to the plan (backup first; the task's go covers it; the task itself still gets done). The fix waits
  for the go like every step. Report it under "Serious finding (fixed)": what was found, what was removed, how it was
  checked. A task that asks "is the site compromised?": `security-check.md`.
