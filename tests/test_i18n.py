"""
Tests for the internationalization of the CrispWeb add-on.

The module verifies that every page module binds the add-on translator
with a fallback to the translator of the locale, that no translation
call builds its message at run time, that the message template states
every static source string, and that every source line fits the
seventy-nine column limit.
"""

import ast
import importlib.util
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "addon"
POT = ADDON / "po" / "template.pot"
PO_DIR = ADDON / "po"

TRANSLATORS = {"_", "_n", "N_"}
PAGE_FILES = sorted(
    path
    for path in ADDON.glob("*.py")
    if path.name != "CrispWeb.gpr.py"
)


def read_source(path):
    """Returns the UTF-8 text of a source file."""
    return path.read_text(encoding="utf-8")


def call_name(node):
    """
    Returns the translator name of a call, or None when the call states
    no message that the catalog resolves.
    """
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if isinstance(func, ast.Name) and func.id in TRANSLATORS:
        return func.id
    if isinstance(func, ast.Attribute) and func.attr in {"_", "_n"}:
        value = func.value
        if isinstance(value, ast.Name) and value.id == "self":
            return func.attr
    return None


def is_translation_call(node):
    """Returns True when a call resolves a message from the catalog."""
    return call_name(node) is not None


def message_literals(tree):
    """
    Returns the literal source strings of the translation calls. A
    single message call states its identifier as the first argument, a
    plural call states its singular and plural identifiers as the first
    two arguments, and a context argument states no identifier.
    """
    literals = set()
    for node in ast.walk(tree):
        name = call_name(node)
        if name is None:
            continue
        count = 2 if name == "_n" else 1
        for arg in node.args[:count]:
            if isinstance(arg, ast.Constant) and isinstance(
                arg.value, str
            ):
                literals.add(arg.value)
    return literals


def holds_joined_str(node):
    """Returns True when a node holds an f-string anywhere."""
    return any(
        isinstance(child, ast.JoinedStr) for child in ast.walk(node)
    )


def parse_pot(text):
    """Returns the message identifiers that a template states."""
    entries = set()
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        singular = line.startswith("msgid ")
        plural = line.startswith("msgid_plural ")
        if not singular and not plural:
            index += 1
            continue
        marker = "msgid_plural " if plural else "msgid "
        value = ast.literal_eval(line[len(marker):])
        index += 1
        while index < len(lines) and lines[index].strip().startswith('"'):
            value += ast.literal_eval(lines[index].strip())
            index += 1
        entries.add(value)
    return entries


