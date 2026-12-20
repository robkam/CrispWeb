# CrispWeb

CrispWeb is a report for Gramps 6.0 and later. It turns a family tree into a static web site: a set of HTML pages you can read on your desktop, publish to a web server, or keep as an archive. Plain language throughout and an intuitive user interface.

## Features

- Clean, distraction-free layout: two font weights, sentence case, responsive single-column reading, automatic OS dark mode, and print-ready pages that hide navigation and closed panels.
- Up to sixteen directories and overview pages controlled by your data and report options: Individuals, Surnames, Families, DNA, Tags, Events, Places, Heatmaps, Sources, Repositories, Media, Thumbnails, Calendar, Address Book, Statistics, and Updates, plus optional Home, Introduction, Extra, Download, and Contact pages.
- Letter-paginated individual and family rosters, surname cards, tag-grouped sources, and chronological place pages that open under the latest recorded name and jurisdiction while each event shows the name active on its date.
- Interactive place and family maps with OpenStreetMap, OpenTopoMap, Stadia, MapTiler, or custom tiles, optional historical map layers with a Modern/Historical toggle, and links to external historical archives.
- Inline citations attached directly to the facts they support, collapsible source bibliography cards, unified record notes and attributes, and plain-English family headings.
- A profile page for each person and a page for each family, built from the Gramps database as semantic HTML.
- DNA match directory and comparison lists: one page per tagged kit sharer ranking matches by shared centimorgans and longest segment, with provider tags, noise thresholds, and opt-in `DNA Pseudonym` aliases so living testers can share matches without exposing personal pages.
- Cropped and frameless record portraits, face-region overlays on reveal, and a keyboard-driven, swipe-capable media viewer supporting images (zoom and pan), inline text and PDF documents, audio, and video.
- Compact UTF-8 pedigree and descendant trees, with repeated-branch cross-references and separate biological ancestor cards where adopted or foster families exist; child cards, descendant trees, and standalone family pages also state adoption or foster relations.
- Privacy controls for living and private records (withholding linked media and DNA results), Site Identity banner and badge, unified Contact and media path options, multi-language output with a header language switch, and a search-engine opt-out setting.

## Live demos

- [Public demo](https://robkam.github.io/CrispWeb/public/): multilingual public demo in English and German with privacy enabled.
- [Coverage demo](https://robkam.github.io/CrispWeb/coverage/): full coverage and private demo in English only.

Both demos use fictitious people, places, and dates, and share the same random public-domain Wikimedia Commons media files under their original filenames, which do not necessarily match the entries they illustrate.

## Installation and use

Download the latest release archive, [CrispWeb.addon.tgz](https://github.com/robkam/CrispWeb/releases/latest/download/CrispWeb.addon.tgz), from the [latest release](https://github.com/robkam/CrispWeb/releases/latest).

See [addon/README.md](addon/README.md) for installation, report options, and site generation.

The [user guide](docs/user_guide.md) is the end-user reference. It states every option of the report dialog in the order the tabs appear, with the default and the effect of each one, and it walks through the tasks that come up most often: protecting the privacy of living family, handling photographs and media files, and publishing the site.

## Repository map

- `addon/`: the nine flat files Gramps loads and the report uses: `CrispWeb.py` (the report and its options), `CrispWeb.gpr.py` (the registration manifest), `crisp_base.py`, `crisp_person.py`, `crisp_family.py`, `crisp_directories.py`, `crisp_pages.py` (the page classes), `crisp.css` (the stylesheet), and `README.md` (the user guide: what each section holds, installation, and advice on entering places, sources, DNA, and images). The `addon/po/` folder holds the translation templates (`template.pot` and the optional `<lang>-local.po` files), and `addon/locale/` holds the compiled catalogues (`.mo`); neither folder is a Python package.
- `tools/`: scripts for contributors to audit source and output integrity, verify a coverage test site, mark portraits in exported XML, and extract research tasks.
- `test/`: the coverage fixture, the headless pipeline that builds it, and the review checklist that a generated site is tested against.
- `tests/`: automated unit tests (`pytest`) for the repository auditors and helpers.
- `docs/`: design specifications, the [user guide](docs/user_guide.md), contributor guides, and the project roadmap, including `docs/ai/system_instructions.md`, the system instructions for a Google AI Studio session.

## Contributing

You can help with code, documentation, testing, accessibility review, usability feedback, or design ideas. See [CONTRIBUTING.md](CONTRIBUTING.md) for the practical details.

Report bugs or suggest features in the [issue tracker](https://github.com/robkam/CrispWeb/issues). The [roadmap](docs/roadmap.md) shows what is planned, what is still missing, and ideas under consideration.

## Development and maintenance

CrispWeb is developed with AI assistance under human direction. The maintainer specifies requirements, enforces architectural constraints, and verifies changes using automated scanners for Python source integrity and HTML output compliance.

The `test/` directory holds the coverage fixture that the report is tested against, the command that rebuilds it, and the checklist that a generated site is reviewed against. See [test/README.md](test/README.md).

## License and credits

CrispWeb is licensed under GPL-2.0-or-later. It extends the NarrativeWeb architecture originally created by Serge Noiraud and contributors for the Gramps project.

AI tools helped with the technical implementation. Rob Kam defined the design, oversaw the user experience, and reviewed and verified the generated site.