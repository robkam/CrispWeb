#
# CrispWeb coverage portrait verification.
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

"""
CrispWeb coverage portrait verification.

Usage:
    python test/verify_coverage.py [site-directory]

Verifies the portrait and lead image rules of the coverage fixture
against a generated site. The directory defaults to scratch/coverage,
and the handles of the records are read from test/coverage.gramps, so
the checks follow the fixture rather than a handle stated here.

Every record of the fixture that states a portrait marker leads its
record with that image, every record that states none leads its record
with no image, and a portrait opens beside the summary of its record
rather than as a block of its own. The script reads the standard
library alone, and it exits with code 0 when every check passes and
with code 1 when a check fails.
"""

import argparse
import gzip
import os
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

GRAMPS_NS = "{http://gramps-project.org/xml/1.7.2/}"

HERE = os.path.dirname(os.path.abspath(__file__))

FIXTURE = os.path.join(HERE, "coverage.gramps")

DEFAULT_SITE = os.path.join(
    os.path.dirname(HERE), "scratch", "coverage"
)

PAGE_SUFFIXES = (".html", ".htm")

EXTERNAL_PREFIXES = ("http://", "https://", "//", "data:", "mailto:")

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


class Element:
    """
    One element of a parsed page together with its children and the text
    that it states.
    """

    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []
        self.text = []

    def classes(self):
        """Returns the classes of the element as one tuple."""
        return tuple(self.attrs.get("class", "").split())

    def stated(self):
        """Returns the text of the element as one line of words."""
        return " ".join("".join(self.text).split())


class PageParser(HTMLParser):
    """Builds the element tree of one generated page."""

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.root = Element("#document", {})
        self._stack = [self.root]

    def handle_starttag(self, tag, attrs):
        element = Element(tag, attrs)
        self._stack[-1].children.append(element)
        if tag not in VOID_ELEMENTS:
            self._stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self._stack[-1].children.append(Element(tag, attrs))

    def handle_endtag(self, tag):
        for index in range(len(self._stack) - 1, 0, -1):
            if self._stack[index].tag == tag:
                del self._stack[index:]
                return

    def handle_data(self, data):
        self._stack[-1].text.append(data)


def iter_elements(node):
    """Yields every element of a page in document order."""
    for child in node.children:
        yield child
        for element in iter_elements(child):
            yield element


def find_class(node, class_name):
    """Returns every element of a page that carries one class."""
    return [
        element
        for element in iter_elements(node)
        if class_name in element.classes()
    ]


def snapshots(tree):
    """Returns the portrait divisions of a page in document order."""
    return [
        element
        for element in find_class(tree, "snapshot")
        if element.tag == "div"
    ]


def snapshot_images(tree):
    """Returns the images of the portrait divisions of a page."""
    images = []
    for snapshot in snapshots(tree):
        for element in iter_elements(snapshot):
            if element.tag == "img":
                images.append(element)
    return images


def portrait_handle(tree):
    """
    Returns the handle of the record that the portrait division of a
    page links, or None when the page states no portrait.
    """
    for snapshot in snapshots(tree):
        for element in iter_elements(snapshot):
            if element.tag != "a":
                continue
            handle = element.attrs.get("data-crisp-handle")
            if handle:
                return handle
    return None


def portrait_source(tree):
    """
    Returns the source address of the image of the portrait division of
    a page, or an empty string when the page states no such image.
    """
    for image in snapshot_images(tree):
        return image.attrs.get("src") or ""
    return ""


def portrait_crop(tree):
    """
    Returns True when the portrait division of a page states its image
    through the crop viewport of a media reference rectangle.
    """
    for snapshot in snapshots(tree):
        for element in iter_elements(snapshot):
            if (
                element.tag == "span"
                and "crisp-portrait-crop" in element.classes()
            ):
                return True
    return False


def gallery_handles(tree):
    """Returns the handles of the media strip of a page in order."""
    return [
        element.attrs.get("data-crisp-handle", "")
        for element in find_class(tree, "crisp-media-card")
    ]


def resolve(page, address):
    """
    Returns the path that one address of a page resolves to on disk, or
    None when the address leaves the site or names no local file.
    """
    if not address or address.startswith(EXTERNAL_PREFIXES):
        return None
    path = address.split("#", 1)[0].split("?", 1)[0]
    if not path:
        return None
    path = path.replace("/", os.sep)
    return os.path.normpath(os.path.join(os.path.dirname(page), path))


def summary_snapshot(tree):
    """
    Returns True when a portrait division of a page stands inside the
    summary layout of the record.
    """
    for layout in find_class(tree, "crisp-summary-layout"):
        for element in iter_elements(layout):
            if element.tag == "div" and "snapshot" in element.classes():
                return True
    return False


