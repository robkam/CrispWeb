# CrispWeb Design Standard

CrispWeb presents a Gramps database as a static family history site. This document states how the site looks, how it behaves, and why. It is the authority for every presentation decision in the project: code, tests, and reviews follow it.

It is written for contributors. It is not shipped with the add-on, and it is not a user guide.

## 1. What the site is for

A reader arrives with a name, a place, or a date and wants the record. The site exists to put that record in front of them quickly and to let them move sideways to the next record without losing their place. Everything on a page either serves that movement or it is removed.

The goal is stated in established usability terms. ISO 9241-11:2018 judges a site by its effectiveness and efficiency in the context of use, ISO 9241-110:2020 names suitability for the task as the first interaction principle, WCAG 2.2 SC 2.4.5 Multiple Ways (Level AA) requires more than one route to the content, and Nielsen Norman Group Usability Heuristic #8 (Aesthetic and Minimalist Design) with the Modern Web Guidance content-first noise reduction guide removes what does not serve the movement.

## 2. What a page should feel like

A page should be quiet, tidy, and quick to read. The records are the point. The site is the shelf they sit on. Nothing moves, nothing opens on top of what you are reading, and no page looks different from its neighbours. One type family, one scale, one left edge, one palette, one hairline weight.

Consistency of this kind is stated in WCAG 2.2 SC 3.2.3 Consistent Navigation (Level AA) and SC 3.2.4 Consistent Identification (Level AA), and again in Pattern 4.2.3 Use a Consistent Visual Design of the W3C WAI guide Making Content Usable for People with Cognitive and Learning Disabilities.

The one view that leaves the page surface is the image viewer. It is a separate full-screen feature: it opens only when the reader asks for it, it closes on Escape, and it never opens itself.

Opening on request is WCAG 2.2 SC 3.2.5 Change on Request (Level AAA), the closing on Escape is Nielsen Norman Group Usability Heuristic #3 (User Control and Freedom), and the ban on layers over the page is the same group's article Overuse of Overlays together with the Modern Web Guidance dialog and motion guides.

## 3. Where the shape comes from

The layout loosely follows the classic reference-work pattern: a quiet frame, one wide column of text, a summary card at the top of each record, a row of tabs beneath the title, hairline rules between blocks, and small print arranged for comprehending at a glance without distractions.

The personal header, a banner with a badge and a name, follows the header of the familiar social profile style.

The palette is the ramp of the Tailwind colour system, slate by default, with simple alternatives chosen by the user when the site is generated.

The grid and the type discipline follow the International Typographic Style.

Only those traits are borrowed. Everything this site states about itself is in the rules below, and the rules below are the authority.

The presentation aims for the quiet composure of classic reference works: a single reading column with no sidebars, no floating infoboxes, and hairline card boundaries. Reference sites in this family are peers rather than sources: nothing is copied, and where an external example and this document disagree, this document wins.

One reading column is the measure that Butterick's Practical Typography states in Maxims of page layout and Line length, the column that the Nielsen Norman Group F-Shaped Pattern of Reading on the Web shows a reader scans, and the layout without a second rail that the Modern Web Guidance CSS layout and content-first noise reduction guides describe.

## 4. The quiet frame

The quiet frame is the page furniture: the header, the tab row, the margins, and the footer. It is stated in hairline weight and muted colour, so it never competes with the record. A quiet frame is noticed only when it is missing.

Foreground against background is the first maxim of page layout in Butterick's Practical Typography, visual hierarchy and grouping are ISO 9241-125:2017, and a frame that stays behind the content is Nielsen Norman Group Usability Heuristic #8 (Aesthetic and Minimalist Design).

## 5. The fixed rules

These are not preferences. A change that breaks one of them is a change to this document first, or it is not a CrispWeb change.

1. One type family. The system UI sans-serif. No second family, no web font, no icon font. Butterick's Practical Typography makes the case in System fonts and Maxims of page layout, and the Modern Web Guidance typography guide makes it for the screen.
2. One type scale, as stated in section 7. No size outside it. Butterick covers Point size and Headings, WCAG 2.2 SC 1.4.4 Resize Text (Level AA) and SC 1.4.12 Text Spacing (Level AA) require the scale to survive the reader's own text size, and the Modern Web Guidance respect OS text scale guide requires the same on the device.
3. One left edge. The 20px inset is shared by the site title, the tab row, the section banners, the cards, the roster rows, and the footer. Butterick's Grids states the alignment case, ISO 9241-125:2017 asks for consistent alignment and label positions, and the Nielsen Norman Group F-Shaped Pattern of Reading on the Web shows the left edge as the line a scan follows.
4. One hairline weight. Boundaries are one pixel. The rule colour is the palette rule token, and a stronger edge uses the next step of the ramp. Butterick's Rules & borders states the restraint, and WCAG 2.2 SC 1.4.11 Non-text Contrast (Level AA) sets the floor that the boundary of an active control still meets.
5. One palette at a time. The slate ramp, or its dark counterpart, never both. There is no accent hue, and colour never decorates. Text inside a note is authorial content and states its own colour; the palette governs the page, not the record. WCAG 2.2 SC 1.4.1 Use of Color (Level A) forbids a fact carried by hue alone, ISO 9241-125:2017 states the use of colour and coding, Butterick's Color covers the black-on-white page, and the Modern Web Guidance colour guide states the same.
6. No motion. No animation, no transition, no scroll effect, and no transform that changes with a state. A state change repaints colour and nothing else. A transform that draws a fixed shape, such as the chevron of a band that leads to another page, carries no state and is not motion. WCAG 2.2 SC 2.3.3 Animation from Interactions (Level AAA) and SC 2.2.2 Pause, Stop, Hide (Level A), the Nielsen Norman Group article Animation for Attention and Comprehension, and the Modern Web Guidance motion guide all point the same way.
7. Nothing covers text. No panel, menu, or control floats over the words of a record. The image viewer is the single exception, and it is a feature rather than furniture. WCAG 2.2 SC 1.4.10 Reflow (Level AA) and SC 2.4.11 Focus Not Obscured (Minimum) (Level AA) state it, and the Nielsen Norman Group article Overuse of Overlays agrees.
8. No tooltips. No element carries a title attribute, with three narrow exceptions: a media gallery or thumbnails-page thumbnail carries a title stating "Title (Format)", falling back to "filename (Format)" for an untitled record and omitting the format bracket when no format is known, a record portrait carries a title stating the title of the record or the name of its subject, omitted when the record states no title; and an embedded preview frame (iframe) carries a title naming its contents (for example, "PDF preview") because HTML5 requires it. Media directory rows carry no title because the title prints beside the preview, and alt holds the accessible description throughout. WCAG 2.2 SC 1.4.13 Content on Hover or Focus (Level AA) and SC 1.1.1 Non-text Content (Level A) constrain the narrow cases, and the Nielsen Norman Group Tooltip Guidelines state why a bare title attribute carries no accessible description.
9. No italics. The site never slants text of its own. Emphasis is carried by weight, colour tier, and position. Butterick's Bold or italic notes that italic sans-serif forms are weak and reduce legibility, and the W3C WAI cognitive accessibility guidance advises against italic text because the letters of a word run together.
10. Alt text on every image, in the terms of section 11. WCAG 2.2 SC 1.1.1 Non-text Content (Level A) requires it.
11. A fact is stated once per view. No duplicate column, no repeated heading, no summary that repeats the table beneath it. Nielsen Norman Group Usability Heuristic #8 (Aesthetic and Minimalist Design) and the W3C WAI guide Making Content Usable both treat a repeated or decorative element as a cost to the reader rather than information.
12. The site is static. There is no server, no search field, and no interaction that would need one. ISO 9241-110:2020 states the suitability of the task, WCAG 2.2 SC 2.4.5 Multiple Ways (Level AA) is met through the directories, the jump bars, and the cross-links, and the Modern Web Guidance search hidden content guide covers the disclosure that the site does keep.
13. Depth is a cue. A shadow marks an element that floats above the page. Nothing that sits in the flow carries one. ISO 9241-125:2017 states visual coding and the windowing distinction, and Nielsen Norman Group Usability Heuristic #4 (Maintain Consistency and Adhere to Standards) keeps one meaning for one cue.
14. Order inline reference notes and standalone citation lines from the finest to the largest: page or household first, then work, then holder. A grouped master-source bibliography card places the source container and holder at the top (sequence number, source title, author, and repository) and nests its specific citations directly beneath. Elizabeth Shown Mills, Evidence Explained, states the reference note against the grouped source bibliography, and The Chicago Manual of Style states the same shape in its Notes-Bibliography system.
15. Write for family readers, not database administrators. Never leak Gramps schema or internal UI jargon onto the generated site. Every heading, label, and relationship must use plain, everyday English understandable to a non-technical relative, while preserving established genealogical terms that family historians expect. ISO 24495-1:2023 (Plain language, Part 1: Governing principles and guidelines) states the goal, WCAG 2.2 SC 3.1.5 Reading Level (Level AAA) sets the target, Nielsen Norman Group Usability Heuristic #2 (Match Between the System and the Real World) and its article Plain Language Is for Everyone, Even Experts explain why, and Design Guide 4.4.2 of the W3C WAI guide Making Content Usable states it again.

