#
# CrispWeb coverage site verifier.
#
# Copyright (C) 2026 Gramps Development Team
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
# MA 02110-1301, USA.
#

#
# Implementation Note:
# Developed with AI architectural assistance and reviewed/tested by the author
# for Gramps 6.0 compliance under GPL-2.0-or-later.
#

"""
CrispWeb coverage site verification scanner.

Usage:
    python tools/verify_coverage_site.py <site-directory>
    python tools/verify_coverage_site.py <site-directory> \
        --privacy-site <privacy-directory>

The scanner reads a site generated from test/coverage.gramps and states
the checklist of test/README.md section by section, together with the
static accessibility baseline that every page of the site holds. The scan
is read only: it walks the pages that the report wrote and states no page
of its own.

Section A states the integrity of the site as one whole: every local
target of an anchor, of a stylesheet link, of a script, and of an image
resolves on disk, every page states the one script file of the site, no
page repeats the menu control or the return-to-top control as an inline
script, every image states a non empty alternate text and a file on
disk, no image states a zero width, no page reaches a remote image, the
one file that the fixture leaves absent states its notice and no other
record states one, every directory page that a full run writes exists,
and every page states its language, its landmarks, the accessible name
of its controls, and no tooltip on a link. The tab row states the DNA
directory after Families and before Tags.

Section B states the records of the people: the subject of the fixture
with its names, its tag, its ordinances, its associations, its portrait
box, and its gallery, the record of the naturalisation event that states
a citation and no date or place, the record whose name states quotation
marks and angle brackets, and the record of the DNA-linked tree island
with the kits that match it.

Section C states the family pages of the fixture: the cousin marriage
with its sealing ordinance, and the two unions of living partners whose
marriage stands in the full run of the site.

Section D states the directories of the site: the letter buckets of the
surname directory, the tag cards of the sources directory, and the by
title directory of the sources.

Section E states the preview page of the media: the card strip of the
site in place of the table of the legacy report, and the alternate text
of every thumbnail.

Section F states the run of the report that hides private records and
restricts living records: no page and no media path names the private
record, no page names a living record that the report restricts, the
association between the two deceased partners of the DNA-linked tree
island stays in view, and the kit of a living sharer with a DNA
Pseudonym states its alias alone while a restricted sharer without one
states no kit.

Section G states the DNA directory and the DNA cards of the site: one
page states each tagged kit sharer alone, a record that only matches a
kit states no page of its own, a kit sharer states the card of its own
kit alone while a match-only relative states the kits that match it,
every card states the order of its
roster and the thresholds of the report as one quiet note, the directory
states its matches as an index of one line each with no note, every row
states the shared centimorgans and the metric of its match as one
parenthetical line in plain English with the longest segment and the
segment count, the testing service of the match follows the figures, a
row states the unknown label where its record names no service, a row
states the tags of a matched record while the report states the default
of the tag option, the notes of a match stay on the page of the record
that states it, no page states a speculative relationship, the matches
of a kit stay out of the association roster of a record while a DNA
association that no kit states keeps its row, and the matches below the
threshold of the report stay out of the directory.

A family page states the names of its partners rather than a record
identifier, so a family resolves through the roster row of the family
directory that states both partners of the union. A record that states a
portrait states the box of that portrait: the rectangle of a reference is
applied by the thumbnailer, so the crop geometry reaches no markup of a
page.

The scanner exits with code 0 when every check passes and with code 1
when one check fails.
"""

import argparse
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

# File suffixes that identify a generated page.
PAGE_SUFFIXES = (".html", ".htm", ".shtml")

# The one script file that a page of the site states.
SITE_SCRIPT_PATH = "js/crisp.js"

# Elements that carry no closing tag.
VOID_ELEMENTS = frozenset(
    (
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    )
)

# Elements whose text is not part of the reading of a page.
SCRIPTED_ELEMENTS = frozenset(("script", "style"))

# Controls of the map popup that a third party script generates. The
# arrow of the closer rests in the stylesheet, so the markup of the
# control states no name of its own.
PROXIED_CONTROLS = frozenset(("ol-popup-closer",))

# The placeholder of the media viewer. The viewer fills its source, its
# alternate text, and its caption when a reader opens a file, so the
# static markup of the placeholder states no alternate text of its own.
VIEWER_IMAGE_ID = "crispMainImg"
VIEWER_IMAGE_CLASS = "crisp-media-image"

# The brand images of the site. When a banner or a badge repeats the site
# title that the page already states, it carries alt="" so a screen reader
# does not announce the title twice. The attribute stays present; only its
# value empties.
SITE_BRAND_IMAGE_CLASSES = frozenset(
    ("crisp-site-banner-img", "crisp-site-badge-img")
)

# Pages that a full run of the coverage fixture writes.
EXPECTED_PAGES = (
    "index.html",
    "individuals.html",
    "surnames.html",
    "families.html",
    "events.html",
    "places.html",
    "sources.html",
    "sources_title.html",
    "repositories.html",
    "tags.html",
    "media.html",
    "thumbnails.html",
    "addressbook.html",
    "dna.html",
    "dna_02.html",
    "dna_03.html",
    "updates.html",
    "statistics.html",
)

# Pages of the DNA directory that the fixture states, in the alphabetical
# order of the tagged kit sharers, which the site resolves by the surname
# of the kit and then by its given name: the page of one kit, the needle
# that names the kit on the page, and the matches of the kit from the
# closest to the distantest. Only a record that carries the DNA tag
# states a kit, so a record that only matches a kit states no page of its
# own. The record of Hanako Satō carries a Japanese primary name, so the
# site states that name alone.
DNA_PAGES = (
    (
        "dna.html",
        "Alexander Sebastian",
        (
            "\u82b1\u5b50",
            "Tariq Al-Mansoor",
            "Daniel Carter",
            "Clara Bennett",
            "Lucas Hoffman",
        ),
    ),
    (
        "dna_02.html",
        "Sophie Müller",
        ("Tariq Al-Mansoor", "Clara Bennett", "Claire Taylor"),
    ),
    (
        "dna_03.html",
        "\u82b1\u5b50",
        ("Alexander Sebastian", "Clara Bennett"),
    ),
)

# The figures that the directory states for the matches of the fixture,
# stated by the page of the tested kit: the name of the match, the metric
# of the match as one parenthetical line in plain English, and the
# testing service of the match. A record of AncestryDNA states no
# longest segment because the provider reports none, and a match of a
# single segment states the longest segment and the count alone. A
# record that names no service states the unknown label. The metric
# states no average, so the row reads as one line of figures.
DNA_FIGURES = (
    (
        "dna.html",
        (
            (
                "\u82b1\u5b50",
                "3485 cM (longest segment 281 cM, 23 segments)",
                "23andMe",
            ),
            (
                "Tariq Al-Mansoor",
                "1740 cM (longest segment 142 cM, 42 segments)",
                "23andMe",
            ),
            (
                "Daniel Carter",
                "91 cM (8 segments)",
                "AncestryDNA, 23andMe",
            ),
            ("Clara Bennett", "89.4 cM", "Unknown"),
            (
                "Lucas Hoffman",
                "54 cM (longest segment 28.5 cM, 3 segments)",
                "MyHeritage",
            ),
        ),
    ),
    (
        "dna_02.html",
        (
            (
                "Tariq Al-Mansoor",
                "1685 cM (longest segment 138 cM, 39 segments)",
                "Unknown",
            ),
            (
                "Clara Bennett",
                "68.5 cM (longest segment 35.1 cM, 2 segments)",
                "Unknown",
            ),
            (
                "Claire Taylor",
                "64 cM (longest segment 28 cM, 3 segments)",
                "23andMe",
            ),
        ),
    ),
    (
        "dna_03.html",
        (
            (
                "Alexander Sebastian",
                "3485 cM (longest segment 281 cM, 23 segments)",
                "23andMe",
            ),
            (
                "Clara Bennett",
                "148.2 cM (longest segment 38.4 cM, 6 segments)",
                "23andMe",
            ),
        ),
    ),
)

# The provenance note of every kit of the fixture, stated by the page of
# the kit and by the page of its directory: the name of the kit sharer,
# its Gramps ID, the directory page of the kit, and the note that the
# DNA Note attribute states. The alias kit of the privacy run carries the
# note of the living record that holds the pseudonym.
DNA_KIT_NOTES = (
    (
        ("Alexander", "Sebastian", "Müller"),
        "I0007",
        "dna.html",
        "Tested with 23andMe and AncestryDNA; additional matches added "
        "manually from GEDmatch.",
    ),
    (
        ("Sophie", "Müller"),
        "I0008",
        "dna_02.html",
        "Tested with 23andMe; additional matches added manually from "
        "GEDmatch.",
    ),
    (
        ("\u82b1\u5b50",),
        "I0005",
        "dna_03.html",
        "Tested with 23andMe only.",
    ),
)

# The thresholds that a default run of the report applies, as the note of
# the DNA directory states them: the total shared centimorgans and the
# longest segment that a match must reach.
EXPECTED_DNA_THRESHOLDS = (
    "minimums of 40 cM total and 15 cM longest segment"
)

# The notes of the fixture that state DNA evidence, stated by the record
# whose page holds them: the needle of the page and the opening of the
# note that the page states. The directory of the site states no note, so
# a note resolves on the page of the record alone.
DNA_NOTES = (
    (("Alexander", "Sebastian"), "DNA-proven association"),
    (("\u82b1\u5b50",), "Chr 4: 12-45 Mb"),
    (("Lucas", "Hoffman"), "GEDmatch kit #M74102"),
    (("Clara", "Bennett"), "Chr 4: 12-45 Mb"),
    (("Claire", "Taylor"), "Filtering Claire's maternal matches"),
)

# Labels of the lineage cards and of the side headings that the site no
# longer states on the DNA pages.
DNA_LINEAGE_LABELS = (
    "Maternal",
    "Paternal",
    "Immediate family",
)

# Sources that the full run of the coverage fixture publishes. The
# fixture holds fifteen sources, one of them the private dossier, and
# the by title directory states each of them once.
EXPECTED_SOURCE_COUNT = 15

# Tag cards that the sources directory states for the fixture.
EXPECTED_SOURCE_TAGS = (
    "Census",
    "Church Records",
    "Civil Registration",
    "Confidential",
    "DNA",
    "Featured",
    "Military",
    "Newspaper",
    "Untagged",
)

# Tag cards that the tag directory states for the fixture. Every tag of
# the fixture is attached to at least one record that the site states.
EXPECTED_TAG_DIRECTORY = (
    "Census",
    "Church Records",
    "Civil Registration",
    "Unknown Connection",
    "DNA",
    "Unplaced DNA match",
    "Featured",
    "Military",
    "Newspaper",
)

# The media file of the portrait of the subject of the fixture, and the
# record title that its gallery thumbnail states as its tooltip.
SUBJECT_MEDIA_FILE = "1930_US_Census_with_Alma_White.jpg"
SUBJECT_MEDIA_TITLE = "1930 US Census Sheet (Müller Household)"

# Unions of the fixture that the family section resolves, stated by the
# given names of both partners.
FAMILY_UNIONS = (
    ("F0005", ("Alexander", "Zofia")),
    ("F0009", ("Arthur", "Beatrice")),
    ("F0010", ("Daniel", "Clara")),
    ("F0011", ("Frederick", "Eleanor")),
    ("F0013", ("Olivia", "Rachel")),
    ("F0014", ("Ragnar", "Victoria")),
)

# Labels that the directory of the site gives to a bucket of a script.
SCRIPT_LABELS = ("CJK", "Japanese", "Korean")

# The label that the surname directory gives to the bucket of the
# records without a surname. The row of such a bucket states the label
# alone, so the check of a mononym record follows the link of the row to
# the surname page of the records themselves.
MONONYM_BUCKET = "Unknown"

# Text that a run of the report which hides private records removes from
# every page of the site: the name of the private person, the title of
# the private source, the tag of that source, the name of the private
# media file, the name of the portrait of a living record, and the title
# of the private place.
PRIVATE_TEXT = (
    "张伟",
    "Restricted Personnel Dossier",
    "Confidential",
    "La_Gioconda",
    "小野玄妙.jpg",
    "22 Königsallee, Grunewald, Berlin, Germany",
)

# Living people that a run of the report which restricts living records
# removes from every page of the site.
LIVING_NAMES = (
    "Frederick Foster",
    "Rachel Wright",
    "Claire Taylor",
)


class Element:
    """
    One element of a parsed page together with the elements and the text
    that it holds. A generated page nests a handful of levels, so the
    tree of a page rests in memory beside the page that it states.
    """

    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = attrs
        self.children = []

    def get(self, name, default=""):
        """
        Returns the value of one attribute of the element.
        """
        return self.attrs.get(name, default)

    def classes(self):
        """
        Returns the class names that the element states.
        """
        return self.get("class").split()


class PageParser(HTMLParser):
    """
    Builds the tree of one generated page. A closing tag that states no
    opening element closes the elements above it, so a page that states a
    misnested element still resolves into a tree that reads.
    """

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.root = Element("#document", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        """
        Opens one element beneath the element that rests on the stack.
        """
        element = Element(tag, dict(attrs))
        self.stack[-1].children.append(element)
        if tag not in VOID_ELEMENTS:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        """
        States one element that closes itself, so it opens nothing.
        """
        self.stack[-1].children.append(Element(tag, dict(attrs)))

    def handle_endtag(self, tag):
        """
        Closes the nearest open element of the named tag together with
        the elements that it opened.
        """
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        """
        Holds one run of text beneath the element that rests on the
        stack, so the text of an inline run keeps its spaces.
        """
        self.stack[-1].children.append(data)


def iter_elements(node):
    """
    Yields every element beneath a node in document order.
    """
    for child in node.children:
        if isinstance(child, Element):
            yield child
            yield from iter_elements(child)


def states_tag(element, tag):
    """
    Returns True when an element states one of the requested tags. A
    caller states one tag name or a tuple of them.
    """
    if isinstance(tag, str):
        return element.tag == tag
    return element.tag in tag


def find_first(node, tag=None, class_name=None, element_id=None):
    """
    Returns the first element beneath a node that states the requested
    tag, class, and identifier, or None when no element states them. A
    caller may state a tuple of tags, so an element of any of them
    resolves.
    """
    for element in iter_elements(node):
        if tag is not None and not states_tag(element, tag):
            continue
        if class_name is not None and class_name not in element.classes():
            continue
        if element_id is not None and element.get("id") != element_id:
            continue
        return element
    return None


def find_all(node, tag=None, class_name=None):
    """
    Returns every element beneath a node that states the requested tag
    and class. A caller may state a tuple of tags, so an element of any
    of them resolves.
    """
    found = []
    for element in iter_elements(node):
        if tag is not None and not states_tag(element, tag):
            continue
        if class_name is not None and class_name not in element.classes():
            continue
        found.append(element)
    return found


def find_role(node, role):
    """
    Returns the first element that declares one landmark role, or None
    when no element declares it.
    """
    for element in iter_elements(node):
        if element.get("role").strip() == role:
            return element
    return None


def text_of(node, scripted=False):
    """
    Returns the text of a node with its whitespace collapsed to single
    spaces. The text of a script or a style element is skipped unless the
    caller asks for it, so a payload of the viewer reads as code rather
    than as page content.
    """
    parts = []
    for child in node.children:
        if isinstance(child, Element):
            if not scripted and child.tag in SCRIPTED_ELEMENTS:
                continue
            parts.append(text_of(child, scripted))
        else:
            parts.append(child)
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def collect_pages(root):
    """
    Returns the sorted list of generated pages beneath a directory.
    """
    pages = []
    for folder, subfolders, names in os.walk(root):
        subfolders.sort()
        for name in sorted(names):
            if name.lower().endswith(PAGE_SUFFIXES):
                pages.append(os.path.join(folder, name))
    return pages


def resolve_segments(base, path):
    """
    Returns the disk path that the segments of a reference name from a
    base directory, or None when the reference states no segment. The
    segments are joined to the base and the result is normalized, so a
    run of parent segments crosses the directory boundaries of the site
    cleanly, including the three levels that a record page nests
    beneath the root.
    """
    segments = [
        segment for segment in path.split("/") if segment not in ("", ".")
    ]
    if not segments:
        return None
    return os.path.normpath(os.path.join(base, *segments))


def resolve_target(root, page, href):
    """
    Returns the disk path that a reference of a page names, or None when
    the reference addresses a fragment of its own page, a remote target,
    or a scheme beyond the site.
    """
    target = (href or "").strip()
    if not target or target.startswith("#"):
        return None
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path).replace("\\", "/")
    if not path:
        return None
    if path.startswith("/"):
        base = root
        path = path.lstrip("/")
    else:
        base = os.path.dirname(page)
    return resolve_segments(base, path)


