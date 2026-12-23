# CrispWeb roadmap and active defect backlog

## Future enhancements
- Narrative Web leftovers sweep: one pass over every tab and option carried over from the Gramps Narrative Web report, stating in plain language what each still does in the dialog, the user guide and the wiki, or hiding it from the dialog. One-time cleanup, not a standing audit.
- Person lifespan window: an optional collapsible card on a person page stating which of that person's ancestors, descendants and their partners were alive during the person's own lifetime, one row per relative ordered by birth year, following the ancestor and descendant generation settings, with the same card on a relative opening that relative's own window. Scoped to the person so it never grows into a whole-tree timeline. Low priority; deferred until after release.
- Refactor large internal helper functions: split oversized gallery and map script builders in addon/crisp_base.py (such as disp_add_img_as_gallery and _crisp_ol_map_script) and other long helpers into smaller units after v1.0 release without altering generated output.
- Scope option-widget overrides: avoid registering custom `EnumeratedListOption`, `NumberOption`, and multi-select widgets on the shared Gramps plugin manager so opening CrispWeb does not affect other report dialogs in the same session; reduce reliance on private `_guioptions` internals.
- Translation housekeeping: move embedded URLs out of `_()` help strings to silence xgettext warnings, and review dynamic `self._(...)` calls for Weblate extraction.
- Minor polish: align copyright headers between `CrispWeb.gpr.py` and the `.py` modules, and decide whether to add SRI/`crossorigin` attributes (or remove the jQuery CDN tag) on map pages.

## Out of scope
- Static relationship calculator: Computing arbitrary relationships between any two individuals in the browser requires shipping the full tree graph and interactive search controls, conflicting with static-site rules. Distant cousins finding the site online can use the Contact tab to ask the tree administrator directly.
- Full webreport base-class replacement: CrispWeb stays a presentation layer on the Gramps upstream base classes (NavWebReport, NavWebOptions, BasePage, and the 19 page/utility classes, 26 imported modules) rather than vendoring 23,069 upstream lines and about 657 translatable strings into the addon. Subclassing keeps upstream fixes arriving without effort, and an incompatible upstream change surfaces at generation time on a test run. The upstream coupling check under Ongoing audits covers the risk.

## Ongoing audits
- Documentation sync and readability: keep README.md, addon/README.md, docs/user_guide.md, and the Gramps wiki addon page matched to current Crisp Web Site options and behaviour, and keep all documentation plain and easy to read.
- Code quality, modularity, and security review: periodically check addon/, tools/, test/, and tests/ for dead code, duplicated logic, oversized functions, unused upstream webreport imports, and escaping or path edge cases that automated lint rules miss.
- Translation template sync: keep addon/po/template.pot aligned with current add-on source strings when visible labels or options change.
- Design standard evidence: keep docs/design.md aligned with current web, accessibility, and typography standards (Modern Web Guidance, WCAG 2.1/2.2, W3C WAI, Nielsen Norman Group, Butterick's Practical Typography, ISO 9241).
- Repository, licence, and privacy hygiene: confirm GPL-2.0-or-later headers across addon/ and tools/, check .gitignore covers backups and local output, and verify no personal data or email addresses are committed.
- Generated-site verification, usability, accessibility, and benchmarks: build the test site in Gramps, run tools/audit_output.py on it, walk through the manual accessibility and usability checks, and verify performance on a real tree.
- Upstream coupling check after Gramps upgrades: rebuild the coverage fixture site headless, then run tools/audit_output.py and tools/verify_coverage_site.py on the output, so a behaviour change in the inherited base classes surfaces as a failed audit before a site is published.