## 6. The grid

A typographic grid is not a drawing of lines. It is a set of alignment decisions made once, so that every element lands in the same place without anyone judging by eye: where the left edge is, how wide the column of text is, how far apart rows sit, and what the margin is.

CrispWeb's grid is the simplest useful version of that idea.

- Columns: one, at every width, including a record with several unions. The records are the only content, so a second column would only take width from them, and a reader who scans down a page is interrupted by a jump across it.
- Left edge: one, at the 20px inset, shared by every banner, card, and row.
- Spacing rhythm: 4px steps, checked by the audit tool.
- Row padding: 8px 0 for roster rows, 8px for calendar cells, 16px for card insets.
- Indentation: none. A nested record begins on the same edge as its parent, and depth reads from weight and position alone.

The measure of the column is Butterick's subject in Grids and Line length, and it has to hold at the reader's own text size and viewport, so WCAG 2.2 SC 1.4.10 Reflow (Level AA), SC 1.4.8 Visual Presentation (Level AAA), SC 1.3.1 Info and Relationships (Level A), and SC 1.3.2 Meaningful Sequence (Level A) set the floor. ISO 9241-125:2017 states the functional grouping and the arrangement of groups, and the Modern Web Guidance CSS layout, form-factor adaptation, and text layout and legibility guides state the same for the screen.

A grid is working when nobody notices it. If a reader can see the grid before they can see the record, it has become decoration.

Two things sound like the grid but are not. CSS grid is a browser layout feature, used inside one component at most, never for page layout. CSS multi-column is what the directory pages use to pack small cards into a wall. Neither is a page grid, and a multi-column framework is not available for layout.

A directory chooses between the wall of letter cards and the flat roster by what one entry states. The wall serves a short-label name or title directory that a reader scans by initial (`Surnames`, `Sources`, `Heatmaps`): every entry fits inside a 16rem column without wrapping multi-field metadata, so `.crisp-directory-grid` and `.crisp-letter-card` pack the entries into cards without hiding a field. The flat roster serves a directory whose rows carry dates, lifespans, relationships, timestamps, or multi-field metadata (`Individuals`, `Families`, `Events`, `Repositories`, `Media`, `Thumbnails`, `Address Book`, `Updates`, `Statistics`, `Web Calendar`): a `ul.crisp-person-roster` states each row across the full column, so no field of a row wraps inside a narrow card.