class Site:
    """
    The pages of one generated site, parsed once per run.
    """

    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.pages = []
        for folder, subfolders, names in os.walk(self.root):
            subfolders.sort()
            for name in sorted(names):
                if name.lower().endswith(PAGE_SUFFIXES):
                    self.pages.append(os.path.join(folder, name))
        self._trees = {}

    def tree(self, path):
        """Returns the parsed tree of one page, parsed once per run."""
        if path not in self._trees:
            parser = PageParser()
            try:
                with open(
                    path, encoding="utf-8", errors="replace"
                ) as handle:
                    parser.feed(handle.read())
                parser.close()
            except (OSError, ValueError):
                pass
            self._trees[path] = parser.root
        return self._trees[path]

    def page(self, folder, handle):
        """
        Returns the page of one record of the site, resolved through the
        folder of the record and the stem of its file name, or None when
        the site holds no page for the handle. The stem of a record page
        is the handle of the fixture without the leading marker of the
        Gramps XML.
        """
        if not handle:
            return None
        marker = os.sep + folder + os.sep
        for path in self.pages:
            if marker not in path:
                continue
            stem = os.path.splitext(os.path.basename(path))[0]
            if stem == handle:
                return path
        return None


class Fixture:
    """
    The handles of the coverage fixture that the checks read, stated
    without the leading marker of the Gramps XML.
    """

    def __init__(self, path):
        with gzip.open(path, "rb") as handle:
            self.root = ET.fromstring(handle.read())
        self.persons = self._index("people")
        self.families = self._index("families")
        self.sources = self._index("sources")
        self.objects = self._index("objects")
        self.events = {}
        self.event_nodes = {}
        node = self.root.find(GRAMPS_NS + "events")
        if node is not None:
            for record in node:
                handle = self._handle(record)
                self.events[record.get("id")] = handle
                self.event_nodes[handle] = record

    def _index(self, section):
        """Returns the records of one section by their Gramps ID."""
        records = {}
        node = self.root.find(GRAMPS_NS + section)
        if node is None:
            return records
        for record in node:
            records[record.get("id")] = record
        return records

    @staticmethod
    def _handle(record):
        """Returns the handle of one record without its marker."""
        return (record.get("handle") or "").lstrip("_")

    def person(self, gramps_id):
        """Returns the handle of one individual, or None."""
        record = self.persons.get(gramps_id)
        return None if record is None else self._handle(record)

    def family(self, gramps_id):
        """Returns the handle of one family, or None."""
        record = self.families.get(gramps_id)
        return None if record is None else self._handle(record)

    def source(self, gramps_id):
        """Returns the handle of one source, or None."""
        record = self.sources.get(gramps_id)
        return None if record is None else self._handle(record)

    def media(self, gramps_id):
        """Returns the handle of one media object, or None."""
        record = self.objects.get(gramps_id)
        return None if record is None else self._handle(record)

    def event(self, gramps_id):
        """Returns the handle of one event, or None."""
        return self.events.get(gramps_id)

    def event_of(self, person_id, event_type, date_text=None):
        """
        Returns the handle of one event of an individual, resolved
        through the type of the event and its date, or None when the
        individual states no such event.
        """
        person = self.persons.get(person_id)
        if person is None:
            return None
        for ref in person.findall(GRAMPS_NS + "eventref"):
            event = self.event_nodes.get(
                (ref.get("hlink") or "").lstrip("_")
            )
            if event is None:
                continue
            kind = event.find(GRAMPS_NS + "type")
            if kind is None or (kind.text or "").strip() != event_type:
                continue
            if date_text is not None:
                date = event.find(GRAMPS_NS + "dateval")
                if date is None or date.get("val") != date_text:
                    continue
            return self._handle(event)
        return None

    def family_event_of(self, family_id, event_type, date_text=None):
        """
        Returns the handle of one event of a family, resolved through the
        type of the event and its date, or None when the family states no
        such event.
        """
        family = self.families.get(family_id)
        if family is None:
            return None
        for ref in family.findall(GRAMPS_NS + "eventref"):
            event = self.event_nodes.get(
                (ref.get("hlink") or "").lstrip("_")
            )
            if event is None:
                continue
            kind = event.find(GRAMPS_NS + "type")
            if kind is None or (kind.text or "").strip() != event_type:
                continue
            if date_text is not None:
                date = event.find(GRAMPS_NS + "dateval")
                if date is None or date.get("val") != date_text:
                    continue
            return self._handle(event)
        return None

    def place_named(self, name):
        """
        Returns the handle of the place that states one name, or None
        when the fixture states no such place.
        """
        node = self.root.find(GRAMPS_NS + "places")
        if node is None:
            return None
        for record in node:
            for pname in record.findall(GRAMPS_NS + "pname"):
                if pname.get("value") == name:
                    return self._handle(record)
        return None


