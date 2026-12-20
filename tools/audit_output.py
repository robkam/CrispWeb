#
# CrispWeb output integrity scanner.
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
CrispWeb design token and structural integrity scanner.

Usage:
    python tools/audit_output.py <site-directory>

The scanner walks a generated site, parses every page with the standard
library alone, and reports the following classes of defect:

    broken link           an anchor whose relative target is absent
    encoding defect       a replacement character or a byte artifact
    stray markup          literal tag text left in a page
    duplicate jump chip   two jump chips carrying the same label
    missing chip target   a chip fragment that resolves to no identifier
    citation sequence     a bibliography card or a citation link that
                          leaves the sequence of the page
    unauthorized token    a colour outside the palette of the site
    legacy colour         a colour of a legacy theme sheet
    contrast ratio        a text pair below the WCAG ratio
    spatial grid          a padding, margin, or gap value off the grid
    negative offset       a spacing value below zero
    section indentation   a note or a section body that states a left padding
    generic anchor box    a content anchor that states a margin or a padding
    chip boundary         a chip control whose border leaves one pixel
    interactive stability a state rule that displaces the resting layout
    line integrity        a line of record data split into separate boxes
    copy exclusion        navigation that a copy of the page still states
    heading hierarchy     a heading that skips or inverts a level
    column alignment      a table row of another width than its header
    title attribute       an element carrying a tooltip attribute
    boilerplate text      a description paragraph of the legacy index
    legacy section        a section wrapper of the legacy markup
    column list           a column list of the legacy markup
    legacy block          a record table of the legacy markup
    empty summary         a summary list that states no row
    legacy stylesheet     a link to a stylesheet of the legacy themes
    missing stylesheet    a page that states no link to the sheet of the site
    inline stylesheet     a page that carries a style block of its own
    image alt text        a portrait image that states no alternate text
    snapshot context      a portrait division that stands outside the layout
                          of its record
    focus indicator       a ring that leaves the contrast or the offset of
                          the site
    motion declaration    an animation, a transition, or a smooth scroll
    fixed element         a fixed box outside the pinned controls
    italic text           a synthetic italic outside authorial note content
    sticky clearance      a sticky heading or a jump target without
                          clearance
    page language         a document language that is no tag of BCP 47
    page landmark         a page that leaves a landmark or a name out
    skip link             a page that opens on no skip link
    tab order             a tab row whose keyboard order leaves the row
    dialog attribute      a viewer without the dialog semantics
    live region           a viewer without an announcement of its slide
    thumbnail control     a thumbnail that a pointer alone opens
    table scope           a heading cell that states no scope
    page description      a page that states no description meta tag

The scanner exits with code 0 when the site is clean and with code 1
when it reports any defect.

Scope of the stylesheet pass: the stylesheet of the site is one file
beneath the css folder of the site root, so the scan reads that file once
and holds no rule of a page in the pass. A page states the address of
that file alone, and a page that carries a style block of its own marks a
presentation layer that has left the stylesheet of the site.

Scope of the palette pass: every colour declaration of a stylesheet
rule, of an inline style, and of a colour attribute of an element is
read, so a colour reaches a page only as a token of the palette. The
presentation attributes of the legacy markup are read beside the inline
style, because a theme colour can reach the document rather than the
stylesheet that declares it. Text inside a note is authorial content:
the family, the size, and the colour of it belong to the record, and no
pass of this scanner reads them.

Scope of the contrast pass: the ratio of a text colour against the
surface behind it is verified for every rule and every inline style,
with 4.5:1 for text and 3.0:1 for a heading. A hairline separator is
verified as a palette token rather than as a control boundary, because
the site states separation with one weight of hairline rather than with
a coloured boundary.

Scope of the stability pass: a state rule reproduces the padding, the
margin, the border width, and the type size of its resting rule. The
width alone dimensions a border, so a chip repaints the colour of its
hairline under the pointer while the box keeps one pixel of boundary on
every side.

Scope of the anchor pass: a generic content anchor states no box of its
own, so its margin and its padding resolve to zero in the resting rule,
the hover rule, and the focus rule alike. A spacing value below zero is
a defect on every selector, because a negative offset pulls an element
over the line that it rests on.

Scope of the indent pass: the body of a section states the one inset of
its card, so a note and a record begin on that inset at whatever depth
they rest. A rule of a note or of the text of a section body therefore
states no left padding of its own, and a non-zero value marks a measure
that has left the card. The body of the section states the inset of the
card itself, and the button box of a disclosure bar states the inset of
its own control, so both are read as box geometry rather than as an
indent of the text.

Scope of the chip pass: the alphabet chips and the directory tool chips
paint a surface, so each chip states one pixel of boundary at rest and
one pixel of boundary in the hover and focus rules.

Scope of the line pass: the parts of a record line stand as inline boxes
on one row, so a reader copies the row as one line of text. The tags of a
summary and the events of the place ledger therefore state no flexible,
grid, or table box, and the label and the value of a summary field state
an inline box rather than a block one, because either opens a pasted line
inside the row.

Scope of the exclusion pass: the trail of a place states navigation
rather than a record, and the address line above it already states the
hierarchy, so the trail states itself as unselectable and a copy of the
page carries the record alone. A sheet that states no trail rule at all
reports, as does a trail rule that states another value.

Scope of the citation pass: the source cards of a page stand in the
order that the inline citations number, so a card states the number of
its own place in the list, the identifier of a card states that place,
and every citation link of the body copy resolves to an identifier of
the page.

Scope of the ramp pass: the root rule of the light presentation, of the
dark presentation, and of the print sheet states the ten tokens of the
site, so every token resolves to a colour of the palette, and every ink
tier holds the 4.5:1 floor against the surfaces that it rests on.

Scope of the keyboard pass: the first anchor of a page is the skip link,
the link reaches the content landmark, the landmarks of the page state
themselves, the section tabs follow the order of the visual row, and the
viewer states itself as a modal dialog with a polite announcement. A
thumbnail states a control of its own, and a heading cell of a table
states the cells that it governs.

Scope of the motion pass: a page of the site stands still, so the sheet
states no keyframes, no animation, no transition, and no smooth scroll,
states no synthetic italic outside authorial note content, and holds the
viewport with the skip link, the back to top control, and the viewer
alone.