A place directory states its jurisdiction instead of its initials. `places.html` groups its records as country and then region, with one roster beneath each: the country is the band of a section card, the region a single shelf that opens on a hairline and states its name in the quiet tier of the ink, and one `ul.crisp-person-roster` holds every place of that shelf. No city heading stands beneath the shelf, so a county such as Oxfordshire remains an unmistakable peer of the places that it holds. The type of a record states its level in the hierarchy, so a county is always a region and never the city above the places of its towns. A row states the concise local name of its record with the country and the region stripped (`14 Paddington Street, Marylebone, London`, `Oxford`), and the rows of a shelf order by their city and then by that name, so the addresses of one city stay together and never sort under a leading street number. The name of a shelf carries the combined timescale and the total count of the events of its rows as muted figures beside it, so a region reads as a summary of the records beneath it. The row closes with the active timescale of the events at the place (`1905-1938`), the count of them (`3 events`), and the tags that the record carries, each as a muted inline span that takes no accent hue. Gramps can date a place name and a place enclosure. A place whose names and enclosures carry dates states one row per era in use, under the country and region of that era, with only the events of that era; the other eras remain on the place page rather than repeating in the directory row. An event of a place page whose date falls in another era than the heading states the name under which it was recorded (`(recorded as Danzig, West Prussia, Germany)`). A record that no event and no person refers to opens no row, so a default run lists the places that its records reach; a run that states the unused places of the database adds every leaf place of it. An enclosing record that holds at least one child place states no row unless it carries direct events of its own, so a structural country, county, or locality never stands as a row at any option, while a city such as London or Oxford stands as a row where its own records state events. The records that state no country stand together in one `Other / Unassigned` card at the end of the page. The detail page of a place opens under the latest applicable name and jurisdiction of the record (`Gdańsk, Pomeranian Voivodeship, Poland`), while an event states the name and jurisdiction in use on its date (`1922, Danzig, West Prussia, Germany`), and an event that spans a dated change states the name in use until the change and the name in use from it (`Danzig, West Prussia, Germany until 1945; Gdańsk, Pomeranian Voivodeship, Poland from 1946`). The trail states every enclosing hierarchy current for the place rather than one chosen path, so a home in two parishes states both contexts, while an older jurisdiction remains on the dated event that names it. One main trail states the shared country, county, and settlement once, and a further context states only the part below that shared hierarchy as a short `Also in:` line, so neither the hierarchy nor the address repeats; every step states the concise name of its record, links its page where one exists, and states plain text otherwise. The trail replaces both the separate card of enclosing places and the hierarchy rows of the summary: the summary states the active span of the place, the postal code under the label of its country (Postcode, Eircode, ZIP code, or Postal code), and the coordinates alone, and the type of a place states no row. Two records that share a local name state separate rows, so a Marienkirche in Berlin and a Marienkirche of the same name in Gdańsk never collapse into one entry. An undated event at a place whose names or enclosures carry dates keeps the latest name and states one plain line in `place-warnings.txt` beneath the root of the site, so the report never guesses an era; a report whose place labels all resolve writes no warnings file. The places that a place encloses stand under a heading that names the record (`Places in London`), and a dated alternative name states its language in plain English. An event states the place that its record sets, so an event of an enclosed building states that building and reaches its village through this roster rather than repeating in the village ledger. The events of a place follow as one compact ledger grouped by event type in the order of the calendar (births, baptisms and christenings, marriages, residences, occupations, deaths, burials, then every other type in the order of its label), each group under a pluralized `h4.crisp-place-event-group` heading with its count, each event one line of `ul.crisp-place-event-list` holding its date in a fixed tabular column and its participants with their lifespans. The connected records of a place state no event and no participant that the ledger already holds, and a place whose every connected record reaches its own ledger states no connected-records card at all. A person summary states `Birth` and `Death` as its labels and joins the place to the date with a comma (`13 Sep 1905, 14 Paddington Street, Marylebone, London, England, United Kingdom`).

## 7. The type scale

The scale is monotonic and small. Hierarchy comes from size, weight, and position within it, never from a second typeface.

A small monotonic scale is Butterick's argument in Point size and Headings, and the Modern Web Guidance typography guide states it for the screen.

| Role | Size | Weight | Colour | Surfaces |
|---|---|---|---|---|
| Page title | 1.45em | 600 | #0f172a | the subject heading |
| Section band | 1.1em | 600 | #0f172a | the banner of a section |
| Sub-heading | 1em | 600 | #334155 | h4, a note heading, a union block |
| Body | 1em | 400 | #0f172a | paragraphs, values, roster names |
| Key | 0.9em | 600 | #475569 | the label of a summary row |
| Secondary | 0.9em | 400 | #475569 | date, place, description, lifespan, relation note, citation text and date, name note |
| Label | 0.8em | 600 | #64748b | meta label, relation label, event role, union status, record type, calendar kind, confidence, source and citation number |
| Chip | 0.8em | 400 | #475569 | the tag pill and the document pill, both interactive |
| Tree | 0.95em | 400 | #0f172a | pre.lean-tree, monospace stack, line height 1.25 |

Two weights, 400 and 600. Sentence case throughout: no uppercase, no small caps, no tracking. Dates and lifespans use tabular figures from the same family. A person lifespan in a roster, a directory, or a cross-reference states the birth and death years only, keeping the localised date modifiers and the fallback abbreviations (`1900 - 1970`, `about 1902 - before 1985`, `bap. 1903 - bur. 1963`, `1975 - `, `- 1970`), while a record's own summary, its own events, the event detail pages, the calendar anniversaries, and the ancestor and descendant text trees state the full localised dates and places. The tree is the one second family, because box drawing characters need a fixed advance width, and its 1.25 line height keeps a vertical pipe continuous from one row to the next; there is no other.

Sentence case follows Butterick's All caps and the Nielsen Norman Group article All Caps: Hard to Read. WCAG 2.2 SC 1.4.4 Resize Text (Level AA) and SC 1.4.12 Text Spacing (Level AA) hold the scale and its spacing at the reader's own text size, the Modern Web Guidance respect OS text scale and text layout and legibility guides state the same for the screen, and the tree takes the fixed advance width that Butterick's Monospaced fonts describes.

Text inside a note is authorial: the page states its family, size, weight, and colour only where the note states none, so a genealogist who formatted a note receives it as written.

### Dates and lifespans

Lookup surfaces, the directories, the rosters of a record, the family links, and the connected records, state years alone. Archival description standards (DACS, ISAAR(CPF)), the major genealogy platforms, and Shneiderman's overview-first, details-on-demand principle agree that four digit years disambiguate identical names across generations without the variable month widths, punctuation, or places that slow a scan, while the qualifiers and the fallback abbreviations (`bap.`, `chr.`, `bur.`, `crem.`) stay so that an approximate or an indirect date is never mistaken for an exact birth or death year.

Text trees are visual illustrations of lineage rather than flat lookup lists. Following genealogical pedigree chart conventions (National Genealogical Society) and Tufte's principles of macro and micro readings, where visual comparison beats visual memory, each node of a tree keeps its full vital dates and places, so the pacing of the generations, the distribution of the geography, and the balance of the parallel branches read in one frame.

### Ancestor and descendant trees

The text trees follow the genealogical conventions of Curran, Crane, and Wray, Numbering Your Genealogy (National Genealogical Society, 2008), pp. 10-12 and 17-25. Unions of a person stand in chronological order of the earliest non-hidden marriage event, and the children of a union stand in birth order. A child who belongs to a parent's later union by stepchild relation is excluded from that union, so a remarriage states the children that the couple produced or adopted together.

An adopted or foster child states the relation beside the name, in the descendant tree and on the ancestor node, and a child whose selected parental family is adoptive or foster opens a second collapsible card titled Biological Ancestors when a distinct birth family stands in the tree. A custom union label states the text that the family record carries, and a birth or a death without its own event falls back to the first non-hidden fallback event such as a baptism or a burial. A person or a family that the tree meets a second time, such as the two partners of a cousin marriage, states (see above) in place of a repeated expansion, and a loop on one branch states a visible circular loop notice.

## 8. The palette

One hue, many steps. The tokens below are the whole palette.

