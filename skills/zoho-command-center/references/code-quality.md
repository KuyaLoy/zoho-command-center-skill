# Code quality, bulk jobs and the site folder

Read by task, QA and build chats before they write code, a bulk script or put a site in the project folder, and by the
review.

- **Lean code**: before writing code, use what already exists (the site's theme, plugin or helper, then WordPress or the
  platform, then an installed library); add no option, wrapper or abstraction nobody asked for; never cut validation,
  error handling, security or accessibility; new logic with a branch or loop gets one small check.
- **Clean code** (reusable, simple, best practice, no spaghetti; task, QA and build chats, senior WordPress level):
  enqueue CSS and JS, never echo `<style>` or `<script>` from shortcodes or templates; use the theme's or builder's
  globals for colours, fonts and spacing (CSS variables, kit globals, theme.json, ACF options), never hex values or font
  copies; prefix functions, hooks, meta keys, options, shortcode tags, script and style handles, CSS classes and post
  types with the project's prefix (plan.md names it); a value with no global yet gets one added in the theme (a decision
  in the report); one shared helper per piece of logic, no near-copies; lists and names that belong in data go in data
  (ACF, options, a taxonomy), not in code; custom PHP lives in a versioned file (the child theme or an mu-plugin) when
  the site has one, and a site that only uses a snippets plugin also gets the exact code in `tasks/<TASK-ID>/build/`;
  generated SEO titles and descriptions use the SEO plugin's variables, not fixed text per page; scripts and builders
  find elements by selector or ID, never by position ("the third widget"). Before DONE, one checks.md line for a search
  of `<style`, `<script`, hex values and unprefixed names; fixes that bring code up to these rules are always inside the
  plan and its go.
- **Live edits** back up first with the exact-copy script (safety.md > Live WordPress edits).
- **Bulk scripts are safe to re-run**: items a script creates carry a source key (a meta field) and it checks that key,
  slug or ID before each create; a script never trashes or deletes. Duplicates: keep the one that menus or links use,
  else the lowest ID; check what links to the others, then trash them by explicit ID under the rule above (trash only;
  emptying the trash needs the lead's OK).
- **Line endings stay**: a bulk edit, upload, restore or `sed` keeps each file's line endings (CRLF stays CRLF; Python
  writes with `newline=""`; a cPanel save goes through `upload_files` or a URLSearchParams body, as a FormData text
  field turns LF into CRLF); checks.md gets one line "line endings unchanged" (`git diff --stat` or `file`
  before/after).

## DRY, KISS and SOLID (S)

Where they help, never as ceremony (code, plans and the skills' own text):
- **KISS**: the simplest thing that passes the checks; Lean code (above) says what that rules out.
- **DRY**: one source per rule, value or piece of logic, the rest point to it; share on the third copy, not the second
  (no abstraction forced on two near-copies).
- **SOLID**: only S everywhere (one function, component or template part, one job); O, L, I and D only in plugin or PHP
  class code, never in theme templates, ACF, CF7 or Next.js components (there they fight KISS).
- **QA lines** (checks.md, before DONE): `python <this skill's folder>/scripts/dup_check.py <changed files>` exits 0 (no
  repeated block of 10+ lines); each new function or component named with its one job in one line; no option, wrapper
  or setting the task did not ask for.

## The site folder

- **A local copy is outdated until shown otherwise** (the lead often does not know whether a local copy exists or is
  current). When the work is local, the plan pulls a fresh copy from live after the go, live backup first, into the
  project folder (below); an existing local copy is replaced, or kept only when the plan shows it matches live (database
  and files compared, the check in checks.md).
- **The project folder is the site** (a copy in a sibling folder splits the project). A local copy, clone or Duplicator
  install goes in the project folder itself, so the local URL is `<folder>.test`, matching the live name (folder
  "example" -> example.test for example.com). Backups go in `tasks/<TASK-ID>/backup/` (kept off the web, out of git and
  deploys), never in sibling folders; prove a 403 for `tasks/` before a database dump goes there, else keep the dump
  outside the web root. Only for a redesign: the old site is the sibling `<folder>-old` (`<folder>-old.test`), removed
  after go-live on the lead's OK. Putting the site in the folder is a plan step of the task chat, in this order: add the
  handoff skill's file block and a `<Files "board.md">` deny to the root `.htaccess` and `Require all denied` in
  `tasks/` and `eod/`; then remove Command Center's whole-folder deny (merge into the site's `.htaccess`, never replace
  it); check 403 for the handoff files, board.md, `tasks/` and `eod/` and 200 for the home page, again after the install
  and after a permalink save. Site packages and deploys exclude `tasks/`, `eod/` and the handoff files (the plan names
  the filter; check the package).