def is_remote(href):
    """
    Returns True when a reference addresses a target beyond the site.
    """
    parts = urlsplit((href or "").strip())
    return bool(parts.scheme or parts.netloc)


def describe_element(element):
    """
    Returns a short statement of one element for a report line.
    """
    parts = [element.tag]
    if element.get("class").strip():
        parts.append("." + ".".join(element.classes()))
    if element.get("href").strip():
        parts.append("[href=%s]" % element.get("href"))
    elif element.get("src").strip():
        parts.append("[src=%s]" % element.get("src"))
    return "".join(parts)


def describe_pages(pages, limit=4):
    """
    Returns a short statement of the pages that a check could not
    verify, naming the first references of each of them.
    """
    lines = []
    for page in sorted(pages)[:limit]:
        references = sorted(pages[page])
        lines.append("%s states %s" % (page, ", ".join(references[:3])))
    if len(pages) > limit:
        lines.append("and %d further page(s)" % (len(pages) - limit))
    return "; ".join(lines)


def record_id_pattern(gramps_id):
    """
    Returns the pattern that matches one Gramps identifier as a whole
    token of a page, so a bracketed identifier, an identifier between
    tags, and an identifier of a metadata value all match, while a
    longer identifier that merely begins with the same letters does not.
    """
    return re.compile(
        r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(gramps_id)
    )



class Site:
    """
    The pages of one generated site together with the parsed tree and the
    raw text of each page that a check reads.
    """

    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.pages = collect_pages(self.root)
        self._raw = {}
        self._trees = {}

    def relative(self, path):
        """
        Returns the path of a page relative to the site root.
        """
        return os.path.relpath(path, self.root).replace("\\", "/")

    def raw(self, path):
        """
        Returns the raw text of one page, read once per run.
        """
        if path not in self._raw:
            try:
                with open(
                    path, encoding="utf-8", errors="replace"
                ) as handle:
                    self._raw[path] = handle.read()
            except OSError:
                self._raw[path] = ""
        return self._raw[path]

    def tree(self, path):
        """
        Returns the parsed tree of one page, parsed once per run.
        """
        if path not in self._trees:
            parser = PageParser()
            try:
                parser.feed(self.raw(path))
                parser.close()
            except ValueError:
                pass
            self._trees[path] = parser.root
        return self._trees[path]

    def find_record_page(self, folder, gramps_id):
        """
        Returns the page of a record beneath one folder of the site that
        states the identifier of the record, or None when no page states
        it. The identifier is read as a whole token of the page text and
        of the metadata of the page, so a bracketed identifier of a
        summary cell and an identifier of a metadata value both resolve,
        while a page that merely states the identifier of a record that
        it links does not. The raw text of a page is read before the
        page is parsed, so a page that states no identifier costs no
        parse of its own.
        """
        marker = os.sep + folder + os.sep
        pattern = record_id_pattern(gramps_id)
        for path in self.pages:
            if marker not in path:
                continue
            if pattern.search(self.raw(path)) is None:
                continue
            if self._states_record_id(self.tree(path), pattern):
                return path
        return None

    @staticmethod
    def _states_record_id(tree, pattern):
        """
        Returns True when a page states an identifier as the value of a
        summary cell or as the value of a metadata attribute of the
        record, rather than as the name of a linked record alone.
        """
        for cell in find_all(tree, tag="dd"):
            if pattern.search(text_of(cell)):
                return True
        for element in iter_elements(tree):
            if element.tag != "meta":
                continue
            for name in ("content", "value"):
                if pattern.search(element.get(name)):
                    return True
        return False

    def find_person_page(self, parts, gramps_id=None):
        """
        Returns the page of an individual whose heading states every
        part of its name, or None when no page states them. The heading
        of an individual page states the name of the record, so the page
        resolves on a run of the report that leaves the identifiers out
        of the site. The identifier of the record serves as the fallback
        of a run that states it.
        """
        marker = os.sep + "ppl" + os.sep
        for path in self.pages:
            if marker not in path:
                continue
            for heading in find_all(self.tree(path), tag="h2"):
                state = text_of(heading)
                if all(part in state for part in parts):
                    return path
        if gramps_id is None:
            return None
        return self.find_record_page("ppl", gramps_id)

    def find_family_page(self, partners):
        """
        Returns the page of a union, resolved through the roster row of
        the family directory that states both partners of the union.
        """
        for path in self.pages:
            folder, name = os.path.split(path)
            if folder != self.root:
                continue
            if not re.match(r"^families\d*\.html$", name):
                continue
            for row in find_all(self.tree(path), tag="li"):
                links = [
                    child
                    for child in row.children
                    if isinstance(child, Element) and child.tag == "a"
                ]
                if not links:
                    continue
                target = links[0].get("href")
                page = resolve_target(self.root, path, target)
                if page is None:
                    continue
                if os.sep + "fam" + os.sep not in page:
                    continue
                state = text_of(row)
                if not all(partner in state for partner in partners):
                    continue
                if os.path.isfile(page):
                    return page
        return None


class Verdict:
    """
    The checks of one run together with the failures of them, counted by
    the section of the checklist that states the check.
    """

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.failures = []
        self.sections = {}

    def record(self, section, label, passed, detail=""):
        """
        Counts one check and holds its detail when the check fails.
        """
        counts = self.sections.setdefault(section, [0, 0])
        if passed:
            self.passed += 1
            counts[0] += 1
            return True
        self.failed += 1
        counts[1] += 1
        self.failures.append((section, label, detail))
        return False


def check_expected_pages(site, verdict):
    """
    States that every directory page that a full run of the report writes
    exists beneath the site root. The surname directory passes on the
    index page of the report, or on the surname page that the report
    writes in its place, or on the individuals directory.
    """
    for name in EXPECTED_PAGES:
        if name == "surnames.html":
            path = surname_index_page(site)
        else:
            path = os.path.join(site.root, name)
            if not os.path.isfile(path):
                path = None
        verdict.record(
            "A",
            "page %s exists" % name,
            path is not None,
            "no file %s beneath the site root" % name,
        )


def check_local_targets(site, verdict):
    """
    States that every local target of an anchor, of a stylesheet link,
    and of an image resolves on disk, and returns the number of targets
    that the scan read.
    """
    broken = {}
    total = 0
    for path in site.pages:
        for element in iter_elements(site.tree(path)):
            if element.tag == "a" or element.tag == "link":
                reference = element.get("href")
            elif element.tag == "img":
                reference = element.get("src")
            else:
                continue
            target = resolve_target(site.root, path, reference)
            if target is None:
                continue
            total += 1
            if not os.path.exists(target):
                broken.setdefault(site.relative(path), set()).add(
                    reference.strip()
                )
    verdict.record(
        "A",
        "local targets resolve",
        not broken,
        describe_pages(broken),
    )
    return total


def check_images(site, verdict):
    """
    States that every image of the site carries an alternate text, a
    width of its own, and no remote target, and returns the number of
    images that the scan read. A site brand image requires an alternate
    text attribute, which may stand empty; every other non viewer image
    requires non empty alternate text. The placeholder of the media
    viewer rests beyond the scan, since the viewer fills its source and
    its alternate text when a reader opens a file.
    """
    no_alt = {}
    zero_width = {}
    remote = {}
    total = 0
    for path in site.pages:
        page = site.relative(path)
        for element in find_all(site.tree(path), tag="img"):
            if element.get("id") == VIEWER_IMAGE_ID:
                continue
            if VIEWER_IMAGE_CLASS in element.classes():
                continue
            total += 1
            source = element.get("src").strip()
            is_brand = SITE_BRAND_IMAGE_CLASSES.intersection(
                element.classes()
            )
            if is_brand:
                if "alt" not in element.attrs:
                    no_alt.setdefault(page, set()).add(source)
            elif not element.get("alt").strip():
                no_alt.setdefault(page, set()).add(source)
            if re.search(r"width\s*:\s*0px", element.get("style")):
                zero_width.setdefault(page, set()).add(source)
            if is_remote(source):
                remote.setdefault(page, set()).add(source)
    verdict.record(
        "A",
        "every image states an alternate text",
        not no_alt,
        describe_pages(no_alt),
    )
    verdict.record(
        "A",
        "no image states a zero width",
        not zero_width,
        describe_pages(zero_width),
    )
    verdict.record(
        "A",
        "no image reaches a remote file",
        not remote,
        describe_pages(remote),
    )
    return total


def check_site_script(site, verdict):
    """
    States that every page of the site states the one script file of the
    site, that the target of every script resolves on disk, and that no
    page states a script written into the document for the menu control
    or for the return-to-top control.
    """
    root_script = os.path.join(site.root, *SITE_SCRIPT_PATH.split("/"))
    missing = []
    broken = {}
    inline = {}
    for path in site.pages:
        page = site.relative(path)
        stated = False
        for script in find_all(site.tree(path), tag="script"):
            source = script.get("src").strip()
            if not source:
                text = text_of(script, scripted=True)
                for name in ("navFunction", "GoToTop"):
                    if name in text:
                        inline.setdefault(page, set()).add(name)
                continue
            target = resolve_target(site.root, path, source)
            if target is None:
                continue
            if target == root_script:
                stated = True
            if not os.path.exists(target):
                broken.setdefault(page, set()).add(source)
        if not stated:
            missing.append(page)
    verdict.record(
        "A",
        "the script of the site exists",
        os.path.isfile(root_script),
        "no file %s beneath the site root" % SITE_SCRIPT_PATH,
    )
    verdict.record(
        "A",
        "every page states the script of the site",
        not missing,
        ", ".join(missing[:4]),
    )
    verdict.record(
        "A",
        "the target of every script resolves",
        not broken,
        describe_pages(broken),
    )
    verdict.record(
        "A",
        "no page repeats a control as an inline script",
        not inline,
        describe_pages(inline),
    )


def nav_labels(tree):
    """
    Returns the labels of the tab row of a page in the order that the row
    states them.
    """
    nav = find_first(tree, tag="nav")
    if nav is None:
        nav = find_role(tree, "navigation")
    if nav is None:
        return []
    return [text_of(link) for link in find_all(nav, tag="a")]


def check_tab_order(site, verdict):
    """
    States the order of the tab row: the DNA directory follows Families
    and precedes Tags on every page that states the three tabs.
    """
    unordered = []
    checked = 0
    for path in site.pages:
        labels = nav_labels(site.tree(path))
        if "DNA" not in labels or "Families" not in labels:
            continue
        checked += 1
        if "Tags" in labels and not (
            labels.index("Families")
            < labels.index("DNA")
            < labels.index("Tags")
        ):
            unordered.append(site.relative(path))
    verdict.record(
        "A",
        "the tab row states DNA after Families and before Tags",
        checked and not unordered,
        "%d page(s) of %d order the row otherwise: %s"
        % (len(unordered), checked, ", ".join(sorted(unordered)[:4])),
    )


def section_banners(tree):
    """
    Returns the text of every section banner of a page: the heading that
    the header band of a section card states.
    """
    banners = []
    for head in find_all(tree, class_name="crisp-section-head"):
        heading = find_first(head, tag=("h2", "h3"))
        if heading is None:
            continue
        label = text_of(heading).strip()
        if label:
            banners.append(label)
    return banners


def check_plain_headings(site, verdict):
    """
    States that the banner of a section names the records of the page in
    the words of a family reader rather than the name of a Gramps schema
    or of a tab of the desktop program. The jargon of the schema reaches
    no page, and the sections of the fixture state their plain heading.
    """
    banners = set()
    for path in site.pages:
        banners.update(section_banners(site.tree(path)))
    for jargon in (
        "Source References",
        "References",
        "Attributes",
        "Associations",
        "Connected records",
    ):
        verdict.record(
            "D",
            "no page states the heading %s" % jargon,
            jargon not in banners,
            "a section banner states %s" % jargon,
        )
    for heading in (
        "Sources",
        "Cited by",
        "Sources held here",
        "Appears on",
        "Held at",
        "People and families",
        "Other details",
    ):
        verdict.record(
            "D",
            "the site states the heading %s" % heading,
            heading in banners,
            "no section banner states %s" % heading,
        )


def check_missing_notice(site, verdict):
    """
    States that the one file that the fixture leaves absent states its
    notice on the page of that media record, and that no other record
    states one. A site that writes no media page states no notice.
    """
    media_page = os.path.isfile(os.path.join(site.root, "media.html"))
    noticed = {}
    for path in site.pages:
        tree = site.tree(path)
        notices = find_all(tree, class_name="MissingImage")
        if not notices:
            continue
        detail_page = find_first(tree, element_id="GalleryDetail")
        noticed[site.relative(path)] = (
            len(notices),
            detail_page is not None,
        )
    total = 0
    outside = []
    for page, (count, detail) in noticed.items():
        total += count
        if not detail:
            outside.append(page)
    expected = 1 if media_page else 0
    verdict.record(
        "A",
        "one missing file notice states the absent file",
        total == expected and not outside,
        "the site states %d notice(s) of %d, outside a media page: %s"
        % (total, expected, ", ".join(sorted(outside)[:3]) or "none"),
    )


def _svg_accessible_name(element):
    """
    Returns the accessible name that a vector inside a control states, or
    the empty string when no vector states one.
    """
    for vector in find_all(element, tag="svg"):
        label = vector.get("aria-label").strip()
        if label:
            return label
        title = find_first(vector, tag="title")
        if title is not None and text_of(title):
            return text_of(title)
    return ""


def _anchor_fallback_name(element):
    """
    Returns the name of a link that states no name of its own, taken from
    the identifier of the record it names or from the target of a
    repository.
    """
    identifier = find_first(element, tag="span", class_name="grampsid")
    if identifier is not None:
        return element.get("href").strip()
    if re.search(r"(^|/)repo/", element.get("href").strip()):
        return element.get("href").strip()
    return ""


def accessible_name(element):
    """
    Returns the accessible name of a control as the site states it: the
    label of the control, the text that it holds, the alternate text of
    an image inside it, the identifier of the record that it names, the
    target of a repository that states no name of its own, or the
    tooltip of its last resort.
    """
    label = element.get("aria-label").strip()
    if label:
        return label
    text = text_of(element)
    if text:
        return text
    for image in find_all(element, tag="img"):
        label = image.get("alt").strip()
        if label:
            return label
    label = _svg_accessible_name(element)
    if label:
        return label
    if element.tag == "a":
        label = _anchor_fallback_name(element)
        if label:
            return label
    return element.get("title").strip()


def _page_region_state(tree):
    """
    Returns the keys of the regions that a page fails to state: its
    language, its header, its navigation landmark, its content region,
    and its footer.
    """
    missing = []
    document = find_first(tree, tag="html")
    if document is None or not document.get("lang").strip():
        missing.append("lang")
    if find_first(tree, element_id="header") is None:
        missing.append("header")
    if (
        find_first(tree, tag="nav") is None
        and find_role(tree, "navigation") is None
    ):
        missing.append("nav")
    if (
        find_first(tree, tag="main") is None
        and find_first(tree, class_name="content") is None
    ):
        missing.append("content")
    if (
        find_first(tree, tag="footer") is None
        and find_first(tree, element_id="footer") is None
    ):
        missing.append("footer")
    return missing


def _scan_page_controls(tree, page, no_name, titled):
    """
    Records the unnamed controls and the tooltips of a page.
    """
    for control in iter_elements(tree):
        if control.tag not in ("a", "button"):
            continue
        if PROXIED_CONTROLS.intersection(control.classes()):
            continue
        if not accessible_name(control):
            no_name.setdefault(page, set()).add(
                describe_element(control)
            )
        if control.tag == "a" and control.get("title").strip():
            titled.setdefault(page, set()).add(control.get("title"))


