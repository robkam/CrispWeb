# CrispWeb Tools

Standalone utilities for auditing code compliance, checking generated sites, marking record portraits, and extracting research tasks.

## audit_source.py

Audits the Python modules in `addon/` for architectural invariants, monkey-patching, and domain mutations.

```bash
python tools/audit_source.py [addon-directory]
```

## audit_output.py

Scans a generated static site for broken links, contrast defects across Tailwind palette ramps, meta description tags, accessibility compliance, spatial grid violations, and legacy markup.

```bash
python tools/audit_output.py <site-directory>
```

## verify_coverage_site.py

Verifies a static site generated from `test/coverage.gramps` against the automated test suite checklist.

```bash
python tools/verify_coverage_site.py <site-directory> [--privacy-site <privacy-directory>]
```

## mark_portraits.py

Marks record portraits in an exported Gramps XML file by adding a `Portrait` attribute to matching image references without modifying a live tree.

```bash
python tools/mark_portraits.py input.gramps output.gramps --first-image
python tools/mark_portraits.py input.gramps output.gramps --pattern portrait
```

Options: `--attr NAME` (default `Portrait`), `--value VALUE` (default `yes`), `--pattern TEXT` (case-insensitive media path substring), and `--first-image` (fallback to the first image when no pattern matches).

## extract_tasks.py

Extracts research tasks from an exported Gramps XML file into a printable HTML checklist grouped by repository and sorted for archival lookup.

```bash
python tools/extract_tasks.py scratch/tree.gramps -o scratch/research_tasks.html
```

Export your database first via **Family Trees > Export... > Gramps XML (family tree)** to `scratch/tree.gramps`.