- Canvas: #f8fafc, the page surface behind cards.
- Surface: #ffffff, the card and table surface.
- Sunken: #f1f5f9, the softest fill, used for row hover and light separation.
- Rule: #e2e8f0, the hairline weight of every boundary.
- Rule strong: #cbd5e1, a heavier edge, used around an active control.
- Rule soft: #94a3b8, a mid-ramp hairline token.
- Ink: #0f172a, all primary text.
- Ink soft: #334155, a subsection heading.
- Ink muted: #475569, labels, dates, places, and resting link underlines.
- Ink faint: #64748b, the most peripheral metadata and the footer.

There is no accent colour. Nothing on a page is coloured to attract attention. Colour reinforces hierarchy. It does not carry it, and a page reads correctly in black and white. The one exception is authorial: a note that states a colour receives it, because that colour belongs to the record and not to the page.

A theme replaces the ramp and nothing else: the same number of steps, the same lightness relationships, one hue, and the same contrast floor. Body text holds at least 4.5 to 1 against its surface, and large text at least 3 to 1. All 22 standard Tailwind colour palettes are available as user-selectable themes under Crisp Appearance when the site is generated: Slate, the default, plus Gray, Zinc, Neutral, Stone, Red, Orange, Amber, Yellow, Lime, Green, Emerald, Teal, Cyan, Sky, Blue, Indigo, Violet, Purple, Fuchsia, Pink, and Rose. A chosen theme restates the light, dark, and print ramps in its palette, preserves the same step structure, and preserves the contrast floors. It carries no other licence.

WCAG 2.2 SC 1.4.1 Use of Color (Level A), SC 1.4.3 Contrast (Minimum) (Level AA), and SC 1.4.11 Non-text Contrast (Level AA) state the floors above, ISO 9241-125:2017 states the use of colour, Butterick's Color states the black-on-white page, and the Modern Web Guidance colour, dark mode, and browser UI theming guides state the two ramps for the screen.

### Dark mode

A reader who asks the operating system for a dark interface receives one. It is a second ramp of the same hue and the same number of steps, not a different design:

- Canvas: #0f172a.
- Surface: #1e293b.
- Sunken: #334155.
- Rule: #334155.
- Rule strong: #475569.
- Rule soft: #64748b.
- Ink: #f8fafc.
- Ink soft: #e2e8f0.
- Ink muted: #cbd5e1.
- Ink faint: #94a3b8.

The contrast floors hold in both ramps: primary text reads at 17.06 to 1 on the dark canvas, muted labels at 9.85 to 1 on the dark surface, and peripheral metadata at 5.71 to 1. Print output stays light whatever the screen states, and images are never inverted or filtered.

The switch follows the operating system preference. No control sits in the header, because the reader already stated the preference once, and a second control would add an item to every page.

A transparent badge or a pale banner can read differently on a dark surface. That remains the owner's choice, in the terms of section 9.

## 9. The site header

Every page opens with the same header, holding three site elements: an optional banner image, an optional square badge, and the site name as text.

The banner is a band of fixed height with a hairline, inset to the 20px left edge like every card on the site. The artwork fills the band and is cropped to it, so the owner supplies an image that reads well as a band. The badge is a square image, and its artwork is contained rather than cropped, so a transparent background shows whatever sits behind it.

The four states, all of which must look correct:

- Banner and badge: the banner, then the badge at the 20px inset, standing smaller than the banner height and straddling its lower edge, three quarters inside the band and one quarter below it, then the site name beneath.
- Banner only: the banner, then the site name beneath it from the left edge.
- Badge only: the badge at the left, then the site name beside it.
- Neither: the site name alone.

The badge carries an optional 1px hairline border in the rule tier, matching the rest of the site. It is on by default, because a badge reads as a portrait-sized object beside the banner, and it is turned off for a badge whose background is transparent, so the transparent areas stay unframed.

The site name is text and is never placed over an image. Neither branding image competes with a record image. A record image is the portrait or lead image on a person, family, place, event, or source page, and it is the largest image on its page.

A site name set as text rather than as an image of text is WCAG 2.2 SC 1.4.5 Images of Text (Level AA) and SC 1.4.9 Images of Text (No Exception) (Level AAA). One header on every page is the consistent placement of ISO 9241-125:2017 and WCAG 2.2 SC 3.2.3 Consistent Navigation (Level AA), the language selector states each language under SC 3.1.2 Language of Parts (Level AA), and the control that wraps beneath the title on a narrow viewport follows the Modern Web Guidance single-line overflow and form-factor adaptation guides.

The banner and the badge are the owner's choices, like the site name. A pairing that reads poorly, or that looks ugly, is the owner's to make: the site neither validates it nor changes either image, and it adds nothing behind or around them.

On a multi-language site a compact language selector sits at the right end of the site title row, so the reader switches the language of the current page without leaving the page. The selector sits unboxed at rest at 0.75em in the muted ink, with the canvas fill of the site behind it, so it recedes behind the site title and the navigation tabs; its frame and its primary ink appear on hover or on focus, so the control adds no second box to the header at rest. The selector wraps beneath the title at the 20px left edge on a narrow viewport, and the tab row stays reserved for the sections of the site.

Beyond those three elements the header holds nothing: the banner, the badge, and the site name are the whole of it. The footer holds the generated line, the copyright notice, and the optional scope line that states the filter choice, and no author text or rich-text note enters either the header or the footer.

## 10. The record portrait

A portrait belongs to the record, not to the site. It appears beneath the page title inside the top summary card on a person, family, place, event, or source page. On a family page it sits inside the union card, at the top right.

The image is chosen by an explicit `Portrait` attribute, either on the chosen gallery entry or on the record with a media ID or handle. The site never picks an image from a file name, because a file name belongs to its owner and may mean nothing to anyone else. Without this marker, a record shows no portrait and reserves no space for one, unless the owner turns on the optional gallery fallback. With the fallback on, a record with no marker uses its first public image.

A portrait is shown clearly at its natural proportions and is never cropped to fill a background. A page about a document rather than a person, such as an event or a source, follows the same rule for a marked lead image.

A record that shows an image of its subject meets the conformity with user expectations that ISO 9241-110:2020 states. The portrait never forces the layout, so WCAG 2.2 SC 1.4.10 Reflow (Level AA) holds on a narrow screen, and the viewer it opens is reachable under WCAG 2.2 SC 2.1.1 Keyboard (Level A) with a focus indicator under SC 2.4.7 Focus Visible (Level AA).

When the Gramps media reference that marks the image states a selection rectangle, the portrait crops to that selection at the natural proportions of the selection rather than the whole file. The viewport holds the region of the full-resolution image and scales in step with the portrait size presets, and the file itself is neither resampled nor duplicated, so a face read from a large group photo stays as sharp as its region allows. A Media detail page states every tagged selection rectangle of its photo as a hairline region box with a label that names the tagged record, and the label appears on hover and on keyboard focus.

