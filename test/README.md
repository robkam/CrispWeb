# CrispWeb test coverage fixtures

Standard benchmark datasets test volume, pagination, and tree traversal depth, but leave many template blocks and edge cases untouched. The coverage fixture isolates edge cases within a small, synthetic tree of 40 people and 16 families across five generations. Keeping the fixture compact ensures rapid test site generation and makes complete visual inspection practical across every record. The fictional family background behind the fixture is recorded in [docs/coverage_story.md](../docs/coverage_story.md).

## Fixture architecture

Genealogy data is maintained across two companion formats because GEDCOM 5.5.1 cannot represent all Gramps-native capabilities:

1. `coverage.ged`: The baseline GEDCOM 5.5.1 export. Used to test clean import handling, portable relationship types, standard dates, and baseline GEDCOM compatibility. Every record carries a level-1 note beginning with `DEMONSTRATES:` documenting the presentation case it tests.
2. `coverage.gramps`: The authoritative Gramps XML fixture. Contains Gramps-specific capabilities dropped during standard GEDCOM imports, including media crop rectangles, enclosed place hierarchies with dated enclosing references, the divided city of Cieszyn and Český Těšín, a village split between two parishes, two churches that share one name, an uncertain manifest place, styled rich-text notes, custom family relationships, and object-level privacy toggles.
3. `make_coverage.py` and `make_coverage.gpr.py`: The enrichment tool leveraging Gramps' internal Python API. It layers Gramps-specific entities and metadata deterministically onto the imported database, runs database validation, and exports `coverage.gramps`.
4. `build_coverage.py`: The headless runner script executed via standard Python (`python test/build_coverage.py`). It coordinates importing `coverage.ged`, running `make_coverage.py`, executing Check and Repair, exporting `coverage.gramps`, and validating the resulting archive.
5. `media/`: A curated suite of local assets exercising browser-native image formats, GdkPixbuf decoding fallbacks, transparent PNGs, oversized scaling, animated GIFs, document previews, audio, video, Unicode filenames, corrupted headers, and intentional missing-file handling. CrispWeb enforces a strict local-first policy; remote media hotlinking is explicitly disallowed.

Every asset in `test/media/` is a Public Domain work sourced from Wikimedia Commons, and each file keeps its original name on disk for provenance and format testing. The titles of those records in the demo tree are fictionalized to fit the Müller family, so a title never matches the name of the file that it describes. The only synthetic fixtures are `unicode_test.txt` and the intentionally corrupted test JPEG.

## Verification workflow

Site verification combines automated scanning with browser review:
- Automated audit: `python tools/audit_output.py <output-directory>` verifies semantic markup, accessibility gates, contrast ratios, type-scale compliance, and stylesheet isolation.
- Coverage verifier: `python tools/verify_coverage_site.py <output-directory> [--privacy-site <privacy-directory>]` checks the generated coverage site against the itemized checklist below.
- Portrait audit: `python test/verify_coverage.py <output-directory>` checks the portrait and lead image rules of the fixture against the generated pages, reading the record handles from `test/coverage.gramps`. The directory defaults to `scratch/coverage`.
- Manual browser review: Inspect the generated pages against the itemized checklist below to verify typography, rosters, card structures, and media presentation across light and dark themes.

## Regenerating the fixture

Close Gramps, then run:

```
python test/build_coverage.py
```

The runner states each step and its exit code, and it fails when the enrichment marker is missing from the tool output or the exported archive does not validate. `test/coverage.gramps` is the artefact that the report is tested against; `test/coverage.ged` remains the portable baseline.

## Adding a test case

A genealogical fact belongs in `test/coverage.ged`. Add the record, state a note that begins "DEMONSTRATES:" and names the behaviour under test, then run `python test/build_coverage.py`.

Gramps-specific data belongs in `test/make_coverage.py`. Add the write inside the existing transaction, name the section in a comment, and rebuild.

A contributor who does not work in code can open an issue that describes the genealogical edge case, the record that states it, and the result expected in the generated site. The fixture is small enough that a description is usually enough to add the case.

## Verification checklist

The sections below state the itemized review for a site generated from `coverage.gramps`.

---

