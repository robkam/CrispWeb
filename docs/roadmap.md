# CrispWeb roadmap and active defect backlog

## Ideas under consideration
- Document report version of CrispWeb: Consider adapting CrispWeb to a document report directly instead of printing from web pages.

## Future enhancements
- Narrative Web leftovers sweep: one pass over every tab and option carried over from the Gramps Narrative Web report, stating in plain language what each still does in the dialog, the user guide and the wiki, or hiding it from the dialog. One-time cleanup, not a standing audit.
- Era timeline: An optional standalone chronological timeline view (in addition to existing trees, viewed via horizontal scrolling) showing which relatives were alive during an ancestor's lifetime, with optional links to Wikipedia year entries. Low priority; deferred until after release.
- Full webreport base-class replacement: progressively replace remaining imports and superclasses from Gramps upstream gramps.plugins.webreport (NavWebReport, NavWebOptions, BasePage, and the 19 page/utility classes) with self-contained CrispWeb equivalents. Deferred until after v1.0 release because replacing all upstream report/option/map/calendar plumbing before launch risks breaking working features; once isolated, upstream NarrativeWeb changes will not affect CrispWeb.
- Refactor large internal helper functions: split oversized gallery and map script builders in addon/crisp_base.py (such as disp_add_img_as_gallery and _crisp_ol_map_script) and other long helpers into smaller units after v1.0 release without altering generated output.
- Scope option-widget overrides: avoid registering custom `EnumeratedListOption`, `NumberOption`, and multi-select widgets on the shared Gramps plugin manager so opening CrispWeb does not affect other report dialogs in the same session; reduce reliance on private `_guioptions` internals.
- Convert tests for upstream PR packaging: migrate pytest-based tests to stdlib `unittest` under `CrispWeb/tests/` (`test_*.py`) if shipping tests inside the `addons-source` addon directory.
- Translation housekeeping: move embedded URLs out of `_()` help strings to silence xgettext warnings, and review dynamic `self._(...)` calls for Weblate extraction.
- Minor polish: align copyright headers between `CrispWeb.gpr.py` and the `.py` modules, and decide whether to add SRI/`crossorigin` attributes (or remove the jQuery CDN tag) on map pages.

## Out of scope
- Static relationship calculator: Computing arbitrary relationships between any two individuals in the browser requires shipping the full tree graph and interactive search controls, conflicting with static-site rules. Distant cousins finding the site online can use the Contact tab to ask the tree administrator directly.

## Ongoing audits
- Documentation sync and readability: keep README.md, addon/README.md, docs/user_guide.md, and the Gramps wiki addon page matched to current Crisp Web Site options and behaviour, and keep all documentation plain and easy to read.
- Code quality, modularity, and security review: periodically check addon/, tools/, test/, and tests/ for dead code, duplicated logic, oversized functions, unused upstream webreport imports, and escaping or path edge cases that automated lint rules miss.
- Translation template sync: keep addon/po/template.pot aligned with current add-on source strings when visible labels or options change.
- Design standard evidence: keep docs/design.md aligned with current web, accessibility, and typography standards (Modern Web Guidance, WCAG 2.1/2.2, W3C WAI, Nielsen Norman Group, Butterick's Practical Typography, ISO 9241).
- Repository, licence, and privacy hygiene: confirm GPL-2.0-or-later headers across addon/ and tools/, check .gitignore covers backups and local output, and verify no personal data or email addresses are committed.
- Generated-site verification, usability, accessibility, and benchmarks: build the test site in Gramps, run tools/audit_output.py on it, walk through the manual accessibility and usability checks, and verify performance on a real tree.