def test_gpr_supplies_no_translator():
    """The plugin registration file binds no translator of its own."""
    tree = ast.parse(read_source(ADDON / "CrispWeb.gpr.py"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                assert alias.name != "glocale"
        if isinstance(node, ast.Assign):
            for target in node.targets:
                assert not (
                    isinstance(target, ast.Name) and target.id == "_"
                )


def test_every_page_binds_the_addon_translator():
    """Every page module binds the add-on translator with a fallback."""
    for path in PAGE_FILES:
        source = read_source(path)
        assert "get_addon_translator(__file__)" in source, path.name
        assert "ValueError" in source, path.name
        assert "_trans" in source, path.name
        assert "gettext" in source, path.name


def test_no_translation_call_builds_its_message():
    """No translation call joins an f-string or formats its result."""
    for path in ADDON.glob("*.py"):
        tree = ast.parse(read_source(path))
        for node in ast.walk(tree):
            if is_translation_call(node):
                for arg in node.args:
                    assert not holds_joined_str(arg), path.name
            if isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Attribute) and (
                    func.attr == "format"
                ):
                    for child in ast.walk(func.value):
                        assert not is_translation_call(
                            child
                        ), path.name


def test_template_states_every_source_message():
    """The message template states every static source string."""
    text = read_source(POT)
    assert text
    entries = parse_pot(text)
    missing = []
    for path in sorted(ADDON.glob("*.py")):
        tree = ast.parse(read_source(path))
        for literal in message_literals(tree):
            if literal not in entries:
                missing.append((path.name, literal))
    assert not missing, missing


def base_init_target(node):
    """
    Returns the name of the base class that a call initializes, or None
    when the call initializes no page base of the site.
    """
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if not isinstance(func, ast.Attribute) or func.attr != "__init__":
        return None
    owner = func.value
    if not isinstance(owner, ast.Name):
        return None
    if owner.id not in {"CrispBasePage", "BasePage"}:
        return None
    return owner.id


def test_every_page_constructor_binds_the_translator():
    """
    The helper of the page base is the only place that initializes the
    base class, so every page binds the add-on translator before its
    header is written.
    """
    for path in sorted(ADDON.glob("*.py")):
        tree = ast.parse(read_source(path))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            allowed = (
                path.name == "crisp_base.py" and node.name == "_crisp_init"
            )
            for child in ast.walk(node):
                target = base_init_target(child)
                assert target is None or allowed, (
                    path.name,
                    node.name,
                    target,
                )


def read_po_string(lines, index, value):
    """Returns the value of a catalog string and the next index."""
    text = ast.literal_eval(value)
    index += 1
    while index < len(lines) and lines[index].strip().startswith('"'):
        text += ast.literal_eval(lines[index].strip())
        index += 1
    return text, index


def parse_catalog(text):
    """
    Returns the entries of a catalog, each stating its message
    identifiers and its translations.
    """
    lines = text.splitlines()
    entries = []
    entry = None
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line or line.startswith("#"):
            index += 1
            continue
        keyword = line.split(" ", 1)[0]
        if keyword == "msgctxt":
            dummy_context, index = read_po_string(
                lines, index, line[len("msgctxt "):]
            )
            continue
        if keyword == "msgid":
            entry = {"msgstr": []}
            entries.append(entry)
            entry["msgid"], index = read_po_string(
                lines, index, line[len("msgid "):]
            )
            continue
        if keyword == "msgid_plural":
            entry["plural"], index = read_po_string(
                lines, index, line[len("msgid_plural "):]
            )
            continue
        if keyword.startswith("msgstr"):
            value, index = read_po_string(
                lines, index, line[len(keyword) + 1:]
            )
            entry["msgstr"].append(value)
            continue
        index += 1
    return entries


def test_every_catalog_is_complete():
    """
    Every catalog is valid UTF-8, states no fuzzy entry, leaves no
    translation empty, and keeps the brace placeholders of its message.
    """
    for path in sorted(PO_DIR.glob("*.po")):
        text = path.read_text(encoding="utf-8")
        assert "#, fuzzy" not in text, path.name
        for entry in parse_catalog(text):
            if entry["msgid"] == "":
                continue
            assert entry["msgstr"], (path.name, entry["msgid"])
            for value in entry["msgstr"]:
                assert value, (path.name, entry["msgid"])
            if entry.get("plural"):
                assert len(entry["msgstr"]) == 2, (
                    path.name,
                    entry["msgid"],
                )
            sources = [entry["msgid"]]
            if entry.get("plural"):
                sources.append(entry["plural"])
            target = " ".join(entry["msgstr"])
            for placeholder in ("{count}", "{link}"):
                if any(placeholder in source for source in sources):
                    assert placeholder in target, (
                        path.name,
                        entry["msgid"],
                    )


def test_source_lines_fit_the_column_limit():
    """Every source line of the add-on and this module stays within 79."""
    paths = sorted(ADDON.glob("*.py")) + [Path(__file__)]
    for path in paths:
        for number, line in enumerate(read_source(path).splitlines(), 1):
            assert len(line) <= 79, (path.name, number, len(line))


CRISP_BASE = ADDON / "crisp_base.py"
CRISP_PAGES = ADDON / "crisp_pages.py"

TRANSPARENCY_PARTS = {
    "_CRISP_GIF_GCE",
    "_CRISP_PNG_SIGNATURE",
    "_CRISP_SVG_MIMES",
    "_crisp_gif_has_transparency",
    "_crisp_image_has_transparency",
    "_crisp_png_has_trns",
    "_crisp_webp_has_alpha",
}


def module_parts(folder, path, names):
    """
    Imports the requested module level functions and assignments of one
    source file from a temporary module, so a check reaches a helper
    without the Gramps runtime that the add-on imports.
    """
    source = read_source(path)
    tree = ast.parse(source)
    blocks = ["import json", "import os"]
    for node in tree.body:
        segment = None
        if isinstance(node, ast.FunctionDef) and node.name in names:
            segment = ast.get_source_segment(source, node)
        elif isinstance(node, ast.Assign):
            targets = {
                target.id
                for target in node.targets
                if isinstance(target, ast.Name)
            }
            if targets & names:
                segment = ast.get_source_segment(source, node)
        if segment:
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


def transparency_parts(folder):
    """Returns the transparency helpers of the page base."""
    return module_parts(folder, CRISP_BASE, TRANSPARENCY_PARTS)


def png_chunk(tag, data):
    """Returns one PNG chunk with the requested tag and data."""
    return len(data).to_bytes(4, "big") + tag + data + b"\x00\x00\x00\x00"


def png_bytes(color_type, extra=b""):
    """Returns a PNG file of one colour type, one pixel square."""
    body = b"\x00\x00\x00\x01" + b"\x00\x00\x00\x01"
    body += bytes([8, color_type, 0, 0, 0])
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", body)
        + extra
        + png_chunk(b"IDAT", b"")
    )