class Verdict:
    """
    The checks of one run together with the failures of them.
    """

    def __init__(self):
        self.passed = 0
        self.failures = []

    def check(self, label, passed, detail=""):
        """Counts one check and holds the detail of a failure."""
        if passed:
            self.passed += 1
            return True
        self.failures.append((label, detail))
        return False


def check_portrait(site, verdict, label, page, expected, cropped=False):
    """
    Verifies that the portrait division of one record page states the
    handle of the expected media record and that its image resolves on
    disk. A cropped portrait must state its image through the crop
    viewport of a media reference rectangle.
    """
    if page is None:
        verdict.check(
            "%s page resolves" % label,
            False,
            "the site states no page for the record",
        )
        return
    tree = site.tree(page)
    stated = portrait_handle(tree)
    verdict.check(
        "%s portrait states the expected media record" % label,
        stated == expected,
        "the portrait states %s, expected %s" % (stated, expected),
    )
    source = portrait_source(tree)
    target = resolve(page, source)
    verdict.check(
        "%s portrait image resolves on disk" % label,
        target is not None and os.path.isfile(target),
        "the portrait states the source %s" % (source or "none"),
    )
    if cropped:
        verdict.check(
            "%s portrait states a crop viewport" % label,
            portrait_crop(tree),
            "the portrait states no span.crisp-portrait-crop",
        )


def check_page_has_no_portrait(site, verdict, label, page, description):
    """
    Verifies that a record page states no portrait division at all.
    """
    if page is None:
        verdict.check(
            "%s page resolves" % label,
            False,
            "the site states no page for the %s" % description,
        )
        return
    state = snapshots(site.tree(page))
    verdict.check(
        "%s page states no portrait" % label,
        not state,
        "the %s states %d portrait division(s)"
        % (description, len(state)),
    )


def check_summary_portrait(site, verdict, label, page, description):
    """
    Verifies that a record page opens its portrait inside the summary
    layout of the record.
    """
    if page is None:
        verdict.check(
            "%s page resolves" % label,
            False,
            "the site states no page for the %s" % description,
        )
        return
    verdict.check(
        "%s portrait stands inside the summary layout" % label,
        summary_snapshot(site.tree(page)),
        "the %s states no portrait inside its summary layout"
        % description,
    )


def check_gallery_lead(site, verdict, label, page, expected):
    """
    Verifies that the media strip of one record page leads with the
    expected media record.
    """
    handles = gallery_handles(site.tree(page)) if page else []
    lead = handles[0] if handles else "none"
    verdict.check(
        "%s gallery strip leads with the expected media record" % label,
        bool(handles) and handles[0] == expected,
        "the strip leads with %s, expected %s" % (lead, expected),
    )


def check_gallery_states(site, verdict, label, page, expected):
    """
    Verifies that the media strip of one record page states the expected
    media record.
    """
    handles = gallery_handles(site.tree(page)) if page else []
    verdict.check(
        "%s gallery strip states the expected media record" % label,
        expected in handles,
        "the strip states %s" % (", ".join(handles) or "nothing"),
    )


def check_region_box(site, verdict, label, page):
    """
    Verifies that a media page states the crop rectangles of its
    references as region links over the full image.
    """
    if page is None:
        verdict.check(
            "%s media page resolves" % label,
            False,
            "the site states no page for the media record",
        )
        return
    tree = site.tree(page)
    links = []
    for box in find_class(tree, "RegionBox"):
        if box.tag != "ol":
            continue
        for element in iter_elements(box):
            if element.tag == "a":
                links.append(element)
    verdict.check(
        "%s media page states crop region links" % label,
        bool(links),
        "the page states no ol.RegionBox link",
    )


def appears_on(site, page):
    """
    Returns the resolved targets of the Appears on section of one media
    page, or an empty list when the page states no such section.
    """
    tree = site.tree(page)
    for section in iter_elements(tree):
        if section.tag != "section":
            continue
        headings = [
            heading.stated()
            for heading in iter_elements(section)
            if heading.tag == "h3"
        ]
        if "Appears on" not in headings:
            continue
        targets = []
        for link in iter_elements(section):
            if link.tag != "a":
                continue
            target = resolve(page, link.attrs.get("href", ""))
            if target is not None:
                targets.append(os.path.normpath(target))
        return targets
    return []


