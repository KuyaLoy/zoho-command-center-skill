# Helper skills

Used by task, QA and build chats when installed; otherwise the current checks. They serve the task: no extra scope,
steps or approval flow of their own; findings outside the task are not reported, unless serious or major (lean rule 1).

| Helper | When |
|---|---|
| doc_check.py (this skill's `scripts/`, not a skill) | content from a source doc (doc -> page, copy edits): the checks.md line for title, meta, H1, headings and text verbatim (brief.md > The checks list) |
| web-quality-audit | the fresh reader's pass on the staging or live pages the task touched, for M and L tasks and every go-live (Lighthouse: performance, accessibility, SEO, best practices); not for S text edits |
| performance, core-web-vitals | tasks about speed, a PageSpeed score, LCP, CLS or INP |
| accessibility | tasks that add or change forms, menus, new pages or interactive parts |
| seo | tasks on titles, meta, schema, sitemaps or redirects, and every go-live |
| best-practices | security headers, mixed content and console errors, in QA on every go-live |
| wp-plugin-development | any custom PHP (plugin or theme functions): its nonce, capability, sanitising and escaping rules |
| wp-wpcli-and-ops | every WP-CLI job: search-replace, database export or import, local copies, migrations, cache flush |
| wp-performance | backend slowness: slow admin, slow queries, autoloaded options, cron |
| wp-phpstan | L tasks with new custom PHP, when PHPStan is available |
| Chrome DevTools MCP | performance traces, LCP or layout-shift debugging, computed CSS; Playwright stays for clicks, forms and screenshots |
| impeccable | apps or pages with NO design (the lead's own apps): design, polish, critique |
| unslop-anything | UI review before an app's go-live (own apps only) |
| security-and-hardening | any form, login, user input, upload or API work, and every app's go-live |
| diagnosing-bugs | hard bugs and regressions |
| vercel-react-best-practices | Next.js work |
| shadcn | apps on shadcn/ui |
| hallmark | new pages or apps with NO design (the lead's own apps): themes, credited photos, sloplint checks |
| security-audit | only on "security audit this codebase": a full audit with a verifier per finding; security-and-hardening stays for building |
| security-check.md (this skill's reference, not a skill) | "is the site compromised?": outside checks first, evidence per finding, cleanup only on the go |

**1:1 guard**: impeccable, unslop-anything and hallmark never run on a 1:1 build (Figma, designer code, an existing
site's look); there the design is the spec. A look change on an existing site gets the design pass
(below) instead, with accessibility for its interactive parts.

## The design pass

Every task that changes how something looks: think as a designer and choose the best UI/UX for it, never just drop it in.
Do it while building and again on the 1440/390 screenshots, and fix what looks off before the lead sees them (lean rule 4).
- **The site's own style:** its fonts, colours, spacing, buttons and components; reuse a section it already has before
  making a new one.
- **Hierarchy:** one clear focus, headings that lead the eye, related things together; easy to read and to tap.
- **States:** hover, focus, open, error and empty, where the part has them.
- **1440 and 390:** both look intended, nothing awkward (a lone card on a row, uneven heights, a cramped or stretched
  block).
- **Long content:** solved with layout (columns, an accordion, tabs, a wider measure), never by cutting the words.
- **A supplied design** (Figma, the designer's page) is still followed 1:1; the pass only checks that it was.

## Design skill

Design work uses a design skill, and one is installed when none exists. Any task that designs or restyles a page names
"Design skill:" in its brief and its plan:
- **hallmark:** a new page or app with no design.
- **impeccable:** polish an existing design we own.
- **unslop-anything:** UI that looks AI-made or templated.
- **shadcn:** projects on shadcn/ui.
- **None fits:** the plan names one to install (source, licence, what it adds); it is installed after the go, under the
  same check as the skills audit (source and licence pinned to a commit, no workflow of its own that fights the plan and
  the go, proof that it loads in each tool).
- **The 1:1 guard wins:** on a 1:1 build (Figma, designer code, an existing site's look) the line says "Design skill:
  none (the design is the spec)".
