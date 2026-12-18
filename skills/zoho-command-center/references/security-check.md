# Security check: "is the site compromised?"

Open for a task that asks whether a site (WordPress or any other platform) is hacked, and before any cleanup
(safety.md > A serious finding). Read-only until the lead's go; every finding gets its own checks.md line and section.

## Outside checks first (no sign-in, nothing changed)
- Google `site:<domain>` (and with spam words: pharma, casino, Japanese characters) for pages the site never had.
- Redirects that show only to some visitors: the home and 2-3 inner pages fetched as a desktop browser, a phone and
  Googlebot, and with a Google referrer; the status and final URL compared.
- The page source and scripts: unknown domains, hidden iframes or links, obfuscated JavaScript, miners.
- The sitemap and robots.txt: unknown URLs or odd rules.
- Google Safe Browsing and Sucuri SiteCheck results recorded; DNS and TLS match the stated host; HTTP goes to HTTPS.

## Then the platform and the host (the lead signs in; one screen at a time)
- The CMS name and version (WordPress: core, plugins, themes) against known advisories.
- Admin users nobody knows, recent changes, injected code in templates, settings or options.
- Hosting: files changed in the last 30 days, PHP files in upload or image folders, unknown files in admin folders, code
  at the top of index.php and .htaccess, cron jobs, last logins and FTP accounts, the host's malware scan history,
  access logs around suspicious dates.

## Evidence and verdict
- One checks.md line per finding with its evidence (the URL, the file and line, the command and its output), and
  "unknown" where a check could not run; never a verdict from one signal.
- The report ends with: compromised yes, no or unknown; the evidence; the risk from old versions; the cleanup plan.

## Cleanup (its own plan, only after the lead's go)
- A full backup first (files and every database, exact copies: safety.md > Live WordPress edits), then cleanup only
  after the lead's go: remove what was injected, update or replace what was exploited, change the passwords the lead
  names (he types them), and harden (admin access limited, files and folders locked down).
- The outside checks run again after the cleanup, each with its line in checks.md.
