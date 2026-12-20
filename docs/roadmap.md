CRISPWEB ROADMAP & ACTIVE DEFECT BACKLOG

[IDEAS UNDER CONSIDERATION]
- Calendar anniversary family link: Option or default to link wedding anniversary entries on calendar pages to the family record (fam/...) when the Families directory is active, rather than linking each partner separately to their individual profile.
- Anonymous DNA testers: a tested kit that states no person record, so a living tester can share DNA results under a label such as Kit A while their person page stays out of the site.
- Media base path override in Crisp Options: Add an optional base media path override under Crisp Options so a report run can override Edit > Preferences > Family Tree > Base media path without changing database preferences.
- Contact settings in Crisp Options: Move or expose contact page configuration under Crisp Options so contact details are managed in one place rather than split between Page Generation and Edit > Preferences > Researcher.
- Document report version of CrispWeb: Consider adapting CrispWeb to a document report directly instead of printing from web pages.

[FUTURE ENHANCEMENTS]
- Era timeline: An optional standalone chronological timeline view (in addition to existing trees, viewed via horizontal scrolling) showing which relatives were alive during an ancestor's lifetime, with optional links to Wikipedia year entries. Low priority; deferred until after release.
- Full webreport base-class replacement: progressively replace remaining imports and superclasses from Gramps upstream gramps.plugins.webreport (NavWebReport, NavWebOptions, BasePage, and the 19 page/utility classes) with self-contained CrispWeb equivalents. Deferred until after v1.0 release because replacing all upstream report/option/map/calendar plumbing before launch risks breaking working features; once isolated, upstream NarrativeWeb changes will not affect CrispWeb.
- Refactor large internal helper functions: split oversized gallery and map script builders in addon/crisp_base.py (such as disp_add_img_as_gallery and _crisp_ol_map_script) and other long helpers into smaller units after v1.0 release without altering generated output.

[OUT OF SCOPE]
Static relationship calculator: Computing arbitrary relationships between any two individuals in the browser requires shipping the full tree graph and interactive search controls, conflicting with static-site rules. Distant cousins finding the site online can use the Contact tab to ask the tree administrator directly.

[ONGOING AUDITS]
- Documentation sync and readability: keep README.md, addon/README.md, and docs/user_guide.md matched to current Crisp Web Site options and behaviour, and keep all documentation plain and easy to read.
- Code quality, modularity, and security review: periodically check addon/, tools/, test/, and tests/ for dead code, duplicated logic, oversized functions, unused upstream webreport imports, and escaping or path edge cases that automated lint rules miss.
- Translation template sync: keep addon/po/template.pot aligned with current add-on source strings when visible labels or options change.
- Design standard evidence: keep docs/design.md aligned with current web, accessibility, and typography standards (Modern Web Guidance, WCAG 2.1/2.2, W3C WAI, Nielsen Norman Group, Butterick's Practical Typography, ISO 9241).
- Repository, licence, and privacy hygiene: confirm GPL-2.0-or-later headers across addon/ and tools/, check .gitignore covers backups and local output, and verify no personal data or email addresses are committed.
- Generated-site verification, usability, accessibility, and benchmarks: build the test site in Gramps, run tools/audit_output.py on it, walk through the manual accessibility and usability checks, and verify performance on a real tree.