CrispWeb never resizes an image file on disk: it shows the picture at the size the file holds, so a record image is better resized by its owner before it reaches the tree. Desktop portraits cap at 240 pixels wide by default, and the **Portrait size** option under Crisp Appearance raises the cap to Medium (300 pixels) or Large (360 pixels) without stretching a smaller file. Mobile screens and printed pages stay compact at 180 pixels wide, and on a narrow screen the portrait stacks above the summary. Save a portrait at 480 to 720 pixels wide, so a larger preset still reads sharp on a high-resolution screen.

An oval or transparent-background portrait omits its 1px rectangular hairline border by default, so the transparent artwork remains unframed. A portrait that states a solid background states the hairline frame, and a Border: yes attribute (or a Portrait border: yes attribute) restores the frame around a transparent artwork.

## 11. Images and alt text

Every image states alt text. The source of that text differs with the image:

- A portrait uses the page's subject name or record title.
- A gallery image uses the description recorded for the media object.
- A banner or badge uses the description the owner supplies.
- A brand image that merely repeats the site name carries an empty alt, because the site name follows it in text and a screen reader should not hear it twice.

CrispWeb adds no decorative image of its own. A user-supplied banner or badge is brand content, and it is never used as a backdrop for text.

WCAG 2.2 SC 1.1.1 Non-text Content (Level A) states the requirement, and the split above follows the decision it names: a functional image states the text it stands for, and a decorative one states an empty alt.

## 12. The component vocabulary

These are the parts a page is built from. A new view reuses them. A component that is not on this list is not available without an amendment to this document.

- article.crisp-family-card: one union, holding the partnership header, the partnership events, the children, the notes, and the citations.
- ul.crisp-event-roster and li.crisp-event-card: events of a person, a union, or an ordinance, as one card per record.
- ul.crisp-person-roster: a vertical list of records, used by directories, parents, siblings, children, other details, the archives that hold a source, media, downloads, maps, and connected records.
- ul.crisp-family-roster: unions as rows of a family directory.
- div.crisp-event-meta: the quiet secondary metadata line beneath a roster row or event card.
- article.crisp-source-card: one grouped master-source bibliography entry, numbered to match its citation markers, opening with the source number, the source title, the author, and the repository (div.crisp-source-header and div.crisp-source-meta) and nesting its specific citations (ul.crisp-citation-list and li.crisp-citation) directly beneath.
- div.crisp-media-strip, div.crisp-media-card, button.crisp-media-thumb-btn, and img.crisp-media-thumb: the thumbnail gallery strip.
- a.crisp-media-row-link and img.crisp-media-row-thumb: the thumbnail preview and link of a media directory roster row.
- div#GalleryDisplay and ol.RegionBox: the photo of a Media detail page and its tagged selection rectangles. Each li is a hairline face box placed by percentage and hidden at rest; hovering or tabbing onto the photo reveals the boxes and each person's clickable name label.
- nav.crisp-alpha-nav: the jump bar of a directory, holding one pill per letter or label.
- div.crisp-directory-tools and a.crisp-tool-current: the ordering switch of a directory and its active state, and the chips of the DNA directory that open the page of one tested kit.
- span.crisp-union-tag: the flat label stating the type or status of a union.
- span.crisp-meta-chip and a.crisp-meta-chip: the interactive pills of a page, which are the tag pill that opens a directory card and the document pill that opens a file. A pill states its box in every state, and it carries a pointer only because it is a control.
- span.crisp-meta-label: a flat, non-interactive label in the label tier, such as the type of a record, the kind of a calendar event, the confidence of a citation, or the status of a union. A category or a status states one micro plinth: a hairline border, a sunken fill, a two pixel corner, and four pixels of horizontal inset. The plinth hugs the word that it carries, so it states no width of its own and never widens into a column. It states no capsule and it takes no pointer, so it never reads as a control. That one plinth carries span.crisp-meta-label, span.crisp-status-tag, and span.crisp-provider-tag alike, while the interactive pills of span.crisp-meta-chip and a.crisp-meta-chip keep their capsule geometry, their pointer, and the hairline border that every state repaints.
- article.crisp-note: one note, under an h4 heading of its own. The component-wide sub-box states the surface fill, a 1px hairline border, a 6px corner radius, 12px 16px padding, and 12px spacing between consecutive notes. No nested-context reset strips the box; an event note block keeps 8px of air above it, and the first DNA note keeps the same separation. A note of a DNA association states the lines beneath its block of figures, so the row carries the figures and the note carries its words alone.
- div.crisp-note-plain: the text of a note whose leading block of figures the row already states, with the line breaks of the record preserved.
- span.crisp-lifespan: the birth and death years beside a name in a roster, with date modifiers and fallback event abbreviations preserved.
- span.crisp-event-date, span.crisp-event-type, span.crisp-event-role: the three parts of an event heading.
- span.crisp-relation: the relation label on a parent, sibling, or child row.
- span.crisp-attribute-label: a field key such as Address, Residence, Web link, or Phone. A key names a value rather than a category, so it states no plinth: it reads as plain text in the key tier of 0.9em at weight 600 in muted ink, and it closes with a colon.
- pre.lean-tree: the monospaced tree, one line per person. A textual tree provides far more useful information and navigation than a drawn box chart, in less space, and its text can be selected and searched.
- dl.crisp-summary: the universal record summary card across detail pages and statistics, a label and value list in two columns.
- section.crisp-section with header.crisp-section-head and div.crisp-section-body: one card per section of a record, the banner and the content on the same surface, one hairline, one inset. A section that states no records states no card. A card whose records the reader opens and closes states its band as summary.crisp-section-head inside details.crisp-card-disclosure, so the one label of the card is the control of the card, the band carries the count of its records, and a card left closed prints nothing at all. The media gallery, the ancestor tree, the descendant tree, the citations, and the DNA cards state their bands this way, so no card holds a bar of its own. A card whose content is one destination states that destination as its band, so the band is the control and the card states no body.
- article.crisp-family-card: one union embedded in a person page. Its Family or Family N heading opens the standalone family page when that page exists. The relationship of the union names the partner role: Spouse, Unmarried, Civil Union, Unknown, or the custom label. An Unknown relationship falls back to Married and Spouse when a visible marriage event exists, and states Unknown otherwise. A custom relationship of None names the partner Other parent, states a None badge on the standalone family page, and uses the none. prefix in descendant trees.
- span.crisp-map-marker: the marker of a band that is a destination, drawn from two hairlines so no font and no generated content decides whether it appears. It follows the label on the left edge of the band in the rule tier, and it takes the ink tier with the label when the pointer or the keyboard reaches the band, so a navigation band reads apart from the bands that disclose a card.
- div.crisp-map-switcher and button.crisp-map-switch-btn: the Modern and Historical toggle bar placed directly above an interactive map canvas when a historical layer is enabled. Each button states one hairline in every state, the label tier at rest, and the high-contrast ink fill with the surface label for the active layer, with no transition and no animation.
- ul.crisp-dna-roster: the vertical list of DNA matches under a tested kit, and the vertical list of the family kits that match a relative on the page of that relative.
- span.crisp-cm-label: the shared centimorgans as a plain figure rather than a plinth, in tabular figures in the secondary tier at 0.9em and weight 400, so a number reads as a number and the plinths of the site stay reserved for categories.
- span.crisp-dna-metric: the segment metric of a DNA match as one parenthetical line in plain English in the secondary tier at 0.9em and weight 400, stating the longest segment and the segment count, so the two figures that decide whether a match is real read at a glance.
- span.crisp-provider-tag: the flat label stating the DNA testing service on the micro plinth.
- section.crisp-section with ul.crisp-dna-roster: the DNA card of a person page. A record that states a kit of its own states the matches of that kit as one roster, and a record that a kit matches states the kits that match it as one roster, both under the label `DNA Matches` and the count of the roster. The band of the card is its control, so the marker, the label, and the count state on one line and one label opens and closes the card, and the card of a tested kit opens with div.crisp-meta-note holding a link to the directory page of that kit. A roster reads from the closest match to the distantest.
- section.crisp-section with ul.crisp-dna-roster and div.crisp-directory-tools: the DNA directory, stating one tested kit on each page and the chips that open the other pages of the directory in the alphabetical order of the kits. The band states the record, with one div.crisp-section-subtitle beneath the name that gives the order of the roster and the thresholds of the report. The directory states its matches as an index of one line each, so a row carries the figures and the provider of the match alone and leaves the note of the association to the page of the record.
- div.crisp-section-subtitle: the line beneath the name of a band that states whose results a roster holds with the order of that roster and the limits of the report, in the secondary tier at 0.9em in muted ink.
- div.crisp-meta-note: one quiet line beneath a banner, in the secondary tier at 0.9em in muted ink. It states the order and the thresholds of a DNA directory, the line that names whose results a roster states, the link to the directory page of a kit, and the line of a tagged record whose documentary connection the tree does not state, which carries the modifier crisp-dna-link-note and the air beneath it.
- A DNA match states its own card, so the roster of associated people of a record states the documentary associations alone: a match of the kit, including one below the threshold of the report, states no row in that roster.
- The record line: a record leads with its type, suffixes the citation markers that support it, and states its date and place on the line beneath. Guidance rather than a fixed rule, because a record with no type states its date first.
- The type system of section 7, applied through the roles of that table. Guidance for the reading surface rather than a fixed rule, so a new surface states its role rather than a new size.
- div.crisp-site-banner-wrap: container positioning the site badge across the lower edge of the site banner when both are present.
- div.crisp-site-banner and img.crisp-site-banner-img: fixed-height header banner band inset to the 20px left edge with a single hairline border and cropped artwork.
- div.crisp-site-badge and img.crisp-site-badge-img: square site badge canvas with contained artwork, transparent background, and no shadow, stating no border of its own.
- div.crisp-site-badge.crisp-site-badge-framed: the optional frame of the site badge, a 1px hairline border in the rule tier with a 6px corner radius matching a record portrait. It is applied by default and dropped when the badge background is transparent.
- div.crisp-site-brand-row: row pairing the square site badge beside the site title when only the badge is present.
- div.crisp-site-title-row: row pairing the site title (or the brand row of a badge beside the title) with the language selector of a multi-language site, wrapping to the left edge when the viewport is narrow.
- div.crisp-lang-switcher: the container of the language selector at the right end of the site title row.
- select.crisp-lang-select: the language selector of a multi-language site, one option per language, naming each language in its own language and declaring that language with its BCP 47 lang attribute. It states the geometry of a component control in every state.
- div.snapshot.crisp-portrait-frameless: the portrait division without a border or corner radius, used when a portrait has a transparent background.
- img.crisp-media-frameless: a gallery thumbnail, a media directory preview, a thumbnail page card, or a media detail image whose file states transparency, stated without a border, a corner radius, or a box shadow. Transparency decides the frame on every record surface, and an explicit Border: yes (or Portrait border: yes) attribute restores it.
- span.crisp-portrait-crop: the viewport of a cropped portrait, holding the region that the media reference of the record selects from the full-resolution image, at the proportions of that region. It scales with the portrait size presets, and img.crisp-portrait-crop-img states the offset and scale of the region inside it.

