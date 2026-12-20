#
# CrispWeb coverage fixture enrichment tool.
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
Enrich the imported coverage fixture with capabilities GEDCOM cannot state.

The tool runs inside the Gramps process. It locates records by name, path,
or title rather than by Gramps ID, so it does not depend on the identifier
mapping the GEDCOM importer chooses. All changes are written inside one
batch transaction, and the last line of output is the completion marker
that test/build_coverage.py looks for.
"""

from gramps.gen.db import DbTxn
from gramps.gen.lib import (
    Address,
    Attribute,
    AttributeType,
    ChildRefType,
    Citation,
    Date,
    Event,
    EventRef,
    EventRoleType,
    EventType,
    FamilyRelType,
    MediaRef,
    Note,
    NoteType,
    PersonRef,
    Place,
    PlaceName,
    PlaceRef,
    PlaceType,
    Source,
    SrcAttribute,
    SrcAttributeType,
    StyledText,
    StyledTextTag,
    StyledTextTagType,
    Tag,
    Url,
    UrlType,
)
from gramps.gui.plug import tool

COMPLETE_MARKER = "MAKE_COVERAGE_COMPLETE"

STYLED_TEXT = (
    "Styled coverage note. Bold, italic, and underlined. "
    "Colour and highlight. Reference link."
)

SHARED_NOTE_TEXT = (
    "DEMONSTRATES: Universal shared note across entity types"
)


def portrait_attribute(value):
    """
    Returns a Portrait attribute that selects the record portrait or lead
    image. A blank value states the marker as clearly as a stated yes.
    """
    attr = Attribute()
    attr.set_type(AttributeType((AttributeType.CUSTOM, "Portrait")))
    attr.set_value(value)
    return attr


def media_ref_for(record, media_handle):
    """
    Returns the gallery reference of a record that points at a media
    handle, or None when the record states no such reference.
    """
    for media_ref in record.get_media_list():
        if media_ref.get_reference_handle() == media_handle:
            return media_ref
    return None


def span_date(start_year, stop_year):
    """
    Returns a Gregorian span date covering two years.
    """
    date = Date()
    date.set(
        Date.QUAL_NONE,
        Date.MOD_SPAN,
        Date.CAL_GREGORIAN,
        (0, 0, start_year, False, 0, 0, stop_year, False),
    )
    return date


def after_date(year):
    """
    Returns a Gregorian date stating that the event followed a year.
    """
    date = Date()
    date.set(
        Date.QUAL_NONE,
        Date.MOD_AFTER,
        Date.CAL_GREGORIAN,
        (0, 0, year, False),
    )
    return date


def to_date(year):
    """
    Returns a Gregorian date stating that the period ran to a year.
    """
    date = Date()
    date.set(
        Date.QUAL_NONE,
        Date.MOD_TO,
        Date.CAL_GREGORIAN,
        (0, 0, year, False),
    )
    return date


class MakeCoverageOptions(tool.ToolOptions):
    """
    Defines the options of the coverage fixture tool.
    """

    def __init__(self, name, person_id=None):
        tool.ToolOptions.__init__(self, name, person_id)


class MakeCoverageTool(tool.BatchTool):
    """
    Enriches the imported coverage fixture with advanced Gramps data.
    """

    def __init__(self, dbstate, user, options_class, name, callback=None):
        self.uistate = user.uistate
        self.db = dbstate.db
        tool.BatchTool.__init__(self, dbstate, user, options_class, name)
        if self.fail:
            return
        self._enrich()

    # ------------------------------------------------------------------
    # Record lookup
    # ------------------------------------------------------------------

    def _person(self, given, surname):
        """
        Returns the single person matching the given name pieces.
        """
        matches = []
        for person in self.db.iter_people():
            name = person.get_primary_name()
            if surname and name.get_surname() != surname:
                continue
            if given and given not in name.get_first_name():
                continue
            matches.append(person)
        if len(matches) != 1:
            raise LookupError(
                f"person {given} {surname}: {len(matches)} matches"
            )
        return matches[0]

    def _person_matches(self, handle, wanted):
        """
        Returns True when the person behind a handle matches a name pair.
        """
        if wanted is None:
            return handle == ""
        if not handle:
            return False
        person = self.db.get_person_from_handle(handle)
        if person is None:
            return False
        name = person.get_primary_name()
        return (
            name.get_surname() == wanted[1]
            and wanted[0] in name.get_first_name()
        )

    def _family(self, father, mother):
        """
        Returns the family whose partners match the two name pairs.
        """
        for family in self.db.iter_families():
            if not self._person_matches(
                family.get_father_handle(), father
            ):
                continue
            if not self._person_matches(
                family.get_mother_handle(), mother
            ):
                continue
            return family
        raise LookupError(f"family {father} / {mother} not found")

    def _media(self, filename):
        """
        Returns the media object whose path ends with the file name.
        """
        for media in self.db.iter_media():
            path = media.get_path().replace("\\", "/")
            if path.endswith(filename):
                return media
        raise LookupError(f"media not found: {filename}")

    def _source(self, title):
        """
        Returns the source whose title matches.
        """
        for source in self.db.iter_sources():
            if source.get_title() == title:
                return source
        raise LookupError(f"source not found: {title}")

    def _repo(self, name):
        """
        Returns the repository whose name matches.
        """
        for repo in self.db.iter_repositories():
            if repo.get_name() == name:
                return repo
        raise LookupError(f"repository not found: {name}")

    def _place(self, name):
        """
        Returns the place whose primary name matches.
        """
        for place in self.db.iter_places():
            if place.get_name().get_value() == name:
                return place
        raise LookupError(f"place not found: {name}")

    def _event_ref(self, person, event_type):
        """
        Returns the person event reference of the requested type.
        """
        for ref in person.get_event_ref_list():
            event = self.db.get_event_from_handle(ref.ref)
            if event is not None and event.get_type() == event_type:
                return ref
        raise LookupError(f"event {event_type} not found on person")

    def _event(self, person, event_type):
        """
        Returns the person event of the requested type.
        """
        ref = self._event_ref(person, event_type)
        return self.db.get_event_from_handle(ref.ref)

    def _media_reference_count(self, handle):
        """
        Counts media references to a handle across the whole tree.
        """
        sources = (
            self.db.iter_people,
            self.db.iter_families,
            self.db.iter_events,
            self.db.iter_sources,
            self.db.iter_places,
            self.db.iter_citations,
        )
        count = 0
        for iterator in sources:
            for obj in iterator():
                get_list = getattr(obj, "get_media_list", None)
                if get_list is None:
                    continue
                for media_ref in get_list():
                    if media_ref.get_reference_handle() == handle:
                        count += 1
        return count

    # ------------------------------------------------------------------
    # Enrichment
    # ------------------------------------------------------------------

    def _new_place(
        self, trans, name_text, place_type, parent=None, code="",
        ref_date=None,
    ):
        """
        Adds one place and returns it.
        """
        place = Place()
        place.set_name(PlaceName(value=name_text))
        place.set_type(PlaceType(place_type))
        if parent is not None:
            enclosure = PlaceRef()
            enclosure.set_reference_handle(parent.handle)
            if ref_date is not None:
                enclosure.set_date_object(ref_date)
            place.add_placeref(enclosure)
        if code:
            place.set_code(code)
        self.db.add_place(place, trans)
        return place

    def _move_under(self, trans, place, parent):
        """
        States the enclosing place of an imported record.
        """
        for placeref in place.get_placeref_list():
            if placeref.ref == parent.handle:
                return
        enclosure = PlaceRef()
        enclosure.set_reference_handle(parent.handle)
        place.add_placeref(enclosure)
        self.db.commit_place(place, trans)

    @staticmethod
    def _new_place_name(text, language, date):
        """
        Returns a place name of one language and timescale.
        """
        name = PlaceName(value=text)
        name.set_language(language)
        if date is not None:
            name.set_date_object(date)
        return name

    def _new_life_event(
        self, trans, person, event_type, when, place, note=""
    ):
        """
        Adds one event of a stated date or date span to a person and
        states its place.
        """
        event = Event()
        event.set_type(EventType(event_type))
        if isinstance(when, Date):
            event.set_date_object(when)
        else:
            event.set_date_object(Date(when))
        if place is not None:
            event.set_place_handle(place.handle)
        if note:
            event.set_description(note)
        self.db.add_event(event, trans)
        reference = EventRef()
        reference.set_role(EventRoleType.PRIMARY)
        reference.ref = event.handle
        person.add_event_ref(reference)
        self.db.commit_event(event, trans)
        self.db.commit_person(person, trans)
        return event

    def _new_tag(self, trans, name, colour, priority):
        """
        Adds one tag and returns it.
        """
        tag = Tag()
        tag.set_name(name)
        tag.set_color(colour)
        tag.set_priority(priority)
        self.db.add_tag(tag, trans)
        return tag

    def _dna_cite(self, trans, source, page_str):
        """
        Adds one citation of the DNA report and returns it.
        """
        citation = Citation()
        citation.set_reference_handle(source.handle)
        citation.set_page(page_str)
        self.db.add_citation(citation, trans)
        return citation

    @staticmethod
    def _dna_note_attr(person, text):
        """
        Adds one DNA Note provenance attribute to a kit sharer.
        """
        note = Attribute()
        note.set_type(AttributeType((AttributeType.CUSTOM, "DNA Note")))
        note.set_value(text)
        person.add_attribute(note)

    @staticmethod
    def _mark_portrait(record, media_handle, value, rectangle=None):
        """
        Marks the gallery reference of a media handle as the portrait of
        the record, cropping it to a rectangle when one is stated, and
        returns that reference.
        """
        media_ref = media_ref_for(record, media_handle)
        if media_ref is None:
            return None
        media_ref.add_attribute(portrait_attribute(value))
        if rectangle is not None:
            media_ref.set_rectangle(rectangle)
        return media_ref

    def _resolve_records(self):
        """
        Resolves every record that the enrichment writes.
        """
        alex = self._person("Alexander Sebastian", "Müller")
        sophie = self._person("Sophie", "Müller")
        johann = self._person("Johann Wolfgang", "Müller")
        tariq = self._person("Tariq", "Al-Mansoor")
        bobby = self._person("张伟", "张")
        hans = self._person("Hans", "Müller")
        clara = self._person("Clara", "Bennett")
        daniel = self._person("Daniel", "Carter")
        arthur = self._person("Arthur", "Bennett")
        beatrice = self._person("Beatrice", "Brooks")
        lucas = self._person("Lucas", "Hoffman")
        zolc = self._person("Łukasz", "Żółć-Østergaard")
        elodie = self._person("Élodie-Marie", "O'Connor")
        klara = self._person("Klara", "Müller")
        maya = self._person("Maya", "Müller")
        lucia = self._person("Lucia", "Varga-Müller")
        kai = self._person("Kai", "Müller")
        henrik = self._person("Henrik", "Hofmann")
        schmidt = self._person("Clara", "Schmidt")
        sakura = self._person("Sakura", "")
        hanako = self._person("花子", "佐藤")
        ragnar = self._person("Ragnar", "Olsen")
        victoria = self._person("Victoria", "Taylor")
        claire = self._person("Claire", "Taylor")
        paul = self._person("Paul", "Müller")
        margarete = self._person("Margarete", "Müller")
        gertrud = self._person("Gertrud", "Müller")
        thomas_taylor = self._person("Thomas", "Taylor")
        f3 = self._family(
            ("Johann Wolfgang", "Müller"), ("ليلى", "المنصور")
        )
        f4 = self._family(
            ("Łukasz", "Żółć-Østergaard"), ("Klara", "Müller")
        )
        f1 = self._family(
            ("Hans", "Müller"), ("Élodie-Marie", "O'Connor")
        )
        f5 = self._family(
            ("Alexander Sebastian", "Müller"),
            ("Zofia", "Żółć-Østergaard"),
        )
        f6 = self._family(
            ("Alexander Sebastian", "Müller"), ("Sakura", "")
        )
        f8 = self._family(("Hans", "Müller"), ("Clara", "Schmidt"))
        f11 = self._family(
            ("Frederick", "Foster"), ("Eleanor", "Davies")
        )
        f13 = self._family(
            ("Olivia", "Parker"), ("Rachel", "Wright")
        )
        f14 = self._family(
            ("Ragnar", "Olsen"), ("Victoria", "Taylor")
        )
        f41 = self._family(("Paul", "Müller"), ("Margarete", "Müller"))
        f42 = self._family(("Thomas", "Taylor"), ("Gertrud", "Müller"))
        parish = self._source("Parish Register of St Marylebone")
        census = self._source("1930 United States Federal Census")
        naturalisation = self._source(
            "Index to Certificates of Naturalisation"
        )
        army = self._source("British Army Service Records")
        reg39 = self._source("England and Wales 1939 National Register")
        gazette = self._source("London Gazette Announcements, 1950-1995")
        bonds = self._source("Diocese of London Marriage Licences")
        can_census = self._source("Canadian Federal Census of 1951")
        dossier = self._source("Restricted Personnel Dossier")
        dna_rep = self._source(
            "Autosomal DNA Match Report: Müller-Bennett Cluster"
        )
        electoral = self._source(
            "Kensington and Chelsea Electoral Register, 1990-2024"
        )
        gro_birth = self._source(
            "General Register Office Birth Index, 1960"
        )
        standesamt = self._source(
            "Berlin Standesamt Marriage Register, 1922"
        )
        archives = self._repo("The National Archives")
        staging = self._repo("Staging Repository B")
        berger = self._media("Peter_Joseph_Berger_Family_1849.jpg")
        muller = self._media(
            "Portrait_of_Émile_Muller_1864_(transparent).png"
        )
        census_sheet = self._media(
            "1930_US_Census_with_Alma_White.jpg"
        )
        gioconda = self._media("La_Gioconda,_Leonardo_Da_Vinci.jpg")
        webp = self._media(
            "Portrait_de_Madeleine_Zillhardt_"
            "(Breslau,_Musée_d'Orsay,_Paris).webp"
        )
        nodeesc = self._media(
            "Sherlock_Holmes_-_The_Man_with_the_Twisted_Lip_"
            "(colored).jpg"
        )
        unused = self._media("A_Vase_of_Flowers_NG_1883_.png")
        djvu_doc = self._media(
            "Cyclopaedia_of_English_Literature_1844_Volume_1_page_548"
            ".djvu"
        )
        private_place = self._place("22 Königsallee")
        birt = self._event(alex, EventType.BIRTH)
        birt_ref = self._event_ref(alex, EventType.BIRTH)
        bapm = self._event(alex, EventType.BAPTISM)
        # The 1930 census of the elder Müller states the household of the
        # census sheet, so the fixture resolves it.
        self._event(hans, EventType.CENSUS)
        self._event(alex, EventType.RESIDENCE)
        return {
            "alex": alex,
            "sophie": sophie,
            "johann": johann,
            "tariq": tariq,
            "bobby": bobby,
            "hans": hans,
            "clara": clara,
            "daniel": daniel,
            "arthur": arthur,
            "beatrice": beatrice,
            "lucas": lucas,
            "zolc": zolc,
            "elodie": elodie,
            "klara": klara,
            "maya": maya,
            "lucia": lucia,
            "kai": kai,
            "henrik": henrik,
            "schmidt": schmidt,
            "sakura": sakura,
            "paul": paul,
            "margarete": margarete,
            "gertrud": gertrud,
            "thomas_taylor": thomas_taylor,
            "hanako": hanako,
            "ragnar": ragnar,
            "victoria": victoria,
            "claire": claire,
            "f1": f1,
            "f3": f3,
            "f4": f4,
            "f5": f5,
            "f6": f6,
            "f8": f8,
            "f11": f11,
            "f13": f13,
            "f14": f14,
            "f41": f41,
            "f42": f42,
            "parish": parish,
            "census": census,
            "naturalisation": naturalisation,
            "army": army,
            "reg39": reg39,
            "gazette": gazette,
            "bonds": bonds,
            "can_census": can_census,
            "dossier": dossier,
            "dna_rep": dna_rep,
            "electoral": electoral,
            "gro_birth": gro_birth,
            "standesamt": standesamt,
            "archives": archives,
            "staging": staging,
            "berger": berger,
            "muller": muller,
            "census_sheet": census_sheet,
            "gioconda": gioconda,
            "webp": webp,
            "nodeesc": nodeesc,
            "unused": unused,
            "djvu_doc": djvu_doc,
            "private_place": private_place,
            "birt": birt,
            "birt_ref": birt_ref,
            "bapm": bapm,
        }

    def _enrich(self):
        """
        Writes the enrichment data inside one batch transaction.
        """
        print("make_coverage: resolving fixture records")
        rec = self._resolve_records()
        with DbTxn(
            "Enrich Coverage Fixture", self.db, batch=True
        ) as trans:
            self._enrich_privacy_and_relations(rec, trans)
            self._enrich_events_and_attributes(rec, trans)
            self._enrich_london_places(rec, trans)
            self._enrich_historical_places(rec, trans)
            self._enrich_migration_events(rec, trans)
            self._enrich_addresses_and_urls(rec, trans)
            self._enrich_portraits(rec, trans)
            self._enrich_media_extras_and_citations(rec, trans)
            self._enrich_notes_and_tags(rec, trans)
            self._enrich_dna_matches(rec, trans)
            self._commit_final_records(rec, trans)
            self._normalise_media_paths(trans)
        print(COMPLETE_MARKER)

    def _enrich_privacy_and_relations(self, rec, trans):
        """
        States the privacy flags, the call name, and the relationship
        types of the fixture.
        """
        db = self.db
        # a. privacy flags
        print("make_coverage: privacy flags")
        bobby = rec["bobby"]
        gioconda = rec["gioconda"]
        private_place = rec["private_place"]
        bobby.set_privacy(True)
        db.commit_person(bobby, trans)
        gioconda.set_privacy(True)
        db.commit_media(gioconda, trans)
        private_place.set_privacy(True)
        db.commit_place(private_place, trans)

        # b. private birth name and transition note
        print("make_coverage: private birth name")
        lucia = rec["lucia"]
        for alt in lucia.get_alternate_names():
            if alt.get_first_name() == "Leo":
                alt.set_privacy(True)
                break
        transition = Note(
            "The original birth entry was recorded as Leo Varga-Müller. "
            "The affirmed record is Lucia Varga-Müller."
        )
        transition.set_type(NoteType.PERSON)
        transition.set_privacy(True)
        db.add_note(transition, trans)
        lucia.add_note(transition.handle)
        db.commit_person(lucia, trans)

        # c. call name
        print("make_coverage: call name")
        alex = rec["alex"]
        alex.get_primary_name().set_call_name("Sebastian")
        db.commit_person(alex, trans)

        # d. relationship types
        print("make_coverage: relationship types")
        f3 = rec["f3"]
        f6 = rec["f6"]
        f3.set_relationship(FamilyRelType.UNMARRIED)
        db.commit_family(f3, trans)
        f6.set_relationship(
            (FamilyRelType.CUSTOM, "Partner")
        )
        db.commit_family(f6, trans)
        f11 = rec["f11"]
        f11.set_relationship(FamilyRelType.CIVIL_UNION)
        db.commit_family(f11, trans)
        f13 = rec["f13"]
        child_refs = f13.get_child_ref_list()
        for child_ref in child_refs:
            child_ref.set_father_relation(ChildRefType.BIRTH)
            child_ref.set_mother_relation(ChildRefType.ADOPTED)
        f13.set_child_ref_list(child_refs)
        db.commit_family(f13, trans)
        f14 = rec["f14"]
        f14.set_relationship((FamilyRelType.CUSTOM, "None"))
        family_note = Note(
            "Biological parents; DNA testing identified Ragnar Olsen as "
            "the father."
        )
        family_note.set_type(NoteType.FAMILY)
        db.add_note(family_note, trans)
        f14.add_note(family_note.handle)
        db.commit_family(f14, trans)

    def _enrich_events_and_attributes(self, rec, trans):
        """
        States the shared events, the person and event attributes, and
        the source and media attributes of the fixture.
        """
        db = self.db
        # d. shared events and attributes
        print("make_coverage: shared events and attributes")
        sophie = rec["sophie"]
        f5 = rec["f5"]
        alex = rec["alex"]
        birt = rec["birt"]
        birt_ref = rec["birt_ref"]
        parish = rec["parish"]
        berger = rec["berger"]
        bapm = rec["bapm"]
        witness = EventRef()
        witness.set_role(EventRoleType.WITNESS)
        witness.ref = bapm.handle
        sophie.add_event_ref(witness)
        # The DNA Pseudonym attribute permits the living kit sharer to
        # publish her kit under an alias on a restricted site.
        pseudonym = Attribute()
        pseudonym.set_type(
            AttributeType((AttributeType.CUSTOM, "DNA Pseudonym"))
        )
        pseudonym.set_value("Kit A")
        sophie.add_attribute(pseudonym)
        db.commit_person(sophie, trans)

        celebration = Event()
        celebration.set_type(
            EventType((EventType.CUSTOM, "Anniversary Celebration"))
        )
        celebration.set_date_object(Date(2018))
        celebration.set_description(
            "30th wedding anniversary dinner at The Savoy"
        )
        savoy_note = Note(
            "A 30th wedding anniversary dinner for immediate family at "
            "The Savoy, arranged as a surprise gift by their daughters to "
            "revisit where Alex and Zofia had celebrated their engagement "
            "in 1988."
        )
        savoy_note.set_type(NoteType.EVENT)
        db.add_note(savoy_note, trans)
        celebration.add_note(savoy_note.handle)
        db.add_event(celebration, trans)
        family_ref = EventRef()
        family_ref.set_role(EventRoleType.FAMILY)
        family_ref.ref = celebration.handle
        f5.add_event_ref(family_ref)
        db.commit_family(f5, trans)

        ident = Attribute()
        ident.set_type(AttributeType.ID)
        ident.set_value("ID-12345-ABC")
        alex.add_attribute(ident)
        clearance = Attribute()
        clearance.set_type(
            AttributeType(
                (AttributeType.CUSTOM, "Security Clearance")
            )
        )
        clearance.set_value("Top Secret")
        alex.add_attribute(clearance)

        hospital = Attribute()
        hospital.set_type(
            AttributeType((AttributeType.CUSTOM, "Hospital"))
        )
        hospital.set_value("St Mary's Hospital")
        birt.add_attribute(hospital)
        db.commit_event(birt, trans)

        district = Attribute()
        district.set_type(
            AttributeType(
                (AttributeType.CUSTOM, "Registration District")
            )
        )
        district.set_value("Marylebone")
        birt_ref.add_attribute(district)

        classification = SrcAttribute()
        classification.set_type(
            SrcAttributeType(
                (SrcAttributeType.CUSTOM, "Classification")
            )
        )
        classification.set_value("Parish Register")
        parish.add_attribute(classification)
        db.commit_source(parish, trans)

        resolution = Attribute()
        resolution.set_type(
            AttributeType((AttributeType.CUSTOM, "Resolution"))
        )
        resolution.set_value("1200 DPI")
        berger.add_attribute(resolution)
        db.commit_media(berger, trans)

    def _enrich_london_places(self, rec, trans):
        """
        States the London, Oxford, and Montréal places and the homes
        beneath them.
        """
        db = self.db
        # e. place hierarchy and details
        print("make_coverage: place hierarchy")
        london = self._place("London")
        oxford = self._place("Oxford")
        montreal = self._place("Montréal, Québec, Canada")

        # London sits directly under England, so its addresses read
        # without a county between the city and the country.
        england = self._place("England")
        greater = None
        for candidate in db.iter_places():
            if candidate.get_name().get_value() == "Greater London":
                greater = candidate
                break
        if greater is not None:
            refs = [
                placeref
                for placeref in london.get_placeref_list()
                if placeref.ref != greater.handle
            ]
            enclosure = PlaceRef()
            enclosure.set_reference_handle(england.handle)
            refs.append(enclosure)
            london.set_placeref_list(refs)
            london.set_title("London, England, United Kingdom")
            names = [
                name
                for name in london.get_alternative_names()
                if (name.get_value() or "")
                != "London, Greater London, England, United Kingdom"
            ]
            london.set_alternative_names(names)
            db.commit_place(london, trans)
            db.remove_place(greater.handle, trans)

        marylebone = self._new_place(
            trans,
            "Marylebone",
            PlaceType.LOCALITY,
            london,
            ref_date=after_date(1888),
        )
        paddington = self._new_place(
            trans,
            "14 Paddington Street",
            PlaceType.BUILDING,
            marylebone,
            code="W1U 5QN",
        )
        devonshire = self._new_place(
            trans,
            "38 Devonshire Street",
            PlaceType.BUILDING,
            marylebone,
            code="W1G 7AW",
        )
        kensington = self._new_place(
            trans, "South Kensington", PlaceType.LOCALITY, london
        )
        queensgate = self._new_place(
            trans,
            "14 Queen's Gate",
            PlaceType.BUILDING,
            kensington,
            code="SW7 5HR",
        )
        walton = self._new_place(
            trans,
            "18 Walton Street",
            PlaceType.BUILDING,
            oxford,
            code="OX2 6AE",
        )
        saintdenis = self._new_place(
            trans, "Rue Saint-Denis", PlaceType.STREET, montreal
        )
        rec.update(
            {
                "london": london,
                "oxford": oxford,
                "montreal": montreal,
                "england": england,
                "marylebone": marylebone,
                "paddington": paddington,
                "devonshire": devonshire,
                "kensington": kensington,
                "queensgate": queensgate,
                "walton": walton,
                "saintdenis": saintdenis,
            }
        )

    def _enrich_historical_places(self, rec, trans):
        """
        States the historical places, the divided city, the adjoining
        parishes, and the same-name churches of the fixture.
        """
        db = self.db
        london = rec["london"]
        montreal = rec["montreal"]
        england = rec["england"]
        canada = self._new_place(trans, "Canada", PlaceType.COUNTRY)
        quebec = self._new_place(
            trans, "Québec", PlaceType.PROVINCE, canada
        )
        self._move_under(trans, montreal, quebec)
        montreal.set_type(PlaceType(PlaceType.CITY))
        montreal.get_name().set_value("Montréal")
        montreal.set_title("Montréal, Québec, Canada")
        db.commit_place(montreal, trans)

        # The historical place states the German name under which the
        # city stood until 1945 as an alternative name, and the Polish
        # name that follows it as the primary name dated from 1945,
        # under the jurisdiction that held the city in each era.
        poland = self._new_place(trans, "Poland", PlaceType.COUNTRY)
        pomerania = self._new_place(
            trans, "Pomeranian Voivodeship", PlaceType.STATE, poland
        )
        germany = self._new_place(trans, "Germany", PlaceType.COUNTRY)
        westprussia = self._new_place(
            trans, "West Prussia", PlaceType.STATE, germany
        )
        gdansk = Place()
        gdansk.set_name(
            self._new_place_name("Gdańsk", "pl", after_date(1945))
        )
        gdansk.set_type(PlaceType(PlaceType.CITY))
        pomerania_ref = PlaceRef()
        pomerania_ref.set_reference_handle(pomerania.handle)
        pomerania_ref.set_date_object(after_date(1945))
        gdansk.add_placeref(pomerania_ref)
        prussia_ref = PlaceRef()
        prussia_ref.set_reference_handle(westprussia.handle)
        prussia_ref.set_date_object(to_date(1945))
        gdansk.add_placeref(prussia_ref)
        gdansk.add_alternative_name(
            self._new_place_name("Danzig", "de", span_date(1793, 1945))
        )
        gdansk_note = Note("Danzig, known as Gdańsk after 1945.")
        gdansk_note.set_type(NoteType.GENERAL)
        db.add_note(gdansk_note, trans)
        gdansk.add_note(gdansk_note.handle)
        db.add_place(gdansk, trans)
        db.commit_place(gdansk, trans)

        london.set_latitude("51.5074")
        london.set_longitude("-0.1278")
        db.commit_place(london, trans)

        self._new_place(trans, "Unknown Parish", PlaceType.PARISH)

        # The place cases that a dated name, a divided city, an
        # uncertain manifest, two parishes of one village, and two
        # churches of one name state. Every uncertain place keeps the
        # name that its source states and no enclosing place that the
        # source does not.
        neudorf = self._new_place(trans, "Neudorf", PlaceType.VILLAGE)
        neudorf_note = Note("Needs further research.")
        neudorf_note.set_type(NoteType.GENERAL)
        db.add_note(neudorf_note, trans)
        neudorf.add_note(neudorf_note.handle)
        db.commit_place(neudorf, trans)

        austria_hungary = self._new_place(
            trans, "Austria-Hungary", PlaceType.COUNTRY
        )
        austrian_silesia = self._new_place(
            trans,
            "Austrian Silesia",
            PlaceType.STATE,
            austria_hungary,
        )
        silesia_poland = self._new_place(
            trans, "Silesia", PlaceType.STATE, poland
        )
        cieszyn = self._new_place(trans, "Cieszyn", PlaceType.CITY)
        austrian_ref = PlaceRef()
        austrian_ref.set_reference_handle(austrian_silesia.handle)
        austrian_ref.set_date_object(to_date(1920))
        cieszyn.add_placeref(austrian_ref)
        polish_ref = PlaceRef()
        polish_ref.set_reference_handle(silesia_poland.handle)
        cieszyn.add_placeref(polish_ref)
        db.commit_place(cieszyn, trans)

        czechoslovakia = self._new_place(
            trans, "Czechoslovakia", PlaceType.COUNTRY
        )
        silesia_czechoslovakia = self._new_place(
            trans,
            "Silesia",
            PlaceType.STATE,
            czechoslovakia,
        )
        czechia = self._new_place(trans, "Czechia", PlaceType.COUNTRY)
        silesia_czechia = self._new_place(
            trans, "Silesia", PlaceType.STATE, czechia
        )
        cesky_tesin = self._new_place(
            trans, "Český Těšín", PlaceType.CITY
        )
        czechoslovak_ref = PlaceRef()
        czechoslovak_ref.set_reference_handle(
            silesia_czechoslovakia.handle
        )
        czechoslovak_ref.set_date_object(to_date(1992))
        cesky_tesin.add_placeref(czechoslovak_ref)
        czech_ref = PlaceRef()
        czech_ref.set_reference_handle(silesia_czechia.handle)
        cesky_tesin.add_placeref(czech_ref)
        db.commit_place(cesky_tesin, trans)

        wiltshire = self._new_place(
            trans, "Wiltshire", PlaceType.COUNTY
        )
        self._move_under(trans, wiltshire, england)
        avonham = self._new_place(
            trans, "Avonham", PlaceType.VILLAGE, wiltshire
        )
        avonham_note = Note(
            "The smallholdings on Church Lane and Mill Lane adjoin, "
            "although the parish boundary runs between them."
        )
        avonham_note.set_type(NoteType.GENERAL)
        db.add_note(avonham_note, trans)
        avonham.add_note(avonham_note.handle)
        db.commit_place(avonham, trans)

        aetherius = self._new_place(
            trans, "St Aetherius Parish", PlaceType.PARISH
        )
        self._move_under(trans, aetherius, wiltshire)
        sebastian = self._new_place(
            trans, "St Sebastian Parish", PlaceType.PARISH
        )
        self._move_under(trans, sebastian, wiltshire)
        church_lane = self._new_place(
            trans, "14 Church Lane", PlaceType.BUILDING, avonham
        )
        self._move_under(trans, church_lane, aetherius)
        mill_lane = self._new_place(
            trans, "137 Mill Lane", PlaceType.BUILDING, avonham
        )
        self._move_under(trans, mill_lane, sebastian)
        for home in (church_lane, mill_lane):
            home.add_note(avonham_note.handle)
            db.commit_place(home, trans)

        berlin = None
        for candidate in db.iter_places():
            name = candidate.get_name().get_value()
            if name.split(",")[0].strip() == "Berlin":
                berlin = candidate
                break
        if berlin is None:
            berlin = self._new_place(
                trans, "Berlin", PlaceType.CITY
            )
        marienkirche_danzig = self._new_place(
            trans, "Marienkirche", PlaceType.BUILDING, gdansk
        )
        marienkirche_berlin = self._new_place(
            trans, "Marienkirche", PlaceType.BUILDING, berlin
        )

        passenger = Source()
        passenger.set_title("Passenger Manifest Index, 1960")
        passenger.set_author("Board of Trade")
        passenger.set_publication_info("Public Record Office, 1960")
        db.add_source(passenger, trans)
        rec.update(
            {
                "canada": canada,
                "quebec": quebec,
                "poland": poland,
                "pomerania": pomerania,
                "germany": germany,
                "westprussia": westprussia,
                "gdansk": gdansk,
                "neudorf": neudorf,
                "cieszyn": cieszyn,
                "cesky_tesin": cesky_tesin,
                "avonham": avonham,
                "church_lane": church_lane,
                "mill_lane": mill_lane,
                "marienkirche_danzig": marienkirche_danzig,
                "marienkirche_berlin": marienkirche_berlin,
                "passenger": passenger,
            }
        )

    def _enrich_migration_events(self, rec, trans):
        """
        States the events of the migration story, from the era of
        Danzig to the generation in Oxford and the branch in Montréal.
        """
        db = self.db
        hans = rec["hans"]
        zolc = rec["zolc"]
        henrik = rec["henrik"]
        schmidt = rec["schmidt"]
        beatrice = rec["beatrice"]
        lucas = rec["lucas"]
        johann = rec["johann"]
        sophie = rec["sophie"]
        gdansk = rec["gdansk"]
        neudorf = rec["neudorf"]
        cieszyn = rec["cieszyn"]
        cesky_tesin = rec["cesky_tesin"]
        marienkirche_danzig = rec["marienkirche_danzig"]
        marienkirche_berlin = rec["marienkirche_berlin"]
        church_lane = rec["church_lane"]
        mill_lane = rec["mill_lane"]
        paddington = rec["paddington"]
        devonshire = rec["devonshire"]
        queensgate = rec["queensgate"]
        walton = rec["walton"]
        saintdenis = rec["saintdenis"]
        passenger = rec["passenger"]
        reg39 = rec["reg39"]

        # One event states the German era of the city and one states
        # the Polish era, each within the lifespan of its person.
        self._new_life_event(
            trans, hans, EventType.RESIDENCE, 1922, gdansk,
            note="Hospital clinical placement",
        )
        self._new_life_event(
            trans, zolc, EventType.RESIDENCE, 1952, gdansk
        )

        # The divided city, the undated era, the two parishes of one
        # village, the two churches of one name, and the manifest that
        # states a village alone.
        self._new_life_event(
            trans, hans, EventType.RESIDENCE, 1910, cieszyn
        )
        self._new_life_event(
            trans, schmidt, EventType.RESIDENCE, 1925, cesky_tesin
        )
        self._new_life_event(
            trans, zolc, EventType.RESIDENCE, 1950, cieszyn
        )
        self._new_life_event(
            trans,
            hans,
            EventType.RESIDENCE,
            span_date(1939, 1946),
            gdansk,
        )
        self._new_life_event(
            trans, zolc, EventType.RESIDENCE, Date(), gdansk
        )
        self._new_life_event(
            trans, hans, EventType.CHRISTEN, 1901, marienkirche_danzig
        )
        self._new_life_event(
            trans, henrik, EventType.CHRISTEN, 1942, marienkirche_berlin
        )
        self._new_life_event(
            trans,
            schmidt,
            EventType.RESIDENCE,
            span_date(1956, 1970),
            mill_lane,
        )
        self._new_life_event(
            trans,
            beatrice,
            EventType.RESIDENCE,
            span_date(1956, 2008),
            church_lane,
        )

        manifest_event = self._new_life_event(
            trans, henrik, EventType.RESIDENCE, 1960, neudorf
        )
        manifest_citation = Citation()
        manifest_citation.set_reference_handle(passenger.handle)
        manifest_citation.set_page("Permanent home: Neudorf")
        db.add_citation(manifest_citation, trans)
        manifest_event.add_citation(manifest_citation.handle)
        db.commit_event(manifest_event, trans)

        # 14 Paddington Street states the birth and the census of
        # Clara Schmidt and the residence of Hans Müller.
        schmidt_birth = self._event(schmidt, EventType.BIRTH)
        schmidt_birth.set_place_handle(paddington.handle)
        db.commit_event(schmidt_birth, trans)
        self._new_life_event(
            trans, schmidt, EventType.CENSUS, 1911, paddington
        )
        self._new_life_event(
            trans,
            hans,
            EventType.RESIDENCE,
            span_date(1931, 1938),
            paddington,
        )

        # 38 Devonshire Street states the residence of Clara Schmidt.
        self._new_life_event(
            trans,
            schmidt,
            EventType.RESIDENCE,
            span_date(1935, 1952),
            devonshire,
        )

        # The upward move of the family, the Oxford home of the
        # scion, and the Montréal branch.
        self._new_life_event(
            trans,
            johann,
            EventType.RESIDENCE,
            span_date(1962, 1985),
            queensgate,
        )
        self._new_life_event(
            trans,
            sophie,
            EventType.RESIDENCE,
            span_date(1984, 1998),
            walton,
        )
        self._new_life_event(
            trans, henrik, EventType.RESIDENCE, 1965, saintdenis
        )
        self._new_life_event(
            trans, lucas, EventType.RESIDENCE, 1995, saintdenis
        )

        place_citation = Citation()
        place_citation.set_reference_handle(reg39.handle)
        place_citation.set_page(
            "RG 101/0142B, 14 Paddington Street"
        )
        db.add_citation(place_citation, trans)
        paddington.add_citation(place_citation.handle)
        place_note = Note(
            "DEMONSTRATES: Place-level note on a building record."
        )
        place_note.set_type(NoteType.GENERAL)
        db.add_note(place_note, trans)
        paddington.add_note(place_note.handle)
        db.commit_place(paddington, trans)

    def _enrich_addresses_and_urls(self, rec, trans):
        """
        States the addresses and the web links of the subject.
        """
        db = self.db
        alex = rec["alex"]
        # f. addresses and web links
        print("make_coverage: addresses and web links")
        home = Address()
        home.set_date_object(span_date(1990, 2024))
        home.set_street("14 Queen's Gate")
        home.set_locality("South Kensington")
        home.set_city("London")
        home.set_state("England")
        home.set_country("United Kingdom")
        home.set_postal_code("SW7 5HR")
        home.set_phone("+44 20 7946 0999")
        home_note = Note(
            "Main residence during London appointment"
        )
        home_note.set_type(NoteType.GENERAL)
        db.add_note(home_note, trans)
        home.add_note(home_note.handle)
        alex.add_address(home)

        sparse = Address()
        sparse.set_city("Montréal")
        sparse.set_country("Canada")
        alex.add_address(sparse)

        for path, url_type, description in (
            (
                "https://example.com/profile",
                UrlType.WEB_HOME,
                "Personal Profile",
            ),
            (
                "example.org/no-scheme",
                UrlType.CUSTOM,
                "Architecture Wiki",
            ),
            ("alex@example.org", UrlType.EMAIL, ""),
            ("ftp.example.org/files", UrlType.WEB_FTP, ""),
            ("https://example.org/no-desc", UrlType.WEB_HOME, ""),
        ):
            link = Url()
            link.set_path(path)
            link.set_type(UrlType(url_type))
            if description:
                link.set_description(description)
            alex.add_url(link)
        db.commit_person(alex, trans)
        rec["home"] = home

    def _enrich_portraits(self, rec, trans):
        """
        Marks the portrait of every record that states one.
        """
        db = self.db
        alex = rec["alex"]
        hans = rec["hans"]
        johann = rec["johann"]
        nodeesc = rec["nodeesc"]
        berger = rec["berger"]
        webp = rec["webp"]
        muller = rec["muller"]
        birt = rec["birt"]
        census = rec["census"]
        census_sheet = rec["census_sheet"]
        f1 = rec["f1"]
        # g. media extras and citation sharing
        print("make_coverage: media and shared citation")

        # A Portrait marker selects the record image explicitly, so the
        # gallery order never decides it. One person keeps media without
        # a marker, so the site states no portrait for that person.
        self._mark_portrait(alex, nodeesc.handle, "yes")
        db.commit_person(alex, trans)

        hans_portrait = self._mark_portrait(
            hans, berger.handle, "", rectangle=(49, 27, 68, 59)
        )
        # The WebP image leads the gallery and the marked portrait
        # follows it, so the marker selects the portrait over the
        # order of the gallery.
        hans_webp = media_ref_for(hans, webp.handle)
        if hans_portrait is not None and hans_webp is not None:
            ordered = [hans_webp, hans_portrait]
            for media_ref in hans.get_media_list():
                if media_ref not in ordered:
                    ordered.append(media_ref)
            hans.set_media_list(ordered)
        db.commit_person(hans, trans)

        self._mark_portrait(johann, muller.handle, "no-border")
        db.commit_person(johann, trans)

        # Clara Schmidt states the WebP image as her portrait, so the
        # same media record leads one page without a marker and supplies
        # the portrait of another.
        schmidt = rec["schmidt"]
        self._mark_portrait(schmidt, webp.handle, "yes")
        db.commit_person(schmidt, trans)

        # The group photograph states a cropped portrait for each
        # relative, so each page states the face of its own record
        # rather than the whole family.
        for relative, rectangle in (
            (rec["elodie"], (28, 30, 44, 58)),
            (rec["klara"], (6, 34, 22, 66)),
            (rec["zolc"], (11, 16, 26, 48)),
            (rec["maya"], (74, 36, 91, 68)),
            (rec["lucia"], (39, 10, 53, 41)),
            (rec["kai"], (61, 13, 74, 43)),
        ):
            crop = MediaRef()
            crop.set_reference_handle(berger.handle)
            crop.add_attribute(portrait_attribute("yes"))
            crop.set_rectangle(rectangle)
            relative.add_media_reference(crop)
            db.commit_person(relative, trans)

        self._mark_portrait(f1, berger.handle, "yes")
        db.commit_family(f1, trans)

        self._mark_portrait(birt, census_sheet.handle, "yes")
        db.commit_event(birt, trans)

        self._mark_portrait(census, census_sheet.handle, "yes")
        db.commit_source(census, trans)

    def _enrich_media_extras_and_citations(self, rec, trans):
        """
        States the media extras, the shared citation, and the citation
        of the London address of the subject.
        """
        db = self.db
        gdansk = rec["gdansk"]
        djvu_doc = rec["djvu_doc"]
        nodeesc = rec["nodeesc"]
        unused = rec["unused"]
        census = rec["census"]
        census_sheet = rec["census_sheet"]
        hans = rec["hans"]
        home = rec["home"]
        alex = rec["alex"]
        electoral = rec["electoral"]
        staging = rec["staging"]

        # The scanned DjVu page states the MIME type of a DjVu
        # document, so the site states the type of the file rather
        # than the unknown placeholder that an import leaves.
        djvu_doc.set_mime_type("image/vnd.djvu")
        db.commit_media(djvu_doc, trans)

        # The historical city states a scanned DjVu page in its
        # gallery without a portrait marker, so the place page states
        # no lead image and the record opens as a document.
        place_document = MediaRef()
        place_document.set_reference_handle(djvu_doc.handle)
        gdansk.add_media_reference(place_document)
        db.commit_place(gdansk, trans)

        nodeesc.set_description("")
        db.commit_media(nodeesc, trans)

        count = self._media_reference_count(unused.handle)
        if count:
            raise RuntimeError(
                "A_Vase_of_Flowers_NG_1883_.png has "
                f"{count} references"
            )
        print("make_coverage: unused media is unreferenced")

        shared = Citation()
        shared.set_reference_handle(census.handle)
        shared.set_page("Sheet 4B")
        db.add_citation(shared, trans)
        hans.add_citation(shared.handle)
        census_sheet.add_citation(shared.handle)
        db.commit_person(hans, trans)
        db.commit_media(census_sheet, trans)

        # The London address of the subject cites the electoral
        # register of the ward that states the household.
        address_citation = Citation()
        address_citation.set_reference_handle(electoral.handle)
        address_citation.set_page("Queen's Gate Ward, 1990-2001")
        db.add_citation(address_citation, trans)
        home.add_citation(address_citation.handle)
        db.commit_person(alex, trans)

        staging.set_name("")
        db.commit_repository(staging, trans)

    def _enrich_notes_and_tags(self, rec, trans):
        """
        States the styled note, the shared note, and the tags of the
        fixture.
        """
        db = self.db
        alex = rec["alex"]
        f5 = rec["f5"]
        birt = rec["birt"]
        parish = rec["parish"]
        archives = rec["archives"]
        berger = rec["berger"]
        paddington = rec["paddington"]
        hans = rec["hans"]
        army = rec["army"]
        reg39 = rec["reg39"]
        naturalisation = rec["naturalisation"]
        bonds = rec["bonds"]
        gazette = rec["gazette"]
        electoral = rec["electoral"]
        gro_birth = rec["gro_birth"]
        standesamt = rec["standesamt"]
        can_census = rec["can_census"]
        dna_rep = rec["dna_rep"]
        dossier = rec["dossier"]
        clara = rec["clara"]
        lucas = rec["lucas"]
        hanako = rec["hanako"]
        sophie = rec["sophie"]
        # h. styled note, shared note, and tags
        print("make_coverage: notes and tags")
        tags = []
        for tag_type, value, phrase in (
            (StyledTextTagType.BOLD, True, "Bold"),
            (StyledTextTagType.ITALIC, True, "italic"),
            (StyledTextTagType.UNDERLINE, True, "underlined"),
            (
                StyledTextTagType.FONTCOLOR,
                "#e11d48",
                "Colour",
            ),
            (
                StyledTextTagType.HIGHLIGHT,
                "#fef08a",
                "highlight",
            ),
            (
                StyledTextTagType.LINK,
                "https://example.org/reference",
                "Reference link",
            ),
        ):
            start = STYLED_TEXT.find(phrase)
            if start < 0:
                raise RuntimeError(f"phrase not found: {phrase}")
            tags.append(
                StyledTextTag(
                    tag_type,
                    value,
                    [(start, start + len(phrase))],
                )
            )
        styled_note = Note()
        styled_note.set_styledtext(StyledText(STYLED_TEXT, tags))
        styled_note.set_type(NoteType.GENERAL)
        db.add_note(styled_note, trans)
        alex.add_note(styled_note.handle)

        shared_note = Note(SHARED_NOTE_TEXT)
        shared_note.set_type(NoteType.GENERAL)
        db.add_note(shared_note, trans)
        for owner in (
            alex,
            f5,
            birt,
            parish,
            archives,
            berger,
            paddington,
        ):
            owner.add_note(shared_note.handle)

        featured = Tag()
        featured.set_name("Featured")
        featured.set_color("#2563eb")
        featured.set_priority(1)
        db.add_tag(featured, trans)
        heatmap = Tag()
        heatmap.set_name("Heatmap-Test")
        heatmap.set_color("#dc2626")
        heatmap.set_priority(2)
        db.add_tag(heatmap, trans)

        census_tag = self._new_tag(trans, "Census", "#059669", 3)
        church_tag = self._new_tag(trans, "Church Records", "#7c3aed", 4)
        civil_tag = self._new_tag(
            trans, "Civil Registration", "#0891b2", 5
        )
        military_tag = self._new_tag(trans, "Military", "#b45309", 6)
        news_tag = self._new_tag(trans, "Newspaper", "#475569", 7)
        dna_tag = self._new_tag(trans, "DNA", "#d97706", 8)
        conf_tag = self._new_tag(trans, "Confidential", "#991b1b", 9)
        conn_tag = self._new_tag(
            trans, "Unknown Connection", "#0284c7", 10
        )
        link_tag = self._new_tag(
            trans, "Unplaced DNA match", "#6d28d9", 11
        )

        for owner in (alex, f5, berger):
            owner.add_tag(featured.handle)
        hans.add_tag(heatmap.handle)

        parish.add_tag(featured.handle)
        parish.add_tag(church_tag.handle)
        paddington.add_tag(census_tag.handle)
        army.add_tag(featured.handle)
        army.add_tag(military_tag.handle)
        reg39.add_tag(census_tag.handle)
        reg39.add_tag(civil_tag.handle)
        naturalisation.add_tag(civil_tag.handle)
        gro_birth.add_tag(civil_tag.handle)
        electoral.add_tag(civil_tag.handle)
        standesamt.add_tag(civil_tag.handle)
        bonds.add_tag(church_tag.handle)
        gazette.add_tag(news_tag.handle)
        can_census.add_tag(census_tag.handle)
        dna_rep.add_tag(dna_tag.handle)
        dossier.add_tag(conf_tag.handle)
        # Only the three records whose test results or match exports
        # were shared carry the DNA tag: Alexander Sebastian Müller,
        # Hanako Satō, and Sophie Müller. A record that only matches a
        # kit states no tag of its own.
        alex.add_tag(dna_tag.handle)
        hanako.add_tag(dna_tag.handle)
        sophie.add_tag(dna_tag.handle)
        # Clara Bennett states the one public line of a record that
        # DNA confirms while the documentary connection stays
        # unfound.
        clara.add_tag(link_tag.handle)
        # Lucas Hoffman states the status of his branch as a tag of his
        # own, so a report that states the tags of a DNA match shows
        # the tag beside the match without stating the DNA marker.
        lucas.add_tag(conn_tag.handle)
        db.commit_person(lucas, trans)

        dossier.set_privacy(True)
        db.commit_source(dossier, trans)
        db.commit_person(clara, trans)
        for source in (
            parish,
            army,
            reg39,
            naturalisation,
            gro_birth,
            electoral,
            standesamt,
            bonds,
            gazette,
            can_census,
            dna_rep,
            dossier,
        ):
            db.commit_source(source, trans)

    def _enrich_dna_matches(self, rec, trans):
        """
        States the DNA match associations of the fixture and the DNA
        Note provenance attribute of every kit sharer: each tagged kit
        sharer states the matches that the exported results of the kit
        report, a record that only matches a kit states no association of
        its own, and the research note of Claire Taylor states the
        identification of her father without a DNA association row.
        """
        db = self.db
        hanako = rec["hanako"]
        clara = rec["clara"]
        sophie = rec["sophie"]
        tariq = rec["tariq"]
        daniel = rec["daniel"]
        lucas = rec["lucas"]
        alex = rec["alex"]
        claire = rec["claire"]
        arthur = rec["arthur"]
        beatrice = rec["beatrice"]
        dna_rep = rec["dna_rep"]
        print("make_coverage: DNA match associations")
        self._dna_note_attr(
            alex,
            "Tested with 23andMe and AncestryDNA; additional matches "
            "added manually from GEDmatch.",
        )
        self._dna_note_attr(hanako, "Tested with 23andMe only.")
        self._dna_note_attr(
            sophie,
            "Tested with 23andMe; additional matches added manually "
            "from GEDmatch.",
        )

        # The kit of Hanako Satō states its matches. A label that the
        # comparison service wrote for an imported kit states the
        # company in its last letter, so the row of Clara Bennett states
        # 23andMe. The note of the match states the segments of the
        # research evidence.
        ref_h_c = PersonRef()
        ref_h_c.set_reference_handle(clara.handle)
        ref_h_c.set_relation("DNA Match (Migration - V4 - M)")
        c1 = self._dna_cite(
            trans, dna_rep, "148.2 cM, longest 38.4 cM, 6 segments"
        )
        ref_h_c.add_citation(c1.handle)
        n1 = Note()
        n1.set_type(NoteType.RESEARCH)
        n1.set_styledtext(
            StyledText("Chr 4: 12-45 Mb, Chr 7: 80-92 Mb")
        )
        db.add_note(n1, trans)
        ref_h_c.add_note(n1.handle)
        hanako.add_person_ref(ref_h_c)

        # Hanako Satō states her son Alexander Sebastian Müller as a
        # match of her kit.
        ref_h_a = PersonRef()
        ref_h_a.set_reference_handle(alex.handle)
        ref_h_a.set_relation("DNA Match (23andMe)")
        c2 = self._dna_cite(
            trans, dna_rep, "3485.0 cM, longest 281.0 cM, 23 segments"
        )
        ref_h_a.add_citation(c2.handle)
        hanako.add_person_ref(ref_h_a)

        ref_h_art = PersonRef()
        ref_h_art.set_reference_handle(arthur.handle)
        ref_h_art.set_relation("DNA Match (23andMe)")
        c6 = self._dna_cite(
            trans, dna_rep, "32.0 cM, longest 15.0 cM, 1 segment"
        )
        ref_h_art.add_citation(c6.handle)
        hanako.add_person_ref(ref_h_art)

        # Beatrice Brooks states one fragmented match: 46.0 cM across
        # seven segments with a longest segment of 9.5 cM, so the
        # default longest segment threshold withholds her from the
        # directory while the total threshold alone states her.
        ref_h_b = PersonRef()
        ref_h_b.set_reference_handle(beatrice.handle)
        ref_h_b.set_relation("DNA Match (23andMe)")
        c8 = self._dna_cite(
            trans, dna_rep, "46.0 cM, longest 9.5 cM, 7 segments"
        )
        ref_h_b.add_citation(c8.handle)
        hanako.add_person_ref(ref_h_b)

        # The kit of Sophie Müller publishes under the pseudonym Kit A,
        # so no note of her associations states her name. The upload
        # site where the kits of Clara Bennett meet states the unknown
        # label.
        ref_s_c = PersonRef()
        ref_s_c.set_reference_handle(clara.handle)
        ref_s_c.set_relation("DNA Match (GEDmatch)")
        c3 = self._dna_cite(
            trans, dna_rep, "68.5 cM, longest 35.1 cM, 2 segments"
        )
        ref_s_c.add_citation(c3.handle)
        sophie.add_person_ref(ref_s_c)

        ref_s_cl = PersonRef()
        ref_s_cl.set_reference_handle(claire.handle)
        ref_s_cl.set_relation("DNA Match (23andMe)")
        c4 = self._dna_cite(
            trans, dna_rep, "64.0 cM, longest 28.0 cM, 3 segments"
        )
        ref_s_cl.add_citation(c4.handle)
        sophie.add_person_ref(ref_s_cl)

        ref_s_t = PersonRef()
        ref_s_t.set_reference_handle(tariq.handle)
        ref_s_t.set_relation("DNA Match (GEDmatch)")
        c5 = self._dna_cite(
            trans, dna_rep, "1685.0 cM, longest 138.0 cM, 39 segments"
        )
        ref_s_t.add_citation(c5.handle)
        sophie.add_person_ref(ref_s_t)

        # The kit of Alexander Sebastian Müller states his matches. The
        # baseline GEDCOM already states the association between him and
        # Clara Bennett in both directions at 89.4 cM, so that pair
        # reads once per kit. Daniel Carter matches the kit through two
        # services, so the directory states the closest figure once and
        # names both services of the comparison.
        ref_a_d = PersonRef()
        ref_a_d.set_reference_handle(daniel.handle)
        ref_a_d.set_relation("DNA Match (AncestryDNA)")
        c9 = self._dna_cite(trans, dna_rep, "91.0 cM, 8 segments")
        ref_a_d.add_citation(c9.handle)
        alex.add_person_ref(ref_a_d)

        ref_a_d2 = PersonRef()
        ref_a_d2.set_reference_handle(daniel.handle)
        ref_a_d2.set_relation("DNA Match (23andMe)")
        c10 = self._dna_cite(
            trans, dna_rep, "88.2 cM, longest 45.3 cM, 4 segments"
        )
        ref_a_d2.add_citation(c10.handle)
        alex.add_person_ref(ref_a_d2)

        ref_a_art = PersonRef()
        ref_a_art.set_reference_handle(arthur.handle)
        ref_a_art.set_relation("DNA Match (23andMe)")
        c11 = self._dna_cite(
            trans, dna_rep, "25.4 cM, longest 12.1 cM, 1 segment"
        )
        ref_a_art.add_citation(c11.handle)
        alex.add_person_ref(ref_a_art)

        ref_a_t = PersonRef()
        ref_a_t.set_reference_handle(tariq.handle)
        ref_a_t.set_relation("DNA Match (23andMe)")
        c13 = self._dna_cite(
            trans, dna_rep, "1740.0 cM, longest 142.0 cM, 42 segments"
        )
        ref_a_t.add_citation(c13.handle)
        alex.add_person_ref(ref_a_t)

        # The reciprocal reference states the same match that the kit of
        # Hanako Satō reports, so the match of the two kits reads once
        # per kit with the same figures in both directions.
        ref_a_h = PersonRef()
        ref_a_h.set_reference_handle(hanako.handle)
        ref_a_h.set_relation("DNA Match (23andMe)")
        c14 = self._dna_cite(
            trans, dna_rep, "3485.0 cM, longest 281.0 cM, 23 segments"
        )
        ref_a_h.add_citation(c14.handle)
        alex.add_person_ref(ref_a_h)

        # Lucas Hoffman states no association of his own and no DNA tag,
        # so the kit of Alexander Sebastian Müller states the match
        # without stating a second tested kit. The note states the
        # figures on its first line and the service on its second, and
        # the prose beneath them is the note of the record.
        ref_a_l = PersonRef()
        ref_a_l.set_reference_handle(lucas.handle)
        ref_a_l.set_relation("DNA Match (GEDmatch)")
        c15 = self._dna_cite(
            trans, dna_rep, "54.0 cM, longest 28.5 cM, 3 segments"
        )
        ref_a_l.add_citation(c15.handle)
        n2 = Note()
        n2.set_type(NoteType.RESEARCH)
        n2.set_styledtext(
            StyledText(
                "54.0 cM, longest 28.5 cM, 3 segments\n"
                "MyHeritage\n"
                "\n"
                "Matched via GEDmatch kit #M74102; shared Chr 12 "
                "segment with Alexander Sebastian Müller; exact "
                "genealogical link between Berlin and Montréal "
                "branches not yet proven."
            )
        )
        db.add_note(n2, trans)
        ref_a_l.add_note(n2.handle)
        alex.add_person_ref(ref_a_l)

        # Claire Taylor states no kit of her own and no DNA tag, so her
        # page states no DNA association row. The research note of her
        # record states the paternal matches that the filtered maternal
        # matches left and the father whom they identify.
        research = Note(
            "Filtering Claire's maternal matches, including Sophie Müller "
            "at 64.0 cM, left her private paternal matches: a paternal "
            "half-sibling at about 1,750 cM and a paternal first cousin at "
            "about 850 cM in Norway. The matches conclusively identify "
            "Ragnar Olsen, a 1965 exchange student in London, as her "
            "biological father without adding his Norwegian relatives to "
            "the Müller tree."
        )
        research.set_type(NoteType.RESEARCH)
        db.add_note(research, trans)
        claire.add_note(research.handle)
        db.commit_person(claire, trans)

    def _commit_final_records(self, rec, trans):
        """
        Commits the records that the sections above amend.
        """
        db = self.db
        db.commit_person(rec["hanako"], trans)
        db.commit_person(rec["tariq"], trans)
        db.commit_person(rec["johann"], trans)
        db.commit_person(rec["alex"], trans)
        db.commit_person(rec["sophie"], trans)

        db.commit_family(rec["f5"], trans)
        db.commit_event(rec["birt"], trans)
        db.commit_source(rec["parish"], trans)
        db.commit_repository(rec["archives"], trans)
        db.commit_media(rec["berger"], trans)
        db.commit_place(rec["paddington"], trans)
        db.commit_person(rec["hans"], trans)

    def _normalise_media_paths(self, trans):
        """
        States the media paths relative to the tree, so the export
        carries no location that belongs to the host.
        """
        db = self.db
        for handle in db.get_media_handles():
            media = db.get_media_from_handle(handle)
            path = (media.get_path() or "").replace("\\", "/")
            name = path.rsplit("/", 1)[-1]
            if not name:
                continue
            if media.get_path() != "media/" + name:
                media.set_path("media/" + name)
                db.commit_media(media, trans)
        if db.get_mediapath():
            db.set_mediapath("")