def check_back_references(site, verdict, label, page, expected):
    """
    Verifies that the Appears on section of one media page states every
    page that the record expects, and returns nothing.
    """
    if page is None:
        verdict.check(
            "%s media page resolves" % label,
            False,
            "the site states no page for the media record of %s" % label,
        )
        return
    targets = appears_on(site, page)
    verdict.check(
        "%s media page states an Appears on section" % label,
        bool(targets),
        "the page states no Appears on entry",
    )
    stated = ", ".join(os.path.basename(item) for item in targets)
    for description, target in expected:
        verdict.check(
            "%s media page lists the %s" % (label, description),
            target is not None
            and os.path.normpath(target) in targets,
            "the Appears on section states %s" % (stated or "nothing"),
        )


def check_hans(site, fixture, verdict):
    """
    Verifies the portrait and the media strip of the elder Müller, whose
    portrait marker names the second image of a strip that the WebP
    image leads. The portrait states a cropped face of the group
    photograph.
    """
    page = site.page("ppl", fixture.person("I0001"))
    check_portrait(
        site,
        verdict,
        "@I1@",
        page,
        fixture.media("M_BERGER"),
        cropped=True,
    )
    if page is None:
        return
    check_gallery_lead(
        site, verdict, "@I1@", page, fixture.media("M_WEBP")
    )


def check_alex(site, fixture, verdict):
    """
    Verifies the portrait of the subject, which states the untitled
    Sherlock Holmes record as the image of the record while the
    census manifest remains in the media strip through the event
    reference of the record.
    """
    page = site.page("ppl", fixture.person("I0007"))
    check_portrait(
        site, verdict, "@I7@", page, fixture.media("M_NODESC")
    )
    if page is None:
        return
    check_gallery_states(
        site, verdict, "@I7@", page, fixture.media("M_MANIFEST")
    )


def check_johann(site, fixture, verdict):
    """
    Verifies that a record whose gallery reference carries a frameless
    portrait marker states the transparent portrait as its page image
    inside a division that drops the portrait frame.
    """
    page = site.page("ppl", fixture.person("I0003"))
    check_portrait(
        site, verdict, "@I3@", page, fixture.media("M_MULLER")
    )
    if page is None:
        return
    frameless = [
        snapshot
        for snapshot in snapshots(site.tree(page))
        if "crisp-portrait-frameless" in snapshot.classes()
    ]
    verdict.check(
        "@I3@ portrait states no frame",
        bool(frameless),
        "the portrait division states no crisp-portrait-frameless class",
    )


def check_schmidt(site, fixture, verdict):
    """
    Verifies that the WebP media record, which leads the gallery strip of
    the elder Müller without a marker, states the marked portrait of
    Clara Schmidt.
    """
    page = site.page("ppl", fixture.person("I0019"))
    check_portrait(site, verdict, "@I19@", page, fixture.media("M_WEBP"))


def check_hanako(site, fixture, verdict):
    """
    Verifies that a record whose media carries no portrait marker states
    no page portrait while its media strip still holds the CJK image.
    """
    page = site.page("ppl", fixture.person("I0005"))
    check_page_has_no_portrait(
        site, verdict, "@I5@", page, "CJK record of the fixture"
    )
    if page is None:
        return
    check_gallery_states(
        site, verdict, "@I5@", page, fixture.media("M_CJK")
    )


def check_relative_crops(site, fixture, verdict):
    """
    Verifies that each relative of the group photograph states a cropped
    portrait of it and that the media page states the crop links.
    """
    for gramps_id, label in (
        ("I0002", "@I2@"),
        ("I0004", "@I4@"),
        ("I0010", "@I10@"),
        ("I0013", "@I13@"),
        ("I0014", "@I14@"),
        ("I0015", "@I15@"),
    ):
        page = site.page("ppl", fixture.person(gramps_id))
        check_portrait(
            site,
            verdict,
            label,
            page,
            fixture.media("M_BERGER"),
            cropped=True,
        )
    check_region_box(
        site,
        verdict,
        "Berger",
        site.page("img", fixture.media("M_BERGER")),
    )


def check_family(site, fixture, verdict):
    """
    Verifies that the portrait of a union stands inside the union card
    of the family page rather than beside it.
    """
    page = site.page("fam", fixture.family("F0001"))
    if page is None:
        verdict.check(
            "@F1@ page resolves",
            False,
            "the site states no page for the union",
        )
        return
    tree = site.tree(page)
    cards = [
        element
        for element in iter_elements(tree)
        if element.tag == "article"
        and "crisp-family-card" in element.classes()
    ]
    verdict.check(
        "@F1@ family page states one union card",
        len(cards) == 1,
        "the page states %d union card(s)" % len(cards),
    )
    inside = len(snapshots(cards[0])) if cards else 0
    verdict.check(
        "@F1@ portrait stands inside the union card",
        inside == 1,
        "the union card states %d portrait division(s)" % inside,
    )
    total = len(snapshots(tree))
    verdict.check(
        "@F1@ page states no portrait outside the union card",
        total == inside,
        "the page states %d portrait division(s)" % total,
    )