A union lists the birth, adopted, or foster children of that union. Stepchildren from another union are not duplicated into a later union. A child's Parents card shows birth, adoptive, or foster parents; Stepfamily, Stepfather, and Stepmother appear only where Gramps explicitly attaches the child with the Stepchild relationship.

The vocabulary is one implementation of WCAG 2.2 SC 1.3.1 Info and Relationships (Level A), SC 2.4.6 Headings and Labels (Level AA), and SC 3.2.4 Consistent Identification (Level AA). ISO 9241-125:2017 states the labelling and the visual coding, ISO 9241-161:2016 states the visual user-interface elements, and the Nielsen Norman Group articles Flat-Design Best Practices, Memory Recognition and Recall in User Interfaces, and Progressive Disclosure, with the Modern Web Guidance CSS and search hidden content guides, state the same for the screen.

## 13. Common tropes, and the principles they break

Family history sites share a set of habits. A habit is not wrong because it is common. It is wrong when it breaks one of the principles below, and each habit listed afterwards breaks one for a reason that generalises.

The principles:

1. The record is the content, and the surface stays behind it.
2. A fact is stated in text, never in colour, an icon, or a motion alone.
3. Nothing is hidden until a pointer arrives.
4. Nothing moves under the reader.
5. Navigation serves the record and does not compete with it.

Each principle restates an external rule. The first is Nielsen Norman Group Usability Heuristic #8 (Aesthetic and Minimalist Design). The second is WCAG 2.2 SC 1.4.1 Use of Color (Level A) with the contrast floors of SC 1.4.3 Contrast (Minimum) (Level AA). The third is SC 1.4.13 Content on Hover or Focus (Level AA) and the Nielsen Norman Group Tooltip Guidelines. The fourth is SC 2.2.2 Pause, Stop, Hide (Level A) and SC 2.3.3 Animation from Interactions (Level AAA). The fifth is Butterick's Rules & borders and Color, with the W3C WAI guide Making Content Usable on clutter.

Examples, rather than a complete list:

