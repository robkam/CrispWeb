# Contributing to CrispWeb

Thanks for your interest. You do not need to be a Gramps developer to help. Code, documentation, testing, accessibility review, usability feedback, and design ideas are all useful.

## Reporting a bug

Report bugs in the [issue tracker](https://github.com/robkam/CrispWeb/issues).

Describe the problem in whatever way is easiest for you. We can ask for more details if needed. The Gramps example tree is often the easiest way to reproduce a problem without sharing personal data.

Do not include anything that should be kept confidential.

## Where things live

- `addon/` holds the files you edit: the report entry point `CrispWeb.py`, the registration manifest `CrispWeb.gpr.py`, the generator modules `crisp_base.py`, `crisp_person.py`, `crisp_family.py`, `crisp_directories.py`, and `crisp_pages.py`, the stylesheet `crisp.css`, and `README.md`. These are the nine payload files, and they sit flat in `addon/` with no package directory and no `__init__.py`. `addon/po/` holds the translation templates (`template.pot` and the optional `<lang>-local.po` files), and `addon/locale/` holds the compiled catalogues (`.mo`); neither folder is a Python package.
- The Gramps user plugin directory holds a copy, not the source.
- A generated site is output, not source.
- `css/crisp.css` is copied from the plugin stylesheet when the report runs. Do not edit it in a generated site.
- `tools/` holds the contributor utilities (see `tools/README.md`): `audit_source.py` for architectural and plugin isolation checks, `audit_output.py` for HTML, CSS, and accessibility checks, `verify_coverage_site.py` for verifying coverage sites, `mark_portraits.py` for marking portraits, and `extract_tasks.py` for research checklists.
- `tests/` holds automated unit tests (`pytest`) for the repository auditors and tools.
- `pyproject.toml`, `.stylelintrc.json`, and `.htmlvalidate.json` hold the Python, CSS, and HTML linter configurations.
- `.github/workflows/ci.yml` runs the automated CI quality gate on every push and pull request.
- `test/` holds the coverage fixture, its headless build pipeline, and the review checklist that a generated site is tested against.

## Making a change

Keep each change small and focused, and describe the intent in your pull request. Edit the files in `addon/`.

Test each change against the automated checks and both auditors before you deploy it:

1. Edit the module of `addon/` that states the part of the site you change, or `addon/crisp.css`. The manifest and `addon/README.md` change only when the add-on itself changes.
2. Run `python tools/audit_source.py` and `python -m pytest` until both report clean. When `ruff` or `stylelint` are available locally, also run `python -m ruff check .` and `stylelint --config-basedir "$(npm root -g)" addon/crisp.css`.
3. Delete the previous generated site.
4. Generate a new site from Gramps with the CrispWeb report.
5. Run `python tools/audit_output.py "<site-directory>"`.
6. Read the site in a browser and check the page that changed.
7. Copy the nine payload files into the user plugin directory and verify binary identity with `cmp -s`.

Both auditors must report clean results. The plugin directory holds a copy of the add-on, not the source, so the copy is the last step and never the first:

```bash
DEST="$APPDATA/gramps/gramps60/plugins/CrispWeb"
for f in CrispWeb.py CrispWeb.gpr.py crisp_base.py crisp_person.py \
  crisp_family.py crisp_directories.py crisp_pages.py crisp.css README.md; do
  cp "addon/$f" "$DEST/$f"
  cmp -s "addon/$f" "$DEST/$f" && echo "OK: $f" || echo "MISMATCH: $f"
done
```

`CHANGELOG.md` is written when a version is released, from the commits since the previous tag: short, present tense lines for user-visible capabilities and structural changes. Per-task entries and routine documentation edits are not added.

## CI quality gates and testing

CrispWeb uses red-green testing, regression testing, and an automated CI quality gate:

1. Find or reproduce the bug.
2. Add or run a test or linter check so it fails first (red-green testing), proving the check catches the problem.
3. Fix the underlying code in `addon/`, `tools/`, or `test/` until the check passes. Never weaken, silence, or work around a test or linter rule to hide a defect.
4. Keep the check in `tests/` and CI permanently (regression testing) so the bug cannot come back.

Every push and pull request runs `.github/workflows/ci.yml`, which fails the build unless all of these checks pass:

- `python -m py_compile addon/*.py test/*.py tools/*.py tests/*.py`
- `python tools/audit_source.py`
- `ruff check .`
- `pytest`
- trailing-whitespace and conflict-marker checks across `addon/`, `test/`, `tools/`, and `tests/`
- `stylelint --config-basedir "$(npm root -g)" addon/crisp.css`

For local checks, install `pytest`, `ruff`, and the CSS and HTML linters inside a virtual environment (`.venv/`, ignored by `.gitignore`) so the `addon/` runtime keeps zero external dependencies and nothing enters `node_modules/` or `package.json` in the repository root. `nodeenv` installs Node 20 inside `.venv`, which is what lets the linters live there:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install pytest ruff nodeenv
nodeenv -p --node=20
npm install -g stylelint stylelint-config-recommended html-validate
python -m pytest
python -m ruff check .
stylelint --config-basedir "$(npm root -g)" addon/crisp.css
```

Validate generated HTML output with `html-validate --config .htmlvalidate.json "<site-directory>"`.

## How the add-on replaces a page

Gramps builds a page by calling a method for each part of it. A report add-on subclasses the page class of the Gramps report and states a method of the same name, so the add-on decides what that part of the page states.

CrispWeb does this in the page classes of its flat modules: `CrispBasePage` and `CrispRecordMixin` in `crisp_base.py`, `CrispPersonPages` in `crisp_person.py`, `CrispFamilyPages` in `crisp_family.py`, the directory pages in `crisp_directories.py`, and the overview pages in `crisp_pages.py`. Those classes read the record from the database view of the report (`self.r_db`) and write CrispWeb markup for it. The files installed with Gramps are never edited, no NarrativeWeb class is patched at run time, and the markup of the NarrativeWeb report is never restyled.

## Using Cline (optional)

Some changes can be developed with Cline in VSCodium. This setup is optional. Use any editor or process that works for you, with or without AI.

In that workflow, Architect/Plan discusses the change with you first. Builder/Act edits the files, verifies that `python tools/audit_source.py` passes cleanly, and copies the add-on files to Gramps. Generate a test site, let Architect/Plan check the output scanner results and generated HTML, then check the site in a browser. See [docs/workflow.md](docs/workflow.md) for more detail.

## Testing with the coverage fixture

The Gramps example tree is the quickest way to reproduce a reported problem. For a check that covers the record shapes CrispWeb states, use the coverage fixture in `test/`:

- `test/coverage.gramps` is the authoritative tree: 40 people, 16 families, 15 sources, 16 media records, a multi-level place hierarchy, shared events and citations, styled notes, tags, and crop rectangles.
- `test/coverage.ged` is the portable GEDCOM 5.5.1 baseline behind it.
- `test/media/` holds the assets that the record sections reference.

Generate a site from `coverage.gramps` after a change that touches a record section, a card, a roster, or a media branch, then run both auditors. The fixture is small enough that the whole site is reviewable in one pass.

Rebuild the fixture after changing its data:

```
python test/build_coverage.py
```

The runner installs its tool, imports the GEDCOM file, enriches the tree, runs check and repair, exports `test/coverage.gramps`, validates the archive, and removes the temporary tree. Close Gramps first, because the Gramps command line takes a single-instance lock.

`test/README.md` states the fixture architecture, the regeneration procedure, and the full review checklist.

## Coding standards

- The Python standard library and the official Gramps API alone. Zero external dependencies.
- PEP 8: 4 spaces, 79 columns for Python code, comments, and docstrings. Markdown documentation files (.md) use fluid single-line paragraphs and list items that adapt to the reader's viewport, with no hard-wrapped prose.
- Strict plugin isolation: Upstream Gramps modules (`narrativeweb`, `BasePage`, `Html`) must never be monkey-patched or mutated globally.
- Read-only data integrity: Database domain objects (`Person`, `Family`, `Event`, etc.) must never be mutated during report generation.
- Safe serialization: Data passed into inline scripts or viewer payloads must be serialized using `json.dumps()`, never naive string formatting.
- The name `_` is reserved for the gettext translation function and never carries another value.
- Event and relationship types are compared against the integer enumeration constants of `EventType` and `FamilyRelType`, never against localised text.
- Privacy is read through `getattr(obj, "private", False)`.
- The parents of a person are read through `person.get_parent_family_handle_list()`.
- Places are formatted through `gramps.gen.display.place.displayer.display(db, place, date, format_index)` with the event date and the place format of the site language. A place label is never reconstructed from comma-split text.
- Object dictionary entries (`self.report.obj_dict[cls][handle]`) default to `set()` and carry variable-length tuples; guard with `isinstance(info, tuple)` and check `len(info)` before indexing.
- HTML formatting (`libhtml.Html`): pass `inline=True` only to inline elements (`a`, `span`, `time`) and strictly inline `li` rows; never pass `inline=True` to block containers (`div`, `ul`, `ol`, `dl`, `section`, `article`) or to `li` elements holding block children.
- HTML escaping: wrap database strings (names, titles, descriptions, roles, and remote URLs) with `html_escape(...)` at HTML seams, and validate user web links before writing `href` attributes.
- Defensive error handling: check database lookups for `None` before accessing attributes, and catch specific exceptions (such as `OSError`, `TypeError`, or `ValueError`) rather than broad `except Exception:`.

## Presentation rules

- Each page links only to css/crisp.css. Any print styling belongs there in @media print rules. Do not link or import another stylesheet.
- Pages are generated from the database proxy (`self.r_db`) as semantic HTML5: `article`, `section`, `header`, `nav`, `dl`, `ul`, and `li`.
- Established components are reused: `.crisp-family-card`, `.crisp-person-roster`, `.crisp-event-card`, `.crisp-source-card`, `.crisp-section`, `details.crisp-card-disclosure`, and `dl.crisp-summary`.
- A legacy structure is replaced at the class override seam. It is never neutralised with CSS.
- One section box per section: the heading of the section and the records of the section sit on one surface, so a banner never floats above a block that belongs to it.
- One left edge. The site title, the section banners, the records, and the footer begin on the one inset of the page.
- Nothing is indented to express nesting. A nested record begins on the same edge as its parent, and depth reads from weight and position alone.
- One column at every width, including a record with several unions.
- A record line leads with its type and puts its date and place on the line beneath. A citation marker suffixes the statement that it supports.
- One type system: one family, a documented monospace exception for the trees, one monotonic type scale, two weights, four ink tiers, sentence case throughout, and nothing outside it. Text inside a note is authorial: the page states its type and colour only where the note states none.
- No table where a record row is clearer, and no column heading row that repeats the values beneath it.
- A fact is stated once per view.
- An address is stated from the finest part to the grossest.
- Web links are a list of links: the description is the link, and the type is quiet metadata beside it.
- The site is quiet, left aligned, generous with space, one hairline, no heavy card chrome, in its own type scale and palette. It imitates no other site; the design family it belongs to is listed in `docs/design.md`.

## Commit messages

State what the change does, in the present tense, in one line. No emojis and no conversational padding.

## License

By contributing you agree that your work is licensed under GPL-2.0-or-later.

## Translations

CrispWeb uses standard gettext translation templates in `addon/po/` and compiled catalogues in `addon/locale/`. `addon/po/template.pot` holds the translatable messages for the add-on. `addon/po/de-local.po` is provided as an initial reference translation for testing; native-speaker community translators are welcome to review, refine, or replace it, or contribute new translations. `addon/po/en_GB-local.po` provides the British English UI wording overrides (`Colour theme`, `colour`).

## Release

A release copies the nine payload files from `addon/` into a new addon directory in a fork of the Gramps addons-source repository. The version in the registration manifest sets the release.
