"""Tests for union labels, family links, and note surfaces."""

import ast
import importlib.util
import re
import textwrap
from pathlib import Path
from types import SimpleNamespace
from xml.sax.saxutils import escape

import pytest

ROOT = Path(__file__).resolve().parents[1]
CRISP_BASE = ROOT / "addon" / "crisp_base.py"
CRISP_DIRECTORIES = ROOT / "addon" / "crisp_directories.py"
CRISP_PAGES = ROOT / "addon" / "crisp_pages.py"
CRISP_PERSON = ROOT / "addon" / "crisp_person.py"
CRISP_CSS = ROOT / "addon" / "crisp.css"
CRISP_WEB = ROOT / "addon" / "CrispWeb.py"

# The living settings of the upstream LivingProxyDb that the association
# guard reads, stated here so the extracted renderer tests run without
# the Gramps runtime.
MODE_REPLACE_COMPLETE_NAME = 3
MODE_INCLUDE_ALL = 99


def html_escape(text):
    """Returns document text for a custom relationship label."""
    return escape(str(text), {'"': "&quot;"})


class FamilyRelType:
    """States the enumeration values used by the extracted methods."""

    UNKNOWN = 0
    MARRIED = 1
    UNMARRIED = 2
    CIVIL_UNION = 3
    CUSTOM = 4


class MiniHtml:
    """Serializes the small HTML trees used by these method tests."""

    def __init__(self, tag, *children, **attrs):
        self.tag = tag
        self.children = list(children)
        self.attrs = attrs

    def __iadd__(self, child):
        self.children.append(child)
        return self

    def __str__(self):
        attrs = []
        for name, value in self.attrs.items():
            if name == "inline":
                continue
            if name == "class_":
                name = "class"
            attrs.append(' %s="%s"' % (name, html_escape(value)))
        content = "".join(str(child) for child in self.children)
        return "<%s%s>%s</%s>" % (
            self.tag,
            "".join(attrs),
            content,
            self.tag,
        )


class Relationship:
    """States one integer or custom Gramps relationship value."""

    def __init__(self, kind, text=""):
        self.kind = kind
        self.text = text

    def __int__(self):
        return self.kind

    def __str__(self):
        return self.text


class Family:
    """States the relationship and handle needed by a union test."""

    def __init__(self, relationship, handle="family-handle"):
        self.relationship = relationship
        self.handle = handle

    def get_relationship(self):
        return self.relationship

    def get_handle(self):
        return self.handle


class Spouse:
    """States one linked partner."""

    def get_handle(self):
        return "spouse-handle"


class Person:
    """States the gender constants of one person record."""

    FEMALE = 0
    MALE = 1
    OTHER = 2
    UNKNOWN = 3


class ChildRefType:
    """States the child relation constants of a family record."""

    BIRTH = 1
    ADOPTED = 2
    FOSTER = 3
    STEPCHILD = 4


class Relation:
    """States one child relation value with its printed name."""

    def __init__(self, value, text):
        self.value = value
        self.text = text

    def __int__(self):
        return self.value

    def __str__(self):
        return self.text


class RosterFamily:
    """States the parent handles and child references of a family."""

    def __init__(self, father, mother, child_refs=()):
        self.father = father
        self.mother = mother
        self.child_refs = list(child_refs)

    def get_father_handle(self):
        return self.father

    def get_mother_handle(self):
        return self.mother

    def get_child_ref_list(self):
        return list(self.child_refs)


class RosterChildRef:
    """States the relations that one family states for a child."""

    def __init__(self, ref, frel, mrel):
        self.ref = ref
        self.frel = frel
        self.mrel = mrel

    def get_father_relation(self):
        return self.frel

    def get_mother_relation(self):
        return self.mrel


class RosterPerson:
    """States the handle and gender of one record in the roster."""

    def __init__(self, handle, gender=Person.UNKNOWN):
        self.handle = handle
        self.gender = gender

    def get_handle(self):
        return self.handle


class RosterDatabase:
    """States the records and families that the roster reads."""

    def __init__(self, people, families=None):
        self.people = people
        self.families = families or {}

    def get_person_from_handle(self, handle):
        return self.people.get(handle)

    def get_family_from_handle(self, handle):
        return self.families.get(handle)


PARENT_METHODS = {
    "_crisp_child_relation_label",
    "_crisp_parent_entry_for_role",
    "_crisp_parent_role_map",
    "_crisp_sibling_entry",
    "_render_parent_family_entries",
}