### A. Automated site-wide integrity checks (every run)
- [ ] **HTML & Links:** Every internal `href` and `<link>` stylesheet resolves on disk (zero broken local links).
- [ ] **Scripts & Tabs:** Every page links the one external `js/crisp.js`, which resolves on disk, no page states an inline `navFunction` or `GoToTop` script, and the tab row states DNA after Families and before Tags.
- [ ] **All Images (`<img>`):** Every `<img>` has an `alt` attribute (non-empty on all content images; empty `alt=""` permitted only on unlabelled decorative brand images and the viewer placeholder), a `src` file that exists on disk (zero 404s), and **zero** `style="width: 0px"`.
- [ ] **No Unintended Fallbacks in Healthy Records:** No unexpected `MissingImage` spans except on the 1 intentionally missing file (`missing_file.jpg`), and zero live external hotlinked `<img src="http...">` tags.
- [ ] **Expected Tabs & Directories Exist:** Home, Introduction, Extra page, Surnames, Individuals, Families, DNA, Tags, Events, Places, Heatmaps, Sources, Repositories, Media, Thumbnails, Calendar, Address Book, Download, Contact, Statistics, Updates, and Language Index (2nd translation), in that order.
- [ ] **HTML/XSS Escaping:** Strings containing `&`, `<`, `>`, `"`, `'` (in `@I7@` alt name `"Alex" & <Test>`, `@I17@`, notes, and media descriptions) render as literal text, never broken markup.
- [ ] **Note surfaces:** Every `article.crisp-note` keeps the same surface fill, 1px border, 6px radius, and 12px 16px padding in sections, events, and DNA rosters. Consecutive notes have 12px spacing, event and first DNA notes retain 8px of air above the block, and no nested-context reset removes the box.
- [ ] **Console & Build Logs:** Zero Python exceptions/partial builds; `python test/build_coverage.py` reports exit code 0 at every step and ends with `Result: coverage.gramps built`; the `coverage.ged` import step reports exactly one error, the deliberate `media/missing_file.jpg`, and nothing else; `_WRONGMEDIAPATH` logs *only* that same file.
- [ ] **Portrait Placement & Lead Images (`python test/verify_coverage.py <output-directory>`):** Every record with a portrait marker leads its page with that image, a marked union shows its portrait inside the union card, a record page with no marker shows no portrait, and a media page lists its `Appears on` back-references.
  - [ ] `@I1@` (Hans) shows a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait inside `span.crisp-portrait-crop` while the `Clara Schmidt, c. 1925` record (`Portrait_de_Madeleine_Zillhardt_(Breslau,_Musée_d'Orsay,_Paris).webp`) leads the gallery strip.
    - [ ] `@I19@` (Clara Schmidt) shows `Portrait_de_Madeleine_Zillhardt_(Breslau,_Musée_d'Orsay,_Paris).webp` as her page portrait, because that media record carries her portrait marker.
  - [ ] `@I7@` (Alex) shows the untitled `Sherlock_Holmes` record as the page portrait while the gallery strip still shows `1930_US_Census_with_Alma_White.jpg` through its event reference.
  - [ ] `@I3@` (Johann) shows `Portrait_of_Émile_Muller_1864_(transparent).png` as a frameless page portrait inside `div.snapshot.crisp-portrait-frameless`.
  - [ ] `@I5@` (Hanako) shows no page portrait while the gallery strip states `小野玄妙.jpg`, because the media carries no portrait marker.
  - [ ] `@I2@`, `@I4@`, `@I10@`, `@I13@`, `@I14@`, and `@I15@` each show a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait inside `span.crisp-portrait-crop`, and the media page of that photograph states its crop rectangles as `ol.RegionBox` links.
  - [ ] `@F1@` shows its portrait inside `article.crisp-family-card`, never beside it.
  - [ ] The `@I7@` Birth event and `@S2@` (1930 Census) open a lead image inside `.crisp-summary-layout`, because each record has a portrait marker, while the `Gdańsk` place page opens no lead image.
  - [ ] The `@F1@` Marriage event and the `@I28@` Immigration event open no lead image, because neither event has a portrait marker.
  - [ ] The `Peter_Joseph_Berger_Family_1849.jpg` media page lists its `Appears on` back-references as the `@F1@` union card and the `@F1@` marriage event, while the `1930_US_Census_with_Alma_White.jpg` media page lists the 1930 census event of `@I1@`, the birth event of `@I7@`, and the 1930 Census source.

---

### B. People, names, and relationships

#### 1. Main subject (`@I7@` Alexander "Alex" Sebastian Müller) - *Inspect this page thoroughly*
- [ ] **Summary Block:** Shows Gramps ID, Gender, Birth (`12 JAN 1960`), Death (`31 DEC 2024`), Age at Death (`64`), Primary Portrait (the untitled `Sherlock_Holmes` record), and the tag `Featured`.
- [ ] **Names:** Primary name (`Alexander Sebastian Müller`), Nickname (`Alex`), Call Name (`Sebastian`, visually distinguished if supported), Alt Name 1 (`Alex Miller`), Alt Name 2 (`"Alex" & <Test> Müller`), plus Name-level Citation and Name-level Note.
- [ ] **Parents, Half-Siblings & Full Siblings:** Shows parents (`@I3@`, `@I5@`), full sibling (`@I8@` Sophie), and half-sibling (`@I9@` Tariq via `@F3@`) when *half-siblings* and *parent information* options are enabled.
- [ ] **Multiple Unions (`@F5@` & `@F6@`):** Both partner families appear cleanly; `@I7@` appears under both spouse branches in partner-initial family indexes.
- [ ] **12 Events & Date Variants:** Birth (with **2 citations**, quoted `DATA.TEXT`, citation note), Baptism (shared with `@I8@` Witness), Education (`University of Oxford (Philosophy and Modern Languages)`, `BET 1978 AND 1982`, Oxford), Graduation (`BA (Hons) in Philosophy and Modern Languages`, `15 JUN 1982`), Education (`McGill University (Linguistics)`, `BET 1982 AND 1986`, Montréal), Graduation (`PhD in Linguistics`, `1986`), Occupation (`Professor of Linguistics`, `FROM 1986 TO 2020`), Residence (`AFT 1990`), Retirement (`Retired as Professor of Linguistics`, `2020`), Custom Achievement (`Elected Fellow of the British Academy (FBA)`, `19 JUL 2012`), Death (`31 DEC 2024`), Burial (`05 JAN 2025`).
- [ ] **Attributes & Notes:** Person-level standard and custom attribute; event-level and event-reference-level attributes; shared note; inline multi-paragraph note (`CONT`/`CONC`); styled rich-text note (**Bold**, *Italic*, Underline, Link, and text and background colours).
- [ ] **LDS Ordinances:** `BAPL`, `CONL`, `ENDL`, and `SLGC` with temple, date, status `COMPLETED`, and a citation on the baptism.
- [ ] **Associations:** Public association (`Godchild` -> `@I16@` Nadia Varga, with Note & Citation), ordinary `Family correspondence` association to `@I3@` Johann Wolfgang Müller with its own citation and note, Witness association (`@I17@` in the non-privacy run), and the reciprocal `DNA` association to `@I22@` Clara Bennett, whose evidence of `89.4 cM` and citation of `@S11@` state on the DNA card of `@I7@` alone. The `Cited by` roster of `@S1@` states the `Godchild` and the `Family correspondence` relationship on their association rows.
- [ ] **Addresses & Web Links:** Dated full address (all components + phone + note + citation of `@S14@` `Kensington and Chelsea Electoral Register`), sparse address (`Montréal, Canada` with **no stray commas/separators**), and all 5 web links (HTTPS with desc, no-scheme with inserted `https://`, email with inserted `mailto:`, FTP with inserted `ftp://`, no-description falling back to URL).
- [ ] **Gallery Deduplication:** `1930_US_Census_with_Alma_White.jpg` appears **only once** in `@I7@`'s gallery through the `@I7@` Birth event reference, while retaining all back-references. The page portrait is the untitled `Sherlock_Holmes` record, because its gallery reference carries the `Portrait` marker.
- [ ] **Pedigree / Ancestor & Descendant Charts (on `@I7@`, `@I1@`, `@I13@`):**
  - [ ] Ancestor depth 4 renders up to `@I1@`/`@I2@` cleanly.
  - [ ] Descendant chart from `@I1@` handles `@F5@` **cousin marriage (pedigree collapse)** without infinite loops, duplicate-ID collisions, or broken relative links.