Manual checks remaining: keyboard navigation and focus trapping,
screen-reader live announcements, and the reflow of the layout at 320
pixels and at 400 percent zoom are verified by hand rather than by this
scanner.
"""

import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

# File suffixes that identify a generated page.
PAGE_SUFFIXES = (".html", ".htm", ".shtml")

# The eleven steps of every standard Tailwind palette, from 50 to 950.
# A generated site states one palette as its presentation ramp, so every
# colour declaration of a page resolves to a token of these ramps, to
# white, to an approved keyword, or to a defect.
PALETTE_RAMPS = {
    "slate": (
        "#f8fafc", "#f1f5f9", "#e2e8f0", "#cbd5e1", "#94a3b8",
        "#64748b", "#475569", "#334155", "#1e293b", "#0f172a",
        "#020617",
    ),
    "gray": (
        "#f9fafb", "#f3f4f6", "#e5e7eb", "#d1d5db", "#9ca3af",
        "#6b7280", "#4b5563", "#374151", "#1f2937", "#111827",
        "#030712",
    ),
    "zinc": (
        "#fafafa", "#f4f4f5", "#e4e4e7", "#d4d4d8", "#a1a1aa",
        "#71717a", "#52525b", "#3f3f46", "#27272a", "#18181b",
        "#09090b",
    ),
    "neutral": (
        "#fafafa", "#f5f5f5", "#e5e5e5", "#d4d4d4", "#a3a3a3",
        "#737373", "#525252", "#404040", "#262626", "#171717",
        "#0a0a0a",
    ),
    "stone": (
        "#fafaf9", "#f5f5f4", "#e7e5e4", "#d6d3d1", "#a8a29e",
        "#78716c", "#57534e", "#44403c", "#292524", "#1c1917",
        "#0c0a09",
    ),
    "red": (
        "#fef2f2", "#fee2e2", "#fecaca", "#fca5a5", "#f87171",
        "#ef4444", "#dc2626", "#b91c1c", "#991b1b", "#7f1d1d",
        "#450a0a",
    ),
    "orange": (
        "#fff7ed", "#ffedd5", "#fed7aa", "#fdba74", "#fb923c",
        "#f97316", "#ea580c", "#c2410c", "#9a3412", "#7c2d12",
        "#431407",
    ),
    "amber": (
        "#fffbeb", "#fef3c7", "#fde68a", "#fcd34d", "#fbbf24",
        "#f59e0b", "#d97706", "#b45309", "#92400e", "#78350f",
        "#451a03",
    ),
    "yellow": (
        "#fefce8", "#fef9c3", "#fef08a", "#fde047", "#facc15",
        "#eab308", "#ca8a04", "#a16207", "#854d0e", "#713f12",
        "#422006",
    ),
    "lime": (
        "#f7fee7", "#ecfccb", "#d9f99d", "#bef264", "#a3e635",
        "#84cc16", "#65a30d", "#4d7c0f", "#3f6212", "#365314",
        "#1a2e05",
    ),
    "green": (
        "#f0fdf4", "#dcfce7", "#bbf7d0", "#86efac", "#4ade80",
        "#22c55e", "#16a34a", "#15803d", "#166534", "#14532d",
        "#052e16",
    ),
    "emerald": (
        "#ecfdf5", "#d1fae5", "#a7f3d0", "#6ee7b7", "#34d399",
        "#10b981", "#059669", "#047857", "#065f46", "#064e3b",
        "#022c22",
    ),
    "teal": (
        "#f0fdfa", "#ccfbf1", "#99f6e4", "#5eead4", "#2dd4bf",
        "#14b8a6", "#0d9488", "#0f766e", "#115e59", "#134e4a",
        "#042f2e",
    ),
    "cyan": (
        "#ecfeff", "#cffafe", "#a5f3fc", "#67e8f9", "#22d3ee",
        "#06b6d4", "#0891b2", "#0e7490", "#155e75", "#164e63",
        "#083344",
    ),
    "sky": (
        "#f0f9ff", "#e0f2fe", "#bae6fd", "#7dd3fc", "#38bdf8",
        "#0ea5e9", "#0284c7", "#0369a1", "#075985", "#0c4a6e",
        "#082f49",
    ),
    "blue": (
        "#eff6ff", "#dbeafe", "#bfdbfe", "#93c5fd", "#60a5fa",
        "#3b82f6", "#2563eb", "#1d4ed8", "#1e40af", "#1e3a8a",
        "#172554",
    ),
    "indigo": (
        "#eef2ff", "#e0e7ff", "#c7d2fe", "#a5b4fc", "#818cf8",
        "#6366f1", "#4f46e5", "#4338ca", "#3730a3", "#312e81",
        "#1e1b4b",
    ),
    "violet": (
        "#f5f3ff", "#ede9fe", "#ddd6fe", "#c4b5fd", "#a78bfa",
        "#8b5cf6", "#7c3aed", "#6d28d9", "#5b21b6", "#4c1d95",
        "#2e1065",
    ),
    "purple": (
        "#faf5ff", "#f3e8ff", "#e9d5ff", "#d8b4fe", "#c084fc",
        "#a855f7", "#9333ea", "#7e22ce", "#6b21a8", "#581c87",
        "#3b0764",
    ),
    "fuchsia": (
        "#fdf4ff", "#fae8ff", "#f5d0fe", "#f0abfc", "#e879f9",
        "#d946ef", "#c026d3", "#a21caf", "#86198f", "#701a75",
        "#4a044e",
    ),
    "pink": (
        "#fdf2f8", "#fce7f3", "#fbcfe8", "#f9a8d4", "#f472b6",
        "#ec4899", "#db2777", "#be185d", "#9d174d", "#831843",
        "#500724",
    ),
    "rose": (
        "#fff1f2", "#ffe4e6", "#fecdd3", "#fda4af", "#fb7185",
        "#f43f5e", "#e11d48", "#be123c", "#9f1239", "#881337",
        "#4c0519",
    ),
}

# The palette of the site: the eleven steps of every standard palette,
# with white for the card surface of a light ramp.
PALETTE = frozenset(("#ffffff",)).union(*PALETTE_RAMPS.values())

# Keywords that declare no colour of their own.
PALETTE_KEYWORDS = frozenset(("transparent", "inherit", "currentcolor"))

# Surface that a text colour inherits when its rule declares none. It is
# the canvas fill of the site.
CANVAS_SURFACE = "#f8fafc"

# Colours painted by the legacy theme sheets, grouped by the theme that
# declares them. The scoped stylesheet of CrispWeb neutralizes every
# theme, so their presence in a page marks an escaped theme boundary.
LEGACY_COLOURS = {
    "#ffc35e": "peach",
    "#ffe09f": "peach",
    "#fffbe7": "peach",
    "#ea8414": "peach",
    "#8c581c": "peach",
    "#36220b": "peach",
    "#f7a046": "orange",
    "#d36900": "orange",
    "#e87a00": "orange",
    "#c05000": "orange",
    "#e2822a": "orange",
    "#e76b00": "orange",
    "#ffa54f": "orange",
    "#204d91": "spruce",
    "#0a65b5": "spruce",
    "#7ca3dd": "spruce",
    "#bfd0ea": "spruce",
    "#70b1ed": "spruce",
    "#0186ba": "spruce",
    "#04acec": "spruce",
    "#0299d3": "spruce",
    "#174867": "spruce",
    "#67a5cd": "spruce",
    "#7b9ebd": "spruce",
    "#2e2e61": "lilac",
    "#b4b4cb": "lilac",
    "#e0e0e9": "lilac",
    "#fafaff": "lilac",
    "#666699": "lilac",
    "#445544": "cypress",
    "#7c8f7c": "cypress",
    "#882211": "cypress",
    "#9dbf9d": "cypress",
    "#d8f3d6": "cypress",
    "#5d835f": "nebraska",
    "#767d25": "mainz",
    "#7d5925": "mainz",
    "#d8c19f": "mainz",
    "#fff2c6": "mainz",
    "#ffffe7": "mainz",
    "#c1b398": "nebraska",
    "#00029d": "nebraska",
    "#453619": "nebraska",
    "#f6f2ee": "nebraska",
    "#f1ece2": "nebraska",
    "#aa9977": "nebraska",
    "#554422": "nebraska",
}

# Colour keywords of CSS. A declaration states a hexadecimal token of the
# palette, so a bare keyword outside the approved set is a defect.
NAMED_COLOURS = frozenset(
    (
        "aliceblue",
        "aqua",
        "beige",
        "black",
        "blue",
        "brown",
        "coral",
        "crimson",
        "cyan",
        "fuchsia",
        "gold",
        "gray",
        "green",
        "grey",
        "indigo",
        "ivory",
        "khaki",
        "lavender",
        "lime",
        "magenta",
        "maroon",
        "navy",
        "olive",
        "orange",
        "orchid",
        "pink",
        "plum",
        "purple",
        "red",
        "salmon",
        "silver",
        "tan",
        "teal",
        "tomato",
        "violet",
        "wheat",
        "white",
        "yellow",
    )
)

# Properties whose value paints a colour.
COLOUR_PROPERTIES = frozenset(
    (
        "background",
        "background-color",
        "border",
        "border-bottom",
        "border-bottom-color",
        "border-color",
        "border-left",
        "border-left-color",
        "border-right",
        "border-right-color",
        "border-top",
        "border-top-color",
        "box-shadow",
        "caret-color",
        "color",
        "column-rule",
        "column-rule-color",
        "fill",
        "outline",
        "outline-color",
        "stroke",
        "text-decoration",
        "text-decoration-color",
        "text-shadow",
    )
)

# Properties whose value paints the surface behind a text colour.
SURFACE_PROPERTIES = frozenset(("background", "background-color"))

# Properties that a state layer must not change, because a change
# displaces the line that the pointer rests on.
SHIFT_PROPERTIES = frozenset(
    (
        "border",
        "border-bottom",
        "border-bottom-width",
        "border-left",
        "border-left-width",
        "border-right",
        "border-right-width",
        "border-top",
        "border-top-width",
        "border-width",
        "column-gap",
        "font-size",
        "font-weight",
        "gap",
        "margin",
        "margin-bottom",
        "margin-left",
        "margin-right",
        "margin-top",
        "padding",
        "padding-bottom",
        "padding-left",
        "padding-right",
        "padding-top",
        "row-gap",
    )
)

# Properties measured against the four pixel grid.
GRID_PROPERTIES = frozenset(
    (
        "column-gap",
        "gap",
        "margin",
        "margin-bottom",
        "margin-left",
        "margin-right",
        "margin-top",
        "padding",
        "padding-bottom",
        "padding-left",
        "padding-right",
        "padding-top",
        "row-gap",
    )
)

# Values that resolve from the cascade and therefore keep the geometry
# of the resting state.
CASCADE_VALUES = frozenset(("inherit", "initial", "revert", "unset"))

# Selectors of a generic content anchor. The anchor of a prose line, of a
# data cell, and of a text tree states no box of its own, so its margin
# and its padding resolve to zero in every state.
ANCHOR_SELECTORS = frozenset((".content a", "a"))

# Properties that state the box of an element along its line.
BOX_PROPERTIES = frozenset(
    (
        "margin",
        "margin-bottom",
        "margin-left",
        "margin-right",
        "margin-top",
        "padding",
        "padding-bottom",
        "padding-left",
        "padding-right",
        "padding-top",
    )
)

# Values of a length that resolve to no space at all.
ZERO_LENGTHS = frozenset(("0", "0%", "0em", "0px", "0rem"))

# Selectors of the pill controls of a directory. A chip paints a surface,
# so it states one pixel of boundary and one padding in every state.
CHIP_SELECTORS = frozenset(
    (
        ".content .crisp-alpha-nav a",
        ".content .crisp-directory-tools a",
    )
)

# Width of the hairline that a chip states in every state.
CHIP_BORDER_WIDTH = "1px"

# Selectors of the container of a record line. The parts of the line stand
# as inline boxes on one row, so the container states no flexible, grid,
# or table box: such a box opens a pasted line at every part that it
# holds, which reads as a column.
LINE_SELECTORS = frozenset(
    (
        ".content .crisp-place-event-row",
        ".content .crisp-summary-row .crisp-meta-chips",
    )
)

# Selectors of the parts of a record line. The label and the value of a
# summary field stand on one row, so each states an inline box.
INLINE_SELECTORS = frozenset(
    (
        ".content .crisp-summary-row > dd",
        ".content .crisp-summary-row > dt",
    )
)

# Displays that split a line of record data into separate boxes.
SPLIT_DISPLAYS = frozenset(
    (
        "flex",
        "grid",
        "inline-flex",
        "inline-grid",
        "table",
    )
)

# Displays that keep the parts of a row on one line.
LINE_DISPLAYS = frozenset(("inline", "inline-block"))

# Selectors of navigation that a copy of the page leaves out. The trail of
# a place states the hierarchy that the address line above it already
# states, so the clipboard carries the record alone.
NO_PASTE_SELECTORS = frozenset((".content .crisp-breadcrumb",))

# Artifacts that mark a corrupted character span. The scanner compares
# every decoded text node and every attribute value.
ENCODING_ARTIFACTS = (
    ("\ufffd", "unicode replacement character"),
    ("\u00c2\u00a0", "double encoded no-break space"),
    ("a0a0", "byte escape artifact"),
)

# Tag text that a page presents as data when markup reaches a text node.
STRAY_ARTIFACTS = ("</a>", "</span>", "</td>", "</th>")

# Class that identifies a jump chip of a surname directory.
CHIP_CLASS = "crisp-alpha-chip"

# Class of the container of authorial note content. The text inside a note
# belongs to the record rather than to the site: a genealogist may state
# any family, size, weight, decoration, or colour in it, and the page
# states its own only where the note states none. The palette and the
# contrast of that text are therefore the author's, and no pass of this
# scanner reads them.
AUTHORIAL_CLASS = "grampsstylednote"

# Identifier that marks the boilerplate description paragraph of a
# directory page, and the sentence that opens it.
DESCRIPTION_IDENTIFIER = "description"
DESCRIPTION_PREFIX = "This page contains"

# Class that marks the bibliography of a record: the card of one entry
# and the sequence number that the card states.
SOURCE_CARD_CLASS = "crisp-source-card"
SOURCE_NUMBER_CLASS = "crisp-source-number"

# Fragment prefix of the inline citations and of the cards that they
# target.
SOURCE_FRAGMENT = "#sref"

# Class that marks a record table of the legacy markup.
RECORD_TABLE_CLASS = "infolist"

# Class that marks a section wrapper of the legacy markup. A section of
# the site states itself as a card, so a div that carries the legacy
# subsection class marks a section that has not reached that vocabulary.
LEGACY_SECTION_CLASS = "subsection"

# Class that marks a column list of the legacy markup, whose entries the
# site states as roster rows of their own.
LEGACY_LIST_CLASS = "Col1"

# Class that marks the summary list of a record. A summary that states no
# row is an empty surface rather than the fields of a record.
SUMMARY_CLASS = "crisp-summary"

# Class that marks the portrait division of a record, and the containers
# that hold it: the summary layout of a record page and the union card of
# a family page. A portrait opens beside the summary of its record, so a
# portrait that stands outside both containers holds a surface of its own.
SNAPSHOT_CLASS = "snapshot"
SUMMARY_LAYOUT_CLASS = "crisp-summary-layout"
FAMILY_CARD_CLASS = "crisp-family-card"

# Class of the skip link, the identifier of the content landmark that it
# reaches, and the identifier of the bar of section tabs. The first anchor
# of a page is the skip link, so the header and the tabs stand outside the
# keyboard walk of a reader who asks for the content.
SKIP_CLASS = "crisp-skip-link"
SKIP_TARGET = "#crisp-main"
MAIN_IDENTIFIER = "crisp-main"
MAIN_TABINDEX = "-1"
NAV_IDENTIFIER = "nav"

# Class that marks the control of the current section, which states its
# own state rather than the colour of the site alone.
CURRENT_CLASS = "CurrentSection"
CURRENT_VALUE = "page"

# Landmarks of a page, and the landmarks that every page states.
LANDMARK_TAGS = frozenset(("header", "nav", "main", "footer"))
LANDMARK_REQUIRED = ("header", "main", "footer")

# Targets of the section tabs, in the order in which the row states them.
TAB_TARGETS = frozenset(("surnames.html", "individuals.html"))
TAB_SURNAMES = "surnames.html"
TAB_INDIVIDUALS = "individuals.html"

# Identifier of the modal viewer of a page, the identifier of the image of
# a slide, and the classes of the decorative images of the site. A banner,
# a badge, and the image of a slide state an empty alternate text.
MODAL_IDENTIFIER = "CrispMediaModal"
MAIN_IMAGE_IDENTIFIER = "crispMainImg"
DECORATIVE_CLASSES = frozenset(
    ("crisp-site-banner-img", "crisp-site-badge-img")
)

# Class of a gallery thumbnail and the elements that state its control. A
# thumbnail opens the viewer from the keyboard and through an assistive
# technology, so it stands inside an anchor or a button.
THUMB_CLASS = "crisp-media-thumb"
THUMB_WRAPPERS = frozenset(("a", "button"))

# Class of the strip that holds the thumbnails of a record.
STRIP_CLASS = "crisp-media-strip"

# Elements that state emphasis as an italic, and the scopes that a column
# heading of a table declares.
ITALIC_TAGS = frozenset(("i", "em"))
TABLE_SCOPES = frozenset(("col", "row", "colgroup", "rowgroup"))

# Languages that state the locale of a library rather than the language of
# a page.
POSIX_LANGUAGES = frozenset(("c", "posix"))

# Names of the stylesheets of the legacy report, covering the screen and
# print sheets of the narrative web report, the alternate theme sheets,
# and the sheets of the bundled themes. A page that links one of them
# carries a presentation file of the legacy report rather than the
# stylesheet of CrispWeb.
LEGACY_SHEET_PATTERN = re.compile(
    r"(?:^|/)(?:Basic-[A-Za-z]+|Mainz|Nebraska|narrative-[A-Za-z]+)"
    r"\.css$",
    re.IGNORECASE,
)

# Address of the stylesheet of the site beneath the root of the site. The
# report writes that one file, and every page states the address of it.
SITE_SHEET = "css/crisp.css"

# The ten presentation tokens of the site, in the order of the ramp that
# states them. The light presentation, the dark presentation, and the print
# sheet each state all ten, so a surface, a rule, and an ink tier resolve
# at every width and under every preference of a reader.
RAMP_TOKENS_ORDERED = (
    "--crisp-canvas",
    "--crisp-surface",
    "--crisp-sunken",
    "--crisp-rule",
    "--crisp-rule-strong",
    "--crisp-rule-soft",
    "--crisp-ink",
    "--crisp-ink-soft",
    "--crisp-ink-muted",
    "--crisp-ink-faint",
)
RAMP_TOKENS = frozenset(RAMP_TOKENS_ORDERED)

# The ramps of the stylesheet, in the order in which they are read.
RAMP_ORDER = ("light", "dark", "print")
RAMP_DARK = "prefers-color-scheme: dark"
RAMP_PRINT = "@media print"

# Ink tiers of a ramp and the surfaces that they rest on. The three strong
# tiers hold the text floor against every surface of the ramp, and the
# faint tier holds it against the canvas and the card surface alone.
RAMP_INKS = ("--crisp-ink", "--crisp-ink-soft", "--crisp-ink-muted")
RAMP_SURFACES = ("--crisp-canvas", "--crisp-surface", "--crisp-sunken")
RAMP_FAINT = "--crisp-ink-faint"
RAMP_FAINT_SURFACES = ("--crisp-canvas", "--crisp-surface")

# Contrast floor of the text of the site, and the overlay of the viewer.
RAMP_CONTRAST = 4.5
VIEWER_OVERLAY = "#0f172a"

# Selector of a generic content anchor and the last element of a selector
# that states the box which carries the underline of a link.
CONTENT_ANCHOR = ".content a"
ANCHOR_TAIL_PATTERN = re.compile(r"(?:^|[\s>])a$")

# Width and offset of the keyboard ring of the site.
FOCUS_WIDTH = "2px"
FOCUS_OFFSET = "2px"

# Selectors that hold the viewport: the skip link, the back to top control,
# and the viewer. No other box of a page leaves the flow.
FIXED_SELECTORS = frozenset(
    (".crisp-skip-link", "#gototop", "#CrispMediaModal")
)

# Properties that state a movement of the surface, and the styles of a
# synthetic italic.
MOTION_PROPERTIES = frozenset(
    ("animation", "animation-name", "transition", "transition-property")
)
ITALIC_STYLES = frozenset(("italic", "oblique"))
KEYFRAMES_PATTERN = re.compile(r"@(?:-webkit-)?keyframes\b", re.IGNORECASE)

# Selectors of a sticky column heading and the clearance that a jump
# target states, so a jump lands beneath the bars above it.
STICKY_HEADING_SELECTORS = (
    ".content thead th",
    '.content th[scope="col"]',
)
STICKY_CLEARANCE_TARGETS = (
    ("html", "scroll-padding-top"),
    (".content section.crisp-section", "scroll-margin-top"),
    (".content [id]", "scroll-margin-top"),
)
STICKY_PROPERTIES = frozenset(("scroll-padding-top", "scroll-margin-top"))

# Attributes of the document that paint a colour: the inline style of an
# element and the presentation vocabulary of the legacy markup. Every
# colour token of these attributes resolves to a palette token, a theme
# colour, or a defect.
COLOUR_ATTRIBUTES = frozenset(
    (
        "alink",
        "background",
        "bgcolor",
        "bordercolor",
        "color",
        "fill",
        "link",
        "stroke",
        "style",
        "text",
        "vlink",
    )
)

# Elements that carry no closing tag and therefore no nested surface.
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

# Schemes whose targets live outside the generated site.
EXTERNAL_SCHEMES = frozenset(
    ("data", "ftp", "http", "https", "javascript", "mailto", "tel")
)

# Report categories.
LINK = "broken link"
ENCODING = "encoding defect"
STRAY = "stray markup"
DUPLICATE = "duplicate jump chip"
TARGET = "missing chip target"
TOKEN = "unauthorized token"
SEQUENCE = "citation sequence"
LEGACY = "legacy colour"
CONTRAST = "contrast ratio"
GRID = "spatial grid"
NEGATIVE = "negative offset"
INDENT = "section indentation"
ANCHOR = "generic anchor box"
CHIP = "chip boundary"
WOBBLE = "interactive stability"
LINE = "line integrity"
SELECTION = "copy exclusion"
HIERARCHY = "heading hierarchy"
COLUMNS = "column alignment"
TOOLTIP = "title attribute"
BOILERPLATE = "boilerplate text"
LEGACY_SECTION = "legacy section"
COLUMN_LIST = "column list"
LEGACY_BLOCK = "legacy block"
EMPTY_SUMMARY = "empty summary"
LEGACY_SHEET = "legacy stylesheet"
MISSING_SHEET = "missing stylesheet"
INLINE_SHEET = "inline stylesheet"
UNREADABLE = "unreadable page"
IMAGE_ALT = "image alt text"
SNAPSHOT_CONTEXT = "snapshot context"
FOCUS_RULE = "focus indicator"
MOTION = "motion declaration"
FIXED_ELEMENT = "fixed element"
ITALIC = "italic text"
STICKY_CLEARANCE = "sticky clearance"
LANG_ATTR = "page language"
LANDMARK = "page landmark"
SKIP_LINK = "skip link"
TAB_ORDER = "tab order"
DIALOG_ATTR = "dialog attribute"
LIVE_REGION = "live region"
THUMB_CONTROL = "thumbnail control"
TABLE_SCOPE = "table scope"
DESCRIPTION = "page description"

# Patterns of the stylesheet and of the document.
COMMENT_PATTERN = re.compile(r"/\*.*?\*/", re.DOTALL)
COLOUR_PATTERN = re.compile(
    r"(#[0-9a-fA-F]{3,8}\b)|((?:rgba?|hsla?)\(([^()]*)\))"
)
WORD_PATTERN = re.compile(r"\b[a-zA-Z]{3,}\b")
PIXEL_PATTERN = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)px")
PSEUDO_PATTERN = re.compile(r":(?:hover|focus|active)\b")

# A border shorthand states its width beside the style and the colour of
# the boundary. The width alone dimensions the box, so the stability pass
# compares two borders by the width that they state.
BORDER_SHORTHANDS = frozenset(
    (
        "border",
        "border-bottom",
        "border-left",
        "border-right",
        "border-top",
    )
)
BORDER_WIDTH_PATTERN = re.compile(
    r"^(?:thin|medium|thick|[+-]?(?:\d+(?:\.\d+)?|\.\d+)"
    r"(?:px|em|rem|ex|ch|pt|pc|in|cm|mm|vw|vh|vmin|vmax|%))$"
)

HEADING_PATTERN = re.compile(r"\bh[1-4]\b")

def expand_hex(text):
    """
    Returns the six digit hexadecimal form of a colour written in three,
    four, six, or eight digits, and None for any other text. The alpha
    channel of a four or eight digit colour is carried by the caller.
    """
    digits = text[1:].lower()
    if len(digits) in (3, 4):
        digits = "".join(character * 2 for character in digits)
    if len(digits) not in (6, 8):
        return None
    return digits


def clamp_channel(value):
    """Returns a channel number inside the range of a colour channel."""
    return max(0, min(255, int(round(value))))


def channel_value(text):
    """Returns the number that one channel of a colour function states."""
    text = text.strip()
    if text.endswith("%"):
        return float(text[:-1]) * 2.55
    return float(text)


def fraction_value(text):
    """Returns a fractional channel, given as a number or a percentage."""
    text = text.strip()
    if text.endswith("%"):
        return float(text[:-1]) / 100.0
    return float(text)


def hue_to_channel(first, second, hue):
    """Returns one colour channel of a hue expressed as a fraction."""
    hue = hue % 1.0
    if hue < 1.0 / 6.0:
        return first + (second - first) * 6.0 * hue
    if hue < 0.5:
        return second
    if hue < 2.0 / 3.0:
        return first + (second - first) * (2.0 / 3.0 - hue) * 6.0
    return first


def hsl_channels(arguments):
    """
    Returns the red, green, blue, and alpha channels that an hsl or an
    hsla function states, or None when the arguments are incomplete.
    """
    parts = arguments.replace("/", " ").replace(",", " ").split()
    if len(parts) < 3:
        return None
    hue = float(parts[0].strip().lower().rstrip("deg")) / 360.0
    saturation = fraction_value(parts[1])
    light = fraction_value(parts[2])
    alpha = fraction_value(parts[3]) if len(parts) > 3 else 1.0
    if saturation == 0.0:
        channel = clamp_channel(light * 255.0)
        return (channel, channel, channel, alpha)
    second = (
        light * (1.0 + saturation)
        if light < 0.5
        else light + saturation - light * saturation
    )
    first = 2.0 * light - second
    return (
        clamp_channel(hue_to_channel(first, second, hue + 1.0 / 3.0) * 255.0),
        clamp_channel(hue_to_channel(first, second, hue) * 255.0),
        clamp_channel(hue_to_channel(first, second, hue - 1.0 / 3.0) * 255.0),
        alpha,
    )


def rgb_channels(arguments):
    """
    Returns the red, green, blue, and alpha channels that an rgb or an
    rgba function states, or None when the arguments are incomplete.
    """
    parts = arguments.replace("/", " ").replace(",", " ").split()
    if len(parts) < 3:
        return None
    alpha = fraction_value(parts[3]) if len(parts) > 3 else 1.0
    return (
        clamp_channel(channel_value(parts[0])),
        clamp_channel(channel_value(parts[1])),
        clamp_channel(channel_value(parts[2])),
        alpha,
    )


def colour_tokens(value):
    """
    Returns every colour token that a declaration value states. A token
    carries the raw text, the six digit hexadecimal form (or the keyword
    when the value states a named colour), and the alpha channel.
    """
    tokens = []
    for match in COLOUR_PATTERN.finditer(value):
        if match.group(1):
            digits = expand_hex(match.group(1))
            if digits is None:
                continue
            alpha = 1.0
            if len(digits) == 8:
                alpha = int(digits[6:8], 16) / 255.0
            tokens.append((match.group(1), "#" + digits[:6], alpha))
            continue
        spelling = match.group(2).split("(")[0].strip().lower()
        try:
            if spelling.startswith("rgb"):
                channels = rgb_channels(match.group(3))
            else:
                channels = hsl_channels(match.group(3))
        except ValueError:
            channels = None
        if channels is None:
            continue
        tokens.append(
            (
                match.group(2),
                "#%02x%02x%02x" % channels[:3],
                channels[3],
            )
        )
    for match in WORD_PATTERN.finditer(value):
        word = match.group(0).lower()
        if word in NAMED_COLOURS:
            tokens.append((match.group(0), word, 1.0))
    return tokens


def rgb_triple(code):
    """Returns the three channels of a six digit hexadecimal colour."""
    return (
        int(code[1:3], 16),
        int(code[3:5], 16),
        int(code[5:7], 16),
    )


def relative_luminance(channels):
    """
    Returns the relative luminance that the W3C contrast definition
    assigns to a colour. Every channel is an integer between 0 and 255.
    """

    def linearize(channel):
        value = channel / 255.0
        if value <= 0.04045:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = channels
    return (
        0.2126 * linearize(red)
        + 0.7152 * linearize(green)
        + 0.0722 * linearize(blue)
    )


def contrast_ratio(first, second):
    """
    Returns the WCAG contrast ratio of two colour triples. The ratio
    runs from 1.0 for two identical colours to 21.0 for black on white.
    """
    high = relative_luminance(first)
    low = relative_luminance(second)
    if high < low:
        high, low = low, high
    return (high + 0.05) / (low + 0.05)


def composite_channels(channels, alpha, backing):
    """
    Returns the colour that a translucent layer paints over a backing
    colour at the stated alpha channel.
    """
    return tuple(
        clamp_channel(channel * alpha + base * (1.0 - alpha))
        for channel, base in zip(channels, backing, strict=True)
    )

def blank_comments(text):
    """
    Returns stylesheet text whose comment spans are replaced by spaces,
    so that a selector scan never reads a brace that a comment holds.
    Newlines of a comment are kept, so line numbers stay stable.
    """

    def blank(match):
        return " " + "\n" * match.group(0).count("\n")

    return COMMENT_PATTERN.sub(blank, text)


def split_rules(css_text):
    """
    Returns the selector, the declaration body, and the offset of every
    rule of a stylesheet, descending into the blocks of an at rule.
    """
    rules = []
    for _dummy_media, selector, body, offset in split_rules_with_media(
        css_text
    ):
        rules.append((selector, body, offset))
    return rules


def split_rules_with_media(css_text, media=""):
    """
    Returns the media query, the selector, the declaration body, and the
    offset of every rule of a stylesheet, descending into the blocks of an
    at rule. A rule keeps the media query of the block that holds it, so
    the light presentation, the dark presentation, and the print sheet
    stay apart, and a rule outside every block states an empty query.
    """
    rules = []
    index = 0
    length = len(css_text)
    while index < length:
        brace = css_text.find("{", index)
        if brace < 0:
            break
        selector = css_text[index:brace].strip()
        cursor = brace
        depth = 0
        while cursor < length:
            character = css_text[cursor]
            if character == "{":
                depth += 1
            elif character == "}":
                depth -= 1
                if depth == 0:
                    break
            cursor += 1
        body = css_text[brace + 1:cursor]
        if selector.startswith("@"):
            inner = media
            if selector.lower().startswith("@media"):
                inner = selector
            for nested in split_rules_with_media(body, inner):
                rules.append(
                    (nested[0], nested[1], nested[2], brace + 1 + nested[3])
                )
        else:
            rules.append((media, selector, body, index))
        index = cursor + 1
    return rules


def split_declarations(body):
    """
    Returns the text of every declaration of a rule body, honouring the
    quoted text and the function arguments that a value carries.
    """
    chunks = []
    start = 0
    depth = 0
    quote = ""
    for index, character in enumerate(body):
        if quote:
            if character == quote:
                quote = ""
            continue
        if character in ("'", '"'):
            quote = character
        elif character == "(":
            depth += 1
        elif character == ")":
            depth = max(depth - 1, 0)
        elif character == ";" and depth == 0:
            chunks.append(body[start:index])
            start = index + 1
    if start < len(body):
        chunks.append(body[start:])
    return chunks


def normalise_value(value):
    """
    Returns a declaration value without its comment spans and without
    its importance marker.
    """
    value = COMMENT_PATTERN.sub(" ", value)
    value = value.replace("!important", " ")
    value = value.replace("! important", " ")
    return " ".join(value.split())


def declarations_of(body):
    """Returns the property and the value of every declaration."""
    declarations = []
    for text in split_declarations(body):
        if ":" not in text:
            continue
        property_name, value = text.split(":", 1)
        property_name = property_name.strip().lower()
        if not property_name:
            continue
        declarations.append((property_name, normalise_value(value)))
    return declarations


def selector_names(selector):
    """Returns the normalised selectors of a selector list."""
    names = []
    for part in selector.split(","):
        name = " ".join(part.split())
        if name:
            names.append(name)
    return names

def audit_palette(label, declarations, line, add):
    """Reports every colour declaration that leaves the palette."""
    for property_name, value in declarations:
        if property_name not in COLOUR_PROPERTIES:
            continue
        for raw, code, _alpha in colour_tokens(value):
            if code in PALETTE:
                continue
            theme = LEGACY_COLOURS.get(code)
            if theme is not None:
                add(
                    LEGACY,
                    line,
                    "%s paints the %s theme colour %s"
                    % (label, theme, raw.upper()),
                    True,
                )
                continue
            add(
                TOKEN,
                line,
                "%s declares the colour %s" % (label, raw),
                True,
            )


def audit_grid(label, declarations, line, add):
    """
    Reports every padding, margin, and gap value that leaves the four
    pixel grid of the layout.
    """
    for property_name, value in declarations:
        if property_name not in GRID_PROPERTIES:
            continue
        for match in PIXEL_PATTERN.finditer(value):
            if float(match.group(1)) % 4 == 0:
                continue
            add(
                GRID,
                line,
                "%s states %s: %s" % (label, property_name, value),
                True,
            )
            break


def resolved_selector(selector):
    """
    Returns a selector without its state pseudoclass, so that the resting
    rule and the state rules of one element share one name.
    """
    return " ".join(PSEUDO_PATTERN.sub("", selector).split())


def zero_length(value):
    """
    Returns True when every length of a value resolves to no space at
    all. A value of the cascade states no length of its own.
    """
    tokens = value.lower().split()
    if not tokens:
        return False
    if tokens[0] in CASCADE_VALUES:
        return True
    for token in tokens:
        if token not in ZERO_LENGTHS:
            return False
    return True


def span_width(value):
    """
    Returns the width that a border shorthand, a border side, or a border
    width declaration states. A shorthand that omits the width resolves to
    the medium width of CSS, and a bare zero resolves to no boundary.
    """
    for token in value.lower().split():
        if token in ZERO_LENGTHS:
            return token
        if BORDER_WIDTH_PATTERN.match(token):
            return token
    return "medium"


def audit_offsets(label, declarations, line, add):
    """
    Reports a negative margin, a negative padding, or a negative gap. A
    negative offset pulls an element over the line that it rests on, so
    every spacing value of the layout is a length of at least zero.
    """
    for property_name, value in declarations:
        if property_name not in GRID_PROPERTIES:
            continue
        for match in PIXEL_PATTERN.finditer(value):
            if not match.group(1).startswith("-"):
                continue
            add(
                NEGATIVE,
                line,
                "%s states %s: %s" % (label, property_name, value),
                True,
            )
            break


# Selectors whose text opens on the inset of the section card that holds
# them. A rule of such a selector states no left padding of its own.
SECTION_TEXT_SELECTORS = frozenset(
    (".grampsstylednote", ".crisp-section-body")
)


def audit_indent(selector, declarations, line, add):
    """
    Reports a rule that indents the text of a section card. The body of a
    section states the one inset of its card, so a note and a record open
    on that inset at whatever depth they rest, and a rule of their own
    states no left padding. The body of the section states the inset of a
    box rather than the indent of a text, so it resolves clean.
    """
    name = resolved_selector(selector)
    if not any(marker in name for marker in SECTION_TEXT_SELECTORS):
        return
    if name.endswith(".crisp-section-body"):
        return
    for property_name, value in declarations:
        if property_name != "padding-left":
            continue
        if zero_length(value):
            continue
        add(
            INDENT,
            line,
            "%s states %s: %s" % (selector, property_name, value),
            True,
        )
        return


def audit_anchor_box(selector, declarations, line, add):
    """
    Reports a generic content anchor that states a margin or a padding of
    its own. The anchor of a prose line, of a data cell, and of a text
    tree holds no box, so its margin and its padding resolve to zero in
    the resting rule, the hover rule, and the focus rule alike.
    """
    if resolved_selector(selector) not in ANCHOR_SELECTORS:
        return
    for property_name, value in declarations:
        if property_name not in BOX_PROPERTIES:
            continue
        if zero_length(value):
            continue
        add(
            ANCHOR,
            line,
            "%s states %s: %s" % (selector, property_name, value),
            True,
        )


def audit_chip(selector, declarations, line, add):
    """
    Reports a chip control whose boundary leaves the one pixel hairline of
    the site. A chip repaints the colour of its boundary in a state without
    resizing the box, so every border of a chip states one pixel of width
    in the resting rule and in the state rules alike.
    """
    if resolved_selector(selector) not in CHIP_SELECTORS:
        return
    for property_name, value in declarations:
        if property_name in BORDER_SHORTHANDS or property_name in (
            "border-width",
            "border-bottom-width",
            "border-left-width",
            "border-right-width",
            "border-top-width",
        ):
            width = span_width(value)
        else:
            continue
        if width == CHIP_BORDER_WIDTH:
            continue
        add(
            CHIP,
            line,
            "%s states %s: %s" % (selector, property_name, value),
            True,
        )


def audit_line(selector, declarations, line, add):
    """
    Reports a record line that states a container which splits the row
    into separate boxes, and a part of such a line that leaves the row.
    The parts of a row stand as inline boxes on one line, so a copied row
    states one line of text rather than one line per part.
    """
    name = resolved_selector(selector)
    for property_name, value in declarations:
        if property_name != "display":
            continue
        lowered = value.lower()
        if name in LINE_SELECTORS and lowered in SPLIT_DISPLAYS:
            add(
                LINE,
                line,
                "%s states display: %s" % (selector, value),
                True,
            )
        if name in INLINE_SELECTORS and lowered not in LINE_DISPLAYS:
            add(
                LINE,
                line,
                "%s states display: %s" % (selector, value),
                True,
            )


def audit_contrast(label, declarations, line, add, canvas=None):
    """
    Reports a text colour whose ratio against its surface falls below
    the WCAG threshold of the element that carries it. The canvas holds
    the surface that the element inherits, and the site canvas stands in
    for it when the caller states none.
    """
    text_token = None
    surface_token = None
    for property_name, value in declarations:
        tokens = [
            token for token in colour_tokens(value) if token[1] in PALETTE
        ]
        if not tokens:
            continue
        if property_name == "color" and text_token is None:
            text_token = tokens[0]
        elif property_name in SURFACE_PROPERTIES and surface_token is None:
            surface_token = tokens[0]
    if text_token is None:
        return
    inherited = rgb_triple(CANVAS_SURFACE)
    backing = CANVAS_SURFACE
    if canvas is not None:
        inherited = canvas
        backing = "#%02x%02x%02x" % canvas
    channel = inherited
    if surface_token is not None:
        backing = surface_token[0]
        channel = rgb_triple(surface_token[1])
        if surface_token[2] < 1.0:
            channel = composite_channels(
                channel, surface_token[2], inherited
            )
    ratio = contrast_ratio(rgb_triple(text_token[1]), channel)
    threshold = 3.0 if HEADING_PATTERN.search(label) else 4.5
    if ratio + 1e-09 >= threshold:
        return
    add(
        CONTRAST,
        line,
        "%s renders %s on %s at %.2f:1, below %.1f:1"
        % (label, text_token[0], backing, ratio, threshold),
        True,
    )


def ramp_name(media):
    """
    Returns the ramp that a media query holds: the dark presentation of a
    reader who prefers it, the print sheet, or the light presentation of
    the site.
    """
    lowered = media.lower()
    if RAMP_DARK in lowered:
        return "dark"
    if RAMP_PRINT in lowered:
        return "print"
    return "light"


def collect_ramps(rules):
    """
    Returns the root declarations of every ramp of the stylesheet and the
    line of each root rule. A root rule states the presentation tokens of
    its ramp, and a token that resolves to no colour of the palette is
    held beside the text that it states.
    """
    roots = {"light": {}, "dark": {}, "print": {}}
    lines = {"light": 0, "dark": 0, "print": 0}
    for media, selector, declarations, line in rules:
        if selector_names(selector) != [":root"]:
            continue
        name = ramp_name(media)
        root = roots[name]
        if not root:
            lines[name] = line
        for property_name, value in declarations:
            if property_name not in RAMP_TOKENS:
                continue
            codes = [
                token[1]
                for token in colour_tokens(value)
                if token[1] in PALETTE
            ]
            root[property_name] = (codes[0] if codes else None, value)
    return roots, lines


def audit_ramp_pair(label, root, ink, surface, line, add):
    """
    Reports an ink tier of a ramp whose ratio against one surface of the
    ramp falls below the text floor of the site.
    """
    ink_entry = root.get(ink)
    surface_entry = root.get(surface)
    if ink_entry is None or surface_entry is None:
        return
    if ink_entry[0] is None or surface_entry[0] is None:
        return
    ratio = contrast_ratio(
        rgb_triple(ink_entry[0]), rgb_triple(surface_entry[0])
    )
    if ratio + 1e-09 >= RAMP_CONTRAST:
        return
    add(
        CONTRAST,
        line,
        "the %s renders %s on %s at %.2f:1, below %.1f:1"
        % (label, ink, surface, ratio, RAMP_CONTRAST),
        True,
    )


def audit_ramp(name, root, line, add):
    """
    Reports the tokens that one ramp of the site leaves out, the tokens
    that resolve to no colour of the palette, and the ink tiers that fall
    below the text floor against the surfaces of the ramp.
    """
    label = "%s ramp" % name
    for token in RAMP_TOKENS_ORDERED:
        if token not in root:
            add(
                CONTRAST,
                line,
                "the %s states no %s token" % (label, token),
                True,
            )
            continue
        if root[token][0] is not None:
            continue
        add(
            CONTRAST,
            line,
            "the %s states %s as %s, which is no colour of the palette"
            % (label, token, root[token][1]),
            True,
        )
    for ink in RAMP_INKS:
        for surface in RAMP_SURFACES:
            audit_ramp_pair(label, root, ink, surface, line, add)
    for surface in RAMP_FAINT_SURFACES:
        audit_ramp_pair(label, root, RAMP_FAINT, surface, line, add)


def audit_ramps(rules, add):
    """
    Verifies that the root rule of every ramp of the site states the ten
    presentation tokens, that each token resolves to a colour of the
    palette, and that every ink tier holds the 4.5:1 floor against the
    surfaces that it rests on. Returns the colour of each resolved token,
    so that a later pass reads the same ramp.
    """
    roots, lines = collect_ramps(rules)
    ramps = {"light": {}, "dark": {}, "print": {}}
    for name in RAMP_ORDER:
        audit_ramp(name, roots[name], lines[name], add)
        for token, entry in roots[name].items():
            if entry[0] is None:
                continue
            ramps[name][token] = entry[0]
    return ramps


def audit_colour_floor(label, colour, surface, surface_name, line, add):
    """
    Reports a colour whose ratio against a surface falls below the text
    floor of the site.
    """
    ratio = contrast_ratio(rgb_triple(colour), rgb_triple(surface))
    if ratio + 1e-09 >= RAMP_CONTRAST:
        return
    add(
        CONTRAST,
        line,
        "%s renders %s on %s at %.2f:1, below %.1f:1"
        % (label, colour, surface_name, ratio, RAMP_CONTRAST),
        True,
    )


def anchor_selector(selector):
    """
    Returns True when the last element of a selector is an anchor, which
    is the box that carries the underline of a link.
    """
    return bool(ANCHOR_TAIL_PATTERN.search(resolved_selector(selector)))


def _audit_underline_against_ramp(selector, colour, ramp, line, add):
    """
    Reads one underline colour against the faint surfaces of one ramp. A
    surface that the ramp states no colour for is skipped.
    """
    for surface_name in RAMP_FAINT_SURFACES:
        surface = ramp.get(surface_name)
        if surface is None:
            continue
        audit_colour_floor(
            selector, colour, surface, surface_name, line, add
        )


def audit_underline(selector, declarations, line, add, ramps):
    """
    Verifies that the underline of a resting anchor holds the text floor
    against the surface behind it. A literal colour of the rule is read
    against the light ramp of the site, and a token of the palette is read
    against the canvas and the card surface of every ramp.
    """
    for property_name, value in declarations:
        if property_name != "text-decoration-color":
            continue
        if value.lower().startswith("var("):
            token = value[value.find("(") + 1:value.find(")")].strip()
            for name in RAMP_ORDER:
                colour = ramps[name].get(token)
                if colour is None:
                    continue
                _audit_underline_against_ramp(
                    selector, colour, ramps[name], line, add
                )
            continue
        for token in colour_tokens(value):
            if token[1] not in PALETTE:
                continue
            _audit_underline_against_ramp(
                selector, token[1], ramps["light"], line, add
            )


def outline_state(declarations):
    """
    Returns the width, the colours, and the offset that the outline of a
    rule states. A shorthand states the width and the colour of the ring
    together, and a ring of no width states no ring at all.
    """
    width = None
    colours = []
    offset = None
    for property_name, value in declarations:
        if property_name == "outline":
            for token in value.split():
                if BORDER_WIDTH_PATTERN.match(token.lower()):
                    width = token.lower()
                    break
            colours.extend(
                token[1]
                for token in colour_tokens(value)
                if token[1] in PALETTE
            )
        elif property_name == "outline-width":
            tokens = value.split()
            width = tokens[0].lower() if tokens else None
        elif property_name == "outline-color":
            colours.extend(
                token[1]
                for token in colour_tokens(value)
                if token[1] in PALETTE
            )
        elif property_name == "outline-offset":
            offset = value.lower()
    return width, colours, offset


def _viewer_ring_visible(names, width, colours, offset):
    """
    Returns True when a rule states the light keyboard ring of a viewer
    control: a selector of the viewer at the stated width and offset with
    a colour that holds the contrast floor against the overlay.
    """
    if width != FOCUS_WIDTH or offset != FOCUS_OFFSET:
        return False
    if not any(name.startswith("#" + MODAL_IDENTIFIER) for name in names):
        return False
    for code in colours:
        ratio = contrast_ratio(
            rgb_triple(code), rgb_triple(VIEWER_OVERLAY)
        )
        if ratio + 1e-09 < RAMP_CONTRAST:
            continue
        return True
    return False


def audit_focus(rules, add):
    """
    Verifies that the keyboard ring of the site states a two pixel outline
    with a two pixel offset, and that a control of the viewer states a
    light ring of the same width and offset against the dark overlay.
    """
    ring = False
    viewer = False
    for _media, selector, declarations, _line in rules:
        names = selector_names(selector)
        if not any(":focus-visible" in name for name in names):
            continue
        width, colours, offset = outline_state(declarations)
        if ":focus-visible" in names:
            if width == FOCUS_WIDTH and offset == FOCUS_OFFSET:
                ring = True
        if _viewer_ring_visible(names, width, colours, offset):
            viewer = True
    if not ring:
        add(
            FOCUS_RULE,
            0,
            "the sheet states no :focus-visible rule with a %s ring and "
            "a %s offset" % (FOCUS_WIDTH, FOCUS_OFFSET),
            True,
        )
    if not viewer:
        add(
            FOCUS_RULE,
            0,
            "the sheet states no %s ring of the viewer with a %s offset"
            % (FOCUS_WIDTH, FOCUS_OFFSET),
            True,
        )


def audit_motion(css_text, rules, base_line, add):
    """
    Reports a moving declaration of the stylesheet. A page of the site
    stands still: it states no keyframes, no animation, no transition, and
    no smooth scroll, so the reading surface never moves beneath the
    pointer or the keyboard.
    """
    for match in KEYFRAMES_PATTERN.finditer(css_text):
        add(
            MOTION,
            base_line + css_text.count("\n", 0, match.start()),
            "the sheet states the %s at rule" % match.group(0),
            True,
        )
    for _media, selector, declarations, line in rules:
        for property_name, value in declarations:
            if property_name in MOTION_PROPERTIES:
                if value.lower() == "none":
                    continue
                add(
                    MOTION,
                    line,
                    "%s states %s: %s" % (selector, property_name, value),
                    True,
                )
                continue
            if property_name != "scroll-behavior":
                continue
            if value.lower() == "auto":
                continue
            add(
                MOTION,
                line,
                "%s states %s: %s" % (selector, property_name, value),
                True,
            )


def border_width(value):
    """
    Returns the width that a border shorthand states. The width is the
    geometry of a border, so a state rule that repaints a boundary in
    another colour or in another style leaves the box of the element
    untouched. A shorthand that omits the width resolves to the medium
    width of CSS.
    """
    for token in value.split():
        if BORDER_WIDTH_PATTERN.match(token):
            return token
    return "medium"


def audit_fixed(selector, declarations, line, add):
    """
    Reports a fixed box outside the pinned controls of the site. The skip
    link and the back to top control hold the viewport, and the viewer
    covers it, so no other box of a page leaves the flow.
    """
    for property_name, value in declarations:
        if property_name != "position":
            continue
        if value.lower() != "fixed":
            continue
        for name in selector_names(selector):
            if resolved_selector(name) in FIXED_SELECTORS:
                continue
            add(
                FIXED_ELEMENT,
                line,
                "%s states position: fixed" % name,
                True,
            )


def audit_italic(selector, declarations, line, add):
    """
    Reports a synthetic italic of the stylesheet. The site states emphasis
    with weight, so an italic of a site element marks a measure that has
    left the typography of the site.
    """
    for property_name, value in declarations:
        if property_name != "font-style":
            continue
        if value.lower() not in ITALIC_STYLES:
            continue
        add(
            ITALIC,
            line,
            "%s states %s: %s" % (selector, property_name, value),
            True,
        )


def _collect_sticky_rules(rules):
    """
    Returns the selectors that state a sticky position and the clearance
    that the sheet states for its jump targets. The print sheet states
    the flow of a page, so its rules stand outside the pass.
    """
    sticky = set()
    clearance = {}
    for media, selector, declarations, _line in rules:
        if RAMP_PRINT in media.lower():
            continue
        for name in selector_names(selector):
            resolved = resolved_selector(name)
            for property_name, value in declarations:
                if property_name == "position":
                    if value.lower() == "sticky":
                        sticky.add(resolved)
                    continue
                if property_name not in STICKY_PROPERTIES:
                    continue
                clearance[(resolved, property_name)] = value
    return sticky, clearance


def audit_sticky(rules, add):
    """
    Verifies that a sticky column heading holds the reading viewport and
    that every jump target states the clearance of the bars above it. The
    print sheet states the flow of a page, so its rules stand outside the
    pass.
    """
    sticky, clearance = _collect_sticky_rules(rules)
    for name in STICKY_HEADING_SELECTORS:
        if name in sticky:
            continue
        add(
            STICKY_CLEARANCE,
            0,
            "%s states no sticky position" % name,
            True,
        )
    for name, property_name in STICKY_CLEARANCE_TARGETS:
        value = clearance.get((name, property_name))
        if value is not None and not zero_length(value):
            continue
        add(
            STICKY_CLEARANCE,
            0,
            "the sheet states no %s clearance on %s"
            % (property_name, name),
            True,
        )


def audit_state(selector, declarations, resting, line, add):
    """
    Reports every layout property that a state rule changes against the
    resting rule of the same selector. A border is compared by its width,
    because the colour and the style of a boundary repaint it without
    resizing it.
    """
    stripped = " ".join(PSEUDO_PATTERN.sub("", selector).split())
    settled = resting.get(stripped, {})
    for property_name, value in declarations:
        if property_name not in SHIFT_PROPERTIES:
            continue
        lowered = value.lower()
        if lowered in CASCADE_VALUES:
            continue
        resting_value = settled.get(property_name)
        if property_name in BORDER_SHORTHANDS:
            lowered = border_width(lowered)
            if resting_value is not None:
                resting_value = border_width(resting_value)
        if resting_value == lowered:
            continue
        add(
            WOBBLE,
            line,
            "%s changes %s to %s" % (selector, property_name, value),
            True,
        )


def _collect_resting_styles(rules):
    """
    Returns the declared value of every layout property at rest, keyed by
    selector and property. A state rule states a change against the
    resting rule of the same selector, so it stands outside the map.
    """
    resting = {}
    for _media, selector, declarations, _line in rules:
        for name in selector_names(selector):
            if PSEUDO_PATTERN.search(name):
                continue
            entry = resting.setdefault(name, {})
            for property_name, value in declarations:
                if property_name in SHIFT_PROPERTIES:
                    entry[property_name] = value.lower()
    return resting


def _record_resting_contracts(resolved, declarations, chips, excluded):
    """
    Records the resting boundary of a jump chip and the resting
    selection of a no-paste control.
    """
    if resolved in CHIP_SELECTORS:
        for property_name, value in declarations:
            if property_name in BORDER_SHORTHANDS:
                chips[resolved] = span_width(value)
    if resolved in NO_PASTE_SELECTORS:
        for property_name, value in declarations:
            if property_name == "user-select":
                excluded[resolved] = value.lower()


def _audit_resting_selector(name, declarations, line, ramps, chips,
                            excluded, add):
    """
    Runs the resting passes of one selector, records the contracts that
    it states, and returns True when it is the content anchor with its
    underline declared at rest.
    """
    audit_indent(name, declarations, line, add)
    audit_anchor_box(name, declarations, line, add)
    audit_chip(name, declarations, line, add)
    audit_line(name, declarations, line, add)
    resolved = resolved_selector(name)
    content_anchor = False
    if resolved == CONTENT_ANCHOR:
        if any(
            property_name == "text-decoration-color"
            for property_name, value in declarations
        ):
            content_anchor = True
    if anchor_selector(name):
        audit_underline(name, declarations, line, add, ramps)
    _record_resting_contracts(resolved, declarations, chips, excluded)
    return content_anchor


def _audit_rule_selectors(names, declarations, resting, ramps, line,
                          chips, excluded, add):
    """
    Runs the selector passes of one rule and returns True when a resting
    selector of the rule is the content anchor with its underline.
    """
    content_anchor = False
    for name in names:
        if PSEUDO_PATTERN.search(name):
            audit_state(name, declarations, resting, line, add)
            continue
        if _audit_resting_selector(
            name, declarations, line, ramps, chips, excluded, add
        ):
            content_anchor = True
    return content_anchor


def _report_missing_style_contracts(content_anchor, chips, excluded, add):
    """
    Reports the content anchor underline, the chip boundary, and the
    no-paste selection that the sheet never states.
    """
    if not content_anchor:
        add(
            CONTRAST,
            0,
            "%s states no text-decoration-color at rest" % CONTENT_ANCHOR,
            True,
        )

    for name in sorted(CHIP_SELECTORS):
        width = chips.get(name)
        if width == CHIP_BORDER_WIDTH:
            continue
        add(
            CHIP,
            0,
            "%s states no %s boundary at rest"
            % (name, CHIP_BORDER_WIDTH),
            True,
        )

    for name in sorted(NO_PASTE_SELECTORS):
        if excluded.get(name) == "none":
            continue
        add(
            SELECTION,
            0,
            "%s states no user-select: none" % name,
            True,
        )


def audit_styles(css_text, base_line, add):
    """
    Runs the palette, grid, offset, indent, anchor, chip, line, contrast,
    exclusion, stability, ramp, underline, focus, motion, fixed, italic,
    and sticky passes over one stylesheet and reports every defect that it
    holds.
    """
    css_text = blank_comments(css_text)
    rules = []
    for media, selector, body, offset in split_rules_with_media(css_text):
        line = base_line + css_text.count("\n", 0, offset)
        rules.append((media, selector, declarations_of(body), line))

    ramps = audit_ramps(rules, add)
    audit_motion(css_text, rules, base_line, add)
    audit_focus(rules, add)
    audit_sticky(rules, add)

    resting = _collect_resting_styles(rules)
    chips = {}
    excluded = {}
    content_anchor = False
    for _media, selector, declarations, line in rules:
        names = selector_names(selector)
        if not names:
            continue
        audit_palette(names[0], declarations, line, add)
        audit_grid(names[0], declarations, line, add)
        audit_offsets(names[0], declarations, line, add)
        audit_contrast(names[0], declarations, line, add)
        audit_fixed(selector, declarations, line, add)
        audit_italic(selector, declarations, line, add)
        if _audit_rule_selectors(
            names,
            declarations,
            resting,
            ramps,
            line,
            chips,
            excluded,
            add,
        ):
            content_anchor = True

    _report_missing_style_contracts(content_anchor, chips, excluded, add)


class PageScanner(HTMLParser):
    """
    Collects the anchors, the jump chips, the identifiers, the headings,
    the table geometry, the landmarks, the images, the inline styles, the
    colour tokens of the element attributes, and the encoding defects of
    one generated page. The rules of a page stand in the stylesheet of the
    site, so a style block of the page is held as a defect of the page
    rather than parsed as a sheet.
    """

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.links = []
        self.chips = []
        self.identifiers = set()
        self.titles = []
        self.defects = []
        self.stray = []
        self.headings = []
        self.tables = []
        self.style_blocks = []
        self.inline = []
        self.attribute_colours = []
        self.boilerplate = []
        self.legacy_blocks = []
        self.legacy_sections = []
        self.column_lists = []
        self.empty_summaries = []
        self.sheets = []
        self.cards = []
        self.snapshot_alt_missing = []
        self.snapshot_orphans = []
        self.images = []
        self.languages = []
        self.italics = []
        self.inline_italics = []
        self.inline_motion = []
        self.inline_fixed = []
        self.first_anchor = None
        self.skip_links = []
        self.landmarks = []
        self.navs = []
        self.mains = []
        self.current_sections = []
        self.nav_links = []
        self.modal = None
        self.modal_live = False
        self.thumbs = []
        self.cells = []
        self.metas = []
        self.has_head = False
        self._card_stack = []
        self._chip_stack = []
        self._style_depth = 0
        self._layers = []
        self._table_stack = []
        self._summary_stack = []
        self._snapshot_stack = []
        self._order = 0
        self._modal_depth = 0
        self._strip_depth = 0

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        self._record_open(tag, attrs, line)
        self._open_element(tag, attrs, line)
        classes = self._classes(attrs)
        if CHIP_CLASS in classes:
            self._chip_stack.append(
                {
                    "tag": tag,
                    "href": self._attribute(attrs, "href") or "",
                    "line": line,
                    "text": [],
                }
            )
        if SOURCE_CARD_CLASS in classes:
            self._card_stack.append(
                {
                    "tag": tag,
                    "id": self._attribute(attrs, "id") or "",
                    "line": line,
                    "number_tag": None,
                    "number": [],
                }
            )
        elif self._card_stack and SOURCE_NUMBER_CLASS in classes:
            card = self._card_stack[-1]
            card["number_tag"] = tag
            card["number"] = []

    def handle_startendtag(self, tag, attrs):
        line = self.getpos()[0]
        self._record_open(tag, attrs, line)
        self._open_element(tag, attrs, line)

    def handle_data(self, data):
        if self._style_depth:
            return
        if not self._in_script():
            self._check_text(data, "text")
        for chip in self._chip_stack:
            chip["text"].append(data)
        if self._card_stack:
            card = self._card_stack[-1]
            if card["number_tag"]:
                card["number"].append(data)

    def _open_snapshot(self, line):
        """
        Opens the portrait division of one record and holds the line and
        the alternate text of it until the division closes. A portrait
        belongs beside the summary of its record, so a division that
        states no summary layout and no union card above it stands as a
        block of the page content rather than beside the record.
        """
        self._snapshot_stack.append(
            {
                "line": line,
                "divisions": 1,
                "images": 0,
                "alt": False,
            }
        )
        holders = [layer[4] for layer in self._layers if len(layer) > 4]
        if any(
            SUMMARY_LAYOUT_CLASS in names or FAMILY_CARD_CLASS in names
            for names in holders
        ):
            return
        self.snapshot_orphans.append(line)

    def _close_snapshot(self):
        """
        Closes one portrait division and records the absence of the
        alternate text of an image that the division holds. A division
        that carries a video, a document, or a notice rather than an
        image states no image to describe.
        """
        entry = self._snapshot_stack[-1]
        entry["divisions"] -= 1
        if entry["divisions"] > 0:
            return
        self._snapshot_stack.pop()
        if entry["images"] and not entry["alt"]:
            self.snapshot_alt_missing.append(entry["line"])

    def _in_script(self):
        """
        Returns True while the position under scan holds the body of a
        script element, whose text is executable code rather than the data
        of the page.
        """
        return bool(self._layers) and self._layers[-1][0] == "script"

    def _in_nav(self):
        """Returns True while the position under scan holds the tabs."""
        return any(
            layer[2] == NAV_IDENTIFIER for layer in self._layers
        )

    def _in_snapshot(self):
        """Returns True while the position under scan holds a portrait."""
        return any(SNAPSHOT_CLASS in layer[4] for layer in self._layers)

    def _in_wrapper(self):
        """
        Returns True while the position under scan holds an anchor or a
        button, which is the control of a thumbnail.
        """
        return any(layer[0] in THUMB_WRAPPERS for layer in self._layers)

    def _authorial(self, classes):
        """
        Returns True when an element states authorial note content, either
        through its own class or through the note that holds it.
        """
        if AUTHORIAL_CLASS in classes:
            return True
        return bool(self._layers) and self._layers[-1][3]

    def handle_endtag(self, tag):
        if self._modal_depth:
            self._modal_depth -= 1
        if self._strip_depth:
            self._strip_depth -= 1
        if tag == "style" and self._style_depth:
            self._style_depth -= 1
        if tag == "table" and self._table_stack:
            self.tables.append(self._table_stack.pop())
        if tag == "dl" and self._summary_stack:
            summary = self._summary_stack.pop()
            if not summary["rows"]:
                self.empty_summaries.append(summary["line"])
        if tag == "div" and self._snapshot_stack:
            self._close_snapshot()
        self._close_element(tag)
        self._close_source_card(tag)
        self._close_jump_chip(tag)

    def _close_source_card(self, tag):
        """
        Closes the sequence number and the card of one source citation
        when the closing tag belongs to them.
        """
        if not self._card_stack:
            return
        card = self._card_stack[-1]
        if card["number_tag"] == tag:
            self.cards.append(
                (
                    card["id"],
                    " ".join("".join(card["number"]).split()),
                    card["line"],
                )
            )
            card["number_tag"] = None
        elif card["tag"] == tag:
            self._card_stack.pop()

    def _close_jump_chip(self, tag):
        """
        Closes the label of one jump chip and records it when the closing
        tag belongs to the chip.
        """
        if not self._chip_stack:
            return
        chip = self._chip_stack[-1]
        if chip["tag"] != tag:
            return
        self._chip_stack.pop()
        label = " ".join("".join(chip["text"]).split())
        self.chips.append((label, chip["href"], chip["line"]))

    def _record_open(self, tag, attrs, line):
        """
        Records the anchors, the identifiers, the headings, the table
        geometry, the landmarks, the images, and the attribute text of one
        opening element.
        """
        self._order += 1
        order = self._order
        self._record_attrs_text(attrs)
        classes = self._classes(attrs)
        identifier = self._attribute(attrs, "id")
        self._record_document_meta(tag, attrs, line)
        self._record_title(tag, attrs, classes, line)
        if tag == "a":
            self._record_anchor(attrs, classes, line, order)
        if tag in LANDMARK_TAGS:
            self._record_landmark(tag, attrs, identifier, line, order)
        self._record_modal_and_strip(tag, attrs, classes, identifier, line)
        self._record_media_and_typography(
            tag, attrs, classes, identifier, line
        )
        self._record_identifier(identifier, line)
        self._record_structure_markers(tag, classes, line)
        self._record_snapshot_open(tag, attrs, classes, line)
        self._record_table_tag(tag, attrs, classes, line)

    def _record_attrs_text(self, attrs):
        """Checks the value of every attribute of one element."""
        for name, value in attrs:
            if value:
                self._check_text(value, "attribute %s" % name)

    def _record_document_meta(self, tag, attrs, line):
        """
        Records the language of the document, the description metas, and
        the stylesheet links of one element.
        """
        if tag == "html":
            self.languages.append((line, self._attribute(attrs, "lang")))
        if tag == "head":
            self.has_head = True
        if tag == "meta":
            self.metas.append(
                (
                    line,
                    self._attribute(attrs, "name") or "",
                    self._attribute(attrs, "content") or "",
                )
            )
        if tag == "link":
            relations = (self._attribute(attrs, "rel") or "").lower()
            if "stylesheet" in relations:
                self.sheets.append(
                    (
                        relations,
                        self._attribute(attrs, "href") or "",
                        line,
                    )
                )

    def _record_title(self, tag, attrs, classes, line):
        """Records the title attribute of one element."""
        title = self._attribute(attrs, "title")
        if title is not None:
            self.titles.append((line, tag, classes, self._in_snapshot()))

    def _record_anchor(self, attrs, classes, line, order):
        """
        Records the target, the tab state, and the skip control of one
        anchor.
        """
        href = self._attribute(attrs, "href") or ""
        if self._attribute(attrs, "href") is not None:
            self.links.append((href, line))
        if self.first_anchor is None:
            self.first_anchor = (href, classes, line, order)
        if self._in_nav():
            self.nav_links.append((href, line, order))
        if CURRENT_CLASS in classes:
            self.current_sections.append(
                (
                    href,
                    self._attribute(attrs, "aria-current") or "",
                    self._in_nav(),
                    line,
                )
            )
        if SKIP_CLASS in classes:
            self.skip_links.append((href, line, order))

    def _record_landmark(self, tag, attrs, identifier, line, order):
        """
        Records one landmark of the page, and the name of a tab bar or
        the focus target of the main content.
        """
        self.landmarks.append((tag, line, order))
        if tag == "nav":
            label = self._attribute(attrs, "aria-label") or ""
            named = self._attribute(attrs, "aria-labelledby") or ""
            self.navs.append((line, bool(label.strip() or named.strip())))
        elif tag == "main":
            self.mains.append(
                (
                    line,
                    identifier or "",
                    self._attribute(attrs, "tabindex"),
                )
            )

    def _record_modal_and_strip(self, tag, attrs, classes, identifier,
                                line):
        """
        Records the viewer role and the live region of the viewer, and
        the depth of the citation strip and of the viewer division that
        one opening element enters.
        """
        if identifier == MODAL_IDENTIFIER:
            self.modal = (
                line,
                self._attribute(attrs, "role") or "",
                self._attribute(attrs, "aria-modal") or "",
                self._attribute(attrs, "aria-label") or "",
                self._attribute(attrs, "aria-labelledby") or "",
            )
            self._modal_depth = 1
        elif self._modal_depth and tag not in VOID_ELEMENTS:
            self._modal_depth += 1
        if self._modal_depth:
            live = (self._attribute(attrs, "aria-live") or "").lower()
            atomic = (self._attribute(attrs, "aria-atomic") or "").lower()
            if live.strip() == "polite" and atomic.strip() == "true":
                self.modal_live = True
        if STRIP_CLASS in classes:
            self._strip_depth = 1
        elif self._strip_depth and tag not in VOID_ELEMENTS:
            self._strip_depth += 1


    def _record_media_and_typography(self, tag, attrs, classes,
                                     identifier, line):
        """
        Records one image, its thumbnail control, one italic element,
        and one table heading cell.
        """
        if tag == "img":
            self.images.append(
                (
                    line,
                    self._attribute(attrs, "alt"),
                    identifier or "",
                    classes,
                )
            )
            if THUMB_CLASS in classes:
                self.thumbs.append(
                    (
                        line,
                        self._attribute(attrs, "onclick") is not None,
                        self._strip_depth > 0 and not self._in_wrapper(),
                    )
                )
        if tag in ITALIC_TAGS:
            self.italics.append((line, tag, self._authorial(classes)))
        if tag == "th":
            self.cells.append(
                (
                    line,
                    self._attribute(attrs, "scope") or "",
                    self._authorial(()),
                )
            )

    def _record_identifier(self, identifier, line):
        """
        Records one identifier of the page, and the description
        identifier of the legacy index as boilerplate.
        """
        if not identifier:
            return
        self.identifiers.add(identifier)
        if identifier == DESCRIPTION_IDENTIFIER:
            self.boilerplate.append(line)

    def _record_structure_markers(self, tag, classes, line):
        """
        Records the legacy subsection and column list, the summary row
        list, one heading, and the depth of a style block.
        """
        if tag == "div" and LEGACY_SECTION_CLASS in classes:
            self.legacy_sections.append(line)
        if tag == "ol" and LEGACY_LIST_CLASS in classes:
            self.column_lists.append(line)
        if tag == "dl" and SUMMARY_CLASS in classes:
            self._summary_stack.append({"line": line, "rows": 0})
        elif tag == "dt" and self._summary_stack:
            self._summary_stack[-1]["rows"] += 1
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append((int(tag[1]), line))
        if tag == "style":
            self._style_depth += 1
            self.style_blocks.append(line)

    def _record_snapshot_open(self, tag, attrs, classes, line):
        """
        Opens the portrait division of one record, counts the divisions
        that it holds, and records the alternate text of its images.
        """
        if tag == "div" and SNAPSHOT_CLASS in classes:
            self._open_snapshot(line)
        elif tag == "div" and self._snapshot_stack:
            self._snapshot_stack[-1]["divisions"] += 1
        if tag == "img" and self._snapshot_stack:
            entry = self._snapshot_stack[-1]
            entry["images"] += 1
            alt = self._attribute(attrs, "alt")
            if alt is not None and alt.strip():
                entry["alt"] = True

    def _record_table_tag(self, tag, attrs, classes, line):
        """
        Records one table of the page, the rows of the table, and the
        spans of one cell. A legacy record table stands as a block of the
        page content.
        """
        if tag == "table":
            if RECORD_TABLE_CLASS in classes:
                self.legacy_blocks.append(line)
            self._table_stack.append(
                {"line": line, "rows": [], "row": None, "head": False}
            )
        elif tag in ("thead", "tbody", "tfoot") and self._table_stack:
            self._table_stack[-1]["head"] = tag == "thead"
        elif tag == "tr" and self._table_stack:
            table = self._table_stack[-1]
            row = {"line": line, "head": table["head"], "cells": []}
            table["rows"].append(row)
            table["row"] = row
        elif tag in ("td", "th") and self._table_stack:
            table = self._table_stack[-1]
            if table["row"] is not None:
                table["row"]["cells"].append(
                    (
                        self._span(attrs, "colspan"),
                        self._span(attrs, "rowspan"),
                    )
                )

    def _open_element(self, tag, attrs, line):
        """
        Records the inline style of one element against the surface that
        the element inherits, reads the colour tokens of the attributes of
        the element, and opens the surface, the identity, and the classes
        of the element. An element inside authorial note content states
        the family, the size, and the colour of the record rather than of
        the site, so its declarations are held by the stylesheet of the
        note alone and are read by no pass of this scanner.
        """
        base = self._surface()
        authorial = False
        if self._layers:
            authorial = self._layers[-1][3]
        if AUTHORIAL_CLASS in self._classes(attrs):
            authorial = True
        style = self._attribute(attrs, "style")
        declarations = declarations_of(style) if style else []
        surface = base
        if style:
            if not authorial:
                self.inline.append(
                    (
                        "the inline style of a %s" % tag,
                        declarations,
                        base,
                        line,
                    )
                )
            surface = self._resolved_surface(declarations, base)
        if not authorial:
            self._check_colour_attributes(tag, attrs, line, declarations)
            self._check_inline_style(declarations, line)
        if tag not in VOID_ELEMENTS:
            identifier = self._attribute(attrs, "id") or ""
            self._layers.append(
                (
                    tag,
                    surface,
                    identifier,
                    authorial,
                    self._classes(attrs),
                )
            )

    @staticmethod
    def _resolved_surface(declarations, base):
        """
        Returns the surface that a style paints over the base surface
        that the element inherits. A translucent colour composites over
        the base, and a declaration outside the properties of a surface
        leaves it untouched.
        """
        for property_name, value in declarations:
            if property_name not in SURFACE_PROPERTIES:
                continue
            tokens = [
                token
                for token in colour_tokens(value)
                if token[1] in PALETTE
            ]
            if not tokens:
                continue
            channel = rgb_triple(tokens[0][1])
            if tokens[0][2] < 1.0:
                channel = composite_channels(
                    channel, tokens[0][2], base
                )
            return channel
        return base

    def _check_inline_style(self, declarations, line):
        """
        Records the italic, moving, and fixed declarations of an inline
        style. The style of authorial note content stands outside the
        pass, because it states the typography of the record.
        """
        for property_name, value in declarations:
            lowered = value.lower()
            if property_name == "font-style" and lowered in ITALIC_STYLES:
                self.inline_italics.append(line)
            elif property_name in MOTION_PROPERTIES and lowered != "none":
                self.inline_motion.append(
                    (line, property_name, value)
                )
            elif property_name == "position" and lowered == "fixed":
                self.inline_fixed.append(line)

    def _check_colour_attributes(self, tag, attrs, line, declarations):
        """
        Records every colour that an attribute of one element states. A
        colour property of an inline style reaches the declaration pass
        alone, so the other properties of that style and every
        presentation attribute of the element are read here. A theme
        colour that reaches the document rather than a stylesheet is held
        with the theme that declares it, and any other colour is held as
        an unauthorized token of the page.
        """
        for property_name, value in declarations:
            if property_name in COLOUR_PROPERTIES:
                continue
            self._record_colours(tag, "style", value, line)
        for name, value in attrs:
            if not value or name == "style":
                continue
            if name not in COLOUR_ATTRIBUTES:
                continue
            self._record_colours(tag, name, value, line)

    def _record_colours(self, tag, name, value, line):
        """Records every colour that the value of one attribute states."""
        for raw, code, _dummy_alpha in colour_tokens(value):
            if code in PALETTE:
                continue
            self.attribute_colours.append(
                (line, tag, name, raw, LEGACY_COLOURS.get(code))
            )

    def _close_element(self, tag):
        """Closes the surface of one element and of its children."""
        if tag in VOID_ELEMENTS:
            return
        for index in range(len(self._layers) - 1, -1, -1):
            if self._layers[index][0] == tag:
                del self._layers[index:]
                return

    def _surface(self):
        """Returns the surface colour that the page paints at this point."""
        if self._layers:
            return self._layers[-1][1]
        return rgb_triple(CANVAS_SURFACE)

    def _check_text(self, text, where):
        """
        Records a defect for every encoding artifact held by text, for
        every tag fragment that a page presents as its own data, and for
        the sentence that opens the boilerplate description of a
        directory page.
        """
        line = self.getpos()[0]
        for artifact, reason in ENCODING_ARTIFACTS:
            if artifact in text:
                self.defects.append((line, where, reason))
        for artifact in STRAY_ARTIFACTS:
            if artifact in text:
                self.stray.append((line, where, artifact))
        if DESCRIPTION_PREFIX in text:
            self.boilerplate.append(line)

    @staticmethod
    def _span(attrs, name):
        """Returns the span that a cell declares, defaulting to one."""
        value = PageScanner._attribute(attrs, name)
        try:
            span = int(value)
        except (TypeError, ValueError):
            return 1
        return max(1, span)

    @staticmethod
    def _attribute(attrs, name):
        for key, value in attrs:
            if key == name and value is not None:
                return value
        return None

    @staticmethod
    def _classes(attrs):
        value = PageScanner._attribute(attrs, "class")
        if not value:
            return ()
        return tuple(value.split())

def collect_pages(root):
    """
    Returns the sorted list of generated pages held beneath root.
    """
    pages = []
    for folder, subfolders, names in os.walk(root):
        subfolders.sort()
        for name in sorted(names):
            if name.lower().endswith(PAGE_SUFFIXES):
                pages.append(os.path.join(folder, name))
    return pages


def resolve_target(root, page, href):
    """
    Returns the file system path that an anchor targets, or None when
    the anchor points outside the generated site or at its own
    document. A root relative path resolves from root, and every other
    path resolves from the folder of the linking page.
    """
    target = href.strip()
    if not target or target.startswith("#"):
        return None
    parts = urlsplit(target)
    if parts.scheme.lower() in EXTERNAL_SCHEMES:
        return None
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path).replace("\\", "/")
    if not path:
        return None
    if path.startswith("/"):
        base = root
        path = path.strip("/")
    else:
        base = os.path.dirname(page)
    segments = [
        segment for segment in path.split("/") if segment not in ("", ".")
    ]
    if not segments:
        return None
    return os.path.normpath(os.path.join(base, *segments))


def table_widths(table):
    """
    Returns the row and the occupied column count of every row of one
    table, honouring the column and row spans that its cells declare.
    """
    carried = {}
    widths = []
    for row in table["rows"]:
        for column in list(carried):
            carried[column] -= 1
            if carried[column] <= 0:
                del carried[column]
        column = 0
        for colspan, rowspan in row["cells"]:
            while column in carried:
                column += 1
            if rowspan > 1:
                for offset in range(colspan):
                    carried[column + offset] = rowspan
            column += colspan
        while column in carried:
            column += 1
        widths.append((row, column))
    return widths


def audit_tables(tables, add):
    """
    Reports every row of another occupied width than the header row of
    its own table.
    """
    for table in tables:
        widths = table_widths(table)
        if len(widths) < 2:
            continue
        header = None
        for row, width in widths:
            if row["head"]:
                header = width
                break
        if header is None:
            header = widths[0][1]
        if header < 2:
            continue
        for row, width in widths:
            if width == header:
                continue
            add(
                COLUMNS,
                row["line"],
                "the table of line %d states %d columns in its header "
                "and %d in this row" % (table["line"], header, width),
                False,
            )


def audit_headings(headings, add):
    """
    Verifies that the headings of a page descend one level at a time from
    the title of the site. The title states the first level, so the first
    heading beneath it states the second level, and a section that opens
    two levels beneath the heading above it reads as a section of nothing.
    A page that states no title of the site opens its outline at the level
    of its first heading, and a page whose outline is one heading alone
    stays valid.
    """
    stack = []
    root = None
    for level, line in headings:
        while stack and stack[-1] > level:
            stack.pop()
        if not stack:
            if root is None:
                root = level
            elif level < root:
                add(
                    HIERARCHY,
                    line,
                    "h%d rises above the root h%d of the page"
                    % (level, root),
                    False,
                )
                root = level
            stack.append(level)
            continue
        top = stack[-1]
        if level == top:
            continue
        if level != top + 1:
            add(
                HIERARCHY,
                line,
                "h%d follows h%d without an h%d between them"
                % (level, top, top + 1),
                False,
            )
        stack.append(level)

def audit_sheets(sheets, add):
    """
    Verifies that a page states the stylesheet of the site and no sheet of
    the legacy report. The generated site carries its presentation in one
    stylesheet file beneath the css folder of the site root, so a page that
    states no link to that file reaches a browser with no design system,
    and a link to a theme sheet marks a presentation layer that has
    escaped the document head seam.
    """
    states_site_sheet = False
    for relations, href, line in sheets:
        path = urlsplit(href).path.replace("\\", "/")
        if path.endswith(SITE_SHEET):
            states_site_sheet = True
            continue
        if not LEGACY_SHEET_PATTERN.search(path):
            continue
        add(
            LEGACY_SHEET,
            line,
            "the page links the legacy stylesheet %s through a %s relation"
            % (href, relations),
            False,
        )
    if not states_site_sheet:
        add(
            MISSING_SHEET,
            0,
            "the page states no link to the stylesheet %s of the site"
            % SITE_SHEET,
            True,
        )


def audit_citations(cards, links, identifiers, add):
    """
    Verifies that the bibliography of a page states its entries in
    sequence. A source card holds the number of its own place in the
    list, the identifier of the card states that place, and every
    citation link of the body copy resolves to an identifier of the
    page.
    """
    position = 0
    for identifier, label, line in cards:
        position += 1
        place = identifier or "without identifier"
        if identifier != "sref%d" % position:
            add(
                SEQUENCE,
                line,
                "source card %s stands at position %d of the bibliography"
                % (place, position),
                False,
            )
        expected = "%d." % position
        if label != expected:
            add(
                SEQUENCE,
                line,
                "source card %s states the number %s rather than %s"
                % (place, label or "none", expected),
                False,
            )
    for href, line in links:
        if not href.startswith(SOURCE_FRAGMENT):
            continue
        if href[1:] in identifiers:
            continue
        add(
            SEQUENCE,
            line,
            "citation link %s resolves to no entry of the bibliography"
            % href,
            False,
        )


def audit_images(images, add):
    """
    Verifies that every image of a page states alternate text. A banner, a
    badge, and the image of a viewer slide state an empty text, because
    the page names them in words rather than in an image.
    """
    for line, alt, identifier, classes in images:
        if alt is None:
            add(
                IMAGE_ALT,
                line,
                "an image states no alternate text",
                False,
            )
            continue
        if alt.strip():
            continue
        if identifier == MAIN_IMAGE_IDENTIFIER:
            continue
        if DECORATIVE_CLASSES.intersection(classes):
            continue
        add(
            IMAGE_ALT,
            line,
            "an image states an empty alternate text",
            False,
        )


def audit_titles(titles, add):
    """
    Verifies that no element of a page states a tooltip. A record portrait
    and a gallery thumbnail state the description of their record in a
    tooltip, so an image of those roles keeps the attribute. An embedded
    preview frame keeps its title because the frame needs a name.
    """
    for line, tag, classes, snapshot in titles:
        if tag == "img" and (snapshot or THUMB_CLASS in classes):
            continue
        if tag == "iframe":
            continue
        add(
            TOOLTIP,
            line,
            "a %s element carries a title attribute" % tag,
            False,
        )


def valid_language(value):
    """
    Returns True when a value states a language tag of BCP 47, which
    carries no encoding suffix, no modifier, and no underscore.
    """
    if not value:
        return False
    text = value.strip()
    if not text:
        return False
    if any(marker in text for marker in ("_", ".", "@")):
        return False
    return text.casefold() not in POSIX_LANGUAGES


def audit_language(languages, add):
    """
    Verifies that the document states its language as a tag of BCP 47. A
    locale that carries an encoding, a modifier, or an underscore states
    the locale of a library rather than the language of a page.
    """
    if not languages:
        add(LANG_ATTR, 0, "the page states no html element", True)
        return
    for line, value in languages:
        if valid_language(value):
            continue
        add(
            LANG_ATTR,
            line,
            "the document states the language %s" % (value or "none"),
            True,
        )


def audit_italics(italics, add):
    """
    Reports an italic element outside authorial note content. The site
    states emphasis with weight, so a synthetic italic of a site element
    marks a measure that has left the typography of the site.
    """
    for line, tag, authorial in italics:
        if authorial:
            continue
        add(
            ITALIC,
            line,
            "a %s element stands outside authorial note content" % tag,
            False,
        )


def audit_skip_link(scanner, add):
    """
    Verifies that the first anchor of a page is the skip link, that the
    link reaches the content landmark, and that it precedes the header,
    the tabs, and the content of the page.
    """
    first = scanner.first_anchor
    if first is None:
        add(SKIP_LINK, 0, "the page states no skip link", True)
        return
    href, classes, line, order = first
    if SKIP_CLASS not in classes or href != SKIP_TARGET:
        add(
            SKIP_LINK,
            line,
            "the first anchor of the page is no skip link to %s"
            % SKIP_TARGET,
            True,
        )
        return
    for tag in ("header", "nav", "main"):
        places = [entry[2] for entry in scanner.landmarks if entry[0] == tag]
        if not places or min(places) > order:
            continue
        add(
            SKIP_LINK,
            line,
            "the skip link follows the %s of the page" % tag,
            True,
        )
    if any(
        identifier == MAIN_IDENTIFIER and tabindex == MAIN_TABINDEX
        for _dummy_line, identifier, tabindex in scanner.mains
    ):
        return
    add(
        SKIP_LINK,
        0,
        "the page states no %s landmark with tabindex %s"
        % (MAIN_IDENTIFIER, MAIN_TABINDEX),
        True,
    )


def audit_landmarks(scanner, add):
    """
    Verifies that a page states its header, its content, and its footer as
    landmarks, that every bar of controls states an accessible name, and
    that the control of the current section states its own state.
    """
    present = {entry[0] for entry in scanner.landmarks}
    for tag in LANDMARK_REQUIRED:
        if tag in present:
            continue
        add(LANDMARK, 0, "the page states no %s landmark" % tag, True)
    for line, named in scanner.navs:
        if named:
            continue
        add(
            LANDMARK,
            line,
            "a navigation region states no accessible name",
            False,
        )
    for _dummy_href, current, inside, line in scanner.current_sections:
        if not inside or current == CURRENT_VALUE:
            continue
        add(
            LANDMARK,
            line,
            "the control of the current section states no "
            "aria-current of page",
            False,
        )


def audit_tab_order(scanner, add):
    """
    Verifies that the section tabs of a page state the surnames before the
    individuals, so the order of the visual row matches the order in which
    the keyboard walks it.
    """
    places = {}
    for href, line, order in scanner.nav_links:
        name = os.path.basename(urlsplit(href).path)
        if name not in TAB_TARGETS:
            continue
        if name in places:
            continue
        places[name] = (line, order)
    first = places.get(TAB_SURNAMES)
    second = places.get(TAB_INDIVIDUALS)
    if first is None or second is None:
        return
    if first[1] < second[1]:
        return
    add(
        TAB_ORDER,
        second[0],
        "the %s tab precedes the %s tab"
        % (TAB_INDIVIDUALS, TAB_SURNAMES),
        False,
    )


def audit_viewer(scanner, add):
    """
    Verifies that the media viewer states itself as a modal dialog with an
    accessible name and that it announces the slide that it states.
    """
    modal = scanner.modal
    if modal is None:
        return
    line, role, aria_modal, label, labelled = modal
    if role.strip().lower() != "dialog":
        add(DIALOG_ATTR, line, "the viewer states no role of dialog", False)
    if aria_modal.strip().lower() != "true":
        add(
            DIALOG_ATTR,
            line,
            "the viewer states no aria-modal of true",
            False,
        )
    if not (label.strip() or labelled.strip()):
        add(
            DIALOG_ATTR,
            line,
            "the viewer states no accessible name",
            False,
        )
    if scanner.modal_live:
        return
    add(
        LIVE_REGION,
        line,
        "the viewer states no polite live region that announces a slide",
        False,
    )


def audit_thumbs(thumbs, add):
    """
    Verifies that a thumbnail of a gallery strip states a control of its
    own. A thumbnail opens the viewer from the keyboard and through an
    assistive technology, so it stands inside an anchor or a button and
    carries no inline handler.
    """
    for line, handler, bare in thumbs:
        if handler:
            add(
                THUMB_CONTROL,
                line,
                "a thumbnail states an inline event handler",
                False,
            )
        if not bare:
            continue
        add(
            THUMB_CONTROL,
            line,
            "a thumbnail of a strip stands outside an anchor and a button",
            False,
        )


def audit_scopes(cells, add):
    """
    Verifies that a heading cell states the cells that it governs. A cell
    of an authorial note belongs to the record, so its table stands
    outside the pass.
    """
    for line, scope, authorial in cells:
        if authorial:
            continue
        if scope.strip().lower() in TABLE_SCOPES:
            continue
        add(
            TABLE_SCOPE,
            line,
            "a heading cell states no scope of its cells",
            False,
        )


def audit_description(metas, has_head, add):
    """
    Verifies that a page states a description meta tag with content, so a
    search engine states the summary of the record that the page
    presents. A document that states no head is a frame of a page rather
    than a page of the site, and no description reaches a frame.
    """
    if not has_head:
        return
    described = [
        content
        for _dummy_line, name, content in metas
        if name.casefold() == "description"
    ]
    if any(content.strip() for content in described):
        return
    line = metas[0][0] if metas else 1
    add(
        DESCRIPTION,
        line,
        "the page states no description meta tag",
        True,
    )


def finding_adder(findings, shared, subject):
    """
    Returns a function that appends one finding for a subject of the scan,
    which is a page of the site or the stylesheet of the site. A defect
    that every page of the site carries is kept once.
    """

    def add(category, line, message, shared_finding):
        """
        Appends one finding, and keeps a single occurrence of a defect
        that every page of the site carries.
        """
        if shared_finding:
            key = (category, message)
            if key in shared:
                return
            shared.add(key)
        findings.append((category, subject, line, message))

    return add


def _audit_page_inline_and_attrs(scanner, add):
    """
    Runs the declaration passes over the inline styles of one page,
    reports the colour tokens that its attributes state, and reports the
    italic, moving, and fixed declarations of its inline styles.
    """
    for label, declarations, base, line in scanner.inline:
        audit_palette(label, declarations, line, add)
        audit_grid(label, declarations, line, add)
        audit_offsets(label, declarations, line, add)
        audit_contrast(label, declarations, line, add, base)

    for line, tag, name, raw, theme in scanner.attribute_colours:
        if theme is None:
            add(
                TOKEN,
                line,
                "the %s attribute of a %s declares the colour %s"
                % (name, tag, raw),
                True,
            )
            continue
        add(
            LEGACY,
            line,
            "the %s attribute of a %s paints the %s theme colour %s"
            % (name, tag, theme, raw.upper()),
            True,
        )

    for line in scanner.inline_italics:
        add(
            ITALIC,
            line,
            "an inline style states a synthetic italic",
            False,
        )

    for line, property_name, value in scanner.inline_motion:
        add(
            MOTION,
            line,
            "an inline style states %s: %s" % (property_name, value),
            False,
        )

    for line in scanner.inline_fixed:
        add(
            FIXED_ELEMENT,
            line,
            "an inline style states position: fixed",
            False,
        )


def _audit_page_links_and_chips(root, page, scanner, add):
    """
    Reports every anchor of one page that resolves to an absent target,
    and every jump chip that targets an absent anchor or repeats a label.
    """
    for href, line in scanner.links:
        target = resolve_target(root, page, href)
        if target is None:
            continue
        if os.path.isfile(target) or os.path.isdir(target):
            continue
        missing = os.path.relpath(target, root).replace("\\", "/")
        add(
            LINK,
            line,
            "%s resolves to absent target %s" % (href, missing),
            False,
        )

    labels = {}
    for label, href, line in scanner.chips:
        if href.startswith("#"):
            anchor = href[1:]
            if anchor and anchor not in scanner.identifiers:
                add(
                    TARGET,
                    line,
                    "chip %s targets absent anchor %s" % (label, href),
                    False,
                )
        if label in labels:
            add(
                DUPLICATE,
                line,
                "chip %s repeats the label of line %d"
                % (label, labels[label]),
                False,
            )
            continue
        labels[label] = line


def _audit_page_markers(scanner, text, add):
    """
    Reports the encoding defects and the stray tag text of one page,
    then the marker groups that it holds, then the legacy theme colours
    of its text.
    """
    for line, where, reason in scanner.defects:
        add(ENCODING, line, "%s in %s" % (reason, where), False)

    for line, where, artifact in scanner.stray:
        add(
            STRAY,
            line,
            "literal tag text %s in %s" % (artifact, where),
            False,
        )

    markers = (
        (
            scanner.style_blocks,
            INLINE_SHEET,
            "the page carries a style block of its own",
            True,
        ),
        (
            scanner.boilerplate,
            BOILERPLATE,
            "the page carries a description paragraph of the legacy index",
            False,
        ),
        (
            scanner.legacy_sections,
            LEGACY_SECTION,
            "a section carries the legacy subsection wrapper",
            False,
        ),
        (
            scanner.column_lists,
            COLUMN_LIST,
            "the page carries a column list of the legacy markup",
            False,
        ),
        (
            scanner.legacy_blocks,
            LEGACY_BLOCK,
            "the page carries a record table of the legacy markup",
            False,
        ),
        (
            scanner.empty_summaries,
            EMPTY_SUMMARY,
            "a summary list of the page states no row",
            False,
        ),
        (
            scanner.snapshot_alt_missing,
            IMAGE_ALT,
            "a portrait image states no alternate text",
            False,
        ),
        (
            scanner.snapshot_orphans,
            SNAPSHOT_CONTEXT,
            "a portrait division stands outside the summary layout and "
            "the union card of its record",
            False,
        ),
    )
    for lines, category, message, shared_flag in markers:
        for line in sorted(set(lines)):
            add(category, line, message, shared_flag)

    lowered = text.lower()
    for code, theme in LEGACY_COLOURS.items():
        if code in lowered:
            add(
                LEGACY,
                0,
                "the page text carries the %s theme colour %s"
                % (theme, code.upper()),
                True,
            )


def audit_page(root, page, findings, shared):
    """
    Appends a finding for every defect held by one page and returns the
    number of anchors, jump chips, tables, and headings that it holds.
    """
    with open(page, encoding="utf-8-sig", errors="replace") as handle:
        text = handle.read()

    scanner = PageScanner()
    scanner.feed(text)
    scanner.close()

    add = finding_adder(findings, shared, page)

    _audit_page_inline_and_attrs(scanner, add)

    audit_headings(scanner.headings, add)
    audit_tables(scanner.tables, add)
    audit_sheets(scanner.sheets, add)
    audit_citations(scanner.cards, scanner.links, scanner.identifiers, add)
    audit_images(scanner.images, add)
    audit_titles(scanner.titles, add)
    audit_language(scanner.languages, add)
    audit_italics(scanner.italics, add)
    audit_skip_link(scanner, add)
    audit_landmarks(scanner, add)
    audit_tab_order(scanner, add)
    audit_viewer(scanner, add)
    audit_thumbs(scanner.thumbs, add)
    audit_scopes(scanner.cells, add)
    audit_description(scanner.metas, scanner.has_head, add)

    _audit_page_links_and_chips(root, page, scanner, add)
    _audit_page_markers(scanner, text, add)

    return {
        "anchors": len(scanner.links),
        "chips": len(scanner.chips),
        "tables": len(scanner.tables),
        "headings": len(scanner.headings),
    }


def emit(text):
    """
    Writes one report line without raising an encoding error on a
    console that cannot represent the label of a jump chip.
    """
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    line = text.encode(encoding, "backslashreplace").decode(encoding)
    sys.stdout.write(line + "\n")


def report(root, pages, stats, findings):
    """
    Prints the audit summary and the ordered list of findings.
    """
    emit("CrispWeb output audit")
    emit("Target: %s" % root)
    emit("Pages: %d" % len(pages))
    emit("Anchors: %d" % stats["anchors"])
    emit("Jump chips: %d" % stats["chips"])
    emit("Tables: %d" % stats["tables"])
    emit("Headings: %d" % stats["headings"])
    emit("Stylesheets: %d" % stats["stylesheets"])
    emit(
        "Manual checks remaining: keyboard navigation and focus trapping, "
        "screen-reader live announcements, 320px/400% zoom reflow"
    )
    if not findings:
        emit("Result: clean")
        return

    emit("")
    ordered = sorted(
        findings, key=lambda item: (item[1], item[2], item[0])
    )
    for category, page, line, message in ordered:
        location = os.path.relpath(page, root).replace("\\", "/")
        if line > 0:
            location = "%s:%d" % (location, line)
        emit("FAIL [%s] %s: %s" % (category, location, message))

    counts = {}
    for finding in findings:
        counts[finding[0]] = counts.get(finding[0], 0) + 1
    emit("")
    for category in sorted(counts):
        emit("  %-22s %d" % (category, counts[category]))
    affected = len({finding[1] for finding in findings})
    emit(
        "Result: %d failure(s) across %d page(s)"
        % (len(findings), affected)
    )


def audit_site_sheet(root, findings, shared):
    """
    Reads the stylesheet of the site from the css folder of the site root
    and runs the stylesheet passes over it once. A site that holds no such
    file reaches a browser with no design system, so the absence of the
    file is reported as a defect of the site.
    """
    path = os.path.join(root, *SITE_SHEET.split("/"))
    if not os.path.isfile(path):
        findings.append(
            (
                MISSING_SHEET,
                path,
                0,
                "the site states no stylesheet at %s" % SITE_SHEET,
            )
        )
        return False
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        css_text = handle.read()
    audit_styles(css_text, 1, finding_adder(findings, shared, path))
    return True


def main(argv):
    """
    Audits the site held by the directory named on the command line and
    returns the exit code of the scan.
    """
    if len(argv) != 2:
        sys.stderr.write("usage: audit_output.py <site-directory>\n")
        return 1
    root = os.path.abspath(argv[1])
    if not os.path.isdir(root):
        sys.stderr.write("error: %s is not a directory\n" % argv[1])
        return 1
    pages = collect_pages(root)
    if not pages:
        sys.stderr.write("error: no page found beneath %s\n" % root)
        return 1

    findings = []
    shared = set()
    stats = {"anchors": 0, "chips": 0, "tables": 0, "headings": 0}
    stats["stylesheets"] = 1 if audit_site_sheet(root, findings, shared) else 0
    for page in pages:
        try:
            counted = audit_page(root, page, findings, shared)
        except OSError as error:
            findings.append((UNREADABLE, page, 0, str(error)))
            continue
        for key in stats:
            if key == "stylesheets":
                continue
            stats[key] += counted[key]

    report(root, pages, stats, findings)
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