- Parchment, aged paper, or photographs behind text: the record loses contrast to a costume.
- Coats of arms and family logos inside record pages: decoration that claims more than the data does. The site badge in the header is the one place a crest belongs.
- A colour per sex, status, or confidence: a fact carried by colour alone is lost in print and to a colour-blind reader.
- An icon beside every event, place, or person: repetition turns a sign into noise.
- A drawn box tree: wide, fragile on a phone, and its labels cannot be selected or searched, where the text tree can.
- Hover panels, tooltips, and popups: content that a touch or keyboard reader never receives. A media gallery thumbnail, a thumbnails-page thumbnail, or a record portrait is the narrow exception: the media thumbnail carries a title stating its title and format for pointer hover, the portrait carries a title stating the title of the record or the name of its subject, omitted when the record states no title, a media directory row carries no title because the title prints beside the preview, and alt and the viewer preserve the label for a keyboard or touch reader.
- Carousels, reveals, scroll effects, background music, and custom cursors: motion and sound between the reader and the record.
- A sidebar or a search field on a static site: a second navigation system where the cross-references and the browser already serve.
- Heavy shadows, gradients, and large rounded cards: depth and shape used as decoration rather than as a cue that something floats above the page.

## 14. Scripts

Scripts exist only for the closed list of behaviour the reader invokes:

- The return-to-top control, the menu control, and the disclosure that opens when a citation marker is followed.
- The card that a reader opens on a page, which stays as the reader left it on that page until the browsing session ends.
- The language selector of a multi-language site, which opens the current page in the chosen language.
- The image viewer.

Nothing else runs. A script whose purpose is to move, animate, amuse, or follow the pointer is decoration, and decoration is forbidden. A new script must name the reader action it serves, and that action becomes a new entry in this list.

The closed list is the controllability of ISO 9241-110:2020 in practice. WCAG 2.2 SC 3.2.5 Change on Request (Level AAA) and SC 2.3.3 Animation from Interactions (Level AAA) forbid what the list omits, Nielsen Norman Group Usability Heuristic #3 (User Control and Freedom) states why, and the Modern Web Guidance search hidden content and motion guides put no other behaviour in reach.

The behaviour of the chrome arrives as one generated file. Every page links `js/crisp.js` with `defer`, and that file holds the menu control, the return-to-top control, the listener that opens the disclosure of a citation, the memory of the cards that a reader opened, and the listener of the language selector. The reader loads one file once per visit, and no page repeats the code of a control that every page states.

## 15. The image viewer

The viewer is a separate layer with its own rules. It exists so that a reader can check a document against the claim it supports. It opens full screen when the reader asks for an image, it holds one item at a time, it supports zoom, pan, keyboard navigation, and download, and it closes on Escape, on a click outside the image, or on the close control. It renders an image, an audio recording, or a video inline by MIME type and offers a direct file link for a document, and it keeps a single-item, user-invoked modal that never opens itself and never becomes a place where other features live. Because it is a feature rather than page furniture, it sets no precedent for panels or popups elsewhere.

The viewer meets WCAG 2.2 SC 2.1.1 Keyboard, SC 2.1.2 No Keyboard Trap, and SC 2.4.3 Focus Order (Level A), follows Nielsen Norman Group Usability Heuristic #3 (User Control and Freedom) and that group's article Overuse of Overlays, and takes the Modern Web Guidance dialog guide.

## 16. Navigation aids

- The tab row sits beneath the site name and wraps onto further lines at every width. No menu button collapses it, because navigation that hides behind a control has to be found twice.
- Directory pages carry a jump bar of letters or labels. It stays at the top of the viewport while the directory scrolls beneath it.
- A long table keeps its column headings at the top of the viewport while its rows scroll, so a heading is never separated from the record it describes.
- The return-to-top control is a pill labelled Top, fixed to the lower right, appearing after the reader has travelled far enough down the page to lose the tab row. It is the only floating control outside the image viewer, and its shadow marks it as floating.
- A band that opens and closes a card carries the disclosure triangle on its left, and a band that leads to another page carries a chevron beside its label. The two marks never swap: the triangle means more of this card, the chevron means another page. A marker is drawn from rules rather than typed as a character, so no font and no generated content decides whether it appears.
- An in-page jump is instant. There is no smooth scrolling, because a reference work should arrive where the reader asked without an interval in between.

The return-to-top control follows the Nielsen Norman Group Back-to-Top Button Design Guidelines, a sticky heading follows Sticky Headers: 5 Ways to Make Them Better, and a disclosure band follows Accordions on Desktop: When and How to Use and Accordions Are Not Always the Answer for Complex Content on Desktops. Navigation that reaches the content without the tab row is WCAG 2.2 SC 2.4.1 Bypass Blocks (Level A), more than one route to a record is SC 2.4.5 Multiple Ways (Level AA), a control that never hides the text beneath it is SC 2.4.11 Focus Not Obscured (Minimum) (Level AA), and the instant jump with its fixed marks is SC 2.3.3 Animation from Interactions (Level AAA) together with the Nielsen Norman Group article Animation for Attention and Comprehension.

## 16b. Report dialog options

The report dialog is part of the product, so a tab states only the settings that reach the site. Two treatments separate the controls a reader cannot use:

- Hide completely: a control that never applies to CrispWeb, and a sub-control that belongs exclusively to an unselected choice. A permanently inert row is noise, not information.
- Keep visible and greyed out with an explanatory tooltip: a control that is temporarily unavailable because a parent toggle or a compatible choice has not been selected. The control stays visible so the reader discovers the capability and learns from the tooltip which setting enables it.

The split is the suitability for the task and the self-descriptiveness of ISO 9241-110:2020, the Progressive Disclosure of Nielsen Norman Group, and Pattern 4.2.5 Clearly Identify Controls and Their Use in the W3C WAI guide Making Content Usable.