#### 2. Edge-case individual pages (spot-check each)
- [ ] **`@I1@` (Hans Jürgen Müller):** Birth name as primary with `Dr.` and `Sr.` on a dated `aka` alternate name (`AFT 1930`); umlaut (`ü`), married family (`@F1@`) with two children, the tag `Heatmap-Test`, and a 1930 Census event (`14 APR 1930`, `New York, New York, USA`) cited to `@S2@` with the 1930 census sheet as its media; four media references (the WebP test image leads the gallery, a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` carries a blank `Portrait` marker and opens as the page portrait inside `span.crisp-portrait-crop` ahead of gallery order, then the animated GIF and the plain-text document) open in the gallery and the viewer.
- [ ] **`@I2@` (Élodie-Marie O'Connor):** Leading accent (`É`), apostrophe (`'`), `ABT 1902` and `ABT 1938` dates, and a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait.
- [ ] **`@I3@` (Johann Wolfgang Müller):** Two unions; `Portrait_of_Émile_Muller_1864_(transparent).png` carries a `no-border` portrait marker and opens as a frameless page portrait inside `div.snapshot.crisp-portrait-frameless`.
- [ ] **`@I4@` (Klara Müller):** No Death event -> Burial (`BURI`) fallback works cleanly, and a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` opens as the page portrait.
- [ ] **`@I5@` (花子 佐藤 / Hanako Satō):** CJK Kanji primary name + Latin macron (`ō`) alt name + `小野玄妙.jpg` CJK filename; the unmarked media states no page portrait.
- [ ] **`@I6@` (ليلى المنصور / Layla Al-Mansoor):** Arabic RTL primary name + hyphenated alt name; layout doesn't break RTL/LTR alignment.
- [ ] **`@I8@` (Sophie Müller):** Shared-event Witness role back-link to `@I7@`'s Baptism.
- [ ] **`@I10@` (Łukasz Żółć-Østergaard):** Polish (`Ł/Ż/ó/ć`) + Nordic (`Ø`) sorting; a bare Naturalisation event (`NATU`) with no date, place, or description, whose citation renders inside `.crisp-event-detail` beneath the heading, and a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait.
- [ ] **`@I12@` (Sakura):** Mononym (no surname) lands in the **Unknown** surname bucket cleanly without blank-surname errors.
- [ ] **`@I13@` (Maya Müller):** A cropped face from `Peter_Joseph_Berger_Family_1849.jpg` opens as the page portrait.
- [ ] **`@I14@` (Lucia Varga-Müller):** An affirmed name and gender with a private birth name (`Leo Varga-Müller`) and a private transition note; **Multiple pairs of parents** displayed cleanly (`Adopted` in `@F5@` + `Biological` in `@F7@`), and a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait.
- [ ] **`@I15@` (Kai Müller):** **Foster** child relationship label (`@F6@`) (and Stepchild if added), and a cropped face from `Peter_Joseph_Berger_Family_1849.jpg` as the page portrait.
- [ ] **`@I16@` (Nadia Varga):** Single parent (`@F7@`); no Birth (`CHR` fallback); no Death (`CREM` fallback); back-link for Godchild association.
- [ ] **`@I17@` (`张伟 "Bobby" & <Test> /张/`):** Simplified Chinese + escaping in non-privacy run.
- [ ] **`@I18@` (Isolated Record):** Unknown gender (`U`), zero dates, zero places, zero parents/partners/children -> zero crashes or empty-table artefacts.
- [ ] **`@I20@`-`@I24@` (Bennett / Brooks / Carter):** A separate DNA-linked tree island that no relation joins to the main subject; `@I22@` Clara Bennett carries the tag `Unplaced DNA match` and the reciprocal `DNA` association to `@I7@`, so her page states the kits that match her in a DNA card with no kit of her own, and her page links into the island through `@F9@` and `@F10@`.
- [ ] **`@I25@`-`@I27@` (Foster / Davies) and `@I31@`-`@I33@` (Olivia Parker / Rachel Wright):** Living couples and their living children in Oxford and London; Frederick Foster is cited to a military service record, `@F11@` is a post-2019 opposite-sex civil union with no marriage event, Olivia Parker and Rachel Wright form a post-2014 same-sex marriage in London, and Samuel Parker is recorded as Olivia's birth child and Rachel's adopted child.
- [ ] **`@I28@`-`@I30@` (Hofmann / Laurent):** An international migration family with a Berlin birth, a Montréal death, and a marriage in `Montréal, Québec, Canada` that states no coordinates; `@I28@` Henrik Hofmann carries his localised emigration name `Henri Hoffman` as a dated alternate name, and `@I30@` Lucas Hoffman carries the tag `Unknown Connection`, which the tag directory states as a card of its own.
- [ ] **`@I34@`-`@I36@` (Olsen / Taylor):** Deceased Ragnar Olsen and Victoria Taylor form a biological-only union whose custom relationship is `None`, with living child Claire Taylor. Ragnar's card names Victoria `Other parent:` and its `<h3>Family</h3>` heading opens `@F14@`; his descendant tree states `none.`. Ragnar states no parents and no DNA card: he was a 1965 exchange student in London who returned to Norway and never took a DNA test. Claire states `DNA Matches (1)` for the kit of Sophie Müller (`64 cM`) and the research note that filtering her maternal matches identified Ragnar Olsen as her biological father without adding his Norwegian relatives to the Müller tree.
- [ ] **`@I42@`-`@I45@` (Müller / Taylor ancestors):** `@I42@` Paul Müller (`ABT 1874`-`ABT 1945`) and `@I43@` Margarete Müller (`ABT 1877`-`ABT 1952`) of `@F41@` are the parents of `@I1@` Hans Jürgen Müller and `@I44@` Gertrud Müller (`ABT 1905`-`ABT 1985`), so Johann Wolfgang Müller and Victoria Taylor are first cousins and Sophie Müller and Claire Taylor are second cousins. Gertrud marries `@I45@` Thomas Taylor (`ABT 1903`-`ABT 1978`) in `@F42@` (`1932`), and their daughter `@I35@` Victoria Taylor forms a biological-only union with `@I34@` Ragnar Olsen in `@F14@`.

---

### C. Family pages (`@F1@`-`@F14@`)
- [ ] **`@F1@`:** Married (`12 DEC 1922`) with no divorce, with a shared media reference on the marriage and on the union; the marriage states a citation carrying a page and a note, and the union states a family citation of the 1930 Census (`Household 18, Sheet 4B`); the portrait of the union stands inside the union card, never beside it.
- [ ] **`@F2@`:** Two marriage events (`05 MAY 1958` civil, `10 MAY 1958` religious) + 2 children.
- [ ] **`@F3@`:** `Unmarried` relationship label, child, **no marriage event**.
- [ ] **`@F4@`:** `Married` relationship label, London marriage (`14 MAY 1955`) and divorce (`AFT 1975`).
- [ ] **`@F5@`:** **Cousin marriage**, biological + adopted children, `MARR`, LDS `SLGS` sealing, an added Family-role event reference, and the Family Map; the marriage and the sealing carry plain citations of `@S1@` without notes.
- [ ] **`@F6@`:** **Custom relationship label** (`Partner`), mononym spouse, foster child, no marriage event.
- [ ] **`@F7@`:** **Single-parent family** (mother `@I16@` only, no father -> zero `NoneType` errors).
- [ ] **`@F8@`:** Second marriage of `@I1@` to `@I19@` Clara Schmidt, `MARR` (`14 FEB 1940`), no children.
- [ ] **`@F9@`:** Deceased union (Arthur Bennett + Beatrice Brooks, `10 JUN 1956`) in the separate DNA-linked tree island, its marriage cited to `@S1@` (`Marriage entry 1956/214`) and `@S7@` (`Licence Register 1956/4.`).
- [ ] **`@F10@`:** Mixed-status marriage (living Daniel Carter + deceased Clara Bennett, `15 MAY 1989`), one living child, no marriage-place ambiguity.
- [ ] **`@F11@`:** Living post-2019 opposite-sex `Civil Union` in Oxford with one living child and no marriage event; both spouses and the child are alive.
- [ ] **`@F13@`:** Living same-sex marriage in London (`24 AUG 2015`) with one living child, recorded with Olivia as birth parent and Rachel as adoptive parent; both spouses and the child are alive.
- [ ] **`@F12@`:** International union (deceased Henrik Hofmann + living Marie Laurent) in `Montréal, Québec, Canada`.
- [ ] **`@F14@`:** Custom `None` relationship with no marriage event, one living child, and the public family note `Biological parents; DNA testing identified Ragnar Olsen as the father.` The standalone page states a `None` badge; embedded cards use `Other parent:` and descendant trees use `none.`. Single `<h3>Family</h3>` and numbered `<h4>Family N</h4>` headings on person pages open their standalone family pages, while partner roles read `Spouse:`, `Unmarried:`, `Civil Union:`, `Unknown:`, `Other parent:`, or the custom label such as `Partner:`. `@F41@` (Paul Müller + Margarete Müller, `1898`) carries the line of Johann Wolfgang Müller and Victoria Taylor, and `@F42@` (Thomas Taylor + Gertrud Müller, `1932`) carries the line to Victoria Taylor.

---

### D. Directory, index, and archival pages

- [ ] **Individuals & Surnames Indexes:** Alpha-sorting & letter-bucket grouping handle `Müller`, `O'Connor`, `Żółć-Østergaard`, `佐藤` / `Satō`, `المنصور` / `Al-Mansoor`, `张`, and `Unknown` (`Sakura`); the individuals index resolves to 15 Latin initial buckets plus the CJK, Arabic, and Unknown buckets, and letter `B` carries more than one surname (`Bennett`, `Brooks`).
- [ ] **Events Index:** Cards appear for all 14+ event types; shared events show all participants & roles (`Witness`, family role).
- [ ] **Places & Maps / Heatmaps:**
  - [ ] The place page of the historical city opens as `Gdańsk, Pomeranian Voivodeship, Poland`; its 1922 event shows `Danzig, West Prussia, Germany`, and its 1939 to 1946 event shows `Danzig, West Prussia, Germany until 1945; Gdańsk, Pomeranian Voivodeship, Poland from 1946`. The page opens no lead image and its media gallery lists the DjVu record `History and Map of Danzig, 1844` as a document.
  - [ ] A dated alternative name and dated enclosing references show `Danzig` and `Gdańsk` as separate directory eras with their own event spans and counts.
  - [ ] `Cieszyn` opens as `Cieszyn, Silesia, Poland`; its 1910 event states `Cieszyn, Austrian Silesia, Austria-Hungary`, and its 1950 event states the modern jurisdiction.
  - [ ] `Český Těšín` opens as `Český Těšín, Silesia, Czechia`; its 1925 event states `Český Těšín, Silesia, Czechoslovakia`.
  - [ ] The directory keeps the historical `Austria-Hungary` and `Czechoslovakia` shelves for dated events, while both place pages open under current countries.
  - [ ] `14 Church Lane, Avonham` states the `St Aetherius Parish` context and `137 Mill Lane, Avonham` states the `St Sebastian Parish` context. The main trail states the shared hierarchy and address once, and the second parish states as `Also in:` without repeating either. Both pages state that the adjoining smallholdings lie in different parishes.
  - [ ] `Marienkirche, Berlin, Germany` and `Marienkirche, Gdańsk, Pomeranian Voivodeship, Poland` remain two separate directory rows and pages despite their shared local name. Neither invents an English name.
  - [ ] `Neudorf` stays a village with the note `Needs further research.` and no invented country, region, or parish. Its 1960 residence cites `Passenger Manifest Index, 1960`.
  - [ ] `place-warnings.txt` states the undated Gdańsk event and no other place warning. A site whose place labels all resolve writes no warnings file.
  - [ ] Leading numerical addresses (`14 Paddington Street`, `38 Devonshire Street`) sort and display cleanly; accented (`Montréal`, `Český Těšín`), minimal (`Unknown Parish`), and **Unused** places render properly when **Include unused place pages** is checked under **Include**.
  - [ ] Multiple events at `14 Paddington Street` combine cleanly in map popups, including the residence of `@I1@` from 1931 to 1938; the building shows the postal code `W1U 5QN` and no coordinates, while `London` shows `51.5074` and `-0.1278`. The building also includes a citation of the 1939 National Register (`RG 101/0142B, 14 Paddington Street`) as an inline marker on its summary card and a `Sources` card holding the register.
  - [ ] A place without coordinates (`Montréal`) does not break map scripts.
  - [ ] Tag Heatmap (`Heatmap-Test`) renders points for tagged person/events.
- [ ] **Sources & Citations (`@S1@`-`@S15@`):**
  - [ ] `@S1@`: Full title, author, abbreviation, publication info, repository link + call number + media type, attached PDF, note, attributes, tags.
  - [ ] `@S2@`: Title starting with year (`1930...`) collates properly; no repository doesn't leave broken links; its `Cited by` roster lists one row per record without repeating a record.
  - [ ] `sources.html` (By tag) groups across the 8 named tags (`Census`, `Church Records`, `Civil Registration`, `Confidential`, `DNA`, `Featured`, `Military`, `Newspaper`) plus `Untagged`, and every tag card lists its sources with no duplicate rows; `@S1@`, `@S4@`, and `@S5@` appear under more than one tag card.
  - [ ] `@S6@` links its repository `@R2@`, which states no name, to the clean `Untitled Repository` fallback instead of a blank or broken link.
  - [ ] `sources_title.html` (By title) collates all 15 sources across 13 initial buckets; sources without a tag land under `Untagged` only.
  - [ ] Shared Citation (`@S2@ Sheet 4B`) lists its back-references across the person record of `@I1@` and the census sheet, while the census event of `@I1@` and the union `@F1@` show their own citations of the same source; `@S1@` lists one `Cited by` row for `@I7@` although the subject cites it through a name, a birth, an ordinance, and an association; citation numbering & bibliography agree.
- [ ] **Repositories (`@R1@`, `@R2@`):**
  - [ ] `@R1@`: Type, address, phone, email, URL, note, source back-links.
  - [ ] `@R2@`: Blank name displays `"Untitled Repository"` (or fallback label) cleanly.
- [ ] **Address Book:** Populates index and detail pages from `@I7@`'s addresses & web links.
- [ ] **Web Calendar:** Jan (`12 JAN`, `05 JAN`, `15 JAN`, `19 JAN`, `24 JAN`) and Dec (`04 DEC`, `12 DEC`, `14 DEC`, `18 DEC`, `28 DEC`, `31 DEC`) birthdays, marriages, and deaths appear; **January <-> December** year-boundary navigation works smoothly.
- [ ] **Statistics:** Gender counts (`Male`, `Female`, `Unknown`, `Other` if present), lifespan/age stats handle missing dates without division-by-zero, surname/event/media counts match fixture (incl. missing-file count = 1).
- [ ] **Updates Page:** Lists recent changes cleanly.
- [ ] **Home, Intro, Extra, Contact, Download & Notes:** Header/footer/home/intro/contact notes appear; Home & Intro images render (when configured); 2 download files + descriptions exist and download links resolve; 2nd-language switch works.

---

### E. Media matrix and upstream fixes verification (`test/media/`)

The defects enumerated below are resolved upstream defects of the NarrativeWeb report that CrispWeb replaces with its own generators. Each item remains a regression safeguard for the replacement.

- [ ] `Peter_Joseph_Berger_Family_1849.jpg`: Main portrait source, landscape thumbnailing, oversized original downscaling, cropped faces for `@I1@`, `@I2@`, `@I4@`, `@I10@`, `@I13@`, `@I14@`, and `@I15@`, gallery deduplication across person and event references, viewer zoom/pan, and Next/Previous navigation. Its media page shows its crop rectangles as `ol.RegionBox` links and lists the union card and the marriage event under `Appears on`.
- [ ] `Portrait_of_Émile_Muller_1864_(transparent).png`: Frameless page portrait of `@I3@` inside `div.snapshot.crisp-portrait-frameless`, aspect ratio preservation, tall scaling, and alpha transparency preservation in thumbnails (verifying background does not render black).
- [ ] `Animated glider emblem.gif`: GIF MIME handling, animation preservation, and URL space encoding (`%20`) in `href` and `src` attributes.
- [ ] `Case_of_twins_-_question_of_primogeniture_(IA_b30565042).pdf`: PDF document branch handling for a 1-page 1861 primogeniture pamphlet, preview fallback icon at intentional size (Resolved Upstream Defect 5), and direct link to copied file.
- [ ] `Cyclopaedia_of_English_Literature_1844_Volume_1_page_548.djvu`: DjVu document handling for a scanned volume; the record shows a document icon and a direct open/download link instead of a broken browser `<img>` tag, and the `Gdańsk` place page lists it in its gallery without an image of the `.djvu` file.
- [ ] `unicode_test.txt`: Generic non-image plain-text handling, UTF-8 character preservation, and document icon fallback.
- [ ] `Cascading_arpeggios_on_celesta_from_Sugar_Plum_Fairy.mp3`: Audio MIME handling for a celesta arpeggios MP3, document/audio fallback icon at intentional size (Resolved Upstream Defect 5), and direct link to copied file.
- [ ] `Arrivée_d'un_train_à_Perrache_-_Court_métrage_1896.webm.480p.vp9.mp4`: Video MIME handling for the 1896 Lumière train film, document/video fallback icon at intentional size (Resolved Upstream Defect 5), and direct link to copied file.
- [ ] `小野玄妙.jpg`: CJK character path preservation and UTF-8 URL encoding in `href` and `src` attributes.
- [ ] `Sherlock_Holmes_-_The_Man_with_the_Twisted_Lip_(colored).jpg`: Page portrait of `@I7@`; untitled media record verifying non-empty `alt` attribute and `Document` caption fallback when title is blank.
- [ ] `Sherlock_Holmes_-_The_Man_with_the_Twisted_Lip_(corrupted).jpg`: Corrupted JPEG header verifying `image_size` fails safely without crashing and does not emit `style="width: 0px"` (Resolved Upstream Defect 1).
- [ ] `La_Gioconda,_Leonardo_Da_Vinci.jpg`: Private media filtering (must vanish completely from generated HTML, gallery strips, and output folders during a privacy run).
- [ ] `A_Vase_of_Flowers_NG_1883_.png`: Unused media object (present in media table but unreferenced by any person, event, family, or place; appears only when the unused media option is enabled).
- [ ] `1930_US_Census_with_Alma_White.jpg`: High-resolution oversized image handling for a 1930 US Census sheet; verifies unmodified file copying and complete image viewer display. Its media page lists the 1930 census event of `@I1@`, the birth event of `@I7@`, and the 1930 Census source under `Appears on`, and shows the citation marker of the source on its summary card.
- [ ] `Portrait_de_Madeleine_Zillhardt_(Breslau,_Musée_d'Orsay,_Paris).webp`: WebP format validation (Resolved Upstream Defect 1); verifies no `style="width: 0px"` emission when GdkPixbuf lacks a WebP loader, allowing native browser display and safe fallback.
- [ ] `missing_file.jpg`: Intentionally absent on disk (Resolved Upstream Defect 4); verifies `MissingImage` notice and stats count increment with zero broken `<img>` 404 tags on portraits or viewer.
- [ ] `thumbnails.html`: Modernized thumbnail index (Resolved Upstream Defect 3); verifies CrispWeb card grid layout, zero `table.infolist` markup, safe handling of null or empty MIME strings, and zero duplicate rows.
- [ ] **Resolved Upstream Defect 6: Association Source Collection Omission:** Upstream `webreport` traverses person, event, family, and media citations to build `obj_dict[Source]`, but omits citations attached to person associations (`PersonRef` / `ASSO`). Sources cited solely on an association (such as DNA matches or witnesses) are never generated, causing broken local links on the individual page and dropping the source from the Sources directory. CrispWeb traverses association citations during initialization so these sources are published and linked cleanly.

---

### F. Alternate runs and manual browser smoke checks

1. **Privacy Run (`hide private` ON + `restrict living` ON):**
   - [ ] `@I17@` (`张伟...`), Private media (`La_Gioconda` / designated private image), Private place (`22 Königsallee, Grunewald, Berlin, Germany`), and Private note **completely vanish** (zero files, zero index rows, zero search/map entries).
   - [ ] `@I7@`'s `Witness` association to `@I17@` vanishes completely.
   - [ ] Living people (`@I8@`, `@I9@`, `@I11@`, `@I12@`, `@I13@`, `@I14@`, `@I15@`, `@I23@`, `@I24@`, `@I25@`, `@I26@`, `@I27@`, `@I29@`, `@I30@`, `@I31@`, `@I32@`, `@I33@`) are restricted/redacted per settings.
   - [ ] `@S10@` (Restricted Personnel Dossier) and its unique `Confidential` tag card vanish completely: zero source entries, zero `sources.html` or `sources_title.html` rows, and no empty tag card left behind.
   - [ ] Living unions (`@F11@`, `@F13@`) redact the living spouses and their events per settings, while the kit of deceased `@I7@` stays visible with its matches, the living kit sharer `@I8@` publishes her kit under the pseudonym `Kit A` with no name, link, identifier, date, or family link of her record, and the living tagged sharer `@I5@` without a pseudonym states no kit.
2. **GEDCOM Baseline Run (`coverage.ged`):**
   - [ ] Imports with the single deliberate `media/missing_file.jpg` error and no others, then generates cleanly; differences vs. `coverage.gramps` match only the known GEDCOM 5.5.1 omissions.
3. **Report-Option Smoke Tests:**
   - [ ] `gallery` off (no media pages/strips/portraits/`thumbnails.html`).
   - [ ] `create_thumbs_only` on **(Resolved Upstream Defect 4)**: zero 404 `images/...` references in portraits or strips.
   - [ ] `maxinitialimagewidth` at `0`, `800`, `2000` **(Resolved Upstream Defect 1)**: zero `width: 0px` glitches.
   - [ ] Archive / CMS / external map tiles / alternate nav modes / multi-language run (2nd language image paths resolve).
4. **Manual Browser UX Checks (Desktop + Narrow/Mobile Width):**
   - [ ] Image viewer opens, zooms, pans, navigates Previous/Next (first/middle/last), downloads, and closes on `Escape` and backdrop click.
   - [ ] Disclosures, return-to-top, interactive maps, and calendar navigation work with **zero DevTools console errors**.

---

### G. DNA directory and person page DNA cards

- [ ] **One page per tagged kit:** only the records that carry the tag `DNA` state a page, resolved by surname and then by given name: Alexander Sebastian Müller on `dna.html`, Sophie Müller on `dna_02.html`, and Hanako Satō on `dna_03.html`. A record that only matches a kit (Tariq Al-Mansoor, Claire Taylor, and Clara Bennett) states no DNA page of its own, and the directory states no `dna_name.html`.
- [ ] **Person chips:** a row of chips above the card opens every page of the directory in the alphabetical order of the tagged kits, marks the chip of the current page, and states the name of each kit.
- [ ] **Match closeness:** the roster of each page runs from the closest match to the distantest by shared centimorgans, then by the longest segment, then by the name of the match: Alexander states Hanako Satō (`3485 cM`), Tariq Al-Mansoor (`1740 cM`), Daniel Carter (`91 cM`), Clara Bennett (`89.4 cM`), and Lucas Hoffman (`54 cM`); Sophie states Tariq Al-Mansoor (`1685 cM`), Clara Bennett (`68.5 cM`), and Claire Taylor (`64 cM`); Hanako states Alexander Sebastian Müller (`3485 cM`) and Clara Bennett (`148.2 cM`).
- [ ] **Plain English metrics:** each row states the metric of its match as one parenthetical line holding the longest segment and the segment count, with no arithmetic average. Daniel Carter reads `91 cM (8 segments)` and states no longest segment because AncestryDNA reports none, Lucas Hoffman reads `54 cM (longest segment 28.5 cM, 3 segments)`, Clara Bennett on the page of Hanako reads `148.2 cM (longest segment 38.4 cM, 6 segments)`, Clara Bennett on the page of Alexander reads `89.4 cM` with no metric because the GEDCOM baseline states the total alone, and a match of one segment states its longest segment and its count alone. The shared centimorgans and the metric share the secondary tier of the type scale at 0.9em and weight 400, so no figure states a bold weight.
- [ ] **Threshold subtitle:** every directory card opens with one quiet threshold note styled as `crisp-meta-note` that states the record, the order of the roster, and the limits of the report: `DNA matches in this kit. Closest matches first (minimums of 40 cM total and 15 cM longest segment).` on the default run, with a limit of `0` leaving its clause out and a run with both limits at `0` stating the order alone.
- [ ] **One row per match:** Daniel Carter matches the kit of Alexander Sebastian Müller through AncestryDNA (`91.0 cM`, 8 segments) and 23andMe (`88.2 cM`, longest 45.3 cM, 4 segments), so `dna.html` states his closest figure once, `91 cM (8 segments)`, with the pill `AncestryDNA, 23andMe`, while a run that ticks `Show every DNA comparison` states one row for each service.
- [ ] **Unplaced DNA match line:** Clara Bennett carries the tag `Unplaced DNA match`, so her page states `Related by DNA. No documented connection has been found so far.` under her name in place of the tag's chip, the tag directory states a card for the tag holding her record, and she carries no `DNA` tag.
- [ ] **Match tags:** a DNA row states the visible tags of the matched record as pills by default, so Lucas Hoffman's `Unknown Connection` reads beside his `54 cM` row on `dna.html` and on the page of Alexander Sebastian Müller, and the tag directory states a card for the tag. A row never states the `DNA` marker of the kit or the `Unplaced DNA match` tag, and the `Hide DNA match tags` option removes every pill.
- [ ] **Index rows without notes:** the directory states each match as one line of its roster and no note card, so the `Research` notes of the fixture (`Chr 4: 12-45 Mb`, `Matched via GEDmatch kit #M74102`, `DNA-proven association`, `Filtering Claire's maternal matches`) appear on the pages of the records alone, and only in a run that includes the records marked private.
- [ ] **Strictly genealogical pages:** no page states a Maternal or Paternal card, badge, or heading, no page states an inline CSV export block, and a record that only matches a kit states no directory page of its own.
- [ ] **Sub-threshold filtering:** Arthur Bennett (`25.4 cM`, longest `12.1 cM` on the kit of Alexander; `32.0 cM`, longest `15.0 cM` on the kit of Hanako) and the fragmented match of Beatrice Brooks (`46.0 cM` across `7` segments with a longest segment of `9.5 cM` on the 23andMe kit of Hanako) state no row under the default thresholds of `40 cM` total and `15 cM` longest, and they state a row when both thresholds are `0`. A match of a kit states no row in the `Associations` card of a record at any threshold, a DNA association whose subject or partner is living under the living settings of the report states no row either, and an ordinary association such as `Family correspondence` keeps its row.
- [ ] **Person page DNA cards:** a kit sharer states the card of their own kit alone, and a match-only relative states the card of the kits that match them. Alexander Sebastian Müller states one card, `DNA Matches (5)`, holding his own matches from Hanako Satō (`3485 cM`) through Lucas Hoffman (`54 cM`), with the line above the roster that opens the directory page of his kit and no second card. Sophie Müller states one card, `DNA Matches (3)`, for her own kit (Tariq Al-Mansoor, Clara Bennett, Claire Taylor) and no second card. Hanako Satō states one card, `DNA Matches (2)`, for her own kit (Alexander Sebastian Müller, Clara Bennett) and no second card. Clara Bennett states `DNA Matches (3)` holding the kits of Hanako Satō (`148.2 cM`), Alexander Sebastian Müller (`89.4 cM`) and Sophie Müller (`68.5 cM`), with no kit of her own. Tariq Al-Mansoor states `DNA Matches (2)` for the kits of Alexander (`1740 cM`) and Sophie (`1685 cM`), Claire Taylor states `DNA Matches (1)` for the kit of Sophie (`64 cM`) with no DNA association row, and Ragnar Olsen states no DNA card, because he never took a DNA test. Johann Wolfgang Müller states no DNA card, because he carries no tag. The `Show DNA matches open` option states every card open, and a card that the reader leaves closed prints nothing at all.
- [ ] **Services and notes:** every row states the testing service that the second line of its note names, or the service that the bracket of its relation names, and it reads `Unknown` where the record names none, so Lucas Hoffman reads `MyHeritage`, the rows of Alexander Sebastian Müller and Clara Bennett on `dna_03.html` read `23andMe` because the kit of Hanako Satō states 23andMe matches only, while the row of Clara Bennett on `dna.html` and the rows of Tariq Al-Mansoor and Clara Bennett on `dna_02.html` read `Unknown`; a `Migration - V4 - M` label reads `23andMe`, while a chip generation alone, a bare `23`, an upload site, and the placeholder of a picker state `Unknown`, and a sentence written in the service slot prints as the note rather than disappearing. The author of a source never states a service. A `Research` note renders beneath the row or the kit line that carries it on the page of a record, with 8px of air above the card, no row echoes the page text of the citation that states the figures that its labels already carry, and no note states a speculative relationship such as an estimated cousin.
- [ ] **Provenance notes and `DNA Note`:** each kit sharer states a `DNA Note` attribute that renders as one quiet `crisp-meta-note` above the roster on the directory page of the kit and beneath the directory line on the person DNA card, while the Other details Attributes card of the record states no line of it: Alexander Sebastian Müller reads `Tested with 23andMe and AncestryDNA; additional matches added manually from GEDmatch.`, Sophie Müller reads `Tested with 23andMe; additional matches added manually from GEDmatch.`, and Hanako Satō reads `Tested with 23andMe only.`, while Hanako states no Other details card at all. A `DNA Note` marked `Private` is withheld when `Include data marked private` is off and shown when it is on. In the privacy run the note appears on the `Kit A` directory page and on the public DNA card of Alexander Sebastian Müller, and the note states no name, identifier, date, or raw kit number of the living sharer.
- [ ] **Pseudonym on a restricted site:** in the privacy run the directory states two pages only, `Kit A` states the kit of the living sharer Sophie Müller as plain unlinked text in the directory and on the page of Clara Bennett (`68.5 cM`), with no name, link, Gramps ID, date, or family link of her record on those pages, Alexander Sebastian Müller states no alias kit and no `2610 cM` match, Hanako Satō states no kit, and the page of Sophie carries no DNA card that leads to the alias.