def load_methods(folder, path, class_name, names):
    """Extracts selected methods without importing the Gramps runtime."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    body = ["    pass"]
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name != class_name:
            continue
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name in names:
                segment = ast.get_source_segment(source, item)
                body.append(textwrap.indent(textwrap.dedent(segment), "    "))
    target = folder / ("class_%s.py" % class_name)
    target.write_text(
        "class Parts:\n" + "\n".join(body) + "\n", encoding="utf-8"
    )
    spec = importlib.util.spec_from_file_location(target.stem, target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.FamilyRelType = FamilyRelType
    module.html_escape = html_escape
    module.Html = MiniHtml
    return module


def base_page(folder, names):
    """Returns a record renderer with the requested extracted methods."""
    module = load_methods(folder, CRISP_BASE, "CrispRecordMixin", names)
    page = module.Parts()
    page._ = lambda text: text
    page._partnership_event = lambda family: None
    return page


def person_page(folder, names):
    """Returns a person renderer with the requested extracted methods."""
    module = load_methods(folder, CRISP_PERSON, "CrispPersonPages", names)
    page = module.Parts()
    page._ = lambda text: text
    return page


def parent_page(folder, names):
    """Returns a renderer with the parent roster dependencies."""
    methods = set(names)
    methods.add("_crisp_parent_is_father")
    page = person_page(folder, methods)
    namespace = page._crisp_parent_is_father.__globals__
    namespace["Person"] = Person
    namespace["ChildRefType"] = ChildRefType
    return page


@pytest.mark.parametrize(
    "relationship,expected",
    (
        (Relationship(FamilyRelType.MARRIED), "Married"),
        (Relationship(FamilyRelType.UNMARRIED), "Unmarried"),
        (Relationship(FamilyRelType.CIVIL_UNION), "Civil Union"),
        (Relationship(FamilyRelType.UNKNOWN), "Unknown"),
        (Relationship(FamilyRelType.CUSTOM, "None"), "None"),
        (Relationship(FamilyRelType.CUSTOM, "Partner"), "Partner"),
        (Relationship(FamilyRelType.CUSTOM, "Custom"), "Custom"),
        (Relationship(FamilyRelType.CUSTOM, ""), "Custom"),
    ),
)
def test_union_status_labels(tmp_path, relationship, expected):
    """Every family relationship states its settled badge label."""
    page = base_page(tmp_path, {"_union_status_label"})
    assert page._union_status_label(Family(relationship)) == expected


def test_unknown_union_status_with_marriage_event(tmp_path):
    """A visible marriage event marks an unknown relationship as married."""
    page = base_page(tmp_path, {"_union_status_label"})
    page._partnership_event = lambda family: ("event", "reference")
    family = Family(Relationship(FamilyRelType.UNKNOWN))
    assert page._union_status_label(family) == "Married"


@pytest.mark.parametrize(
    "relationship,expected",
    (
        (Relationship(FamilyRelType.MARRIED), "Spouse:"),
        (Relationship(FamilyRelType.UNMARRIED), "Unmarried:"),
        (Relationship(FamilyRelType.CIVIL_UNION), "Civil Union:"),
        (Relationship(FamilyRelType.UNKNOWN), "Unknown:"),
        (Relationship(FamilyRelType.CUSTOM, "None"), "Other parent:"),
        (Relationship(FamilyRelType.CUSTOM, "Partner"), "Partner:"),
        (Relationship(FamilyRelType.CUSTOM, "Custom"), "Custom:"),
    ),
)
def test_union_partner_roles(tmp_path, relationship, expected):
    """Every embedded partner line leads with the relationship role."""
    page = base_page(tmp_path, {"_render_union_spouse"})
    page.new_person_link = lambda *args, **kwargs: "Partner Name"
    page._lifespan_capsule = lambda spouse: None
    line = page._render_union_spouse(Spouse(), Family(relationship))
    assert expected in str(line)
    assert "Partner Name" in str(line)


def test_unknown_partner_role_with_marriage_event(tmp_path):
    """A visible marriage event names the unknown partner as a spouse."""
    page = base_page(tmp_path, {"_render_union_spouse"})
    page._partnership_event = lambda family: ("event", "reference")
    page.new_person_link = lambda *args, **kwargs: "Partner Name"
    page._lifespan_capsule = lambda spouse: None
    family = Family(Relationship(FamilyRelType.UNKNOWN))
    line = page._render_union_spouse(Spouse(), family)
    assert "Spouse:" in str(line)
    assert "Partner Name" in str(line)


def test_custom_partner_role_is_escaped(tmp_path):
    """A custom relationship cannot inject markup into a partner line."""
    page = base_page(tmp_path, {"_render_union_spouse"})
    page.new_person_link = lambda *args, **kwargs: "Partner Name"
    page._lifespan_capsule = lambda spouse: None
    relationship = Relationship(FamilyRelType.CUSTOM, "<Partner>")
    line = page._render_union_spouse(Spouse(), Family(relationship))
    assert "&lt;Partner&gt;:" in str(line)


def test_none_tree_prefix_keeps_union_number(tmp_path):
    """A biological-only union states none in the descendant tree."""
    page = person_page(tmp_path, {"_get_union_label"})
    page._partnership_event = lambda family: None
    family = Family(Relationship(FamilyRelType.CUSTOM, "None"))
    assert page._get_union_label(family) == "none. "
    assert page._get_union_label(family, 2) == "none2. "


def test_family_page_url_requires_a_generated_page(tmp_path):
    """Only a listed family with a destination supplies a heading URL."""
    page = base_page(tmp_path, {"_crisp_family_page_url"})
    family = Family(Relationship(FamilyRelType.MARRIED), "F14")
    page.uplink = True

    class Report:
        options = {"inc_families": True}
        obj_dict = {Family: {"F14": ("fam/F14.html",)}}

        @staticmethod
        def build_url_fname_html(handle, kind, uplink):
            return "../../fam/F14.html"

    page.report = Report()
    page._crisp_family_page_url.__globals__["Family"] = Family
    assert page._crisp_family_page_url(family) == "../../fam/F14.html"
    page.report.options["inc_families"] = False
    assert page._crisp_family_page_url(family) is None
    page.report.options["inc_families"] = True
    page.report.obj_dict = {Family: {"F14": ["fam/F14.html"]}}
    assert page._crisp_family_page_url(family) is None
    page.report.obj_dict = {Family: {"F14": ("",)}}
    assert page._crisp_family_page_url(family) is None


def test_multi_union_heading_links_to_family_page(tmp_path):
    """A numbered embedded card links its heading to its family page."""
    page = base_page(tmp_path, {"_crisp_family_card_body"})
    page._crisp_family_page_url = lambda family: "fam/F14.html"
    page._partnership_event = lambda family: None
    page._union_spouse = lambda individual, family: None
    page._render_union_spouse = lambda spouse, family: None
    page._render_family_events = lambda *args, **kwargs: None
    page._render_family_children = lambda *args, **kwargs: None
    page._render_family_extras = lambda *args: None
    family = Family(Relationship(FamilyRelType.CUSTOM, "None"))
    elements = page._crisp_family_card_body(object(), family, None, 4, 2)
    assert str(elements[0]) == (
        '<h4><a href="fam/F14.html">Family 2</a></h4>'
    )


def test_single_union_heading_links_without_inner_h4(tmp_path):
    """A single union links its h3 banner and adds no inner heading."""
    page = person_page(tmp_path, {"display_relationships"})
    section_page = load_methods(
        tmp_path, CRISP_BASE, "CrispBasePage", {"_crisp_section"}
    ).Parts()
    page._crisp_section = section_page._crisp_section
    page._crisp_family_page_url = lambda family: "fam/F14.html"
    page._marriage_sort_key = lambda family: 0
    page._render_family_card = lambda *args, **kwargs: MiniHtml(
        "article", "Card"
    )
    family = Family(Relationship(FamilyRelType.CUSTOM, "None"))

    class Database:
        @staticmethod
        def get_family_from_handle(handle):
            return family

    class Individual:
        @staticmethod
        def get_family_handle_list():
            return ["F14"]

    page.r_db = Database()
    section = page.display_relationships(Individual(), None)
    markup = str(section)
    assert '<h3><a href="fam/F14.html">Family</a></h3>' in markup
    assert "<h4>Family</h4>" not in markup


def test_female_parents_state_mother_roles_and_maternal_note(tmp_path):
    """Two female parents state Mother, Adoptive mother, and Maternal."""
    page = parent_page(tmp_path, PARENT_METHODS)
    birth = Relation(ChildRefType.BIRTH, "Birth")
    adopted = Relation(ChildRefType.ADOPTED, "Adopted")
    family = RosterFamily("olivia", "rachel")
    page.r_db = RosterDatabase(
        {
            "olivia": RosterPerson("olivia", Person.FEMALE),
            "rachel": RosterPerson("rachel", Person.FEMALE),
            "child": RosterPerson("child", Person.FEMALE),
        },
        {"F0011": family},
    )
    page.person = RosterPerson("child", Person.FEMALE)
    page._crisp_focal_relations = lambda family: (
        ChildRefType.BIRTH,
        ChildRefType.ADOPTED,
    )
    page._render_parent_entry = (
        lambda handle, relation, entry_class: (handle, relation)
    )
    entries = []
    page._render_parent_family_entries(None, None, family, entries)
    assert entries == [
        ("olivia", "Mother"),
        ("rachel", "Adoptive mother"),
    ]
    assert page._crisp_parent_role_map(["F0011"]) == {
        "olivia": "Mother",
        "rachel": "Adoptive mother",
    }
    page._render_sibling_entry = (
        lambda child, relation, note, subject, entry_class: (relation, note)
    )
    child_ref = RosterChildRef("child", birth, adopted)
    relation, note = page._crisp_sibling_entry(family, child_ref)
    assert relation == "Self"
    assert note == "(Maternal: Birth, Maternal: Adopted)"


def test_male_parents_state_father_roles_and_paternal_note(tmp_path):
    """Two male parents state Father, Adoptive father, and Paternal."""
    page = parent_page(tmp_path, PARENT_METHODS)
    birth = Relation(ChildRefType.BIRTH, "Birth")
    adopted = Relation(ChildRefType.ADOPTED, "Adopted")
    family = RosterFamily("felix", "theo")
    page.r_db = RosterDatabase(
        {
            "felix": RosterPerson("felix", Person.MALE),
            "theo": RosterPerson("theo", Person.MALE),
            "child": RosterPerson("child", Person.MALE),
        },
        {"F0013": family},
    )
    page.person = RosterPerson("child", Person.MALE)
    page._crisp_focal_relations = lambda family: (
        ChildRefType.BIRTH,
        ChildRefType.ADOPTED,
    )
    page._render_parent_entry = (
        lambda handle, relation, entry_class: (handle, relation)
    )
    entries = []
    page._render_parent_family_entries(None, None, family, entries)
    assert entries == [
        ("felix", "Father"),
        ("theo", "Adoptive father"),
    ]
    assert page._crisp_parent_role_map(["F0013"]) == {
        "felix": "Father",
        "theo": "Adoptive father",
    }
    page._render_sibling_entry = (
        lambda child, relation, note, subject, entry_class: (relation, note)
    )
    child_ref = RosterChildRef("child", birth, adopted)
    relation, note = page._crisp_sibling_entry(family, child_ref)
    assert relation == "Self"
    assert note == "(Paternal: Birth, Paternal: Adopted)"


def test_equal_adopted_relation_keeps_lowercase_note(tmp_path):
    """Two equal adopted relations still state the adopted note."""
    page = parent_page(tmp_path, {"_crisp_sibling_entry"})
    adopted = Relation(ChildRefType.ADOPTED, "Adopted")
    family = RosterFamily("olivia", "rachel")
    page.r_db = RosterDatabase(
        {
            "olivia": RosterPerson("olivia", Person.FEMALE),
            "rachel": RosterPerson("rachel", Person.FEMALE),
            "child": RosterPerson("child", Person.FEMALE),
        }
    )
    page.person = RosterPerson("child", Person.FEMALE)
    page._crisp_focal_relations = lambda family: (
        ChildRefType.ADOPTED,
        ChildRefType.ADOPTED,
    )
    page._render_sibling_entry = (
        lambda child, relation, note, subject, entry_class: (relation, note)
    )
    child_ref = RosterChildRef("child", adopted, adopted)
    relation, note = page._crisp_sibling_entry(family, child_ref)
    assert relation == "Self"
    assert note == "(adopted)"


def test_note_surface_has_no_nested_context_reset():
    """The shared note box keeps its surface and vertical rhythm."""
    css = CRISP_CSS.read_text(encoding="utf-8")
    assert ".content .crisp-note:last-child {" in css
    assert ".content .crisp-event-notes {\n    margin: 8px 0 0 0;\n}" in css
    assert (
        ".content .crisp-dna-roster .crisp-note + .crisp-note {\n"
        "    margin-top: 0;\n}"
    ) in css
    assert ".content .crisp-section-body .crisp-note {" not in css
    assert ".content .crisp-section-body > .crisp-note," not in css
    assert ".content .crisp-event-card .crisp-note {" not in css


class DnaPerson:
    """States the handle of one record for the DNA cards."""

    def __init__(self, handle):
        self.handle = handle


def dna_page(tmp_path, data):
    """Returns a person renderer with a stub DNA directory."""
    page = person_page(
        tmp_path, {"display_ind_dna", "_dna_subject", "_dna_relative"}
    )

    class Report:
        options = {}

        @staticmethod
        def _crisp_dna_data():
            return data

    page.report = Report()
    return page


def test_kit_sharer_states_only_the_card_of_its_own_kit(tmp_path):
    """A kit sharer states the card of its own kit and no second card."""
    page = dna_page(
        tmp_path,
        {
            "by_handle": {"kit": {"anonymous": False, "matches": [{}]}},
            "relatives": {"kit": {"kits": [{}]}},
        },
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("a kit sharer states no second card")

    page._dna_subject_card = lambda subject: MiniHtml("section", "own")
    page._dna_relative_card = forbidden
    markup = str(page.display_ind_dna(DnaPerson("kit")))
    assert "own" in markup
    assert "other" not in markup


def test_match_relative_states_the_card_of_the_kits(tmp_path):
    """A record that only matches a kit states the kits that match it."""
    page = dna_page(tmp_path, {"by_handle": {}, "relatives": {"rel": {}}})
    page._dna_subject_card = lambda subject: MiniHtml("section", "own")
    page._dna_relative_card = lambda relative: MiniHtml("section", "other")
    markup = str(page.display_ind_dna(DnaPerson("rel")))
    assert "own" not in markup
    assert "other" in markup


def test_alias_kit_states_no_card_on_the_page_of_its_record(tmp_path):
    """A kit under an alias states no card on the page of its record."""
    page = dna_page(
        tmp_path,
        {
            "by_handle": {
                "alias": {"anonymous": True, "matches": [{}]}
            },
            "relatives": {"alias": {"kits": [{}]}},
        },
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("an alias kit states no card")

    page._dna_subject_card = forbidden
    page._dna_relative_card = forbidden
    assert page.display_ind_dna(DnaPerson("alias")) is None


def test_alias_kit_states_escaped_plain_text(tmp_path):
    """An alias kit states escaped plain text and no link or capsule."""
    page = base_page(tmp_path, {"_crisp_dna_name"})

    def forbidden(*args, **kwargs):
        raise AssertionError("an alias kit links no page")

    page.new_person_link = forbidden
    page._lifespan_capsule = forbidden
    parts = page._crisp_dna_name(
        {"anonymous": True, "name": "Kit A & <B>"}
    )
    markup = " ".join(str(part) for part in parts)
    assert markup == (
        '<span class="crisp-dna-alias">Kit A &amp; &lt;B&gt;</span>'
    )


class AssociationRef:
    """States one person reference of the association roster."""

    def __init__(self, target, name, dna):
        self.ref = target
        self.name = name
        self.dna = dna


class AssociationTarget:
    """States one target record of the association roster."""

    tags = ()

    def __init__(self, handle):
        self.handle = handle


class AssociationDatabase:
    """States the record lookup of the association roster."""

    @staticmethod
    def get_person_from_handle(handle):
        return AssociationTarget(handle)


def association_page(tmp_path, kits, own_handle, living=()):
    """Returns a person renderer whose record states three associations."""
    page = person_page(tmp_path, {"_crisp_association_section"})
    page.r_db = AssociationDatabase()
    namespace = page._crisp_association_section.__globals__
    namespace["_CRISP_DNA_HIDE_TAG"] = "No DNA publication"
    namespace["_crisp_person_has_tag"] = (
        lambda db, person, name: name in getattr(person, "tags", ())
    )
    namespace["_crisp_is_dna_reference"] = lambda db, ref: ref.dna
    page.display_ind_associations = lambda refs: MiniHtml(
        "ul", *[item.name for item in refs]
    )

    class Report:
        living_mode = MODE_INCLUDE_ALL

        @staticmethod
        def _crisp_dna_data():
            return {"by_handle": {handle: {} for handle in kits}}

        def _crisp_dna_living(self, handle):
            return (
                self.living_mode != MODE_INCLUDE_ALL
                and handle in living
            )

    class Person:
        handle = own_handle
        tags = ()

        @staticmethod
        def get_person_ref_list():
            return [
                AssociationRef("father", "Family correspondence", False),
                AssociationRef("kit", "Kit match", True),
                AssociationRef("stranger", "Untagged match", True),
            ]

    page.report = Report()
    page.person = Person()
    return page


def test_association_roster_keeps_correspondence_and_untagged_match(
    tmp_path,
):
    """An ordinary association and an untagged DNA row stay on the page."""
    page = association_page(tmp_path, {"kit"}, "me")
    markup = str(page._crisp_association_section())
    assert "Family correspondence" in markup
    assert "Untagged match" in markup
    assert "Kit match" not in markup


def test_association_roster_drops_every_match_of_a_kit_sharer(tmp_path):
    """The DNA card of a kit sharer alone states its matches."""
    page = association_page(tmp_path, {"kit", "me"}, "me")
    markup = str(page._crisp_association_section())
    assert "Family correspondence" in markup
    assert "Kit match" not in markup
    assert "Untagged match" not in markup


def test_association_roster_drops_dna_rows_of_a_living_sharer(tmp_path):
    """A living sharer without a pseudonym states no DNA association."""
    page = association_page(
        tmp_path, kits={"kit"}, own_handle="hanako", living={"hanako"}
    )
    page.report.living_mode = MODE_REPLACE_COMPLETE_NAME
    markup = str(page._crisp_association_section())
    assert "Family correspondence" in markup
    assert "Kit match" not in markup
    assert "Untagged match" not in markup


def test_association_roster_drops_dna_rows_of_a_living_target(tmp_path):
    """A DNA match of a living target states no ordinary association row."""
    page = association_page(
        tmp_path, kits={"kit"}, own_handle="me", living={"stranger"}
    )
    page.report.living_mode = MODE_REPLACE_COMPLETE_NAME
    markup = str(page._crisp_association_section())
    assert "Family correspondence" in markup
    assert "Kit match" not in markup
    assert "Untagged match" not in markup


def dna_section(*args, **kwargs):
    """Returns a section and its body with the body inside the section."""
    section = MiniHtml("section")
    body = MiniHtml("div")
    section += body
    return section, body


class DnaAttrType:
    """States the type name of one DNA attribute."""

    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name

    def xml_str(self):
        return self.name


class DnaAttr:
    """States one attribute of a kit sharer."""

    def __init__(self, name, value, private=False):
        self.type = DnaAttrType(name)
        self.value = value
        self.private = private

    def get_type(self):
        return self.type

    def get_value(self):
        return self.value


class DnaKitPerson(DnaPerson):
    """States a kit sharer with attributes."""

    def __init__(self, attrs, handle="alex"):
        super().__init__(handle)
        self.attrs = list(attrs)

    def get_attribute_list(self):
        return list(self.attrs)

    def get_change_time(self):
        return 0


def dna_report_page(tmp_path, options):
    """Returns a report renderer with the DNA provenance methods."""
    module = load_methods(
        tmp_path,
        CRISP_WEB,
        "CrispWebReport",
        {"_crisp_dna_note", "_crisp_dna_subject"},
    )
    page = module.Parts()
    page.options = options
    namespace = page._crisp_dna_note.__globals__
    namespace["_CRISP_DNA_NOTE_ATTR"] = "DNA Note"
    return page


def test_dna_note_skips_private_attributes_without_private_records(
    tmp_path,
):
    """A private DNA Note stays off a report that excludes private data."""
    page = dna_report_page(tmp_path, {"incl_private": False})
    person = DnaKitPerson(
        [
            DnaAttr("DNA Note", "Public provenance."),
            DnaAttr("DNA Note", "Private provenance.", private=True),
        ]
    )
    assert page._crisp_dna_note(person) == "Public provenance."
    candidate = {
        "person": person,
        "anonymous": False,
        "name": "Alexander",
        "sort_name": ("Alexander", ""),
    }
    subject = page._crisp_dna_subject("alex", candidate, [])
    assert subject["note"] == "Public provenance."


def test_dna_note_states_private_attributes_with_private_records(tmp_path):
    """A private DNA Note appears on a report that includes private data."""
    page = dna_report_page(tmp_path, {"incl_private": True})
    person = DnaKitPerson(
        [
            DnaAttr("DNA Note", "Public provenance."),
            DnaAttr("DNA Note", "Private provenance.", private=True),
        ]
    )
    assert page._crisp_dna_note(person) == (
        "Public provenance. Private provenance."
    )


def test_dna_note_stays_out_of_attributes_card(tmp_path):
    """The DNA attributes state no line in the general Attributes card."""
    page = base_page(tmp_path, {"_crisp_filter_attrs"})
    namespace = page._crisp_filter_attrs.__globals__
    namespace["_CRISP_DNA_NOTE_ATTR"] = "DNA Note"
    namespace["_CRISP_DNA_PSEUDONYM_ATTR"] = "DNA Pseudonym"
    namespace["_crisp_visible_attr"] = lambda attr: True
    attrs = [
        DnaAttr("DNA Note", "Tested with 23andMe only."),
        DnaAttr("DNA Pseudonym", "Kit A"),
        DnaAttr("Security Clearance", "Top Secret"),
    ]
    kept = page._crisp_filter_attrs(attrs)
    assert [attr.get_type().xml_str() for attr in kept] == [
        "Security Clearance"
    ]



def test_dna_directory_card_states_provenance_before_roster(tmp_path):
    """The directory card of a kit states its DNA Note above the roster."""
    page = load_methods(
        tmp_path,
        CRISP_DIRECTORIES,
        "CrispDnaListPage",
        {"_subject_section"},
    ).Parts()
    page._ = lambda text: text
    page._crisp_section = dna_section
    page.new_person_link = lambda *args, **kwargs: "Alexander"
    page._lifespan_capsule = lambda person: None
    page._crisp_dna_threshold_note = lambda *args: "Closest matches first"
    page._crisp_dna_sort_key = lambda match: 0
    page._crisp_dna_row = lambda match, include_notes=False: MiniHtml(
        "li", "row"
    )

    class Report:
        @staticmethod
        def _crisp_dna_data():
            return {"threshold": 40, "longest_threshold": 15}

    page.report = Report()
    subject = {
        "handle": "alex",
        "person": DnaPerson("alex"),
        "anonymous": False,
        "name": "Alexander",
        "note": "Tested with 23andMe only.",
        "matches": [{"handle": "match"}],
    }
    markup = str(page._subject_section(subject))
    note = '<div class="crisp-meta-note">Tested with 23andMe only.</div>'
    assert note in markup
    assert markup.index(note) < markup.index("crisp-dna-roster")


def test_dna_person_card_states_provenance_after_directory_line(tmp_path):
    """The DNA card of a kit states its note after the directory line."""
    page = person_page(tmp_path, {"_dna_subject_card"})

    class Report:
        options = {}

    page.report = Report()
    page._crisp_section = dna_section
    page._dna_directory_line = lambda subject: MiniHtml(
        "div", "directory", class_="crisp-meta-note"
    )
    page._crisp_dna_sort_key = lambda match: 0
    page._crisp_dna_row = lambda match, uplink=True: MiniHtml("li", "row")
    subject = {
        "matches": [{"handle": "match"}],
        "note": "Tested with 23andMe and AncestryDNA.",
    }
    markup = str(page._dna_subject_card(subject))
    note = (
        '<div class="crisp-meta-note">'
        "Tested with 23andMe and AncestryDNA.</div>"
    )
    assert note in markup
    assert markup.index("directory") < markup.index(note)
    assert markup.index(note) < markup.index("crisp-dna-roster")


def test_dna_person_card_places_provenance_before_roster_without_line(
    tmp_path,
):
    """A kit with no directory line states its note before the roster."""
    page = person_page(tmp_path, {"_dna_subject_card"})

    class Report:
        options = {}

    page.report = Report()
    page._crisp_section = dna_section
    page._dna_directory_line = lambda subject: None
    page._crisp_dna_sort_key = lambda match: 0
    page._crisp_dna_row = lambda match, uplink=True: MiniHtml("li", "row")
    subject = {
        "matches": [{"handle": "match"}],
        "note": "Tested with 23andMe only.",
    }
    markup = str(page._dna_subject_card(subject))
    note = '<div class="crisp-meta-note">Tested with 23andMe only.</div>'
    assert note in markup
    assert markup.index(note) < markup.index("crisp-dna-roster")


class LivingName:
    """States the given name and surname of one name record."""

    def __init__(self, first, surname):
        self.first = first
        self.surname = surname

    def get_first_name(self):
        return self.first

    def get_primary_surname(self):
        if self.surname is None:
            return None
        return LivingSurname(self.surname)


class LivingSurname:
    """States the surname value of one name record."""

    def __init__(self, surname):
        self.surname = surname

    def get_surname(self):
        return self.surname


LIVING_HELPERS = {
    "_crisp_private_tokens",
    "_crisp_living_display_name",
    "_crisp_living_surname",
}


def living_parts(folder, preferences):
    """Returns the living label helpers with a stand-in configuration."""
    source = CRISP_BASE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    blocks = []
    for node in tree.body:
        if (
            isinstance(node, ast.FunctionDef)
            and node.name in LIVING_HELPERS
        ):
            segment = ast.get_source_segment(source, node)
            blocks.append(textwrap.dedent(segment))
    target = folder / "parts_living.py"
    target.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    spec = importlib.util.spec_from_file_location(target.stem, target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    class Config:
        def get(self, key):
            return preferences.get(key, "")

    class LivingProxyDb:
        MODE_INCLUDE_ALL = 99
        MODE_REPLACE_COMPLETE_NAME = 3
        MODE_INCLUDE_LAST_NAME_ONLY = 2

    class Translation:
        @staticmethod
        def gettext(text):
            return text

    class Locale:
        translation = Translation()

    module.config = Config()
    module.LivingProxyDb = LivingProxyDb
    module.glocale = Locale()
    return module


def identity_translator(text):
    """Returns the message without translation."""
    return text


def living_translator(text):
    """Translates the Living label into the German of the catalog."""
    return "Lebend" if text == "Living" else text


def test_living_display_name_replaces_complete_name(tmp_path):
    """A redacted given and surname state the translated Living label."""
    module = living_parts(
        tmp_path,
        {
            "preferences.private-given-text": "[Living]",
            "preferences.private-surname-text": "[Living]",
        },
    )
    name = LivingName("[Living]", "[Living]")
    options = {"living_people": 3}
    assert module._crisp_living_display_name(
        name, options, identity_translator
    ) == "Living"
    assert module._crisp_living_display_name(
        name, options, living_translator
    ) == "Lebend"


def test_living_display_name_reads_custom_placeholder(tmp_path):
    """A custom private placeholder resolves to the Living label."""
    module = living_parts(
        tmp_path,
        {
            "preferences.private-given-text": "Private",
            "preferences.private-surname-text": "Private",
        },
    )
    name = LivingName("Private", "Private")
    options = {"living_people": 3}
    assert module._crisp_living_display_name(
        name, options, identity_translator
    ) == "Living"


def test_living_display_name_keeps_last_name(tmp_path):
    """The last-name mode states the label ahead of the kept surname."""
    module = living_parts(
        tmp_path,
        {"preferences.private-given-text": "[Living]"},
    )
    name = LivingName("[Living]", "Müller")
    options = {"living_people": 2}
    assert module._crisp_living_display_name(
        name, options, identity_translator
    ) == "Living Müller"


def test_living_display_name_ignores_include_all(tmp_path):
    """A report that includes every record states no Living label."""
    module = living_parts(
        tmp_path,
        {
            "preferences.private-given-text": "[Living]",
            "preferences.private-surname-text": "[Living]",
        },
    )
    name = LivingName("[Living]", "[Living]")
    options = {"living_people": 99}
    assert module._crisp_living_display_name(
        name, options, identity_translator
    ) is None


def test_living_display_name_ignores_deceased_person(tmp_path):
    """A record that carries no private placeholder states no label."""
    module = living_parts(
        tmp_path,
        {
            "preferences.private-given-text": "[Living]",
            "preferences.private-surname-text": "[Living]",
        },
    )
    name = LivingName("John", "Doe")
    options = {"living_people": 3}
    assert module._crisp_living_display_name(
        name, options, identity_translator
    ) is None


def test_living_surname_only_in_complete_replace_mode(tmp_path):
    """The Living surname label applies only to the complete replace mode."""
    module = living_parts(
        tmp_path,
        {"preferences.private-surname-text": "[Living]"},
    )
    assert module._crisp_living_surname(
        "[Living]", {"living_people": 3}, identity_translator
    ) == "Living"
    assert module._crisp_living_surname(
        "[Living]", {"living_people": 2}, identity_translator
    ) is None
    assert module._crisp_living_surname(
        "Müller", {"living_people": 3}, identity_translator
    ) is None


def test_parent_first_name_states_living_label(tmp_path):
    """A redacted parent states the translated Living label."""
    helpers = living_parts(
        tmp_path,
        {
            "preferences.private-given-text": "[Living]",
            "preferences.private-surname-text": "[Living]",
        },
    )
    page = base_page(tmp_path, {"_parent_first_name"})
    namespace = page._parent_first_name.__globals__
    namespace["_crisp_living_display_name"] = (
        helpers._crisp_living_display_name
    )
    page._ = living_translator
    page.report = SimpleNamespace(
        options={"living_people": MODE_REPLACE_COMPLETE_NAME}
    )
    redacted = SimpleNamespace(
        get_primary_name=lambda: LivingName("[Living]", "[Living]")
    )
    named = SimpleNamespace(
        get_primary_name=lambda: LivingName("John", "Doe")
    )
    page.r_db = RosterDatabase({"dad": redacted, "mom": named})
    assert page._parent_first_name("dad") == "Lebend"
    assert page._parent_first_name("mom") == "John"
    assert page._parent_first_name("") == ""
    assert page._parent_first_name("absent") == ""


def test_home_description_skips_redacted_surname(tmp_path):
    """The landing description never names a redacted surname token."""
    helpers = living_parts(
        tmp_path,
        {"preferences.private-surname-text": "[Living]"},
    )
    module = load_methods(
        tmp_path,
        CRISP_BASE,
        "CrispBasePage",
        {
            "_crisp_home_description",
            "_crisp_plain_text",
            "_crisp_site_name",
        },
    )
    module.re = re
    module._CRISP_DESCRIPTION_SURNAMES = 3
    module._crisp_surname_absent = lambda name: not name.strip()
    module._crisp_living_surname = helpers._crisp_living_surname
    module.get_surnames_list = lambda db: [
        ("[Living]", 5, []),
        ("Müller", 4, []),
        ("Doe", 3, []),
    ]
    page = module.Parts()
    page._ = living_translator
    page.r_db = object()
    page.title_str = "Archive"
    page.report = SimpleNamespace(
        options={"living_people": MODE_REPLACE_COMPLETE_NAME},
        title="Archive",
    )
    description = page._crisp_home_description()
    assert "Müller" in description
    assert "Doe" in description
    assert "[Living]" not in description


def test_language_redirect_script_states_no_type_attribute():
    """The root redirect script omits the legacy type attribute."""
    source = CRISP_PAGES.read_text(encoding="utf-8")
    assert 'type="text/javascript"' not in source
    assert "_CRISP_LANG_REDIRECT" in source