def _collect_accessibility_buckets(site):
    """
    Returns the pages that fail each region statement, the unnamed
    controls of every page, and the tooltips of every link.
    """
    buckets = {
        "lang": [],
        "header": [],
        "nav": [],
        "content": [],
        "footer": [],
    }
    no_name = {}
    titled = {}
    for path in site.pages:
        tree = site.tree(path)
        page = site.relative(path)
        for region in _page_region_state(tree):
            buckets[region].append(page)
        _scan_page_controls(tree, page, no_name, titled)
    return buckets, no_name, titled


def check_accessibility(site, verdict):
    """
    States that every page of the site declares its language, states the
    four regions of its chrome, gives every control an accessible name,
    and states no tooltip on a link. The chrome of a generated page is
    the identified region of the site rather than a semantic element of
    the document, so a region passes on either statement. The closer of
    the map popup rests beyond the check, since its arrow is drawn by
    the stylesheet rather than stated by the markup of the control.
    """
    buckets, no_name, titled = _collect_accessibility_buckets(site)
    verdict.record(
        "A",
        "every page states its language",
        not buckets["lang"],
        ", ".join(buckets["lang"][:4]),
    )
    verdict.record(
        "A",
        "every page states the header region",
        not buckets["header"],
        ", ".join(buckets["header"][:4]),
    )
    verdict.record(
        "A",
        "every page states the navigation landmark",
        not buckets["nav"],
        ", ".join(buckets["nav"][:4]),
    )
    verdict.record(
        "A",
        "every page states the content region",
        not buckets["content"],
        ", ".join(buckets["content"][:4]),
    )
    verdict.record(
        "A",
        "every page states the footer region",
        not buckets["footer"],
        ", ".join(buckets["footer"][:4]),
    )
    verdict.record(
        "A",
        "every control states an accessible name",
        not no_name,
        describe_pages(no_name),
    )
    verdict.record(
        "A",
        "no link states a tooltip",
        not titled,
        describe_pages(titled),
    )


def record_page_found(site, verdict, section, folder, gramps_id, parts=()):
    """
    Returns the page of a record that states its identifier, and counts
    the finding of that page. A person page resolves through the heading
    that states the name of the record, with the identifier of the
    record as the fallback of a run of the report that states it.
    """
    if parts:
        path = site.find_person_page(parts, gramps_id)
        detail = "no page beneath %s states the name %s" % (
            folder,
            " ".join(parts),
        )
    else:
        path = site.find_record_page(folder, gramps_id)
        detail = "no page beneath %s states the identifier %s" % (
            folder,
            gramps_id,
        )
    verdict.record(
        section,
        "page of %s resolved" % gramps_id,
        path is not None,
        detail,
    )
    return path


def tag_pills(tree):
    """
    Returns the text and the target of every tag pill of a page. A tag
    pill is the anchor that states the tag link class, and it opens the
    card of its tag in the tag directory. A document pill states the chip
    class alone, so it never reads as a tag.
    """
    pills = []
    for pill in find_all(tree, class_name="crisp-tag-link"):
        pills.append((text_of(pill), pill.get("href").strip()))
    return pills


def pill_summary(pills):
    """
    Returns the names of a list of tag pills as one report line.
    """
    return ", ".join(name for name, dummy_href in pills[:6]) or "none"


def tags_stated(site):
    """
    Returns True when the site states at least one tag pill. A run of the
    report that leaves the tags out of the site states no tag pill, so the
    checks of a tag rest unstated rather than failed.
    """
    for path in site.pages:
        if (
            find_first(site.tree(path), class_name="crisp-tag-link")
            is not None
        ):
            return True
    return False


def check_subject_page(site, verdict):
    """
    States the page of the subject of the fixture: the names, the tag,
    the ordinances, the associations, the portrait box, and the single
    statement of the portrait media in the gallery of the record.
    """
    path = record_page_found(
        site,
        verdict,
        "B",
        "ppl",
        "I0007",
        ("Alexander", "Sebastian", "Müller"),
    )
    if path is None:
        return None
    tree = site.tree(path)
    text = text_of(tree)
    verdict.record(
        "B",
        "I0007 states the primary name",
        all(part in text for part in ("Alexander", "Sebastian", "Müller")),
        "the page states no Alexander Sebastian Müller",
    )
    pills = tag_pills(tree)
    verdict.record(
        "B",
        "I0007 states the Featured tag",
        any(name == "Featured" for name, dummy_href in pills)
        or not tags_stated(site),
        "the tag pills state %s" % pill_summary(pills),
    )
    verdict.record(
        "B",
        "I0007 links the Featured tag to its directory card",
        any(
            resolve_target(site.root, path, href)
            == os.path.join(site.root, "tags.html")
            and "#" in href
            for name, href in pills
            if name == "Featured"
        )
        or not tags_stated(site),
        "the tag pills state %s" % pill_summary(pills),
    )
    ordinance = find_first(tree, element_id="LDSOrdinance")
    verdict.record(
        "B",
        "I0007 states the LDS ordinance section",
        ordinance is not None,
        "no section states the identifier LDSOrdinance",
    )
    if ordinance is not None:
        ordinance_text = text_of(ordinance)
        verdict.record(
            "B",
            "I0007 states its ordinances",
            all(
                label in ordinance_text
                for label in ("Baptism", "Endowment")
            ),
            "the section states %s" % ordinance_text[:120],
        )
    associations = find_first(tree, class_name="crisp-associations")
    verdict.record(
        "B",
        "I0007 states the association roster",
        associations is not None,
        "no roster states the crisp-associations class",
    )
    if associations is not None:
        roster = text_of(associations)
        verdict.record(
            "B",
            "I0007 states the Godchild association",
            "Godchild" in roster,
            "the roster states %s" % roster[:160],
        )
        verdict.record(
            "B",
            "I0007 states no DNA match in the association roster",
            "Arthur Bennett" not in roster
            and "Clara Bennett" not in roster
            and "cM" not in roster,
            "the roster states %s" % roster[:160],
        )
    dna_rosters = find_all(tree, class_name="crisp-dna-roster")
    dna_text = " ".join(text_of(item) for item in dna_rosters)
    dna_bar = dna_summary(tree)
    verdict.record(
        "B",
        "I0007 states one DNA card",
        len(dna_rosters) == 1,
        "the page states %d DNA roster(s)" % len(dna_rosters),
    )
    verdict.record(
        "B",
        "I0007 states the DNA card behind the band of the card",
        dna_bar is not None and "(5)" in text_of(dna_bar),
        "the DNA card states %s"
        % (text_of(dna_bar) if dna_bar is not None else "no summary"),
    )
    verdict.record(
        "B",
        "I0007 states its DNA matches",
        "Clara Bennett" in dna_text and "Daniel Carter" in dna_text,
        "the DNA card states %s" % dna_text[:160],
    )
    verdict.record(
        "B",
        "I0007 states the shared segments of its matches",
        "89.4 cM" in dna_text and "91 cM" in dna_text,
        "the DNA card states %s" % dna_text[:160],
    )
    verdict.record(
        "B",
        "I0007 orders its DNA matches by closeness",
        ordered_parts(
            dna_text,
            (
                "3485 cM",
                "1740 cM",
                "91 cM",
                "89.4 cM",
                "54 cM",
            ),
        ),
        "the DNA card states %s" % dna_text[:160],
    )
    verdict.record(
        "B",
        "I0007 states no match of Sophie Müller on the DNA card",
        "Sophie Müller" not in dna_text and "2610 cM" not in dna_text,
        "the DNA card states %s" % dna_text[:160],
    )
    verdict.record(
        "B",
        "I0007 states no lineage heading on the DNA card",
        not any(
            label in dna_text
            for label in ("Maternal matches", "Paternal matches")
        ),
        "the DNA card states %s" % dna_text[:160],
    )
    summary = find_first(tree, element_id="summary")
    portrait = None
    if summary is not None:
        portrait = find_first(summary, class_name="snapshot")
    image = None
    if portrait is not None:
        image = find_first(portrait, tag="img")
    resolved = False
    if image is not None:
        target = resolve_target(site.root, path, image.get("src"))
        resolved = target is not None and os.path.isfile(target)
    verdict.record(
        "B",
        "I0007 states the portrait box",
        image is not None and resolved,
        "the summary states no portrait that resolves on disk",
    )
    gallery = find_first(tree, element_id="indivgallery")
    stated = []
    if gallery is not None:
        stated = [
            picture
            for picture in find_all(gallery, tag="img")
            if any(
                picture.get("title").startswith(name)
                for name in (SUBJECT_MEDIA_TITLE, SUBJECT_MEDIA_FILE)
            )
        ]
    verdict.record(
        "B",
        "I0007 states the portrait media once in the gallery",
        gallery is not None and len(stated) == 1,
        "the gallery states the media %d time(s)" % len(stated),
    )
    return path


def check_naturalisation_page(site, verdict):
    """
    States the page of the record whose name holds Polish and Nordic
    letters, and its bare naturalisation event: the citation of the
    event stands inside the detail line of the card, and the card states
    no date and no place.
    """
    path = record_page_found(
        site,
        verdict,
        "B",
        "ppl",
        "I0010",
        ("Łukasz", "Żółć-Østergaard"),
    )
    if path is None:
        return
    tree = site.tree(path)
    verdict.record(
        "B",
        "I0010 states its surname",
        "Żółć-Østergaard" in text_of(tree),
        "the page states no Żółć-Østergaard",
    )
    card = None
    for candidate in find_all(
        tree, tag="li", class_name="crisp-event-card"
    ):
        if "Naturalis" in text_of(candidate):
            card = candidate
            break
    if not verdict.record(
        "B",
        "I0010 states the naturalisation event",
        card is not None,
        "no event card states a naturalisation",
    ):
        return
    details = find_all(card, class_name="crisp-event-detail")
    dates = find_all(card, class_name="crisp-event-date")
    citations = [
        link
        for detail in details
        for link in find_all(detail, tag="a")
        if link.get("href").startswith("#sref")
    ]
    verdict.record(
        "B",
        "I0010 states the citation inside the detail line",
        len(details) == 1 and bool(citations),
        "the card states %d detail line(s) and %d citation(s)"
        % (len(details), len(citations)),
    )
    verdict.record(
        "B",
        "I0010 states no date or place line on the event",
        not dates,
        "the card states %d date line(s)" % len(dates),
    )


def check_escaped_name_page(site, verdict):
    """
    States the page of the record whose alternate name holds a quotation
    mark, an ampersand, and a pair of angle brackets, so the name reads
    as text and never as markup. A straight quotation mark, a
    typographic quotation mark, and a character reference of either
    mark each state the quotation of the name, while the ampersand and
    the angle brackets state only escaped text.
    """
    path = record_page_found(
        site, verdict, "B", "ppl", "I0017", ("张伟",)
    )
    if path is None:
        return
    tree = site.tree(path)
    raw = site.raw(path)
    text = text_of(tree)
    quoted = any(
        marker in text or marker in raw
        for marker in (
            '"Bobby"',
            "“Bobby”",
            "&#8220;Bobby&#8221;",
            "&quot;Bobby&quot;",
        )
    )
    verdict.record(
        "B",
        "I0017 states the escaped name",
        quoted and "& <Test>" in text,
        "the page states no quoted Bobby beside an ampersand and a "
        "pair of angle brackets",
    )
    strays = find_all(tree, tag="test")
    raw_strays = "<Test>" in raw
    verdict.record(
        "B",
        "I0017 states no element of the name",
        not strays and not raw_strays,
        "the page parses %d <Test> element(s) and states %d raw "
        "angle-bracket run(s)" % (len(strays), 1 if raw_strays else 0),
    )
    verdict.record(
        "B",
        "I0017 states no restriction tag",
        "RESN" not in raw,
        "the page states the restriction tag of the import",
    )


def ordered_parts(text, parts):
    """
    Returns True when every part of a list stands in the text in the order
    that the list states, each part after the part before it.
    """
    start = 0
    for part in parts:
        index = text.find(part, start)
        if index < 0:
            return False
        start = index + len(part)
    return True


def dna_summary(tree):
    """
    Returns the summary of the first card that holds a DNA roster, or
    None where no card states a DNA roster. The band of the DNA card is
    the control of the card, and it states the count of the roster.
    """
    for details in find_all(
        tree, tag="details", class_name="crisp-card-disclosure"
    ):
        if find_first(details, class_name="crisp-dna-roster") is None:
            continue
        summary = find_first(details, tag="summary")
        if summary is not None:
            return summary
    return None



def check_dna_page(site, verdict, subject_path):
    """
    States the page of the DNA-linked record: its names, the line of an
    unplaced DNA match, and the kits of the site that match it, which
    return to the subject of the fixture. The record carries no DNA tag,
    because the tag marks a kit sharer alone, so its page states no kit
    of its own and reaches no directory page.
    """
    path = record_page_found(
        site, verdict, "B", "ppl", "I0022", ("Clara", "Bennett")
    )
    if path is None:
        return
    tree = site.tree(path)
    text = text_of(tree)
    verdict.record(
        "B",
        "I0022 states the line of an unplaced DNA match",
        "No documented connection has been found so far" in text,
        "the page states no line of an unplaced DNA match",
    )
    verdict.record(
        "B",
        "I0022 states its name",
        "Clara" in text and "Bennett" in text,
        "the page states no Clara Bennett",
    )
    pills = tag_pills(tree)
    verdict.record(
        "B",
        "I0022 states no DNA tag",
        all(name != "DNA" for name, dummy_href in pills)
        or not tags_stated(site),
        "the tag pills state %s" % pill_summary(pills),
    )
    rosters = find_all(tree, class_name="crisp-dna-roster")
    links = [
        link for roster in rosters for link in find_all(roster, tag="a")
    ]
    back = [
        link
        for link in links
        if subject_path is not None
        and resolve_target(site.root, path, link.get("href"))
        == subject_path
    ]
    state = " ".join(text_of(roster) for roster in rosters)
    card_text = " ".join(
        text_of(section)
        for section in find_all(
            tree, tag="section", class_name="crisp-section"
        )
        if find_first(section, class_name="crisp-dna-roster") is not None
    )
    wrapped = [
        details
        for details in find_all(
            tree, tag="details", class_name="crisp-card-disclosure"
        )
        if find_first(details, class_name="crisp-dna-roster") is not None
    ]
    bar = dna_summary(tree)
    verdict.record(
        "B",
        "I0022 states the DNA comparison card",
        bool(rosters),
        "no roster states the crisp-dna-roster class",
    )
    verdict.record(
        "B",
        "I0022 states the DNA roster behind the band of the card",
        bool(wrapped),
        "the DNA roster stands outside a details element",
    )
    verdict.record(
        "B",
        "I0022 states the count of the kits that match it",
        bar is not None and "(3)" in text_of(bar),
        "the DNA card states %s" % card_text[:160],
    )
    verdict.record(
        "B",
        "I0022 orders the kits by closeness",
        ordered_parts(state, ("148.2 cM", "89.4 cM", "68.5 cM")),
        "the DNA card states %s" % state[:160],
    )
    verdict.record(
        "B",
        "I0022 states no lineage heading",
        not any(label in card_text for label in DNA_LINEAGE_LABELS),
        "the DNA card states %s" % card_text[:160],
    )
    verdict.record(
        "B",
        "I0022 states no lineage badge",
        find_first(tree, class_name="crisp-lineage-badge") is None,
        "the page states the crisp-lineage-badge class",
    )
    verdict.record(
        "B",
        "I0022 states the reciprocal DNA association",
        bool(back),
        "the DNA card states %s" % state[:160],
    )
    verdict.record(
        "B",
        "I0022 reaches no directory page of its own",
        not any(
            re.match(r"^dna(_\d+)?\.html$", site.relative(target))
            for target in (
                resolve_target(site.root, path, link.get("href"))
                for link in links
            )
            if target is not None
        ),
        "the DNA card reaches a directory page of its own",
    )