def run_checks(site, fixture, verdict):
    """
    Runs the portrait checks of the fixture against the site.
    """
    check_hans(site, fixture, verdict)
    check_alex(site, fixture, verdict)
    check_johann(site, fixture, verdict)
    check_schmidt(site, fixture, verdict)
    check_hanako(site, fixture, verdict)
    check_relative_crops(site, fixture, verdict)
    check_family(site, fixture, verdict)

    birth = fixture.event_of("I0007", "Birth", "1960-01-12")
    check_summary_portrait(
        site,
        verdict,
        "@I7@ Birth event",
        site.page("evt", birth),
        "birth event of the subject",
    )

    place = fixture.place_named("Gdańsk")
    check_page_has_no_portrait(
        site,
        verdict,
        "Gdańsk place",
        site.page("plc", place),
        "place of the historical city",
    )

    check_summary_portrait(
        site,
        verdict,
        "@S2@ source",
        site.page("src", fixture.source("S0002")),
        "1930 census source",
    )

    marriage = fixture.family_event_of("F0001", "Marriage")
    check_page_has_no_portrait(
        site,
        verdict,
        "@F1@ Marriage event",
        site.page("evt", marriage),
        "marriage event of the union",
    )

    immigration = fixture.event_of("I0028", "Immigration")
    check_page_has_no_portrait(
        site,
        verdict,
        "@I28@ Immigration event",
        site.page("evt", immigration),
        "immigration event of the Hofmann branch",
    )

    check_back_references(
        site,
        verdict,
        "Berger",
        site.page("img", fixture.media("M_BERGER")),
        (
            (
                "union card",
                site.page("fam", fixture.family("F0001")),
            ),
            (
                "marriage event",
                site.page("evt", marriage),
            ),
        ),
    )

    check_back_references(
        site,
        verdict,
        "1930 US Census",
        site.page("img", fixture.media("M_MANIFEST")),
        (
            (
                "1930 census event",
                site.page("evt", fixture.event_of("I0001", "Census")),
            ),
            (
                "birth event of the subject",
                site.page("evt", birth),
            ),
            (
                "census source",
                site.page("src", fixture.source("S0002")),
            ),
        ),
    )


def emit(text):
    """
    Writes one line without raising an encoding error on a console that
    cannot represent a label of the site.
    """
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    line = text.encode(encoding, "backslashreplace").decode(encoding)
    sys.stdout.write(line + "\n")


def report(site, fixture_path, verdict):
    """
    Prints the statement of the run and the checks that it could not
    verify.
    """
    emit("CrispWeb coverage portrait verification")
    emit("Target: %s" % site.root)
    emit("Fixture: %s" % os.path.abspath(fixture_path))
    emit("Pages: %d" % len(site.pages))
    if verdict.failures:
        emit("")
        for label, detail in verdict.failures:
            emit("FAIL %s: %s" % (label, detail))
    emit("")
    emit(
        "Result: %d passed, %d failed"
        % (verdict.passed, len(verdict.failures))
    )


def main(argv):
    """
    Verifies the site named on the command line and returns the exit code
    of the run.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Verify the portrait and lead image rules of the coverage "
            "fixture against a generated site."
        )
    )
    parser.add_argument(
        "site",
        nargs="?",
        default=DEFAULT_SITE,
        help="directory of the generated site (default: %(default)s)",
    )
    parser.add_argument(
        "--fixture",
        default=FIXTURE,
        help="Gramps XML fixture (default: %(default)s)",
    )
    options = parser.parse_args(argv[1:])

    if not os.path.isfile(options.fixture):
        sys.stderr.write(
            "error: %s is not a file\n" % options.fixture
        )
        return 1
    if not os.path.isdir(options.site):
        sys.stderr.write(
            "error: %s is not a directory\n" % options.site
        )
        return 1

    site = Site(options.site)
    if not site.pages:
        sys.stderr.write(
            "error: no page found beneath %s\n" % options.site
        )
        return 1

    fixture = Fixture(options.fixture)
    verdict = Verdict()
    run_checks(site, fixture, verdict)
    report(site, options.fixture, verdict)
    return 0 if not verdict.failures else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