def webp_bytes(flags):
    """Returns a WebP file whose extended header states one byte."""
    data = bytes([flags, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    chunk = b"VP8X" + len(data).to_bytes(4, "little") + data
    return b"RIFF" + (4 + len(chunk)).to_bytes(4, "little") + b"WEBP" + chunk


def gif_bytes(packed):
    """Returns a GIF file whose graphic control extension states a byte."""
    return b"GIF89a" + b"\x00" * 6 + b"\x21\xf9\x04" + bytes([packed])


def test_transparency_reads_a_png_alpha_channel(tmp_path):
    """A PNG that states an alpha colour type states transparency."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "alpha.png"
    path.write_bytes(png_bytes(6))
    assert parts._crisp_image_has_transparency(str(path))


def test_transparency_reads_a_png_rgb_image(tmp_path):
    """A PNG without an alpha channel and without a palette states none."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "photo.png"
    path.write_bytes(png_bytes(2))
    assert not parts._crisp_image_has_transparency(str(path))


def test_transparency_reads_a_png_palette_colour(tmp_path):
    """An indexed PNG that states a transparent colour states one."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "palette.png"
    path.write_bytes(png_bytes(3, png_chunk(b"tRNS", b"\x00")))
    assert parts._crisp_image_has_transparency(str(path))


def test_transparency_reads_an_svg_file(tmp_path):
    """An SVG file always states transparency."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "art.svg"
    path.write_bytes(b"<svg xmlns='http://www.w3.org/2000/svg'/>")
    assert parts._crisp_image_has_transparency(str(path))
    assert parts._crisp_image_has_transparency(
        str(tmp_path / "absent.svg")
    )
    assert parts._crisp_image_has_transparency("", "image/svg+xml")


def test_transparency_reads_a_webp_alpha_flag(tmp_path):
    """A WebP extended header that sets the alpha flag states one."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "art.webp"
    path.write_bytes(webp_bytes(0x10))
    assert parts._crisp_image_has_transparency(str(path))
    path.write_bytes(webp_bytes(0x00))
    assert not parts._crisp_image_has_transparency(str(path))


def test_transparency_reads_a_gif_transparent_flag(tmp_path):
    """A GIF control extension that sets transparency states it."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "art.gif"
    path.write_bytes(gif_bytes(0x01))
    assert parts._crisp_image_has_transparency(str(path))
    path.write_bytes(gif_bytes(0x00))
    assert not parts._crisp_image_has_transparency(str(path))


def test_transparency_ignores_a_jpeg_file(tmp_path):
    """A JPEG file states no transparency."""
    parts = transparency_parts(tmp_path)
    path = tmp_path / "photo.jpg"
    path.write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01")
    assert not parts._crisp_image_has_transparency(str(path))
    assert not parts._crisp_image_has_transparency(
        str(tmp_path / "gone.jpg")
    )


def asset_url_page(folder):
    """Returns the asset address helper bound to a stand-in page."""
    module = class_parts(
        folder,
        CRISP_BASE,
        "CrispBasePage",
        {"_crisp_root_asset_url"},
    )

    class Page:
        """A stand-in page stating the language and the prefix state."""

        the_lang = "de"
        usecms = False

    Page.asset_url = module.Parts._crisp_root_asset_url
    return Page


def test_root_asset_url_states_one_folder_level(tmp_path):
    """A page of a language folder states the root above its folder."""
    page = asset_url_page(tmp_path)()
    assert page.asset_url("images/icon.svg") == "../images/icon.svg"
    assert page.asset_url("images/icon.svg", uplink=True) == "images/icon.svg"
    assert page.asset_url("https://example.org/a.svg") == (
        "https://example.org/a.svg"
    )
    assert page.asset_url("/images/icon.svg") == "/images/icon.svg"
    assert page.asset_url("../images/icon.svg") == "../images/icon.svg"
    assert page.asset_url("") == ""


def test_root_asset_url_keeps_a_single_site(tmp_path):
    """A site without language folders and a managed prefix keep a path."""
    page = asset_url_page(tmp_path)()
    page.the_lang = None
    assert page.asset_url("images/icon.svg") == "images/icon.svg"
    page.the_lang = "de"
    page.usecms = True
    assert page.asset_url("images/icon.svg") == "images/icon.svg"


class FakeHtml:
    """A minimal Html node that records its tag, value, and attributes."""

    def __init__(self, tag, value=None, **kwargs):
        self.tag = tag
        self.value = value
        self.kwargs = kwargs
        self.children = []

    def __iadd__(self, other):
        self.children.append(other)
        return self


class FakeLocale:
    """A locale that names every language and translates nothing."""

    def __init__(self, mapping):
        self.mapping = mapping
        self.translation = self

    def get_language_dict(self):
        return self.mapping

    def sgettext(self, message):
        return message


class FakeReport:
    """A report that states its default locale and its locale switch."""

    default_lang = "de"

    def set_locale(self, code):
        return FakeLocale({"German": "de", "English": "en"})


def walk_html(node):
    """Returns every node of a stand-in Html tree in document order."""
    queue = [node]
    while queue:
        current = queue.pop(0)
        yield current
        if isinstance(current.value, FakeHtml):
            queue.append(current.value)
        queue.extend(current.children)


def roster_links(roster):
    """Returns the link targets of a stand-in Html tree."""
    return [
        node.kwargs["href"]
        for node in walk_html(roster)
        if node.kwargs.get("href")
    ]


def test_language_index_roster_states_every_folder(tmp_path):
    """The root index links each language folder by its exact code."""
    module = class_parts(
        tmp_path,
        CRISP_PAGES,
        "CrispIndexPage",
        {"_crisp_lang_roster"},
    )
    module.Html = FakeHtml
    module.html_escape = lambda text: text
    page = type("Page", (), {})()
    page.report = FakeReport()
    page.ext = ".html"
    page._ = lambda message: message
    roster = module.Parts._crisp_lang_roster(
        page, [("de", "Familie"), ("en", "Family")]
    )
    assert roster_links(roster) == ["./de/index.html", "./en/index.html"]


def test_language_redirect_states_exact_folder_names(tmp_path):
    """The redirect script states the folder codes alone."""
    base = module_parts(tmp_path, CRISP_BASE, {"_crisp_json_for_script"})
    pages = module_parts(tmp_path, CRISP_PAGES, {"_CRISP_LANG_REDIRECT"})
    folders = ["de", "en_GB"]
    script = pages._CRISP_LANG_REDIRECT % (
        base._crisp_json_for_script(folders),
        ".html",
    )
    assert 'var folders = ["de", "en_GB"];' in script
    assert "folders[j].toLowerCase() === tag" in script
    assert 'folders[k].toLowerCase().split("_")[0] === base' in script
    assert "found = folders[j];" in script
    assert "found = folders[k];" in script
    assert '"./" + found + "/index.html"' in script
