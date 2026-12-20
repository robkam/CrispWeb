"""
Tests for the escaping and path handling of the CrispWeb add-on.

The module loads the script serializer, the marker list of a family map
page, and the archive member helper without the Gramps runtime, so a
payload that states markup reaches the generated script as document
text and a member name reaches the archive as a relative path.
"""

import ast
import importlib.util
import json
import os
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ADDON = Path(__file__).resolve().parents[1] / "addon"
CRISP_BASE = ADDON / "crisp_base.py"
CRISP_PERSON = ADDON / "crisp_person.py"
CRISP_WEB = ADDON / "CrispWeb.py"


def read_source(path):
    """Returns the UTF-8 text of a source file."""
    return path.read_text(encoding="utf-8")


def module_parts(folder, path, names):
    """
    Imports the requested module level functions of one source file from
    a temporary module, so a check reaches a helper without the Gramps
    runtime that the add-on imports.
    """
    source = read_source(path)
    tree = ast.parse(source)
    blocks = ["import json", "import os"]
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            segment = ast.get_source_segment(source, node)
            blocks.append(textwrap.dedent(segment))
    target = folder / ("parts_%s.py" % path.stem)
    target.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    spec = importlib.util.spec_from_file_location(target.stem, target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def class_parts(folder, path, class_name, names):
    """
    Imports the requested methods of one class of a source file inside a
    stand-in class, so a check reaches a page method without the Gramps
    runtime that the add-on imports.
    """
    source = read_source(path)
    tree = ast.parse(source)
    body = ["    pass"]
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name != class_name:
            continue
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name in names:
                segment = ast.get_source_segment(source, item)
                block = textwrap.indent(textwrap.dedent(segment), "    ")
                body.append(block)
    target = folder / ("class_%s.py" % class_name)
    target.write_text(
        "class Parts:\n" + "\n".join(body) + "\n", encoding="utf-8"
    )
    spec = importlib.util.spec_from_file_location(target.stem, target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def html_escape(text):
    """Returns the document text of a value without its markup."""
    return escape(str(text), {'"': "&quot;"})


def base_parts(folder):
    """Returns the script serializer of the page base."""
    return module_parts(folder, CRISP_BASE, {"_crisp_json_for_script"})


def person_parts(folder):
    """Returns the marker list helper of the person pages."""
    module = class_parts(
        folder, CRISP_PERSON, "CrispPersonPages", {"_create_family_tracelife"}
    )
    module._crisp_json_for_script = base_parts(folder)._crisp_json_for_script
    module.html_escape = html_escape
    return module


def web_parts(folder):
    """Returns the archive member helper of the report."""
    return module_parts(folder, CRISP_WEB, {"_crisp_archive_member"})


MARKER_FILE = "images/gramps-geo-mainmap.png"


def map_script_parts(folder):
    """
    Returns the OpenLayers script builder of the page base, so a check
    reaches the overlay handlers of a map without the Gramps runtime.
    """
    module = class_parts(
        folder, CRISP_BASE, "CrispBasePage", {"_crisp_ol_map_script"}
    )
    module._crisp_json_for_script = (
        base_parts(folder)._crisp_json_for_script
    )
    return module


def report_parts(folder):
    """
    Returns the asset copy step of the report inside a stand-in class,
    with the stylesheet table and the graphics of the legacy report
    stated as plain values.
    """
    module = class_parts(
        folder, CRISP_WEB, "CrispWebReport", {"copy_narrated_files"}
    )
    module.os = os
    module.CSS = {
        "favicon2": {"filename": "favicon.ico"},
        "All Images": {"images": ["images/blank.gif", "images/doc.png"]},
        "Copyright": {"filename": "images/cc-by.png"},
        "marker": {"filename": MARKER_FILE},
    }
    module._CC = ("",)
    module.CRISP_JS_CONTENT = "/* crisp */"
    module.CRISP_JS_NAME = "crisp.js"
    module.CRISP_JS_FOLDER = "js"
    module._CRISP_PALETTES = {"slate": {}}
    module._crisp_media_icon_svg = lambda kind, palette=None: "<svg/>"
    return module


class FakeReport:
    """States the options of a report without the Gramps runtime."""

    def __init__(self, options):
        self.options = options


def copied_assets(module, maps):
    """
    Returns every asset that the copy step of a page states, as the
    source, the file name, and the folder of the copy.
    """
    page = module.Parts()
    page.options = {}
    page.copyright = 0
    page.placemappages = maps
    page.familymappages = False
    page.inc_heatmaps = False
    page._crisp_site_banner = None
    page._crisp_site_badge = None
    copied = []

    def copy_file(source, fname, folder, relative=False):
        copied.append((source, fname, folder))

    def copy_text(text, fname, folder, relative=False):
        copied.append((None, fname, folder))

    page.copy_file = copy_file
    page._crisp_copy_text = copy_text
    page.copy_narrated_files()
    return copied


def test_map_script_reveals_the_tooltip_and_popup(tmp_path):
    """An overlay of a map page states its display as it opens."""
    module = map_script_parts(tmp_path)
    page = module.Parts()
    page.report = FakeReport({"mapservice": "OpenStreetMap"})
    page._crisp_has_hist_layer = lambda: False
    script = page._crisp_ol_map_script(
        "marker", "[]", 10.75, 59.91, 10, "images/marker.png"
    )
    assert "tip.style.display = 'block';" in script
    assert "tip.style.display = 'none';" in script
    assert "element.style.display = 'block';" in script
    assert "element.style.display = 'none';" in script
    assert "autoPanAnimation: { duration: 0 }," in script
    assert "duration: 500" not in script
    assert "autoPan: false," in script
    assert "autoPan: true," not in script
    assert "if (!data || !data.trim()) {" in script


def test_map_marker_copies_to_marker_png(tmp_path):
    """A map page states its pin at the file that the canvas links."""
    module = report_parts(tmp_path)
    copied = copied_assets(module, True)
    targets = [
        (entry[1], entry[2]) for entry in copied if entry[0] == MARKER_FILE
    ]
    assert targets == [("marker.png", "images")]


def test_site_without_a_map_copies_no_marker(tmp_path):
    """A site that states no map copies no pin."""
    module = report_parts(tmp_path)
    copied = copied_assets(module, False)
    assert MARKER_FILE not in [entry[0] for entry in copied]


def test_script_serializer_escapes_markup_and_round_trips(tmp_path):
    """A payload that states markup never closes the script element."""
    base = base_parts(tmp_path)
    payload = '</script><script>alert("x")</script> & \u2028 \u2029'
    encoded = base._crisp_json_for_script(payload)
    assert "<" not in encoded
    assert ">" not in encoded
    assert "&" not in encoded
    assert "\u2028" not in encoded
    assert "\u2029" not in encoded
    assert "\\u003c/script\\u003e" in encoded
    assert "\\u0026" in encoded
    assert json.loads(encoded) == payload


def test_script_serializer_escapes_nested_values(tmp_path):
    """A payload of lists and mappings reaches the script escaped."""
    base = base_parts(tmp_path)
    payload = {"name": "<b>Oslo</b>", "rows": ["</script>"]}
    encoded = base._crisp_json_for_script(payload)
    assert "<" not in encoded
    assert json.loads(encoded) == payload


def test_family_map_marker_states_title_as_document_text(tmp_path):
    """A place title of a family map never renders the record markup."""
    module = person_parts(tmp_path)
    page = module.Parts()
    page.mapservice = "OpenStreetMap"
    page.googleopts = ""
    tracelife = module.Parts._create_family_tracelife(
        page, "[", "<b>Oslo</b>", "59.91", "10.75", 1, "''"
    )
    assert "<b>" not in tracelife
    assert "\\u0026lt;b\\u0026gt;Oslo\\u0026lt;/b\\u0026gt;" in tracelife


def test_family_map_marker_escapes_google_title(tmp_path):
    """A place title reaches the Google marker list escaped."""
    module = person_parts(tmp_path)
    page = module.Parts()
    page.mapservice = "Google"
    page.googleopts = "Markers"
    tracelife = module.Parts._create_family_tracelife(
        page, "[", "<i>Bergen</i>", "60.39", "5.32", 2, "''"
    )
    assert "<i>" not in tracelife
    assert "\\u0026lt;i\\u0026gt;Bergen\\u0026lt;/i\\u0026gt;" in tracelife


def test_archive_member_states_a_relative_path(tmp_path):
    """A member name normalizes to a relative archive path."""
    web = web_parts(tmp_path)
    member = web._crisp_archive_member
    assert member("images\\handle\\handle.png") == "images/handle/handle.png"
    assert member("css/crisp.css") == "css/crisp.css"
    assert member("../../etc/passwd") == "etc/passwd"
    assert member("/var/www/index.html") == "var/www/index.html"
    assert member("C:\\temp\\index.html") == "temp/index.html"
    assert member("") == ""
    assert member(None) == ""