def check_dna_directory(site, verdict):
    """
    States the DNA directory of the fixture: one page per tagged kit in
    the alphabetical order of the kits, the chips of the page row opening
    every page, one card of closeness-sorted matches on each page, and no
    page ordered by name, lineage card, or lineage badge.
    """
    verdict.record(
        "G",
        "dna_name.html is absent",
        not os.path.isfile(os.path.join(site.root, "dna_name.html")),
        "the directory still states dna_name.html",
    )
    pages = [entry[0] for entry in DNA_PAGES]
    fragmented = []
    for fname, kit, matches in DNA_PAGES:
        if _check_dna_directory_page(
            site, verdict, fname, kit, matches, pages
        ):
            fragmented.append(fname)
    verdict.record(
        "G",
        "the directory withholds the fragmented match",
        not fragmented,
        "%s states Beatrice Brooks" % ", ".join(fragmented),
    )
    _check_dna_kit_sharers(site, verdict)
    _check_dna_person_cards(site, verdict)
    _check_dna_speculative(site, verdict)


def _check_dna_kit_sharers(site, verdict):
    """
    States the kit model of the site: only the tagged records state a kit
    and one directory page each, while a record that only matches a kit
    states no page of its own and reaches no directory page from the DNA
    card of its page.
    """
    expected = sorted(entry[0] for entry in DNA_PAGES)
    found = sorted(
        path
        for path in (site.relative(item) for item in site.pages)
        if re.match(r"^dna(_\d+)?\.html$", path)
    )
    verdict.record(
        "G",
        "the directory states one page per tagged kit",
        found == expected,
        "the directory states %s" % (", ".join(found) or "no page"),
    )
    for parts in (
        ("Tariq", "Al-Mansoor"),
        ("Claire", "Taylor"),
        ("Clara", "Bennett"),
    ):
        name = " ".join(parts)
        path = site.find_person_page(parts)
        if path is None:
            verdict.record(
                "G",
                "page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        tree = site.tree(path)
        rosters = find_all(tree, class_name="crisp-dna-roster")
        links = [
            link for roster in rosters for link in find_all(roster, tag="a")
        ]
        directory = [
            link.get("href")
            for link in links
            if re.match(
                r"^dna(_\d+)?\.html$",
                os.path.basename(
                    resolve_target(site.root, path, link.get("href")) or ""
                ),
            )
        ]
        verdict.record(
            "G",
            "%s states no kit of its own" % name,
            bool(rosters) and not directory,
            "the DNA card states %s"
            % (
                " ".join(text_of(roster) for roster in rosters)[:160]
                or "no card"
            ),
        )
    alex_path = site.find_person_page(
        ("Alexander", "Sebastian", "Müller"), "I0007"
    )
    if alex_path is not None:
        state = text_of(site.tree(alex_path))
        verdict.record(
            "G",
            "I0007 shares no DNA match with Claire Taylor",
            "Claire Taylor" not in state,
            "the DNA cards state Claire Taylor",
        )
    claire_path = site.find_person_page(("Claire", "Taylor"), "I0036")
    if claire_path is not None:
        tree = site.tree(claire_path)
        rosters = find_all(tree, class_name="crisp-dna-roster")
        state = " ".join(text_of(roster) for roster in rosters)
        verdict.record(
            "G",
            "I0036 states the maternal match of Sophie Müller",
            "Sophie Müller" in state and "64 cM" in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        roster = find_first(tree, class_name="crisp-associations")
        assoc_text = text_of(roster) if roster is not None else ""
        verdict.record(
            "G",
            "I0036 states no DNA association row",
            "cM" not in assoc_text and "Ragnar" not in assoc_text,
            "the association roster states %s" % assoc_text[:160],
        )


def _dna_kit_note(fname=None, gramps_id=None):
    """
    Returns the DNA Note provenance text of one kit, or an empty string
    where the fixture states no note for it.
    """
    for entry in DNA_KIT_NOTES:
        kit_id = entry[1]
        page = entry[2]
        note = entry[3]
        if fname is not None and page == fname:
            return note
        if gramps_id is not None and kit_id == gramps_id:
            return note
    return ""


def _check_dna_person_cards(site, verdict):
    """
    States that a kit sharer states the card of its own kit alone, so no
    second card repeats the kits that match the record: the kit of
    Alexander Sebastian Müller states his five matches, the kit of
    Hanako Satō states her two matches, and the kit of Sophie Müller
    states her three matches. The DNA card of a kit states the DNA Note
    of the record, while the general Attributes card states no line of
    it.
    """
    for parts, gramps_id, name, count, needles in (
        (
            ("Alexander", "Sebastian", "Müller"),
            "I0007",
            "Alexander Sebastian Müller",
            "(5)",
            (
                "\u82b1\u5b50",
                "Tariq Al-Mansoor",
                "Daniel Carter",
                "Clara Bennett",
                "Lucas Hoffman",
            ),
        ),
        (
            ("\u82b1\u5b50",),
            "I0005",
            "Hanako Satō",
            "(2)",
            ("Alexander Sebastian Müller", "Clara Bennett"),
        ),
        (
            ("Sophie", "Müller"),
            "I0008",
            "Sophie Müller",
            "(3)",
            ("Tariq Al-Mansoor", "Clara Bennett", "Claire Taylor"),
        ),
    ):
        path = site.find_person_page(parts, gramps_id)
        if path is None:
            verdict.record(
                "G",
                "page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        tree = site.tree(path)
        cards = _dna_page_cards(tree)
        heads = [head for head, dummy_roster in cards]
        state = " ".join(roster for head, roster in cards)
        card_text = " ".join(
            text_of(card) for card in _dna_cards(tree)
        )
        note = _dna_kit_note(gramps_id=gramps_id)
        verdict.record(
            "G",
            "%s states one DNA card" % name,
            len(cards) == 1,
            "the page states %d DNA card(s)" % len(cards),
        )
        verdict.record(
            "G",
            "%s states the card of its own kit" % name,
            len(cards) == 1 and count in heads[0],
            "the DNA cards state %s" % "; ".join(heads)[:160],
        )
        verdict.record(
            "G",
            "%s states its own matches alone" % name,
            ordered_parts(state, needles),
            "the DNA card states %s" % state[:160],
        )
        verdict.record(
            "G",
            "%s states no match of another kit" % name,
            "2610 cM" not in state,
            "the DNA card states %s" % state[:160],
        )
        verdict.record(
            "G",
            "%s states the provenance note of its kit" % name,
            bool(note) and note in card_text,
            "the DNA card states %s"
            % (card_text[:160] or "no card"),
        )
        attrs = find_first(tree, class_name="crisp-attributes")
        attrs_text = text_of(attrs) if attrs is not None else ""
        verdict.record(
            "G",
            "%s states no DNA Note in its Attributes card" % name,
            "DNA Note" not in attrs_text and note not in attrs_text,
            "the Attributes card states %s"
            % (attrs_text[:160] or "no card"),
        )


def _check_dna_speculative(site, verdict):
    """
    States that no DNA roster of the site states a speculative
    relationship.
    """
    speculative = []
    for path in site.pages:
        for roster in find_all(
            site.tree(path), class_name="crisp-dna-roster"
        ):
            if "estimated" in text_of(roster).casefold():
                speculative.append(site.relative(path))
    verdict.record(
        "G",
        "no DNA roster states a speculative relationship",
        not speculative,
        ", ".join(sorted(set(speculative))[:4]),
    )


def _dna_page_cards(tree):
    """
    Returns the head and the roster text of every DNA card of a page.
    """
    cards = []
    for section in find_all(
        tree, tag="section", class_name="crisp-section"
    ):
        roster = find_first(section, class_name="crisp-dna-roster")
        if roster is None:
            continue
        head = find_first(section, class_name="crisp-section-head")
        cards.append(
            (
                text_of(head) if head is not None else "",
                text_of(roster),
            )
        )
    return cards


def _check_dna_page_row(tree, verdict, fname, pages):
    """
    States the chips of the page row of one DNA page.
    """
    chips = find_all(tree, class_name="crisp-tool-chip")
    hrefs = [(chip.get("href") or "").strip() for chip in chips]
    labels = [text_of(chip) for chip in chips]
    verdict.record(
        "G",
        "%s states one chip per tested kit" % fname,
        len(chips) == len(DNA_PAGES),
        "the page row states %d chip(s)" % len(chips),
    )
    verdict.record(
        "G",
        "%s orders the chips by the name of the kit" % fname,
        hrefs == pages,
        "the page row opens %s" % ", ".join(hrefs),
    )
    verdict.record(
        "G",
        "%s labels the chip of every kit" % fname,
        len(labels) == len(DNA_PAGES)
        and all(
            needle in label
            for needle, label in zip(
                [entry[1] for entry in DNA_PAGES], labels, strict=True
            )
        ),
        "the page row states %s" % ", ".join(labels),
    )


def _check_dna_page_card(tree, verdict, fname, kit, cards):
    """
    States the single card of a tested kit and the note of its order,
    and returns the head and the roster text of that card.
    """
    verdict.record(
        "G",
        "%s states one card of one tested kit" % fname,
        len(cards) == 1,
        "the page states %d DNA card(s)" % len(cards),
    )
    head_text, roster_text = cards[0] if cards else ("", "")
    verdict.record(
        "G",
        "%s states the card of the kit" % fname,
        kit in head_text,
        "the card head states %s" % head_text[:160],
    )
    note = find_first(tree, class_name="crisp-section-subtitle")
    note_text = text_of(note) if note is not None else head_text
    verdict.record(
        "G",
        "%s states the order of the roster" % fname,
        "Closest matches first" in note_text,
        "the page states %s" % (note_text[:160] or "no note"),
    )
    if fname == "dna.html":
        verdict.record(
            "G",
            "dna.html states the thresholds of the report",
            EXPECTED_DNA_THRESHOLDS in note_text,
            "the note states %s" % (note_text[:160] or "no note"),
        )
    return head_text, roster_text


def _check_dna_page_roster(
    tree, verdict, fname, matches, roster_text, head_text, text
):
    """
    States the tags, the matches, and the omissions of the card of one
    DNA page, and returns True when the page states the fragmented match
    that the directory withholds.
    """
    roster = find_first(tree, class_name="crisp-dna-roster")
    pills = (
        find_all(roster, class_name="crisp-meta-chip")
        if roster is not None
        else []
    )
    pill_texts = [text_of(pill) for pill in pills]
    if fname == "dna.html":
        tags_ok = "Unknown Connection" in pill_texts
    elif fname == "dna_03.html":
        tags_ok = "Featured" in pill_texts
    else:
        tags_ok = not pills
    verdict.record(
        "G",
        "%s states the tag of a matched record" % fname,
        tags_ok,
        "the roster states %s"
        % (", ".join(pill_texts) or "no tag pill"),
    )
    verdict.record(
        "G",
        "%s states no unplaced tag on a match" % fname,
        all("Unplaced DNA match" not in name for name in pill_texts),
        "the roster states %s"
        % (", ".join(pill_texts) or "no tag pill"),
    )
    verdict.record(
        "G",
        "%s states every match of the kit" % fname,
        all(name in roster_text for name in matches),
        "the card states %s" % roster_text[:160],
    )
    verdict.record(
        "G",
        "%s orders the matches by closeness" % fname,
        ordered_parts(roster_text, matches),
        "the card states %s" % roster_text[:160],
    )
    verdict.record(
        "G",
        "%s states no lineage heading" % fname,
        not any(label in head_text for label in DNA_LINEAGE_LABELS),
        "the card head states %s" % head_text[:160],
    )
    verdict.record(
        "G",
        "%s states no lineage badge" % fname,
        find_first(tree, class_name="crisp-lineage-badge") is None,
        "the page states the crisp-lineage-badge class",
    )
    verdict.record(
        "G",
        "%s withholds the match below the threshold" % fname,
        "Arthur Bennett" not in text,
        "the page states Arthur Bennett",
    )
    notes = find_all(tree, class_name="crisp-note")
    verdict.record(
        "G",
        "%s states its matches as an index" % fname,
        not notes,
        "the page states %d note card(s)" % len(notes),
    )
    for name, metric, service in dict(DNA_FIGURES).get(fname, ()):
        if metric:
            verdict.record(
                "G",
                "%s states the figures of %s" % (fname, name),
                metric in roster_text,
                "the card states %s" % roster_text[:200],
            )
        verdict.record(
            "G",
            "%s states the service of %s" % (fname, name),
            service in roster_text,
            "the card states %s" % roster_text[:200],
        )
    return "Beatrice Brooks" in text


def _check_dna_directory_page(site, verdict, fname, kit, matches, pages):
    """
    States one page of the DNA directory and returns True when the page
    states the fragmented match that the directory withholds.
    """
    path = os.path.join(site.root, fname)
    if not verdict.record(
        "G",
        "%s exists" % fname,
        os.path.isfile(path),
        "no file %s beneath the site root" % fname,
    ):
        return False
    tree = site.tree(path)
    _check_dna_page_row(tree, verdict, fname, pages)
    head_text, roster_text = _check_dna_page_card(
        tree, verdict, fname, kit, _dna_page_cards(tree)
    )
    expected_note = _dna_kit_note(fname=fname)
    if expected_note:
        card_text = " ".join(
            text_of(card) for card in _dna_cards(tree)
        )
        verdict.record(
            "G",
            "%s states the provenance note of the kit" % fname,
            expected_note in card_text,
            "the DNA card states %s"
            % (card_text[:160] or "no card"),
        )
    return _check_dna_page_roster(
        tree,
        verdict,
        fname,
        matches,
        roster_text,
        head_text,
        text_of(tree),
    )


def check_dna_notes(site, verdict):
    """
    States that the notes of the fixture that state DNA evidence stay
    on the page of the record that states them: the page of a tagged
    kit, the page of the record that a kit matches, and the page of the
    record that states the research of the search each state their own
    note. The directory of the site states its rows as an index, so the
    note reaches the site through these pages alone.
    """
    for parts, needle in DNA_NOTES:
        name = " ".join(parts)
        path = site.find_person_page(parts)
        if path is None:
            verdict.record(
                "G",
                "page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        tree = site.tree(path)
        state = text_of(tree)
        verdict.record(
            "G",
            "%s states the note of its DNA match" % name,
            needle in state,
            "the page states %s" % state[:160],
        )


def family_heading_link(section, label):
    """Returns the standalone family link of one embedded card heading."""
    if section is None:
        return None
    for heading in find_all(section, tag=("h3", "h4")):
        if text_of(heading).strip() == label:
            return find_first(heading, tag="a")
    return None


def check_families(site, verdict):
    """
    States the family pages of the fixture: the cousin marriage with its
    sealing ordinance and its marriage, and the two unions of living
    partners that stand in the full run of the site.
    """
    pages = {}
    for family_id, partners in FAMILY_UNIONS:
        path = site.find_family_page(partners)
        pages[family_id] = path
        verdict.record(
            "C",
            "page of %s resolved" % family_id,
            path is not None,
            "no roster row states both %s" % " and ".join(partners),
        )
    path = pages.get("F0005")
    if path is not None:
        tree = site.tree(path)
        headings = [
            text_of(heading).strip() for heading in find_all(tree, tag="h2")
        ]
        heading = headings[0] if headings else ""
        verdict.record(
            "C",
            "F0005 states the names of its partners in its heading",
            "Alexander" in heading
            and "Zofia" in heading
            and not heading.startswith("Family of "),
            "the page heading states %s" % (heading or "no heading"),
        )
        ordinance = find_first(tree, element_id="LDSOrdinance")
        state = text_of(ordinance) if ordinance is not None else ""
        verdict.record(
            "C",
            "F0005 states the sealing ordinance",
            "Sealed to Spouse" in state,
            "the ordinance section states %s" % state[:120],
        )
        verdict.record(
            "C",
            "F0005 states the marriage of the cousins",
            "1988" in text_of(tree),
            "the page states no marriage in 1988",
        )
    path = pages.get("F0013")
    if path is not None:
        state = text_of(site.tree(path))
        verdict.record(
            "C",
            "F0013 states the living same-sex marriage",
            "2015" in state and "London" in state,
            "the page states no marriage of 2015 in London",
        )
    path = pages.get("F0011")
    if path is not None:
        tree = site.tree(path)
        state = text_of(tree)
        tag = find_first(tree, class_name="crisp-union-tag")
        verdict.record(
            "C",
            "F0011 states the Civil Union badge",
            tag is not None and text_of(tag).strip() == "Civil Union",
            "the family page states no Civil Union badge",
        )
        verdict.record(
            "C",
            "F0011 states its Oxford home and no marriage year",
            "Oxford" in state and "1999" not in state,
            "the page states %s" % state[:180],
        )

    ragnar_path = site.find_person_page(("Ragnar", "Olsen"), "I0034")
    verdict.record(
        "C",
        "I0034 states the biological-only union",
        ragnar_path is not None,
        "no page states Ragnar Olsen",
    )
    if ragnar_path is not None:
        tree = site.tree(ragnar_path)
        section = section_card(tree, "Family")
        state = text_of(section) if section is not None else ""
        link = family_heading_link(section, "Family")
        target = (
            resolve_target(site.root, ragnar_path, link.get("href"))
            if link is not None
            else None
        )
        verdict.record(
            "C",
            "I0034 labels the other parent",
            "Other parent:" in state,
            "the family card states %s" % state[:180],
        )
        verdict.record(
            "C",
            "the single family heading links to F0014",
            target is not None and target == pages.get("F0014"),
            "the heading states no link to the standalone family",
        )
        trees = find_all(tree, class_name="lean-tree")
        verdict.record(
            "C",
            "the descendant tree states the none prefix",
            any("none." in text_of(item) for item in trees),
            "no tree states the custom None prefix",
        )
        notes = (
            find_all(section, class_name="crisp-note")
            if section is not None
            else []
        )
        verdict.record(
            "C",
            "the family note uses the common article surface",
            bool(notes)
            and "DNA testing identified Ragnar Olsen" in state,
            "the family card states no DNA research note",
        )
        verdict.record(
            "C",
            "I0034 states no DNA card",
            not find_all(tree, class_name="crisp-dna-roster"),
            "the page states a DNA card",
        )

    path = pages.get("F0014")
    if path is not None:
        tree = site.tree(path)
        tag = find_first(tree, class_name="crisp-union-tag")
        verdict.record(
            "C",
            "F0014 states the None badge",
            tag is not None and text_of(tag).strip() == "None",
            "the family page states no None relationship badge",
        )
        verdict.record(
            "C",
            "F0014 states its family note",
            "DNA testing identified Ragnar Olsen" in text_of(tree),
            "the family page states no DNA research note",
        )

    alex_path = site.find_person_page(
        ("Alexander", "Sebastian", "Müller"), "I0007"
    )
    if alex_path is not None:
        tree = site.tree(alex_path)
        section = section_card(tree, "Families")
        state = text_of(section) if section is not None else ""
        verdict.record(
            "C",
            "embedded cards state Spouse and Partner roles",
            "Spouse:" in state and "Partner:" in state,
            "the family cards state %s" % state[:180],
        )
        first = family_heading_link(section, "Family 1")
        second = family_heading_link(section, "Family 2")
        verdict.record(
            "C",
            "multi-union headings link to standalone families",
            first is not None and second is not None,
            "a numbered family heading states no link",
        )
        if second is not None:
            target = resolve_target(
                site.root, alex_path, second.get("href")
            )
            tag = find_first(site.tree(target), class_name="crisp-union-tag")
            verdict.record(
                "C",
                "F0006 states the Partner badge",
                tag is not None and text_of(tag).strip() == "Partner",
                "the custom union states no Partner badge",
            )

    johann_path = site.find_person_page(
        ("Johann", "Wolfgang", "Müller"), "I0003"
    )
    if johann_path is not None:
        tree = site.tree(johann_path)
        section = section_card(tree, "Families")
        state = text_of(section) if section is not None else ""
        verdict.record(
            "C",
            "the unmarried card states its partner role",
            "Unmarried:" in state,
            "the family cards state %s" % state[:180],
        )
        link = family_heading_link(section, "Family 2")
        if link is not None:
            target = resolve_target(
                site.root, johann_path, link.get("href")
            )
            tag = find_first(site.tree(target), class_name="crisp-union-tag")
            verdict.record(
                "C",
                "F0003 states the Unmarried badge",
                tag is not None and text_of(tag).strip() == "Unmarried",
                "the union states no Unmarried badge",
            )

    married_path = site.find_person_page(("Łukasz", "Żółć"), "I0010")
    if married_path is not None:
        tree = site.tree(married_path)
        section = section_card(tree, "Family")
        state = text_of(section) if section is not None else ""
        verdict.record(
            "C",
            "the married card states its partner role",
            "Spouse:" in state
            and "1955" in state
            and "1975" in state,
            "the family card states %s" % state[:180],
        )

    _check_victoria_ancestry(site, verdict)


def _check_victoria_ancestry(site, verdict):
    """
    States the cousinship of Victoria Taylor and Johann Wolfgang Müller:
    Thomas Taylor and Gertrud Müller are the parents of Victoria, Gertrud
    and Hans Jürgen Müller are the children of Paul and Margarete
    Müller, and Johann is the son of Hans Jürgen. Ragnar Olsen and
    Thomas Taylor state no parents, so the Norwegian family of Ragnar
    stays out of the tree.
    """
    for parts, gramps_id in (
        (("Ragnar", "Olsen"), "I0034"),
        (("Thomas", "Taylor"), "I0045"),
    ):
        name = " ".join(parts)
        path = site.find_person_page(parts, gramps_id)
        if path is None:
            verdict.record(
                "C",
                "page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        section = section_card(site.tree(path), "Parents")
        verdict.record(
            "C",
            "%s states no parents" % name,
            section is None,
            "the parents card states %s"
            % (text_of(section)[:180] if section is not None else "no card"),
        )
    chain = (
        (("Victoria", "Taylor"), "I0035", ("Thomas", "Gertrud")),
        (("Gertrud", "Müller"), "I0044", ("Paul", "Margarete")),
        (("Hans Jürgen", "Müller"), "I0001", ("Paul", "Margarete")),
        (
            ("Johann Wolfgang", "Müller"),
            "I0003",
            ("Hans Jürgen", "Élodie-Marie"),
        ),
    )
    for parts, gramps_id, expected in chain:
        name = " ".join(parts)
        path = site.find_person_page(parts, gramps_id)
        if path is None:
            verdict.record(
                "C",
                "page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        section = section_card(site.tree(path), "Parents")
        state = text_of(section) if section is not None else ""
        verdict.record(
            "C",
            "%s states its parents" % name,
            all(part in state for part in expected),
            "the parents card states %s" % (state[:180] or "no card"),
        )


def check_note_surfaces(site, verdict):
    """States the common note surface and its event and DNA spacing."""
    path = os.path.join(site.root, "css", "crisp.css")
    css = site.raw(path)
    required = (
        ".content .crisp-note:last-child {",
        "padding: 12px 16px;",
        "margin: 0 0 12px 0;",
        ".content .crisp-event-notes {\n    margin: 8px 0 0 0;\n}",
        ".content .crisp-dna-roster .crisp-note + .crisp-note {",
    )
    for needle in required:
        verdict.record(
            "A",
            "the stylesheet states %s" % needle.splitlines()[0],
            needle in css,
            "the note surface omits the required declaration",
        )
    forbidden = (
        ".content .crisp-section-body .crisp-note {",
        ".content .crisp-section-body > .crisp-note,",
        ".content .crisp-event-card .crisp-note {",
    )
    for needle in forbidden:
        verdict.record(
            "A",
            "the stylesheet omits %s" % needle,
            needle not in css,
            "a nested note reset overrides the common note surface",
        )


def surname_index_page(site):
    """
    Returns the page of the surname directory of a site: surnames.html
    when the report writes it, otherwise the entry page that states the
    letter cards of the surnames, and otherwise the individuals
    directory that states the surname of every record. A site without a
    home page or an introduction page states its surname directory as
    index.html, so the page is resolved from its markup rather than from
    its name alone.
    """
    direct = os.path.join(site.root, "surnames.html")
    if os.path.isfile(direct):
        return direct
    try:
        names = sorted(os.listdir(site.root))
    except OSError:
        names = []
    candidates = []
    for name in names:
        if not name.lower().endswith(PAGE_SUFFIXES):
            continue
        candidates.append(os.path.join(site.root, name))
    for path in candidates:
        text = site.raw(path)
        if "crisp-letter-card" in text and 'id="surnames"' in text:
            return path
    individuals = os.path.join(site.root, "individuals.html")
    if os.path.isfile(individuals):
        return individuals
    return None


def surname_buckets(site):
    """
    Returns the letter cards of the surname directory as a list of the
    title of each card and the element of the card. The caller reads the
    text of a card, and follows the link of a row through the element.
    """
    path = surname_index_page(site)
    if path is None:
        return []
    buckets = []
    for card in find_all(
        site.tree(path), class_name="crisp-letter-card"
    ):
        title = find_first(card, class_name="crisp-card-title")
        buckets.append(
            (
                text_of(title) if title is not None else "",
                card,
            )
        )
    return buckets


def place_row_links(site, needle):
    """
    Returns every place page whose directory row states a needle, in the
    order of the directory. Two records that share a name resolve to the
    pages of both records rather than to the first row alone.
    """
    path = os.path.join(site.root, "places.html")
    if not os.path.isfile(path):
        return []
    links = []
    seen = set()
    for row in find_all(site.tree(path), tag="li"):
        if needle not in text_of(row):
            continue
        for link in find_all(row, tag="a"):
            target = resolve_target(site.root, path, link.get("href"))
            if target is None or target in seen:
                continue
            if os.sep + "plc" + os.sep not in target:
                continue
            if not os.path.isfile(target):
                continue
            seen.add(target)
            links.append((text_of(link), target))
    return links


def place_row_link(site, needle):
    """
    Returns the page of the place whose directory row states a needle, or
    None when no row states it. The link of a row opens the page of the
    place that the row names, so the page resolves from the directory
    rather than from an identifier that an export may renumber.
    """
    path = os.path.join(site.root, "places.html")
    if not os.path.isfile(path):
        return None
    rows = find_all(site.tree(path), tag="li")
    exact = [
        row
        for row in rows
        if text_of(row).startswith(needle + " ")
    ]
    candidates = exact or [
        row for row in rows if needle in text_of(row)
    ]
    for row in candidates:
        for link in find_all(row, tag="a"):
            target = resolve_target(site.root, path, link.get("href"))
            if target is None:
                continue
            if os.sep + "plc" + os.sep not in target:
                continue
            if os.path.isfile(target):
                return target
    return None


def check_places(site, verdict):
    """
    States the place directory of the fixture and the ledger of a place
    page: one regional shelf holds the places of a country, a row states
    the local name, the timescale, the count, and the tags of its record,
    the summary of a place states its active span and no hierarchy row
    that its breadcrumb already states, and the events of a place read as
    one compact ledger grouped by type, one line per event, with no
    reference that the ledger already holds.
    """
    path = os.path.join(site.root, "places.html")
    if os.path.isfile(path):
        tree = site.tree(path)
    else:
        tree = Element("#document", {})
    state = text_of(tree)
    _check_places_directory_rows(tree, state, verdict)
    _check_places_directory_shelves(tree, verdict)
    _check_paddington_place(site, verdict)
    gdansk_state = _check_historical_gdansk(site, verdict)
    _check_place_edge_cases(site, verdict)
    verdict.record(
        "D",
        "the place ledger states both sides of a spanning event",
        "(recorded as Danzig, West Prussia, Germany until 1945; "
        "Gdańsk, Pomeranian Voivodeship, Poland from 1946)" in gdansk_state,
        "the place ledger states no span of its own",
    )
    london = place_row_link(site, "London")
    london_state = text_of(site.tree(london)) if london else ""
    verdict.record(
        "D",
        "the places of a city state their heading",
        "Places in London" in london_state,
        "the page states no heading of its enclosed places",
    )


def _check_places_directory_rows(tree, state, verdict):
    """
    States the regional shelves of the place directory, the timescale
    and the count of a row, and the boundaries of a building.
    """
    verdict.record(
        "D",
        "places.html states a regional shelf",
        bool(find_all(tree, tag="h3", class_name="crisp-place-region")),
        "no h3.crisp-place-region stands in the place directory",
    )
    verdict.record(
        "D",
        "places.html states no city heading",
        not find_all(tree, tag="h6", class_name="crisp-place-city"),
        "a city heading stands beneath the regional shelf",
    )
    for card, shelf, needle in (
        ("Canada", "Québec", "Rue Saint-Denis, Montréal"),
        ("Germany", "West Prussia", "Danzig"),
        ("Poland", "Pomeranian Voivodeship", "Gdańsk"),
        ("Austria-Hungary", "Austrian Silesia", "Cieszyn"),
        ("Poland", "Silesia", "Cieszyn"),
        ("Czechoslovakia", "Silesia", "Český Těšín"),
        (
            "United Kingdom",
            "England",
            "14 Church Lane, Avonham",
        ),
        (
            "United Kingdom",
            "England",
            "137 Mill Lane, Avonham",
        ),
        ("Other / Unassigned", "", "Neudorf"),
        (
            "United Kingdom",
            "England",
            "14 Paddington Street, Marylebone, London",
        ),
        (
            "United Kingdom",
            "England",
            "38 Devonshire Street, Marylebone, London",
        ),
        (
            "United Kingdom",
            "England",
            "14 Queen\u2019s Gate, South Kensington, London",
        ),
        ("United Kingdom", "England", "London"),
        ("United Kingdom", "Oxfordshire", "18 Walton Street, Oxford"),
    ):
        verdict.record(
            "D",
            "places.html states %s beneath %s" % (needle, shelf),
            card in state and shelf in state and needle in state,
            "the directory states no %s in the card of %s" % (needle, card),
        )
    for needle, span, count in (
        ("Rue Saint-Denis, Montréal", "1965-1995", "2 events"),
        (
            "14 Paddington Street, Marylebone, London",
            "1905-1938",
            "3 events",
        ),
        (
            "38 Devonshire Street, Marylebone, London",
            "1935-1952",
            "1 event",
        ),
        (
            "14 Queen\u2019s Gate, South Kensington, London",
            "1962-1985",
            "1 event",
        ),
        ("18 Walton Street, Oxford", "1984-1998", "1 event"),
    ):
        verdict.record(
            "D",
            "%s states its timescale and count" % needle,
            needle in state and span in state and count in state,
            "the row states no %s and no %s" % (span, count),
        )
    verdict.record(
        "D",
        "the directory states no Greater London hierarchy",
        "Greater London" not in state,
        "the directory still states Greater London",
    )
    row_states = [
        text_of(row)
        for row in find_all(tree, tag="li", class_name="crisp-place-row")
    ]
    danzig_rows = [
        text for text in row_states if text.startswith("Danzig ")
    ]
    gdansk_rows = [
        text for text in row_states if text.startswith("Gdańsk ")
    ]
    verdict.record(
        "D",
        "the German era of the historical place states its own row",
        bool(danzig_rows)
        and "1922-1946" in danzig_rows[0]
        and "2 events" in danzig_rows[0]
        and "(after 1945:" not in danzig_rows[0],
        "the German era states %s"
        % (danzig_rows[0] if danzig_rows else "no row"),
    )
    verdict.record(
        "D",
        "the Polish era of the historical place states its own row",
        bool(gdansk_rows)
        and "1952" in gdansk_rows[0]
        and "2 events" in gdansk_rows[0]
        and "(before 1945:" not in gdansk_rows[0],
        "the Polish era states %s"
        % (gdansk_rows[0] if gdansk_rows else "no row"),
    )
    verdict.record(
        "D",
        "a place row states the tag of its record",
        "14 Paddington Street, Marylebone, London" in state
        and "Census" in state,
        "the row of the tagged building states no tag",
    )
    container_labels = (
        "Canada",
        "England",
        "Germany",
        "Greater London",
        "Marylebone",
        "Oxfordshire",
        "Poland",
        "Pomeranian Voivodeship",
        "Québec",
        "South Kensington",
        "United Kingdom",
        "West Prussia",
    )
    row_labels = []
    for row in find_all(tree, tag="li", class_name="crisp-place-row"):
        for link in find_all(row, tag="a"):
            row_labels.append(text_of(link))
    offenders = [
        label for label in container_labels if label in row_labels
    ]
    verdict.record(
        "D",
        "no zero-event container states a directory row",
        not offenders,
        "the directory states a row for %s" % ", ".join(offenders),
    )


def _check_places_directory_shelves(tree, verdict):
    """
    States that every regional shelf of the place directory states its
    span and its count.
    """
    shelves = find_all(tree, tag="h3", class_name="crisp-place-region")
    unmeasured = []
    for shelf in shelves:
        shelf_state = text_of(shelf)
        if not re.search(r"\d{4}(?:-\d{4})?", shelf_state):
            unmeasured.append(shelf_state)
        elif not re.search(r"\d+ events?\b", shelf_state):
            unmeasured.append(shelf_state)
    verdict.record(
        "D",
        "every regional shelf states its span and count",
        bool(shelves) and not unmeasured,
        "a shelf states %s"
        % (unmeasured[0] if unmeasured else "no figure"),
    )
def _check_paddington_place(site, verdict):
    """
    States the summary, the postcode, and the event ledger of the page
    of a Paddington building.
    """
    page = place_row_link(
        site, "14 Paddington Street, Marylebone, London"
    )
    verdict.record(
        "D",
        "page of 14 Paddington Street resolved",
        page is not None,
        "no row of places.html links the building",
    )
    if page is None:
        return
    tree = site.tree(page)
    summary = find_first(tree, element_id="summaryarea")
    summary_state = text_of(summary) if summary is not None else ""
    verdict.record(
        "D",
        "the summary of a place states its active span",
        "Active span" in summary_state and "1905-1938" in summary_state,
        "the summary states %s" % summary_state[:160],
    )
    verdict.record(
        "D",
        "the summary states no hierarchy row of the trail",
        summary is not None
        and "Locality" not in summary_state
        and "City" not in summary_state,
        "the summary repeats the hierarchy of the trail",
    )
    verdict.record(
        "D",
        "the summary of a place states no type row",
        summary is not None and "Type" not in summary_state,
        "the summary still states the type of the place",
    )
    verdict.record(
        "D",
        "the summary states the postcode of a British place",
        "Postcode" in summary_state and "W1U 5QN" in summary_state,
        "the summary states %s" % summary_state[:160],
    )
    events = find_first(tree, element_id="events")
    event_state = text_of(events) if events is not None else ""
    verdict.record(
        "D",
        "the events of a place state one compact ledger",
        events is not None
        and bool(
            find_all(events, tag="ul", class_name="crisp-place-event-list")
        )
        and bool(
            find_all(events, tag="li", class_name="crisp-place-event-row")
        ),
        "the place states no list of event rows",
    )
    verdict.record(
        "D",
        "the events of a place group by type",
        bool(
            find_all(events, tag="h4", class_name="crisp-place-event-group")
        )
        if events is not None
        else False,
        "the place states no heading of an event group",
    )
    verdict.record(
        "D",
        "the events of a place state no event card",
        events is not None
        and not find_all(events, tag="li", class_name="crisp-event-card"),
        "an event card stands on the page of a place",
    )
    verdict.record(
        "D",
        "the ledger states a participant and the lifespan",
        "Clara Schmidt" in event_state
        and "(1905 - 1980)" in event_state,
        "the ledger states %s" % event_state[:160],
    )
    verdict.record(
        "D",
        "the references of a place hold no event of its ledger",
        find_first(tree, element_id="references") is None,
        "the page repeats a reference that the ledger already holds",
    )
def _check_historical_gdansk(site, verdict):
    """
    States the dated names, the note, the breadcrumb, and the events of
    the historical place, and returns the text of its page.
    """
    gdansk = place_row_link(site, "Gdańsk")
    verdict.record(
        "D",
        "page of Gdańsk resolved",
        gdansk is not None,
        "no row of places.html links the historical place",
    )
    if gdansk is None:
        return ""
    gdansk_state = text_of(site.tree(gdansk))
    verdict.record(
        "D",
        "the historical place states its dated alternative name",
        "Danzig" in gdansk_state
        and "German" in gdansk_state
        and "1793" in gdansk_state
        and "1945" in gdansk_state,
        "the page states no dated alternative name",
    )
    verdict.record(
        "D",
        "the historical place states the dated name of its own era",
        "Gdańsk, Pomeranian Voivodeship, Poland" in gdansk_state,
        "the heading states no primary name of the place",
    )
    verdict.record(
        "D",
        "the historical place states its note",
        "Danzig, known as Gdańsk after 1945." in gdansk_state,
        "the page states no note of the historical place",
    )
    verdict.record(
        "D",
        "the German era event states its recorded name",
        "(recorded as Danzig, West Prussia, Germany)" in gdansk_state,
        "the event states no era of its own",
    )
    gdansk_heading = find_first(site.tree(gdansk), tag="h2")
    verdict.record(
        "D",
        "the page of the historical place opens under its modern name",
        gdansk_heading is not None
        and text_of(gdansk_heading)
        == "Gdańsk, Pomeranian Voivodeship, Poland",
        "the heading states %s"
        % (text_of(gdansk_heading) if gdansk_heading is not None else "no"),
    )
    gdansk_navs = find_all(
        site.tree(gdansk), tag="nav", class_name="crisp-breadcrumb"
    )
    gdansk_trails = " ".join(text_of(nav) for nav in gdansk_navs)
    verdict.record(
        "D",
        "the current place states one current enclosing trail",
        len(gdansk_navs) == 1
        and "Poland" in gdansk_trails
        and "Pomeranian Voivodeship" in gdansk_trails
        and "Germany" not in gdansk_trails
        and "West Prussia" not in gdansk_trails,
        "the page states %s" % (gdansk_trails or "no trail"),
    )

    hans_path = site.find_person_page(("Hans", "Müller"))
    hans_state = text_of(site.tree(hans_path)) if hans_path else ""
    verdict.record(
        "D",
        "a dated event states the name of its own year",
        "1922, Danzig, West Prussia, Germany" in hans_state,
        "the 1922 event states no German era name",
    )
    verdict.record(
        "D",
        "an event spanning a dated change states both names",
        "Danzig, West Prussia, Germany until 1945; "
        "Gdańsk, Pomeranian Voivodeship, Poland from 1946" in hans_state,
        "the spanning event states no name for each end of its span",
    )
    return gdansk_state


def _check_place_edge_cases(site, verdict):
    """
    States the place cases of a divided city, two adjoining homes, two
    churches of one name, an uncertain manifest, and the warning log of
    an undated place choice.
    """
    _check_divided_city(site, verdict)
    _check_parish_homes(site, verdict)
    _check_same_name_churches(site, verdict)
    _check_uncertain_place(site, verdict)
    _check_place_warning_log(site, verdict)


def _check_divided_city(site, verdict):
    """
    States the page of each side of the divided city.
    """
    cieszyn_pages = place_row_links(site, "Cieszyn")
    cieszyn_state = (
        text_of(site.tree(cieszyn_pages[0][1])) if cieszyn_pages else ""
    )
    verdict.record(
        "D",
        "the divided city states its modern and historical contexts",
        len(cieszyn_pages) == 1
        and "Cieszyn, Silesia, Poland" in cieszyn_state
        and "recorded as Cieszyn, Austrian Silesia, Austria-Hungary"
        in cieszyn_state,
        "the Cieszyn page states no modern and historical context",
    )
    cesky_pages = place_row_links(site, "Český Těšín")
    cesky_state = (
        text_of(site.tree(cesky_pages[0][1])) if cesky_pages else ""
    )
    verdict.record(
        "D",
        "the other side of the divided city states its modern country",
        "Český Těšín, Silesia, Czechia" in cesky_state,
        "the page states no modern Czech jurisdiction",
    )
    verdict.record(
        "D",
        "the dated event keeps its Czechoslovak jurisdiction",
        "recorded as Český Těšín, Silesia, Czechoslovakia"
        in cesky_state,
        "the page states no Czechoslovak event context",
    )

def _check_parish_homes(site, verdict):
    """
    States the parish context of two adjoining homes and the breadcrumb
    of the second.
    """
    church_lane = place_row_link(site, "14 Church Lane")
    church_state = (
        text_of(site.tree(church_lane)) if church_lane else ""
    )
    mill_lane = place_row_link(site, "137 Mill Lane")
    mill_state = text_of(site.tree(mill_lane)) if mill_lane else ""
    verdict.record(
        "D",
        "two adjoining homes state both of their parish contexts",
        "St Aetherius Parish" in church_state
        and "Avonham" in church_state
        and "St Sebastian Parish" in mill_state
        and "Avonham" in mill_state,
        "a home states %s" % (church_state[:180] or "no context"),
    )
    mill_navs = find_all(
        site.tree(mill_lane), tag="nav", class_name="crisp-breadcrumb"
    ) if mill_lane else []
    mill_nav_state = " ".join(text_of(nav) for nav in mill_navs)
    verdict.record(
        "D",
        "the second context suppresses the shared hierarchy",
        "Avonham / 137 Mill Lane" in mill_nav_state
        and "Also in: St Sebastian Parish" in mill_nav_state
        and mill_nav_state.count("United Kingdom") == 1
        and mill_nav_state.count("137 Mill Lane") == 1,
        "the second context states %s" % mill_nav_state,
    )
    verdict.record(
        "D",
        "the adjoining homes state the boundary note",
        "parish boundary runs between them" in church_state
        and "parish boundary runs between them" in mill_state,
        "a home states no boundary note",
    )

def _check_same_name_churches(site, verdict):
    """
    States that two churches of one local name keep separate pages and
    one current enclosing trail.
    """
    church_pages = place_row_links(site, "Marienkirche")
    church_headings = {
        text_of(find_first(site.tree(path), tag="h2"))
        for dummy_label, path in church_pages
        if find_first(site.tree(path), tag="h2") is not None
    }
    verdict.record(
        "D",
        "two churches of one local name keep separate pages",
        "Marienkirche, Berlin, Germany" in church_headings
        and "Marienkirche, Gdańsk, Pomeranian Voivodeship, Poland"
        in church_headings,
        "the Marienkirche pages state %s" % sorted(church_headings),
    )
    church_clean = True
    for _dummy_label, path in church_pages:
        tree = site.tree(path)
        navs = find_all(
            tree, tag="nav", class_name="crisp-breadcrumb"
        )
        state = " ".join(text_of(nav) for nav in navs)
        if len(navs) != 1 or "West Prussia" in state:
            church_clean = False
    verdict.record(
        "D",
        "a same-name church states one current enclosing trail",
        church_clean,
        "a Marienkirche page states a historical current trail",
    )

def _check_uncertain_place(site, verdict):
    """
    States that an uncertain manifest place stays at the level of its
    source.
    """
    neudorf = place_row_link(site, "Neudorf")
    neudorf_state = text_of(site.tree(neudorf)) if neudorf else ""
    verdict.record(
        "D",
        "an uncertain manifest place stays at the level of its source",
        neudorf is not None
        and "Needs further research." in neudorf_state
        and "United Kingdom" not in neudorf_state
        and "Germany" not in neudorf_state,
        "the uncertain place states %s" % neudorf_state[:180],
    )
def _check_place_warning_log(site, verdict):
    """
    States that the report logs the undated place choice.
    """
    warning_path = os.path.join(site.root, "place-warnings.txt")
    warning_state = ""
    if os.path.isfile(warning_path):
        with open(warning_path, encoding="utf-8") as handle:
            warning_state = handle.read()
    verdict.record(
        "D",
        "the report logs the undated place choice",
        "Gdańsk, Pomeranian Voivodeship, Poland" in warning_state
        and "no date" in warning_state,
        "the place warning log states %s"
        % (warning_state[:180] or "no warning"),
    )


def check_lifespans(site, verdict):
    """
    States that the individual and surname directories and a family page
    state the birth and death years of a record rather than its full
    localized dates.
    """

    def root_pages(pattern):
        """Returns the root pages whose names match a pattern."""
        return [
            path
            for path in site.pages
            if os.path.dirname(path) == site.root
            and re.match(pattern, os.path.basename(path))
        ]

    individual_state = " ".join(
        site.raw(path)
        for path in root_pages(r"^individuals\d*\.html$")
    )
    verdict.record(
        "B",
        "the individual directory states year-only lifespans",
        "1960 - 2024" in individual_state,
        "no row states the years of the subject",
    )
    surname_state = " ".join(
        site.raw(path)
        for path in site.pages
        if os.sep + "srn" + os.sep in path
    )
    verdict.record(
        "B",
        "the surname pages state year-only lifespans",
        "1900 - 1970" in surname_state,
        "no row states the years of the earliest subject",
    )
    family = site.find_family_page(("Alexander", "Zofia"))
    family_state = text_of(site.tree(family)) if family else ""
    verdict.record(
        "C",
        "a family page states year-only lifespans",
        "1960 - 2024" in family_state,
        "the family page states no years of its partner",
    )
    clara = site.find_person_page(("Clara", "Schmidt"))
    summary = (
        find_first(site.tree(clara), element_id="summary")
        if clara
        else None
    )
    summary_state = text_of(summary) if summary is not None else ""
    verdict.record(
        "B",
        "the person summary states the birth label and the comma",
        "Birth" in summary_state
        and "13 Sep 1905, 14 Paddington Street" in summary_state
        and "Birth date" not in summary_state,
        "the summary states %s" % summary_state[:200],
    )
    verdict.record(
        "B",
        "the person summary states the death label",
        "Death" in summary_state and "Death date" not in summary_state,
        "the summary states %s" % summary_state[:200],
    )


def section_card(tree, label):
    """
    Returns the card of one section of a page: the section element whose
    banner states a label, or None when the page states no such card.
    """
    for section in find_all(tree, tag="section"):
        head = find_first(section, class_name="crisp-section-head")
        if head is None:
            continue
        heading = find_first(head, tag=("h2", "h3"))
        if heading is None:
            continue
        if text_of(heading).strip().startswith(label):
            return section
    return None


def cited_by_rows(tree):
    """
    Returns the record names that the Cited by roster of a source page
    states, in the order of the roster, and nothing when the page states
    no such card. The row of an association names the held record and the
    partner beside a `with`, so the roster resolves to the record alone.
    """
    section = section_card(tree, "Cited by")
    if section is None:
        return []
    names = []
    for item in find_all(section, tag="li"):
        link = find_first(item, tag="a")
        if link is None:
            continue
        if " with " in text_of(item):
            continue
        label = text_of(link).strip()
        if label:
            names.append(label)
    return names


def summary_states_cite(tree, element_id="summaryarea"):
    """
    Returns True when the summary card of a page states an inline
    citation marker.
    """
    summary = find_first(tree, element_id=element_id)
    if summary is None:
        return False
    return bool(find_all(summary, class_name="crisp-cite"))


def page_with_heading(site, folder, needle):
    """
    Returns the page of one folder of the site whose heading states a
    fragment of a title, or None when no page of the folder states it.
    The heading resolves a page on a run that leaves the identifiers of
    the records out of the site.
    """
    marker = os.sep + folder + os.sep
    for path in site.pages:
        if marker not in path:
            continue
        for heading in find_all(site.tree(path), tag="h2"):
            if needle in text_of(heading):
                return path
    return None


def event_page_of(site, label, parts):
    """
    Returns the page of the event of one record: the page of the event
    folder whose heading states the label and whose text states every
    part of the name of the record.
    """
    marker = os.sep + "evt" + os.sep
    for path in site.pages:
        if marker not in path:
            continue
        if not all(part in site.raw(path) for part in parts):
            continue
        headings = [
            text_of(heading).strip()
            for heading in find_all(site.tree(path), tag="h2")
        ]
        if label in headings:
            return path
    return None


def check_citation_surfaces(site, verdict):
    """
    States the citation surfaces of the records that the fixture
    documents: the union and its marriage, the building of the parish
    register, the birth event of the subject, the census sheet, and the
    one row per record of a source roster.
    """
    family = site.find_family_page(("Hans", "O'Connor"))
    verdict.record(
        "C",
        "page of the union of Hans and Élodie-Marie resolved",
        family is not None,
        "no roster row states both partners of the union",
    )
    if family is not None:
        tree = site.tree(family)
        verdict.record(
            "C",
            "the union states inline citation markers",
            bool(find_all(tree, class_name="crisp-cite")),
            "the page states no citation marker",
        )
        sources = section_card(tree, "Sources")
        verdict.record(
            "C",
            "the union states the source card of its citations",
            sources is not None
            and bool(find_all(sources, class_name="crisp-source-card")),
            "the page states no Sources card holding a source",
        )

    paddington = place_row_link(
        site, "14 Paddington Street, Marylebone, London"
    )
    verdict.record(
        "D",
        "page of 14 Paddington Street resolved for its citation",
        paddington is not None,
        "no row of places.html links the building",
    )
    if paddington is not None:
        tree = site.tree(paddington)
        verdict.record(
            "D",
            "the summary of the building states its citation marker",
            summary_states_cite(tree),
            "the summary states no citation marker",
        )
        sources = section_card(tree, "Sources")
        verdict.record(
            "D",
            "the building states the source card of its register",
            sources is not None and "RG 101/0142B" in text_of(sources),
            "the page states no source card holding RG 101/0142B",
        )

    subject = site.find_person_page(
        ("Alexander", "Sebastian", "Müller"), "I0007"
    )
    birth = event_page_of(
        site, "Birth", ("Alexander", "Sebastian", "Müller")
    )
    verdict.record(
        "B",
        "the birth event of the subject states its citation markers",
        subject is not None
        and birth is not None
        and summary_states_cite(site.tree(birth)),
        "the summary of the birth event states no citation marker",
    )

    census_sheet = page_with_heading(
        site, "img", "1930 US Census Sheet"
    )
    verdict.record(
        "E",
        "page of the 1930 census sheet resolved",
        census_sheet is not None,
        "no media page states the title of the census sheet",
    )
    verdict.record(
        "E",
        "the census sheet states its citation marker",
        census_sheet is not None
        and summary_states_cite(site.tree(census_sheet)),
        "the summary of the media page states no citation marker",
    )

    parish = page_with_heading(
        site, "src", "Parish Register of St Marylebone"
    )
    parish_rows = cited_by_rows(site.tree(parish)) if parish else []
    verdict.record(
        "D",
        "@S1@ states one row for the subject that it cites",
        parish is not None
        and parish_rows.count("Alexander Sebastian Müller") == 1,
        "@S1@ states the subject %d time(s) of %d row(s)"
        % (
            parish_rows.count("Alexander Sebastian Müller"),
            len(parish_rows),
        ),
    )
    family_union_lead = "Arthur Bennett and Beatrice Brooks"
    verdict.record(
        "D",
        "@S1@ states the citing marriage once as the union row",
        family_union_lead in parish_rows
        and "Arthur Bennett" not in parish_rows
        and "Marriage, %s" % family_union_lead not in parish_rows,
        "@S1@ states the rows %s"
        % (", ".join(parish_rows[:6]) or "none"),
    )
    parish_cited_by = (
        section_card(site.tree(parish), "Cited by") if parish else None
    )
    verdict.record(
        "B",
        "@S1@ states the relationship of its documentary association",
        parish_cited_by is not None
        and "Godchild" in text_of(parish_cited_by),
        "the Cited by roster states no Godchild row",
    )
    census = page_with_heading(
        site, "src", "1930 United States Federal Census"
    )
    census_rows = cited_by_rows(site.tree(census)) if census else []
    verdict.record(
        "D",
        "@S2@ states one row per record that cites it",
        census is not None
        and bool(census_rows)
        and len(census_rows) == len(set(census_rows)),
        "@S2@ states %d row(s): %s"
        % (len(census_rows), ", ".join(census_rows[:4]) or "none"),
    )


def check_djvu_document(site, verdict):
    """
    Verifies that a DjVu record states a document: the media page of the
    record states the icon and the file of a scanned page rather than a
    browser image, and the place page that holds the record lists it
    without an image of the .djvu file.
    """
    page = page_with_heading(site, "img", "History and Map of Danzig")
    verdict.record(
        "E",
        "page of the DjVu document resolved",
        page is not None,
        "no media page states the title of the DjVu document",
    )
    if page is None:
        return
    tree = site.tree(page)
    images = [element.get("src") for element in find_all(tree, tag="img")]
    stated = [src for src in images if src.lower().endswith(".djvu")]
    verdict.record(
        "E",
        "the DjVu media page states no image of the .djvu file",
        not stated,
        "the page states the image source %s"
        % (stated[0] if stated else ""),
    )
    files = []
    for link in find_all(tree, tag="a"):
        target = resolve_target(site.root, page, link.get("href"))
        if target is not None and target.lower().endswith(".djvu"):
            files.append(target)
    verdict.record(
        "E",
        "the DjVu media page links the copied .djvu file",
        bool(files) and os.path.isfile(files[0]),
        "the page states no link to a .djvu file on disk",
    )
    verdict.record(
        "E",
        "the DjVu media page states the document icon",
        "crisp-media-document.svg" in site.raw(page),
        "the page states no document icon",
    )
    summary = find_first(tree, class_name="crisp-summary")
    summary_state = text_of(summary) if summary is not None else ""
    verdict.record(
        "E",
        "the DjVu media page states the DjVu file format",
        "DjVu" in summary_state,
        "the summary states %s" % summary_state[:200],
    )
    verdict.record(
        "E",
        "the DjVu media page states no unknown MIME type",
        "unknown" not in summary_state.casefold(),
        "the summary states %s" % summary_state[:200],
    )

    place = place_row_link(site, "Gdańsk")
    verdict.record(
        "E",
        "page of Gdańsk resolved for its DjVu document",
        place is not None,
        "no row of places.html links the historical city",
    )
    if place is None:
        return
    verdict.record(
        "E",
        "the place page lists the DjVu document",
        "History and Map of Danzig" in site.raw(place),
        "the place page states no DjVu document",
    )
    place_images = [
        element.get("src")
        for element in find_all(site.tree(place), tag="img")
    ]
    broken = [
        src for src in place_images if src.lower().endswith(".djvu")
    ]
    verdict.record(
        "E",
        "the place page states no image of the .djvu file",
        not broken,
        "the place page states the image source %s"
        % (broken[0] if broken else ""),
    )
    tooltips = [
        element.get("title") or ""
        for element in find_all(site.tree(place), tag="img")
    ]
    verdict.record(
        "E",
        "no tooltip of the place page states an unknown MIME type",
        all("unknown" not in tooltip.casefold() for tooltip in tooltips),
        "the place page states the tooltip %s"
        % next(
            (
                tooltip
                for tooltip in tooltips
                if "unknown" in tooltip.casefold()
            ),
            "",
        ),
    )


def check_surname_directory(site, verdict):
    """
    States the letter buckets of the surname directory: the Latin bucket
    that carries several surnames of the DNA-linked tree island, the
    bucket of the records written in CJK, the bucket of the records
    written in Arabic, and the bucket of the records without a surname.
    The bucket of the records without a surname states the label of the
    bucket alone, so its row leads to the surname page that states the
    mononym record itself.
    """
    buckets = surname_buckets(site)
    if not buckets:
        verdict.record(
            "D",
            "surnames.html states letter buckets",
            False,
            "no letter card stands in the surname directory",
        )
        return
    latin = {title: text_of(card) for title, card in buckets}
    latin_b = latin.get("B", "").lower()
    verdict.record(
        "D",
        "the B bucket states Bennett and Brooks",
        "B" in latin and "bennett" in latin_b and "brooks" in latin_b,
        "the B bucket states %s" % latin.get("B", "nothing")[:120],
    )
    cjk = [
        title
        for title, card in buckets
        if "佐藤" in text_of(card)
    ]
    verdict.record(
        "D",
        "the CJK bucket states its surname",
        bool(cjk) and cjk[0] in SCRIPT_LABELS,
        "the surname 佐藤 stands beneath %s"
        % (cjk[0] if cjk else "no card"),
    )
    arabic = [
        title
        for title, card in buckets
        if "المنصور" in text_of(card)
    ]
    letters = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    verdict.record(
        "D",
        "the Arabic bucket states its surname",
        bool(arabic)
        and arabic[0] not in SCRIPT_LABELS
        and arabic[0].upper() not in letters,
        "the surname المنصور stands beneath %s"
        % (arabic[0] if arabic else "no card"),
    )
    index_path = surname_index_page(site)
    mononym = None
    for title, card in buckets:
        if title != MONONYM_BUCKET:
            continue
        for row in find_all(
            card, tag="li", class_name="crisp-surname-row"
        ):
            link = find_first(row, tag="a")
            if link is None or MONONYM_BUCKET not in text_of(link):
                continue
            target = resolve_target(
                site.root, index_path, link.get("href")
            )
            if target is None or not os.path.isfile(target):
                continue
            if "Sakura" in text_of(site.tree(target)):
                mononym = target
                break
        if mononym is not None:
            break
    verdict.record(
        "D",
        "the Unknown bucket states the record without a surname",
        mononym is not None,
        "the row labelled %s reaches no surname page that states a "
        "mononym record" % MONONYM_BUCKET,
    )


def check_source_directory(site, verdict):
    """
    States the by tag directory of the sources: one card per tag of the
    fixture, a source on every card, no duplicate row inside a card, and
    the DNA card stated in the exact markup of the other tag cards.
    """
    path = os.path.join(site.root, "sources.html")
    if not os.path.isfile(path):
        verdict.record(
            "D",
            "sources.html states a card per tag",
            False,
            "no sources.html beneath the site root",
        )
        return
    tree = site.tree(path)
    cards = find_all(tree, class_name="crisp-source-index-card")
    titles = []
    empty = []
    duplicated = []
    dna_cards = []
    for card in cards:
        title = find_first(card, class_name="crisp-card-title")
        label = text_of(title) if title is not None else ""
        titles.append(label)
        if label == "DNA":
            dna_cards.append(card)
        rows = find_all(card, class_name="crisp-source-index-row")
        if not rows:
            empty.append(label or "an untitled card")
        seen = set()
        for row in rows:
            statement = text_of(row)
            if statement in seen:
                duplicated.append("%s: %s" % (label, statement))
            seen.add(statement)
    missing = [tag for tag in EXPECTED_SOURCE_TAGS if tag not in titles]
    verdict.record(
        "D",
        "sources.html states a card per tag",
        not missing,
        "no card states %s" % ", ".join(missing),
    )
    dna_card = dna_cards[0] if dna_cards else None
    dna_heading = None
    if dna_card is not None:
        dna_heading = find_first(
            dna_card, tag="h2", class_name="crisp-card-title"
        )
    dna_markup = (
        dna_card is not None
        and "crisp-letter-card" in dna_card.classes()
        and bool(dna_card.get("id").strip())
        and dna_heading is not None
        and text_of(dna_heading) == "DNA"
        and bool(find_all(dna_card, class_name="crisp-source-index-row"))
    )
    verdict.record(
        "D",
        "sources.html states the DNA tag card",
        dna_markup,
        "the directory states %d card(s) titled DNA" % len(dna_cards),
    )
    verdict.record(
        "D",
        "every source tag card states a source",
        not empty,
        "empty card(s): %s" % ", ".join(empty[:4]),
    )
    verdict.record(
        "D",
        "no source tag card states a duplicate row",
        not duplicated,
        "; ".join(duplicated[:4]),
    )


def tag_card(tree, label):
    """
    Returns the card of one tag of the tag directory, or None when the
    directory states no card for that tag.
    """
    for section in find_all(tree, tag="section", class_name="crisp-section"):
        heading = find_first(section, tag=("h2", "h3"))
        if heading is not None and text_of(heading) == label:
            return section
    return None


def check_tag_directory(site, verdict):
    """
    States the tag directory of the site: the page exists, its jump bar
    states one chip per tag card, and every tag of the fixture states a
    card whose roster rows open the records that carry the tag.
    """
    path = os.path.join(site.root, "tags.html")
    if not os.path.isfile(path):
        verdict.record(
            "D",
            "tags.html states the tags of the site",
            False,
            "no tags.html beneath the site root",
        )
        return
    tree = site.tree(path)
    chips = find_all(tree, class_name="crisp-alpha-chip")
    targets = [chip.get("href").strip().lstrip("#") for chip in chips]
    verdict.record(
        "D",
        "tags.html states a jump chip per tag card",
        bool(chips) and all(targets),
        "the jump bar states %d chip(s)" % len(chips),
    )
    identifiers = set()
    for element in iter_elements(tree):
        identifier = element.get("id").strip()
        if identifier:
            identifiers.add(identifier)
    unresolved = [target for target in targets if target not in identifiers]
    verdict.record(
        "D",
        "every jump chip of tags.html resolves on the page",
        not unresolved,
        "no card states the identifier(s) %s" % ", ".join(unresolved[:4]),
    )
    missing = []
    empty = []
    broken = []
    for label in EXPECTED_TAG_DIRECTORY:
        card = tag_card(tree, label)
        if card is None:
            missing.append(label)
            continue
        rows = find_all(card, tag="li")
        if not rows:
            empty.append(label)
            continue
        for row in rows:
            for link in find_all(row, tag="a"):
                target = resolve_target(site.root, path, link.get("href"))
                if target is None or not os.path.isfile(target):
                    broken.append("%s: %s" % (label, link.get("href")))
    verdict.record(
        "D",
        "tags.html states a card per tag of the fixture",
        not missing,
        "no card states %s" % ", ".join(missing),
    )
    verdict.record(
        "D",
        "every tag card states a record",
        not empty,
        "empty card(s): %s" % ", ".join(empty[:4]),
    )
    verdict.record(
        "D",
        "every record of a tag card resolves",
        not broken,
        "; ".join(broken[:4]),
    )



def check_source_title_directory(site, verdict):
    """
    States the by title directory of the sources: the page states every
    source of the fixture, and each of them once.
    """
    path = os.path.join(site.root, "sources_title.html")
    if not os.path.isfile(path):
        verdict.record(
            "D",
            "sources_title.html states every source",
            False,
            "no sources_title.html beneath the site root",
        )
        return
    tree = site.tree(path)
    targets = set()
    for link in find_all(tree, tag="a"):
        target = resolve_target(site.root, path, link.get("href"))
        if target is None:
            continue
        if os.sep + "src" + os.sep in target:
            targets.add(target)
    verdict.record(
        "D",
        "sources_title.html states every source",
        len(targets) == EXPECTED_SOURCE_COUNT,
        "the page states %d source link(s) of %d"
        % (len(targets), EXPECTED_SOURCE_COUNT),
    )


def check_preview_page(site, verdict):
    """
    States the preview page of the media: the card strip of the site in
    place of the table of the legacy report, and the alternate text of
    every thumbnail of the strip.
    """
    path = os.path.join(site.root, "thumbnails.html")
    if not os.path.isfile(path):
        verdict.record(
            "E",
            "thumbnails.html states the preview strip",
            False,
            "no thumbnails.html beneath the site root",
        )
        return
    tree = site.tree(path)
    tables = [
        element
        for element in iter_elements(tree)
        if element.tag == "table" and "infolist" in element.classes()
    ]
    verdict.record(
        "E",
        "thumbnails.html states no legacy table",
        not tables,
        "%d table(s) state the infolist class" % len(tables),
    )
    strips = find_all(tree, class_name="crisp-media-strip")
    if not strips:
        verdict.record(
            "E",
            "thumbnails.html states the media strip",
            False,
            "no element states the crisp-media-strip class",
        )
        return
    images = [
        img for strip in strips for img in find_all(strip, tag="img")
    ]
    blank = [
        describe_element(image)
        for image in images
        if not image.get("alt").strip()
    ]
    verdict.record(
        "E",
        "every thumbnail states an alternate text",
        bool(images) and not blank,
        "the strip states %d thumbnail(s), %d without a text: %s"
        % (len(images), len(blank), ", ".join(blank[:4])),
    )
    titles = [image.get("title") or "" for image in images]
    djvu_titles = [
        title for title in titles if "History and Map of Danzig" in title
    ]
    verdict.record(
        "E",
        "the DjVu thumbnail states the DjVu file format",
        bool(djvu_titles)
        and all("(DjVu)" in title for title in djvu_titles),
        "the strip states the tooltips %s"
        % (", ".join(title for title in titles if title)[:200] or "none"),
    )
    verdict.record(
        "E",
        "no thumbnail tooltip states an unknown MIME type",
        all("unknown" not in title.casefold() for title in titles),
        "the strip states the tooltip %s"
        % next(
            (title for title in titles if "unknown" in title.casefold()),
            "",
        ),
    )


def private_statement(site):
    """
    Returns the text and the references of a site as one statement, so a
    search for a private record reads every place that a page can name
    it: the text of the page, the payload of its scripts, and the value
    of every attribute that a reader or a browser follows.
    """
    parts = []
    for path in site.pages:
        tree = site.tree(path)
        parts.append(text_of(tree, scripted=True))
        for element in iter_elements(tree):
            for name in ("href", "src", "alt", "title", "aria-label"):
                value = element.get(name)
                if value:
                    parts.append(value)
    return "\n".join(parts)


def media_paths(site, folder="images"):
    """
    Returns the path of every file beneath one folder of the site.
    """
    paths = []
    base = os.path.join(site.root, folder)
    for current, subfolders, names in os.walk(base):
        subfolders.sort()
        for name in sorted(names):
            paths.append(
                os.path.relpath(os.path.join(current, name), site.root)
            )
    return paths


def check_privacy_site(verdict, full_site, site, subject_path):
    """
    States the run of the report that hides private records and restricts
    living records: no page and no media path names the private record,
    no page names a living record that the report restricts, the
    association between the two deceased partners of the DNA-linked tree
    island stays in view, and the alias kit of a living kit sharer states
    no record of its own.
    """
    statement = private_statement(site)
    paths = "\n".join(media_paths(site))
    for text in PRIVATE_TEXT:
        verdict.record(
            "F",
            "the privacy run states no %s" % text,
            text not in statement and text not in paths,
            "a page or a media path of the privacy run states %s" % text,
        )
    for name in LIVING_NAMES:
        verdict.record(
            "F",
            "the privacy run states no %s" % name,
            name not in statement,
            "a page of the privacy run states the living record %s" % name,
        )
    tag_page = os.path.join(site.root, "tags.html")
    if os.path.isfile(tag_page):
        tag_text = text_of(site.tree(tag_page))
    else:
        tag_text = ""
    verdict.record(
        "F",
        "the privacy run states no tag of a private record",
        "Confidential" not in tag_text,
        "the tag directory of the privacy run states the private tag",
    )
    path = site.find_person_page(("Clara", "Bennett"), "I0022")
    verdict.record(
        "F",
        "the privacy run states the DNA-linked record",
        path is not None,
        "no page states the name Clara Bennett",
    )
    if path is None:
        return
    tree = site.tree(path)
    rosters = find_all(tree, class_name="crisp-dna-roster")
    links = [
        link for roster in rosters for link in find_all(roster, tag="a")
    ]
    back = [
        link
        for link in links
        if subject_path is not None
        and resolve_target(site.root, path, link.get("href"))
        == subject_path
    ]
    state = " ".join(text_of(roster) for roster in rosters)
    verdict.record(
        "F",
        "the DNA card stays in view",
        bool(rosters),
        "no roster states the crisp-dna-roster class",
    )
    verdict.record(
        "F",
        "the DNA comparison links back to the subject",
        bool(back),
        "the DNA card states %s" % state[:160],
    )
    verdict.record(
        "F",
        "the DNA card states no lineage heading",
        not any(
            label in state for label in ("Maternal line", "Paternal line")
        ),
        "the DNA card states %s" % state[:160],
    )
    verdict.record(
        "F",
        "the DNA card states no lineage badge",
        find_first(tree, class_name="crisp-lineage-badge") is None,
        "the page states the crisp-lineage-badge class",
    )
    ragnar = site.find_person_page(("Ragnar", "Olsen"), "I0034")
    verdict.record(
        "F",
        "the privacy run states Ragnar Olsen",
        ragnar is not None,
        "no public page states Ragnar Olsen",
    )
    if ragnar is not None:
        rosters = find_all(
            site.tree(ragnar), class_name="crisp-dna-roster"
        )
        state = " ".join(text_of(roster) for roster in rosters)
        verdict.record(
            "F",
            "Ragnar Olsen states no DNA match",
            not rosters,
            "the public DNA card states %s" % state[:180],
        )
    _check_public_dna(verdict, full_site, site)


def _dna_directory_pages(site):
    """
    Returns the pages of the DNA directory of a site in the order of
    their names.
    """
    return sorted(
        path
        for path in site.pages
        if re.match(r"^dna(_\d+)?\.html$", site.relative(path))
    )


def _dna_cards(tree):
    """
    Returns the section of every DNA card of a page, so a page that
    states two cards reports both of them.
    """
    return [
        section
        for section in find_all(
            tree, tag="section", class_name="crisp-section"
        )
        if find_first(section, class_name="crisp-dna-roster") is not None
    ]


def _check_public_dna(verdict, full_site, privacy):
    """
    States the DNA pages of the run that restricts living records: the
    tagged kit of Alexander Sebastian Müller and the alias kit of the
    living record that carries a DNA Pseudonym publish as two pages, the
    alias kit states its pseudonym as plain unlinked text with no name,
    identifier, date, or page of the record behind it, no restricted kit
    sharer without a pseudonym states a kit, and the page of Alexander
    states his own kit alone with no alias kit among its matches.
    """
    pages = _dna_directory_pages(privacy)
    verdict.record(
        "F",
        "the public DNA directory states two pages",
        len(pages) == 2,
        "the directory states %s"
        % (", ".join(privacy.relative(path) for path in pages) or "no page"),
    )
    sophie = full_site.find_person_page(("Sophie", "Müller"))
    sophie_name = os.path.basename(sophie) if sophie is not None else ""
    for path in pages:
        relative = privacy.relative(path)
        raw = privacy.raw(path)
        state = text_of(privacy.tree(path))
        verdict.record(
            "F",
            "%s states no restricted kit sharer" % relative,
            "Hanako" not in state and "\u82b1\u5b50" not in state,
            "the page states the name of a restricted record",
        )
        verdict.record(
            "F",
            "%s states no name of the alias record" % relative,
            "Sophie" not in raw,
            "the page states the name Sophie",
        )
        verdict.record(
            "F",
            "%s states no identifier of the alias record" % relative,
            "I0008" not in raw,
            "the page states the Gramps ID of the alias record",
        )
        verdict.record(
            "F",
            "%s reaches no page of the alias record" % relative,
            not (sophie_name and sophie_name in raw),
            "the page links the person page of the alias record",
        )
        verdict.record(
            "F",
            "%s states no date of the alias record" % relative,
            "1965" not in state,
            "the page states a date of the alias record",
        )


    aliases = [
        path
        for path in pages
        if any(
            "Kit A" in head
            for head, dummy_roster in _dna_page_cards(privacy.tree(path))
        )
    ]
    verdict.record(
        "F",
        "the alias kit states its page",
        len(aliases) == 1,
        "the directory states %d alias page(s)" % len(aliases),
    )
    if aliases:
        path = aliases[0]
        tree = privacy.tree(path)
        cards = _dna_cards(tree)
        head = None
        for card in cards:
            marker = find_first(card, class_name="crisp-section-head")
            if marker is not None and "Kit A" in text_of(marker):
                head = marker
        verdict.record(
            "F",
            "the alias kit states its pseudonym as plain text",
            head is not None
            and find_first(head, class_name="crisp-dna-alias") is not None
            and find_first(head, tag="a") is None,
            "the card head states %s"
            % (text_of(head)[:160] if head is not None else "no head"),
        )
        state = " ".join(text_of(card) for card in cards)
        links = [
            link for card in cards for link in find_all(card, tag="a")
        ]
        targets = [
            resolve_target(privacy.root, path, link.get("href"))
            for link in links
        ]
        verdict.record(
            "F",
            "the alias page reaches no family link",
            all(
                target is None or os.sep + "fam" + os.sep not in target
                for target in targets
            ),
            "the alias page links a family page",
        )
        verdict.record(
            "F",
            "the alias page states no name of its record",
            "Sophie" not in state and "I0008" not in state,
            "the alias card states %s" % state[:160],
        )
        verdict.record(
            "F",
            "the alias roster states no tag chip",
            all(
                not find_all(card, class_name="crisp-meta-chip")
                for card in cards
            ),
            "the alias roster states a tag chip",
        )
        alias_note = _dna_kit_note(gramps_id="I0008")
        verdict.record(
            "F",
            "the alias page states the provenance note of the kit",
            bool(alias_note) and alias_note in state,
            "the alias card states %s" % (state[:160] or "no card"),
        )
    for parts, gramps_id, expected in (
        (("Clara", "Bennett"), "I0022", "68.5 cM"),
    ):
        name = " ".join(parts)
        path = privacy.find_person_page(parts, gramps_id)
        if path is None:
            verdict.record(
                "F",
                "public page of %s resolved" % name,
                False,
                "no page beneath ppl states the name %s" % name,
            )
            continue
        tree = privacy.tree(path)
        cards = _dna_cards(tree)
        state = " ".join(text_of(card) for card in cards)
        links = [
            link for card in cards for link in find_all(card, tag="a")
        ]
        targets = [
            resolve_target(privacy.root, path, link.get("href"))
            for link in links
        ]
        verdict.record(
            "F",
            "%s states the alias kit" % name,
            "Kit A" in state and expected in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        verdict.record(
            "F",
            "%s states no name of the alias record" % name,
            "Sophie" not in state and "I0008" not in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        verdict.record(
            "F",
            "%s reaches no page of the alias record" % name,
            all(
                target is None
                or os.path.basename(target) != sophie_name
                for target in targets
            ),
            "the DNA card links the person page of the alias record",
        )
    alex_path = privacy.find_person_page(
        ("Alexander", "Sebastian", "Müller"), "I0007"
    )
    verdict.record(
        "F",
        "public page of Alexander Sebastian Müller resolved",
        alex_path is not None,
        "no page beneath ppl states the name Alexander Sebastian Müller",
    )
    if alex_path is not None:
        tree = privacy.tree(alex_path)
        state = " ".join(text_of(card) for card in _dna_cards(tree))
        verdict.record(
            "F",
            "the public page of Alexander Sebastian Müller states no "
            "alias kit",
            "Kit A" not in state and "2610" not in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        verdict.record(
            "F",
            "the public page of Alexander Sebastian Müller states its "
            "own matches",
            "Clara Bennett" in state and "89.4 cM" in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        alex_note = _dna_kit_note(gramps_id="I0007")
        verdict.record(
            "F",
            "the public page of Alexander Sebastian Müller states the "
            "provenance note of its kit",
            bool(alex_note) and alex_note in state,
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        attrs = find_first(tree, class_name="crisp-attributes")
        attrs_text = text_of(attrs) if attrs is not None else ""
        verdict.record(
            "F",
            "the public page of Alexander Sebastian Müller states no "
            "DNA Note in its Attributes card",
            "DNA Note" not in attrs_text,
            "the Attributes card states %s"
            % (attrs_text[:160] or "no card"),
        )
    for fname, names, refused in (
        (
            "dna_02.html",
            ("Clara Bennett", "89.4 cM"),
            (
                "Kit A",
                "2610",
                "Tariq",
                "Daniel",
                "Lucas",
                "\u82b1\u5b50",
            ),
        ),
        (
            "dna.html",
            ("Clara Bennett", "68.5 cM"),
            (
                "Tariq",
                "Claire",
                "Kit A 1685",
                "Kit A 64 cM",
                "Alexander Sebastian",
            ),
        ),
    ):
        path = os.path.join(privacy.root, fname)
        if not verdict.record(
            "F",
            "%s exists" % fname,
            os.path.isfile(path),
            "no file %s beneath the root of the privacy site" % fname,
        ):
            continue
        cards = _dna_page_cards(privacy.tree(path))
        state = " ".join(roster for head, roster in cards)
        head_text = cards[0][0] if cards else ""
        verdict.record(
            "F",
            "%s lists its matches alone" % fname,
            all(name in state for name in names)
            and all(name not in state for name in refused),
            "the DNA card states %s" % (state[:160] or "no card"),
        )
        note_id = "I0008" if "Kit A" in head_text else "I0007"
        expected_note = _dna_kit_note(gramps_id=note_id)
        tree = privacy.tree(path)
        card_text = " ".join(
            text_of(card) for card in _dna_cards(tree)
        )
        if expected_note:
            verdict.record(
                "F",
                "%s states the provenance note of the kit" % fname,
                expected_note in card_text,
                "the DNA card states %s"
                % (card_text[:160] or "no card"),
            )
    leaks = []
    for path in privacy.pages:
        for card in _dna_cards(privacy.tree(path)):
            state = text_of(card)
            if "2610" in state or "Sophie" in state:
                leaks.append(privacy.relative(path))
    verdict.record(
        "F",
        "no DNA card of the public site states the alias record",
        not leaks,
        ", ".join(sorted(set(leaks))[:4]),
    )


def emit(text):
    """
    Writes one report line without raising an encoding error on a console
    that cannot represent a label of the site.
    """
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    line = text.encode(encoding, "backslashreplace").decode(encoding)
    sys.stdout.write(line + "\n")


def report(site, privacy, references, images, verdict):
    """
    Prints the statement of the run and the checks that it could not
    verify, section by section.
    """
    emit("CrispWeb coverage site verification")
    emit("Target: %s" % site.root)
    if privacy is not None:
        emit("Privacy target: %s" % privacy.root)
    emit("Pages: %d" % len(site.pages))
    emit("References: %d" % references)
    emit("Images: %d" % images)
    if verdict.failures:
        emit("")
        for section, label, detail in verdict.failures:
            emit("FAIL [%s] %s: %s" % (section, label, detail))
    emit("")
    for section in sorted(verdict.sections):
        passed, failed = verdict.sections[section]
        emit(
            "  Section %s  %d passed, %d failed"
            % (section, passed, failed)
        )
    emit("Result: %d passed, %d failed" % (verdict.passed, verdict.failed))


def run_checks(site, privacy, verdict):
    """
    Runs every check of the checklist against the site, and runs the
    checks of the privacy run when the report states one.
    """
    check_expected_pages(site, verdict)
    references = check_local_targets(site, verdict)
    images = check_images(site, verdict)
    check_site_script(site, verdict)
    check_tab_order(site, verdict)
    check_plain_headings(site, verdict)
    check_missing_notice(site, verdict)
    check_accessibility(site, verdict)
    subject_path = check_subject_page(site, verdict)
    check_naturalisation_page(site, verdict)
    check_escaped_name_page(site, verdict)
    check_dna_page(site, verdict, subject_path)
    check_dna_directory(site, verdict)
    check_dna_notes(site, verdict)
    check_families(site, verdict)
    check_note_surfaces(site, verdict)
    check_places(site, verdict)
    check_lifespans(site, verdict)
    check_citation_surfaces(site, verdict)
    check_djvu_document(site, verdict)
    check_surname_directory(site, verdict)
    check_source_directory(site, verdict)
    check_source_title_directory(site, verdict)
    check_tag_directory(site, verdict)
    check_preview_page(site, verdict)
    if privacy is not None:
        check_privacy_site(
            verdict,
            site,
            privacy,
            privacy.find_person_page(
                ("Alexander", "Sebastian", "Müller"), "I0007"
            ),
        )
    return references, images


def open_site(root, option):
    """
    Returns the site held by one directory of the command line, or None
    when the directory states no page.
    """
    if not os.path.isdir(root):
        sys.stderr.write("error: %s is not a directory\n" % option)
        return None
    site = Site(root)
    if not site.pages:
        sys.stderr.write("error: no page found beneath %s\n" % root)
        return None
    return site


def main(argv):
    """
    Verifies the site named on the command line and returns the exit code
    of the run.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Verify a generated CrispWeb coverage site against the "
            "checklist of test/README.md."
        )
    )
    parser.add_argument(
        "site",
        help="directory of the generated site",
    )
    parser.add_argument(
        "--privacy-site",
        default=None,
        help=(
            "directory of the site generated with hidden private records "
            "and restricted living records"
        ),
    )
    options = parser.parse_args(argv[1:])
    site = open_site(os.path.abspath(options.site), options.site)
    if site is None:
        return 1
    privacy = None
    if options.privacy_site:
        privacy = open_site(
            os.path.abspath(options.privacy_site), options.privacy_site
        )
        if privacy is None:
            return 1
    verdict = Verdict()
    references, images = run_checks(site, privacy, verdict)
    report(site, privacy, references, images, verdict)
    return 0 if not verdict.failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
