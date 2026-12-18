# AGENTS.md

This repository is the **zoho-command-center** skill, packaged as a Claude Code plugin and a one-plugin marketplace.

## Using it

Read `skills/zoho-command-center/SKILL.md` and follow it. The full workflow needs the Claude desktop app (Code tab);
other AI tools run it in one chat (`references/tool-map.md` points each tool to its own file). The Worker rules live
in `references/worker.md`, Command Center's core in `references/cc-core.md` and its steps in
`references/command-center.md`; SKILL.md says when to read each file in `references/`. The line cap is
for SKILL.md only. Keep the frontmatter to `name`, `description` and `license`, and write steps in plain words: tool
names belong in the tool map.

## Changing the skill

- Keep `SKILL.md` under 330 lines and its line width under 120 characters (table rows may be longer). Plain
  English, no dashes as punctuation.
- No real names of people, clients, companies, portals, sites or internal task IDs. Examples use "Alex Example",
  "ABC1-T8" and example.com. Personal details belong in each user's settings block (README), never in the skill.
- Keep the section names and the Command Center step numbers 1 to 7 (in `references/command-center.md`) stable:
  chats in the middle of a task may reload the skill. Add new items as sub-bullets.
- Every rule says what to do; add the date it was learned when the reason helps.
- Before a change is done:
  - `claude plugin validate . --strict` passes;
  - every changed line is in CHANGELOG.md: a change to the skill or the manifests (`skills/`, `.claude-plugin/`)
    under its new version (see Release), a docs-only change under Unreleased;
  - a private-name scan of the repo and its history finds nothing, commit author and committer names and emails
    included (keep the word list outside the repo; commits use the account's noreply address).
- Release: a merge to main that changes the skill is a release, so main is always a released version.
  1. In the pull request: raise the version in `.claude-plugin/plugin.json` and the "Version:" line at the top of
     SKILL.md (the same number; Semantic Versioning: fix = patch, new rule = minor, changed workflow = major) and add
     its `## [x.y.z] - YYYY-MM-DD` section to CHANGELOG.md (move any Unreleased lines into it). The `check` workflow
     fails a pull request that changes the skill without them.
  2. Run the private-name scan, then merge by fast-forwarding main to the pull request's commits
     (`git push origin <branch>:main`). A squash or merge button stamps a new commit with the GitHub account's email.
  3. The `release` workflow tags `zoho-command-center--v<version>` and publishes the GitHub Release with that
     CHANGELOG section. Users with auto-update get it in their next chat; clones with a scheduled pull within days.
  If the workflow fails: `claude plugin tag --push` and a GitHub Release with that CHANGELOG section, by hand.
  Users only get an update when the version changes.
- Licence: MIT.
