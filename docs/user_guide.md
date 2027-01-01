# CrispWeb user guide

CrispWeb is a Gramps report that turns your family tree into a browsable web site: a set of plain pages that open in any browser, read well on a phone, and keep every record you have entered. One run writes the whole site into a folder you choose, and that folder can be kept on your own computer, copied to a memory stick, or uploaded to web space.

Nothing in this guide requires programming. Every setting named here appears in the report dialog that opens when you choose Reports, Web Pages, Crisp Web Site in Gramps.

## Quick start

Download the latest release archive, [CrispWeb.addon.tgz](https://github.com/robkam/CrispWeb/releases/latest/download/CrispWeb.addon.tgz), and follow the installation instructions in [addon/README.md](../addon/README.md) before you start.

1. On the Report Options tab, choose the **Filter** that states how much of the tree the site covers, and choose the **Filter Person** when the filter is built around one person. On the Crisp Trees and Records tab, choose how many generations the ancestor and descendant trees on person pages should reach. On the Site Identity tab, state the site name. Leave the Filter on **Shows the entire database** when you want every record in your tree.
2. Choose the destination folder on the Report Options tab. Gramps suggests a folder named after your tree and ending in `_crispweb`.
3. Click OK and wait for the report to finish. Open the destination folder and double click `index.html` to read the site. No server is needed.

The report keeps your settings between runs, so a second site is one click away once the first one reads the way you want. The Filter Person follows the person active in the People view each time the dialog opens, so check that field before a run that builds the site around one person.

## Demonstration sites

The project publishes two live demonstration sites, both built from the same reference family tree, `coverage.gramps`, that ships in the `test` folder of the repository. Nothing in them is your data, so you can click through every page and compare the result with the settings that produced it.

- The [public demonstration site](https://robkam.github.io/CrispWeb/public/) is multilingual, published in English and German with privacy enabled: private records withheld, living people reduced to the shape you choose, and search indexing switched off. Compare it with your own tree when you prepare a site for the open web.
- The [private demonstration site](https://robkam.github.io/CrispWeb/coverage/) is the full coverage (private) demo, published in English only, showing the full records, including the entries that the public site withholds, as a site that stays inside a family and circulates on a local disk or a private folder.

Both sites use fictitious people, places, and dates, and share the same random public-domain Wikimedia Commons media files under their original filenames, which do not necessarily match the entries they illustrate. Read them before you build your first site to see how a finished CrispWeb site behaves on a phone, on a large screen, and in print.

## What a generated site contains

The site opens on a home page with a tab row across the top. The tabs lead to the directories that the report generates: Individuals, Surnames, Families, DNA, Tags, Events, Places, Heatmaps, Sources, Repositories, Media, Thumbnails, Calendar, Address Book, Download, Contact, Statistics and Updates. A tab appears only when the matching directory is switched on, so a small site keeps a short tab row.

Every person, family, place, event, source and repository record has a page of its own. A record page opens with the name of the record, then states its details, its events, its notes, its sources and its photographs, each inside its own card. Most cards open and close, and each page opens in the state you chose in the dialog.

## Report options reference

The dialog groups its settings on tabs, and the tabs read in the order below. For every setting this guide states the name shown in the dialog, the state the report starts from, what the setting changes in the generated site, and when it is worth changing.

### Report Options

- **Store website in .tar.gz archive.** Default: off. Writes the whole site as one compressed archive instead of a folder of files. Useful when the site is handed to someone as a single file, or when a web host prefers one upload.
- **Destination.** Default: a folder named after your tree with the suffix `_crispweb`, inside the web folder stated in your Gramps preferences. States where the site is written. Point it at a folder of your own when you keep sites together, and keep a copy of an earlier site elsewhere when you rebuild one that is already published.
- **Filter.** Default: Shows the entire database. States the scope of the site. The five built-in choices read **Shows the entire database**, **Shows descendants of X**, **Shows descendants of X and their spouses**, **Shows ancestors of X**, and **Shows people sharing an ancestor with X**, where X is the Filter Person, and your own custom person filters follow them. Useful for a site about one branch, or for a small site that can be checked page by page.
- **Filter Person.** States the centre person of the report, who is the person that the built-in filters under **Filter** are built around. The field lists the filters once a person is chosen, names the person in the relationship card on each person page, and is the person that the footer line links to. It is enabled when a filter other than the entire database is chosen, or when either **Show each person's relationship to the Filter Person** or **Add a footer line stating the site's scope** is ticked. Click the person button to choose another person; the picker lists everyone in the tree, and typing a name in the search box narrows the list.
- **Show each person's relationship to the Filter Person.** Default: off. Adds a **Relation to** card on each person page saying how that person is related to the Filter Person. Useful for a site built around one line of descent. The card is left off when the Filter Person is hidden by the living or privacy settings.
- **Add a footer line stating the site's scope.** Default: off. Adds one line at the end of every page footer. The wording is chosen with **Footer line wording** on the Site Identity tab, which offers **Shows ...**, **Created for ...**, and **Custom text**. Under **Shows ...** the entire database filter reads **Shows the entire database**, a built-in person filter reads **Shows descendants of** and follows with the Filter Person's name as a link, and the other built-in filters read in the same way; under **Created for ...** the entire database filter leads with **Created for** and links the Filter Person, a built-in person filter links the filter name to the Filter Person's page, and a custom filter states its own name without a link; under **Custom text** the line states the words in **Custom footer text** as written, without a link, and falls back to the **Shows ...** wording when empty. The line is left off when a person filter's Filter Person is not part of the site.
- **Living People.** Default: Included, and all data. States how much of a living person appears on the site. The choices are **Included, and all data**, **Full names, but data removed**, **Given names replaced, and data removed**, **Complete names replaced, and data removed**, and **Not included**. CrispWeb displays plain `Living`, or `Living <Surname>` when surnames are kept, translated in each site language (for example `Lebend` in German), ignoring Gramps's *Edit > Preferences > Text* placeholder, and keeps every living relative visible in descendant trees without collapsing branches. Change this before any site leaves your computer.
- **Years from death to consider living.** Available when living people are handled in any way other than included in full. Default: 0. Treats a person who died within this many years as still living. A value of 5 to 10 covers people whose death is recent enough that their family would not expect the record in public.
- **Include data marked private.** Default: off. Includes the records, and the parts of records, that you marked private in Gramps. Leave it off for a public site and switch it on only for a site that stays in the family.

### Crisp Appearance

This tab holds the presentation settings that shape how the site looks and how every page behaves.

- **Color theme.** (Displayed as Colour theme in British English.) Default: Slate. States the colour family of the whole site, from Slate through the blues, greens, purples and reds to Rose, twenty-two in all. Every theme restates the light pages, the dark pages that a reader's system setting asks for, and the printed page, so the contrast stays the same whatever theme you choose.
- **Portrait size.** Default: Standard (240px). States the largest width of the portrait or lead image at the top of a record page on a wide screen. Medium (300px) and Large (360px) suit a site whose photographs are the main attraction. An image smaller than the chosen width is never stretched, and phones and printed pages always keep a compact size.
- **Portrait attribute.** Default: Portrait. States the attribute name that marks the image a record should lead with. Add that attribute in the Gallery tab of the record, either to the image or to the record with the media identifier, and the report states the marked image as the portrait. Choose another name only when your tree already uses a different word for it.
- **Use first gallery image when no portrait is marked.** Default: off. Gives a record a portrait even when no image carries the portrait marker, by using the first public image in its gallery. Documents, missing files and private images are skipped. Convenient for a tree in which portraits were never marked, and best left off once the images that matter are marked, so that a census scan never leads a page.
- **Show media gallery open.** Default: off. Opens the gallery card of every record page instead of leaving it closed under its band. Turn it on for a site where the photographs are the reason to visit.
- **Base media path override.** Default: empty. States a folder used instead of Edit > Preferences > Family Tree > Base media path for this report run. Relative media paths resolve against this folder without changing database preferences, so a single run can read media from another folder while the Family Tree preference stays as it is. Leave it empty to use the Family Tree preference.
- **Ask search engines not to index this site.** Default: off. Asks search engines to keep the site out of their results. Turn it on for any site that carries records of living people, even when those records are reduced.
- **Open external links in new tab.** Default: off. States the http:// and https:// links of the site, which cover a web link of a record, a historical map link of a place, and a link inside a note or the footer, so that they open in a new browser tab and the reader keeps the page that they were reading. A mail address and a local address always keep the current tab.

### Crisp Trees and Records

This tab holds the settings of the text trees and the sources directory on record pages.

- **Ancestor tree on person pages.** Default: on. Adds the collapsible ancestor tree to every person page.
- **Ancestor tree generations.** Default: 4, from 2 to 12. States how many generations of ancestors the tree states. Four generations fit a screen, and a deeper tree suits a well documented line and a reader who wants its whole shape at once.
- **Show ancestor tree open.** Default: off. Opens the ancestor tree on every person page instead of leaving it closed. A site built for reading rather than searching reads well with both trees open.
- **Descendant tree on person pages.** Default: on. Adds the collapsible descendant tree to every person page.
- **Descendant tree generations (0 for all).** Default: 0, which states every generation. Set a number when a couple has so many descendants that the tree becomes hard to follow.
- **Show descendant tree open.** Default: off. Opens the descendant tree on every person page.
- **Group sources by tag.** Default: on. States the sources directory under the tags that your sources carry, with a companion directory by title. Turn it off when your sources carry no tags and the extra directory is noise.
- **Show source references open.** Default: off. Opens the source references card on record pages instead of leaving it closed. Useful for a site whose readers check citations as they read.

### Crisp DNA and Tags

This tab holds the settings of tags, event labels, and DNA matches.

- **Include tag directory.** Default: on. Generates the tag directory and links the tags of a record to it when **Tags** is enabled on the Display tab. Turn it off when you want tag names shown as plain text without a directory.
- **Hide tags.** Default: empty. States tag names, separated by commas, that the site never shows, on record pages or in the tag directory. Use it for working labels such as To Do or Needs Verification.
- **Remap event types.** Default: empty. Renames event types on the site, one replacement per pair, written as old=new and separated by commas, for example LVG=Living or CENS=Census. Useful when your tree records an event under a type that means nothing to a reader.
- **Hide event types.** Default: empty. States event types, separated by commas, that the site leaves out of its event lists and its event directory. Use it to keep housekeeping events such as a Living event out of a public site.
- **Include DNA directory.** Default: off. Generates a DNA directory with one page per person you have tagged `DNA`, listing the matches recorded against that person's kits and ordered by closeness. Only a tagged person states a kit, so tag only the people whose test results or match exports you were given. Switch it on once your tree carries DNA matches, and read the entries before the site goes public.
- **Show DNA matches open.** Default: off. Opens the DNA card of a person page instead of leaving it closed.
- **Minimum DNA match cM threshold.** Default: 40, from 0 to 4000. States the smallest shared amount, in centimorgans, that a match needs before it appears. A match below roughly 20 centimorgans is usually distant noise. In populations where cousins often marry, such as Ashkenazi Jewish, Romani, Acadian or certain Middle Eastern and South Asian families, many distant lines add up, so a threshold between 40 and 90 keeps the list readable.
- **Minimum DNA longest segment (cM).** Default: 15, from 0 to 500. States the smallest longest shared segment that counts as evidence of shared ancestry rather than coincidence. A match with no recorded segment length stays in the list unless the total threshold excludes it.
- **Show every DNA comparison.** Default: off. States one row for every testing service that matches a person, instead of one row per person. Turn it on when it matters which company produced which match.
- **Hide DNA match tags.** Default: off. Leaves the tags of a DNA match off its row. Turn it on when the tags of a match say nothing a reader needs.

### Site Identity

- **Website title.** Default: My Family Tree. States the name in the page header, the browser tab, and the page titles. Use the name the family knows the site by, for example the surname you are documenting.
- **Site banner image.** Default: empty. States a wide image that runs across the page header above the site title. Leave it empty for a plain header.
- **Banner description (alt text).** Default: empty. States the words a screen reader announces for the banner, and the text that a browser shows when the image cannot load. Leave it empty when the banner is purely decorative.
- **Site badge image.** Default: empty. States a small square image, such as a crest or a monogram, beside the site title. A transparent background works.
- **Badge description (alt text).** Default: empty. States the words a screen reader announces for the badge. Leave it empty when the badge only repeats the site name.
- **Show border around site badge.** Default: on. Draws the same hairline border that the rest of the site uses around the badge. Turn it off for a transparent badge that should float on the header.
- **Footer line wording.** Default: Shows .... States the wording of the optional footer line, which is switched on with **Add a footer line stating the site's scope** on the Report Options tab. **Shows ...** restates the Filter choice, **Created for ...** leads with Created for, and **Custom text** uses the words in **Custom footer text**.
- **Custom footer text.** Available when **Footer line wording** is **Custom text**. Default: empty. States the words of the footer line as written, without a link. Leave it empty to fall back to the **Shows ...** wording.

### Contact

- **Include contact page.** Default: off. Generates the Contact page and its tab from the details on this tab. Without any contact detail, the report generates no Contact page.
- **Use Gramps Researcher details.** Default: off. Uses the name, address, and email recorded under Edit > Preferences > Researcher. The seven matching fields below then show the Researcher values and cannot be edited here. Untick it to state the fields from the dialog alone.
- **Contact name.** Default: empty. States the name or organisation on the Contact page and in the footer copyright notice. Leave it empty to omit the name and the copyright notice.
- **Email.** Default: empty. States the email address on the Contact page. A standard address becomes a mailto link, and any other text is shown as written, so a public site can state an obfuscated address such as `info at example dot com`.
- **Telephone.** Default: empty. States a telephone number on the Contact page.
- **Website.** Default: empty. States a website address or text on the Contact page. Separate multiple entries with commas or semicolons; entries that begin with `http://` or `https://` become links.
- **Social media.** Default: empty. States social media links or handles on the Contact page, for example Mastodon, GitHub, or BlueSky. Separate multiple entries with commas or semicolons.
- **Address.** Default: empty. States the street or postal address on the Contact page.
- **City.** Default: empty. States the city or town on the Contact page.
- **State / Province.** Default: empty. States the state, county, or province on the Contact page.
- **Postal / ZIP code.** Default: empty. States the postal or ZIP code on the Contact page.
- **Country.** Default: empty. States the country on the Contact page.
- **Contact note.** Default: none. States a note from your tree on the Contact page, typically who to write to about the records.
- **Contact image.** Default: none. States an image on the Contact page.

### HTML Options

- **File extension.** Default: .html. States the ending of every generated page file. Keep .html unless your host states another ending.
- **Copyright.** Default: Standard copyright. States the copyright notice in the page footer, from the standard notice through the Creative Commons variants to no notice at all. Choose the notice that matches how the records are to be shared.
- **Add previous/next.** Default: off. Adds previous and next links to the navigation row, so a reader can step from one record to the next through a list. Handy for reading a whole branch in order.

### Display

- **Name format.** Default: the format named in your Gramps preferences. States how a name reads on the site, for example given name first or surname first. A site that sorts by surname usually reads best with the surname first.
- **Do we use multiple translations?** Default: off. Generates the site in more than one language, with a language selector in the header. Switch it on when the family reads more than one language, then complete the Translations tab.
- **Translation.** Default: your Gramps language. States the main language of the site.
- **Date format.** Default: the format stated in your preferences. States how dates read, for example a full month name or numbers only.
- **Gramps ID.** Default: Do not include. States the Gramps identifier of each record beside its name and on its page. Useful for a reader who also works in the tree, and noise for a reader who does not.
- **Tags.** Default: Do not include. Controls whether Gramps tags appear on record pages and enables the Tag Directory when **Include tag directory** is ticked on Crisp DNA and Tags. Leave it set to Do not include if you do not want tags published.
- **Sort all children in birth order.** Default: off, which keeps the order in which the children were entered. Turn it on so that the children of a family read from the eldest to the youngest.
- **Include narrative notes just after name, gender.** Default: on. Places the notes of a person among the summary at the top of the page. Turn it off to state the notes further down the page, beside the other details.

### Page Generation

- **Home page note.** Default: none. States a note from your tree as the introduction on the home page. A short paragraph about the family, and about who maintains the site, gives a reader somewhere to start.
- **Home page image.** Default: none. States an image at the top of the home page.
- **Introduction note.** Default: none. States a note on the introduction page, which can say more than the home page about the sources and the scope of the site.
- **Introduction image.** Default: none. States an image on the introduction page.
- The contact note and the contact image sit on the Contact tab, together with the contact details of the site.

The header of every page holds the site banner, the site badge, and the site name only, and the footer holds the generated line, the copyright notice, and the optional scope line that states the filter choice. No note enters either one. Use the Site Identity tab for a banner or a badge, and the HTML Options tab for the copyright notice.

### Extra Pages

- **Extra page name.** Default: empty. States the label of one extra tab in the navigation row, for a page that you have written yourself as a note.
- **Your extra page path.** Default: empty. States the address of that page without its file extension. Fill in both fields to add a page that the report does not generate, such as a house history or an index of photographs.

### Images Generation

- **Include images and media objects.** Default: on. Copies your photographs, documents, audio and video into the site and generates the media pages. Turn it off for a text only site, which is much smaller and quicker to build.
- **Create the images index.** Default: off. Adds a directory that lists every image in the site.
- **Include unused images and media objects.** Default: off. Copies media that no record refers to. Leave it off so that a stray file never reaches a public site.
- **Create and only use thumbnail-sized images.** Default: off. Writes small previews instead of full sized images, which keeps the site small enough for a modest web space. A reader then finds no large version of a photograph.
- **Create the thumbnail index.** Default: off. Adds a directory of the generated thumbnails.
- **Max width of initial image.** Default: 800. States the largest width of the image shown at the top of a media page. A smaller number keeps pages quick on a slow connection.

### Download

- **Include download page.** Default: off. Adds a page from which a reader can download your family tree file.
- **How many downloads.** Default: 2. States how many tree files that page offers.
- **Download Filename #1 and following.** Default: empty. States the file that a reader downloads.
- **Description for download.** Default: Family Tree #1 and following. States the words beside the downloaded file, so a reader knows which copy of the tree they are taking.

### Advanced Options

- **Character set encoding.** Default: Unicode UTF-8 (recommended). States the character encoding of the generated pages. Keep UTF-8: it states every script and every accented name.
- **Include a column for partners on the index pages.** Default: off. Adds Partner lines beneath each person on Surname detail pages.
- **Include a column for parents on the index pages.** Default: off. Adds Parents lines beneath each person on Surname detail pages.
- **Include half and/or step-siblings on the individual pages.** Default: off. States half and step siblings with the brothers and sisters of a person. Turn it on for a family that grew through more than one marriage.

### Include

Each control on this tab adds one directory, or one set of pages, to the site. A site states only the pages that it generates, so a short tab row is the result of a short list here.

- **Include family pages.** Default: off. Generates the families directory and a page for each union.
- **Include event pages.** Default: off. Generates the events directory and a page for each event.
- **Include other roles.** Default: off. States the people who took part in an event in a role other than the main one, such as a witness or an officiant.
- **Include place pages.** Default: off. Generates the places directory and a page for each place.
- **Include unused place pages.** Default: off. Adds the places that no record refers to. Useful while you are still checking that every place is attached to something.
- **Include source pages.** Default: off. Generates the sources directory and a page for each source, with its citations and the records that cite it.
- **Include repository pages.** Default: off. Generates the repositories directory, for the archives, libraries and web sites that hold your sources.
- **Include GENDEX file (/gendex.txt).** Default: off. Writes the small index file that GENDEX style search services read. It matters only to a site that registers with those services.
- **Include address book pages.** Default: off. Generates an address book from the addresses and contact details that your records carry.
- **Include the statistics page.** Default: off. Generates a page that counts the people, families, events and places of the site.

### Place Map Options

The controls on this tab apply only to the pages that state a map, so the report states a service and its details only while a map feature is switched on.

- **Include Place map on Place Pages.** Default: off. Adds a map to each place page that carries coordinates.
- **Include Family Map Pages with all places shown on the map.** Default: off. Adds a map to a person page that plots the places of that family's life. This is the page that most readers enjoy.
- **Map service.** Default: OpenStreetMap (modern, free). States the service that draws every map, from the free OpenStreetMap and OpenTopoMap, the Stadia Maps styles, Google Maps, or a custom tile address. OpenStreetMap needs no account and is the safe default.
- **Stadia map style.** Available for Stadia Maps. Default: Toner. States the Stadia style, from Toner through Terrain and Watercolor to Alidade Smooth.
- **Stadia Maps API key.** Available for Stadia Maps. Default: empty. States your Stadia account key. Stadia may accept the domain of the site instead, so a key is optional when the domain is listed in your Stadia account. Restrict the key to your own domain before the site is published.
- **Google/ FamilyMap Option.** Available for Google Maps. Default: Family Links. States how the family map draws its places: the family as linked markers, one marker, or a labelled marker for every place.
- **Google Maps API key.** Available for Google Maps, and mandatory there. States the key that Google requires before it draws a map.
- **Custom map URL, Custom map attribution, Custom map API key.** Available for a custom service. State the tile address, the credit line that the service asks for, and an optional key. The address states the placeholders for zoom, column and row, for example `https://tiles.example.com/{z}/{x}/{y}.png`, and may also state `{key}` for the API key.
- **Historical map layer.** Available for every service except Google Maps. Default: None, which states the modern map alone. The other choices place a historical survey beneath the modern map, with a switch above each map so that a reader moves between the two. The historical surveys of the United Kingdom, and of London in particular, need a MapTiler key, and a custom historical address is also accepted.
- **Custom historical map URL, Custom historical attribution.** Available when a custom historical layer is chosen. State the tile address and the credit line of that service.
- **Historical map API key.** Available when a historical layer is chosen. States your MapTiler key. Restrict the key to your domain before the site is uploaded.
- **Default map view.** Available when a historical layer is chosen. Default: Modern map first. States which of the two maps a reader sees when the page opens.
- **Show National Library of Scotland links (UK & Ireland).** Default: off. Adds a link from a place in the United Kingdom or Ireland to the historical maps of the National Library of Scotland.
- **Show Susudata historical links (pre-war Germany & Ostpreussen).** Default: off. Adds a link from a place in pre-war Germany or East Prussia to the Susudata historical maps.
- **Show OpenHistoricalMap links (worldwide).** Default: off. Adds a link from every place to OpenHistoricalMap.
- **Fall back to enclosing place coordinates when missing.** Default: off. Draws a place at the position of the larger place that holds it when the place itself carries no coordinates, and marks the position as approximate. Convenient for a tree in which only towns carry coordinates.
- **Coordinate display format.** Default: the first format in the list. States how coordinates read on the pages of the site. It never changes the coordinates stored in Gramps.

### HeatMap Options

- **Include heatmap pages.** Default: on, although the pages appear only when the site states places with coordinates. States a directory of maps that gather the places of the site into a density map.
- **Point size.** Default: 8. States the size of each density point.
- **Blur.** Default: 15. States how softly the points blend.
- **Zoom.** Default: 4. States the zoom level at which a heatmap opens.
- **Events, Surnames, Tags.** Default: nothing selected. State which event types, surnames and tags the heatmaps count. Ticking nothing means that every one of them is counted, and the check grids offer Select all and Clear for a quick sweep.

### Other inclusion (CMS, web calendar, PHP)

- **Do we include these pages in a CMS web?** Default: off. States that the site sits inside a content management system, where every address begins with a prefix, and automatically turns on `.tar.gz` archive output.
- **CMS website URI.** Default: /crispweb. States that prefix. Set it when the site lives in a folder of a larger web site.
- **Include the news and updates page.** Default: on. Generates a page that lists the records changed most recently.
- **Max days for updates.** Default: 1. States how far back the updates page looks, in days.
- **Max number of updates per object to show.** Default: 1. States how many changes to one record the updates page lists.

### Translations

These controls state the further languages of the site, and they read only while Do we use multiple translations is switched on under Display.

- **Second language** through **Sixth language.** Default: your Gramps language. States each further language of the site.
- **Site name for your second language** through **Site name for your sixth language.** Default: This site title. States the site title in that language. A reader switches language from the selector in the header, and the directories of each language are kept apart.

### Calendar Options

- **Include calendar pages.** Default: off. Generates a calendar of the year that states birthdays, wedding anniversaries and, when asked for, the anniversaries of deaths, page by page and month by month.
- **Surname style for married women.** Default: Wives use their own surname. States how a married woman is named on a calendar entry: with her own surname, with her husband's surname, or with a married surname followed by the surname she was born with, each taken from the first or the last union listed. Keeping her own surname keeps the calendar consistent with the rest of the site.
- **Create one day event pages for Year At A Glance calendar.** Default: off. Gives each day of the calendar a page of its own.
- **Include birthdays.** Default: on.
- **Include anniversaries.** Default: on. Each wedding anniversary links to the family page of the couple when family pages are included, or to the individual page of each partner otherwise.
- **Include death dates.** Default: off. Adds the anniversaries of deaths to the calendar.
- **Include only living people.** Default: on. Restricts the calendar to people who are still living, which keeps the calendar small and personal.
- **Show data only after year.** Default: the current year minus the oldest age that Gramps still treats as possibly living. States the earliest year that the calendar looks back to.

## Common tasks

### How do I protect the privacy of living family?

Under **Report Options**, set **Living People** to the treatment you want: **Included, and all data**, which keeps living people and all their details for a private family site; **Full names, but data removed**, which keeps the full name and hides dates, places, media, and notes; **Given names replaced, and data removed**, which shows `Living <Surname>` and hides all details; **Complete names replaced, and data removed**, which shows plain `Living` and hides all details and is recommended for most public sites that keep family connections intact; and **Not included**, which removes living people completely. CrispWeb displays that `Living` or `Living <Surname>` placeholder, translated in each site language such as `Lebend` in German, in place of Gramps's *Edit > Preferences > Text* placeholder, and keeps every living relative visible in descendant trees without collapsing branches. Then set **Years from death to consider living**, so that a recent death is treated with the same care as a living person, and leave **Include data marked private** off, so that the records you marked private in Gramps never reach the site.

Under **Crisp Appearance**, switch on **Ask search engines not to index this site**, and on **Crisp DNA and Tags** use **Hide tags** and **Hide event types** to keep working labels and housekeeping events off the site. A public site that carries no living people can keep search indexing. On individual records, mark confidential items Private in Gramps, tag a living or deceased tester `No DNA publication` to omit their DNA results while keeping their page, or, with permission, use `DNA Pseudonym` to publish a living sharer's kit as an unlinked label.

Privacy is also a matter of what the tree carries. A person with no birth or death date counts as living, and a free-text note or a source detail that names a living person prints as written, so read a few pages of a fresh site before it is shared.

### How do I share one side of the family?

Tag the people you want on the site, including the partners of those people and any disconnected DNA matches that belong to that side. In the People view select the rows to tag, then use the Tag button or the menu to apply the tag in bulk. Create a custom person filter in Gramps with the rule **People with the <tag>**, where <tag> is the tag you applied. In the report dialog open **Filter** on the **Report Options** tab and pick that custom filter from the dropdown. The site then states that side of the family, and the Filter choice supplies its own footer line.

### How do I publish DNA results?

Tag `DNA` only the people whose test results or exported match lists were shared with you. Each tagged person states one page in the DNA directory, and several kits or companies of one person combine on that one page. A relative who is only a match of a kit keeps an ordinary person page and states no DNA page of their own.

FamilyTreeDNA offers a free CSV download of DNA matches. MyHeritage, AncestryDNA, and 23andMe do not. For small lists, copy the matches you want to publish into Gramps by hand using the association note format described in `addon/README.md`. For large lists, track them in a spreadsheet first, or (after checking the testing site's terms of service and privacy settings) export them with a third-party browser extension such as Genealogy Assistant. Filter the list to the matches that matter, then use a spreadsheet or AI assistant to format the 2-line notes for Gramps.

Do not import thousands of raw matches into Gramps, and back up your tree before running any script or bulk import. In endogamous populations (such as Ashkenazi Jewish, Romani, Acadian, island, or certain Middle Eastern and South Asian communities), total cM stacks up across many small segments and predicted cousin labels are unreliable. Filter by longest shared segment (for example, 15 to 30+ cM) rather than relying on total cM or predicted relationship labels alone, and enter only matches you have reviewed.

Record each match as an association of the tagged person to the person they match, with the shared centimorgans, the longest segment, the segment count, and the testing company in the note of the association. CrispWeb displays the recorded evidence and never estimates a relationship from a centimorgan figure, so a match states the figures and the notes that you wrote and nothing more. Ordinary correspondence between two people, such as family letters, stays an ordinary association with its own note and citation, and it states no DNA evidence.

A living person who shared a kit needs your care. With permission, add an attribute of type `DNA Pseudonym` to that person and state the label the site may publish, such as `Kit A`. On a site that restricts living people, that kit then publishes under the label as plain unlinked text, and nothing on the person page, the directory, or another page links the label to the record. Keep the real name and any raw identifying kit number out of public notes and out of the pseudonym itself. A living tagged person without the attribute states no kit on a restricted site.

Add an attribute of type `DNA Note` to each tested person. Its value states which testing service tested the kit and whether GEDmatch or another service supplied matches that you added by hand, for example `Tested with 23andMe; additional matches added manually from GEDmatch.` The note appears beneath the banner of the DNA card on the person page and above the roster on the directory page of the kit. It never appears in the Other details card of the person. Mark the attribute Private to withhold it from a site that leaves Include data marked private off.

One person's DNA page can list a single testing company while another combines several companies and GEDmatch comparisons. Each match row names the testing service that the comparison came through. A kit whose matches all come from one test therefore lists that company alone. A person who gathered matches from several tests or uploaded a kit to GEDmatch lists every service and the GEDmatch comparisons that were added by hand. A row states the original testing service where the record names it, or `Unknown` when the record names only GEDmatch, because GEDmatch is a comparison site rather than a testing company; the `DNA Note` states where the kit itself was tested.

Keep the tree entry focused. Enter the tested person and their parents, then continue only the tested or matching parent's line with one set of grandparents. Keep the wider family of an untested spouse in notes rather than creating extra tree branches or duplicate descendant trees.

### How do I record names for the site?

Keep the name that the person used as the main name in Gramps, whether that is a birth name or an affirmed name. The Summary card of the person page states that name first.

Add a dated alternate name for a later title, suffix, or localised form, such as a `Dr.` prefix, a `Sr.` suffix, or an emigration name written in the language of the new country. The site states each alternate name beneath the primary name, with its date when the record carries one.

When a person affirmed a name different from the name on their birth record, mark the prior birth name Private and add a Private note that states the transition. A site run with **Include data marked private** off leaves both off the page, so the page avoids stating a name that the person no longer used.

### How do I handle photographs and media files?

Gramps states the file path of each photograph, and the report copies every file it can find into the site under `images`, so the site carries its own pictures and never reaches out to another web site. A photograph that is missing on disk is stated as a placeholder rather than breaking the page, and the report lists the missing files when it finishes.

Gramps prefers a relative media path. State the folder that holds your photographs under Edit > Preferences > Family Tree, in the **Base media path** field, and keep the media paths of your records relative to that folder. A relative path survives a move to another folder, another computer, or a backup restored somewhere else, and the report resolves every photograph through that setting, so the pictures reach the site wherever the tree now lives. An absolute path works until the tree and its files part company. The **Base media path override** under Crisp Appearance lets a single report run use a different media folder without changing Family Tree preferences.

To choose the picture that leads a record page, add the Portrait attribute in the Gallery tab of that record, either on the image or on the record with the media identifier, and the report states that image at the right of the page. Without a marker a record states no portrait, unless Use first gallery image when no portrait is marked is switched on. Portrait size states how large that lead image may become on a wide screen. On a media page, Max width of initial image states the picture at the top, and Create and only use thumbnail-sized images keeps a large gallery within a modest web space.

### How do I record unions and adoptions for the trees?

State each union's relationship type in Gramps, from Married, Unmarried, and Civil Union to a custom label such as Partner. The descendant tree prints a custom label as you wrote it and dates the union from its earliest marriage event. For a biological-only or other non-relationship union, choose the Custom relationship type and enter `None`. Embedded family cards then name the partner `Other parent:`, the standalone family page states a `None` badge, and descendant trees use the `none.` prefix. Family and Family N headings on person pages open the standalone family page when family pages are included.

Link a child only to the union whose birth, adopted, or foster child they are, and set the child's relation for each parent on the relationship row (Birth, Adopted, Foster, or Stepchild). A union lists its birth, adopted, and foster children; stepchildren from another union are not duplicated into a later marriage or union. An Adopted or Foster relation prints beside the child's name in the trees. A child's Parents card shows birth, adoptive, or foster parents. Stepfamily, Stepfather, and Stepmother appear only when you explicitly attach that child with the Stepchild relationship in Gramps.

When a person's selected parental family is adoptive or foster and a distinct birth family exists, the page adds a second collapsible card titled Biological Ancestors below Ancestors. A birth or death that has no event of its own falls back to a baptism, christening, burial, or cremation event. When two branches meet, such as the partners of a cousin marriage, the second mention states (see above) instead of repeating the branch.

### How do I publish the site?

For a site that stays on one computer, open the destination folder and double click `index.html`. Keep the folder together, because the pages, the styling, the menu behaviour and the photographs all live in it.

For a site that goes on the web, upload the whole destination folder to your hosting and open the address it receives. Any ordinary web space serves a static site. GitHub Pages, which publishes a folder of a repository as a site, works the same way: copy the folder into the repository, switch on Pages, and the site appears at the address that the repository states. When the site sits inside a larger web site rather than at the root of a domain, state the folder under CMS website URI and switch on Do we include these pages in a CMS web, so that every link points to the right place.

Before uploading, open the site from your own disk and click through the tab row once. A published site whose pages, pictures or links are wrong costs more to correct than a five minute check costs to make.

## Where to get help

The Help button in the report dialog opens the CrispWeb page on the Gramps wiki. The repository also holds this guide, the design standard that the site follows, the changelog that describes what each release added, and the reference family tree that the demonstration sites are built from. An issue in the repository is the right place for a question about the report, and a page of the demonstration sites is a good starting point for a question about how something should look.