Preventing accidental wheel mutation: in human-computer interaction (HCI) and user error prevention (Norman's principles of discoverability and mapping, Nielsen Norman Group heuristic on error prevention, and WCAG 3.2.1 predictable input constraints), viewport scrolling must remain strictly decoupled from field state mutation. Allowing passive cursor hover during mouse wheel scrolling to cycle closed dropdowns or increment numbers violates user intent, creating silent configuration errors. CrispWeb suppresses scroll-wheel event mutation on dropdowns and numeric controls so settings only change through deliberate click or keyboard interaction.

## 17. Adding something new

Ask three questions in order.

1. Does it help a reader find, read, or trust a record? If not, it is decoration, and decoration is not accepted.
2. Does it stay within the fixed rules: one type family, one scale, one left edge, hairline boundaries, one palette, no motion, nothing covering text? If it fails one of those, it belongs in a fork or a separate theme, not in this project.
3. Can you state a test that fails when it is done wrong? If not, it is a matter of taste, and taste is not a reason to change the site.

If you believe one of the fixed rules is itself wrong, that is a legitimate position. Bring it to the maintainer as a change to this document first. A change that quietly contradicts the document is not a contribution to CrispWeb, whatever its quality.

## 18. Alignment with the code

Where the code does not yet meet this document, the gap is recorded in roadmap.md, published with the repository, under its own identifier. This document states the target; the roadmap states the outstanding work. A deviation is not a licence. It is work outstanding.

## 19. Amending this document

Anyone may propose a change to this document, and in a repository a proposal takes the form of a pull request. A change becomes part of CrispWeb when the maintainer merges it. Until then it is a proposal, and a fork is free to take its own direction. A change of structure, or of a fixed rule, is recorded in CHANGELOG.md as a broad-stroke capability or replacement, under the changelog standard of the project.

## 20. Further reading

Background only. Where a reference and this document disagree, this document wins.

CrispWeb formats records with the quiet reference-work composure of classic Wikipedia (Vector 2010), stripped down to a single column with no sidebars, no infoboxes, and a clean hairline card structure.

- Flat design: https://en.wikipedia.org/wiki/Flat_design
- International Typographic Style: https://en.wikipedia.org/wiki/International_Typographic_Style
- Tailwind colour palette: https://tailwindcss.com/docs/colors

### Modern Web Guidance alignment

CrispWeb aligns with the static HTML, CSS, layout, and accessibility subset of the Chrome, Edge, Firefox, and MDN Modern Web Guidance (MWG) standards. Where an MWG guide conflicts with the fixed rules in this document, this document wins.

- [Modern Web Guidance overview](https://developer.chrome.com/docs/modern-web-guidance)
- CSS and layout: [CSS architecture](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/css/css.md), [CSS layout](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/css/css-layout.md), [single-line overflow](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-atoms/single-line-overflow.md)
- Typography: [typography](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/typography.md), [text layout and legibility](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/improve-text-layout-and-legibility.md)
- Colour and theming: [colour](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/color.md), [dark mode](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/dark-mode.md), [browser UI theming](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/browser-ui-theming.md)
- HTML, reflow, and accessibility: [content-first noise reduction](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/user-experience/content-first-noise-reduction.md), [form-factor adaptation](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/user-experience/form-factor-adaptation.md), [OS text scale](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/accessibility/respect-os-text-scale.md), [searching hidden disclosure content](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-behaviors/search-hidden-content.md)
- Interaction and components: [dialog](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-components/dialog.md), [motion](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-behaviors/motion.md)

### Standards and empirical research

The sources behind the anchors of sections 1 to 16b. Background only, in the terms above.

Accessibility and usability standards:

- [W3C Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/): the success criteria cited throughout this document.
- [W3C WAI Making Content Usable for People with Cognitive and Learning Disabilities](https://www.w3.org/TR/coga-usable/): the design patterns and design guides cited above.
- [ISO 9241-11:2018 (Usability: Definitions and concepts)](https://www.iso.org/standard/63500.html)
- [ISO 9241-110:2020 (Interaction principles)](https://www.iso.org/standard/75258.html)
- [ISO 9241-112:2017 (Principles for the presentation of information)](https://www.iso.org/standard/64840.html)
- [ISO 9241-125:2017 (Guidance on visual presentation of information)](https://www.iso.org/standard/64839.html)
- [ISO 9241-161:2016 (Guidance on visual user-interface elements)](https://www.iso.org/standard/60476.html)
- [ISO 24495-1:2023 (Plain language, Part 1: Governing principles and guidelines)](https://www.iso.org/standard/78907.html)

The ISO links open the official catalogue summary pages; full texts are licensed by the International Organization for Standardization rather than freely published.

Nielsen Norman Group:

- [Aesthetic and Minimalist Design (Usability Heuristic #8)](https://www.nngroup.com/articles/aesthetic-minimalist-design/)
- [Maintain Consistency and Adhere to Standards (Usability Heuristic #4)](https://www.nngroup.com/articles/consistency-and-standards/)
- [Match Between the System and the Real World (Usability Heuristic #2)](https://www.nngroup.com/articles/match-system-real-world/)
- [User Control and Freedom (Usability Heuristic #3)](https://www.nngroup.com/articles/user-control-and-freedom/)
- [Memory Recognition and Recall in User Interfaces](https://www.nngroup.com/articles/recognition-and-recall/)
- [Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/)
- [Tooltip Guidelines](https://www.nngroup.com/articles/tooltip-guidelines/)
- [Plain Language Is for Everyone, Even Experts](https://www.nngroup.com/articles/plain-language-experts/)
- [Animation for Attention and Comprehension](https://www.nngroup.com/articles/animation-usability/)
- [Back-to-Top Button Design Guidelines](https://www.nngroup.com/articles/back-to-top/)
- [Sticky Headers: 5 Ways to Make Them Better](https://www.nngroup.com/articles/sticky-headers/)
- [Accordions on Desktop: When and How to Use](https://www.nngroup.com/articles/accordions-on-desktop/)
- [Accordions Are Not Always the Answer for Complex Content on Desktops](https://www.nngroup.com/articles/accordions-complex-content/)
- [Overuse of Overlays](https://www.nngroup.com/articles/overuse-of-overlays/)
- [F-Shaped Pattern of Reading on the Web](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/)
- [All Caps: Hard to Read](https://www.nngroup.com/articles/all-caps-hard-to-read/)
- [Flat-Design Best Practices](https://www.nngroup.com/articles/flat-design-best-practices/)

Butterick's Practical Typography:

- [System fonts](https://practicaltypography.com/system-fonts.html)
- [Monospaced fonts](https://practicaltypography.com/monospaced-fonts.html)
- [Bold or italic](https://practicaltypography.com/bold-or-italic.html)
- [Point size](https://practicaltypography.com/point-size.html)
- [Headings](https://practicaltypography.com/headings.html)
- [Color](https://practicaltypography.com/color.html)
- [Line length](https://practicaltypography.com/line-length.html)
- [Rules & borders](https://practicaltypography.com/rules-and-borders.html)
- [Grids](https://practicaltypography.com/grids.html)
- [Maxims of page layout](https://practicaltypography.com/maxims-of-page-layout.html)
- [All caps](https://practicaltypography.com/all-caps.html)

Genealogical and editorial citation standards:

- Elizabeth Shown Mills, Evidence Explained: Citing History Sources from Artifacts to Cyberspace.
- The Chicago Manual of Style, Notes-Bibliography style.
- Joan Ferris Curran, Madilyn Coen Crane, and John H. Wray, ed. Elizabeth Shown Mills, Numbering Your Genealogy: Basic Systems, Complex Families, and International Kin, rev. ed. (National Genealogical Society, 2008).
