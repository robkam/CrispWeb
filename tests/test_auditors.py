"""
Tests for the CrispWeb source and output auditors.

The module loads the auditors from the tools directory and exercises
each check against small synthetic inputs written to a temporary
directory, so no test writes to the repository.
"""

import ast
import importlib.util
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def load(name):
    """Loads one tool module from the tools directory by name."""
    path = TOOLS / ("%s.py" % name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit_source = load("audit_source")
audit_output = load("audit_output")


def source_categories(folder, source):
    """Returns the categories that the source auditor reports."""
    path = folder / "sample.py"
    path.write_text(source, encoding="utf-8")
    return [
        finding[1] for finding in audit_source.audit_file(path)
    ]


def build_addon(folder):
    """States a flat add-on whose modules and stylesheet are clean."""
    for name in audit_source.REQUIRED_MODULES:
        (folder / name).write_text("PLUGIN = {}\n", encoding="utf-8")
    (folder / "crisp.css").write_text("body {}\n", encoding="utf-8")
    return folder


def test_source_audit_accepts_a_clean_module(tmp_path):
    """A module that states no violation reaches a clean result."""
    assert source_categories(tmp_path, "VALUE = 1\n") == []


def test_source_audit_reports_a_direct_patch(tmp_path):
    """An assignment to an upstream module is a defect."""
    categories = source_categories(
        tmp_path,
        "narrativeweb.PersonPages = CrispPersonPages\n",
    )
    assert categories == ["monkey-patch"]


def test_source_audit_reports_a_header_patch(tmp_path):
    """An assignment to a dispatch method is a defect."""
    categories = source_categories(
        tmp_path,
        "Html.write_header = writer\n",
    )
    assert categories == ["monkey-patch"]


def test_source_audit_reports_an_evasive_patch(tmp_path):
    """A setattr call on an upstream module is a defect."""
    categories = source_categories(
        tmp_path,
        'setattr(BasePage, "write_header", writer)\n',
    )
    assert categories == ["evasive-patch"]


def test_source_audit_reports_a_domain_mutation(tmp_path):
    """A setter call on a database record is a defect."""
    categories = source_categories(
        tmp_path,
        "person.set_media_list([])\n",
    )
    assert categories == ["domain-mutation"]


def test_source_audit_reports_unsafe_js_escaping(tmp_path):
    """A manual replace on a subscript payload is a defect."""
    categories = source_categories(
        tmp_path,
        'payload[0].replace("a", "b")\n',
    )
    assert categories == ["unsafe-js-escaping"]


def test_source_audit_reports_an_unreachable_helper(tmp_path):
    """A borrowed method that calls a foreign helper is a defect."""
    source = (
        "class Owner:\n"
        "    def card(self):\n"
        "        return self._helper()\n"
        "\n"
        "\n"
        "class Elsewhere:\n"
        "    def _helper(self):\n"
        "        return 1\n"
        "\n"
        "\n"
        "class Borrower:\n"
        "    card = Owner.card\n"
    )
    categories = source_categories(tmp_path, source)
    assert categories == ["unreachable-helper"]


def test_source_audit_reports_broken_syntax(tmp_path):
    """An unparseable module is a defect."""
    categories = source_categories(tmp_path, "def broken(:\n")
    assert categories == ["syntax-error"]


def test_source_audit_accepts_a_flat_addon(tmp_path):
    """A flat add-on with a stylesheet passes the audit."""
    root = build_addon(tmp_path)
    assert audit_source.main(["audit_source.py", str(root)]) == 0


def test_source_audit_reports_a_missing_module(tmp_path, capsys):
    """A required module that is absent fails the audit."""
    root = build_addon(tmp_path)
    (root / "crisp_base.py").unlink()
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "missing-module" in capsys.readouterr().out


def test_source_audit_reports_a_nested_package(tmp_path, capsys):
    """A package directory that breaks the flat layout fails."""
    root = build_addon(tmp_path)
    package = root / "nested"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "nested-package" in capsys.readouterr().out


def test_source_audit_reports_a_missing_stylesheet(tmp_path, capsys):
    """An add-on that states no stylesheet fails the audit."""
    root = build_addon(tmp_path)
    (root / "crisp.css").unlink()
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "missing-stylesheet" in capsys.readouterr().out


def test_source_audit_reports_an_empty_stylesheet(tmp_path, capsys):
    """An add-on whose stylesheet is blank fails the audit."""
    root = build_addon(tmp_path)
    (root / "crisp.css").write_text(" \n", encoding="utf-8")
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "empty-stylesheet" in capsys.readouterr().out


def test_source_audit_reports_an_unreadable_stylesheet(
    tmp_path, capsys
):
    """An add-on whose stylesheet is not UTF-8 text fails."""
    root = build_addon(tmp_path)
    (root / "crisp.css").write_bytes(b"\xff\xfe\x00")
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "unreadable-stylesheet" in capsys.readouterr().out


def test_source_audit_catches_a_module_syntax_error(
    tmp_path, capsys
):
    """A module that holds broken syntax fails the audit."""
    root = build_addon(tmp_path)
    (root / "crisp_pages.py").write_text(
        "def broken(:\n", encoding="utf-8"
    )
    assert audit_source.main(["audit_source.py", str(root)]) == 1
    assert "syntax-error" in capsys.readouterr().out


CHIP_CSS = (
    ".content .crisp-alpha-nav a {\n"
    "    border: 1px solid #cbd5e1;\n"
    "}\n"
    ".content .crisp-directory-tools a {\n"
    "    border: 1px solid #cbd5e1;\n"
    "}\n"
)

TRAIL_CSS = (
    ".content .crisp-breadcrumb {\n"
    "    user-select: none;\n"
    "}\n"
)

RAMP_TOKENS = (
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

LIGHT_RAMP = (
    "#f8fafc",
    "#ffffff",
    "#f1f5f9",
    "#e2e8f0",
    "#cbd5e1",
    "#94a3b8",
    "#0f172a",
    "#334155",
    "#475569",
    "#64748b",
)

DARK_RAMP = (
    "#0f172a",
    "#1e293b",
    "#334155",
    "#334155",
    "#475569",
    "#64748b",
    "#f8fafc",
    "#e2e8f0",
    "#cbd5e1",
    "#94a3b8",
)


def ramp_block(colours):
    """States the ten presentation tokens of one ramp."""
    return "".join(
        "        %s: %s;\n" % (token, colour)
        for token, colour in zip(RAMP_TOKENS, colours, strict=True)
    )


RAMP_CSS = (
    ":root {\n" + ramp_block(LIGHT_RAMP) + "}\n"
    "@media (prefers-color-scheme: dark) {\n"
    "    :root {\n" + ramp_block(DARK_RAMP) + "    }\n"
    "}\n"
    "@media print {\n"
    "    :root {\n" + ramp_block(LIGHT_RAMP) + "    }\n"
    "}\n"
)

FOCUS_CSS = (
    ":focus-visible {\n"
    "    outline: 2px solid #0f172a;\n"
    "    outline-offset: 2px;\n"
    "}\n"
    "#CrispMediaModal :focus-visible {\n"
    "    outline: 2px solid #f8fafc;\n"
    "    outline-offset: 2px;\n"
    "}\n"
)

STICKY_CSS = (
    '.content thead th,\n.content th[scope="col"] {\n'
    "    position: sticky;\n"
    "    top: 0;\n"
    "}\n"
    "html {\n"
    "    scroll-padding-top: 5rem;\n"
    "}\n"
    ".content section.crisp-section {\n"
    "    scroll-margin-top: 5rem;\n"
    "}\n"
    ".content [id] {\n"
    "    scroll-margin-top: 5rem;\n"
    "}\n"
)

ANCHOR_CSS = (
    ".content a {\n"
    "    margin: 0;\n"
    "    padding: 0;\n"
    "    border: 0;\n"
    "    background: transparent;\n"
    "    color: #0f172a;\n"
    "    text-decoration: underline;\n"
    "    text-decoration-color: #475569;\n"
    "    text-decoration-thickness: 1px;\n"
    "    text-underline-offset: 3px;\n"
    "}\n"
)

VALID_CSS = (
    RAMP_CSS
    + FOCUS_CSS
    + STICKY_CSS
    + ANCHOR_CSS
    + CHIP_CSS
    + TRAIL_CSS
)


def css_findings(css_text):
    """Returns the findings that the stylesheet audit reports."""
    findings = []
    shared = set()

    def add(category, line, message, shared_finding):
        """Appends one finding, keeping a shared defect once."""
        if shared_finding:
            key = (category, message)
            if key in shared:
                return
            shared.add(key)
        findings.append((category, line, message))

    audit_output.audit_styles(css_text, 1, add)
    return findings


def css_categories(css_text):
    """Returns the categories of the findings of one stylesheet."""
    return [finding[0] for finding in css_findings(css_text)]


def test_stylesheet_audit_accepts_the_site_sheet():
    """A sheet that states the chip and trail rules is clean."""
    assert css_categories(VALID_CSS) == []


def test_stylesheet_audit_reports_a_missing_chip_boundary():
    """A sheet that states no chip rule reports the boundary."""
    assert audit_output.CHIP in css_categories(TRAIL_CSS)


def test_stylesheet_audit_reports_a_missing_copy_exclusion():
    """A sheet that states no trail rule reports the exclusion."""
    assert audit_output.SELECTION in css_categories(CHIP_CSS)


def test_stylesheet_audit_reports_a_theme_colour():
    """A colour of a legacy theme is a defect."""
    css = VALID_CSS + ".content p {\n    color: #aa9977;\n}\n"
    assert audit_output.LEGACY in css_categories(css)


def test_stylesheet_audit_reports_an_unauthorized_token():
    """A colour outside the palette is a defect."""
    css = VALID_CSS + ".content p {\n    color: #123456;\n}\n"
    assert audit_output.TOKEN in css_categories(css)


def test_stylesheet_audit_reports_a_low_contrast_pair():
    """A text colour below the threshold is a defect."""
    css = VALID_CSS + ".content p {\n    color: #cbd5e1;\n}\n"
    assert audit_output.CONTRAST in css_categories(css)


def test_stylesheet_audit_reports_an_off_grid_value():
    """A spacing value off the four pixel grid is a defect."""
    css = VALID_CSS + ".content .crisp-card {\n    padding: 3px;\n}\n"
    assert audit_output.GRID in css_categories(css)


def test_stylesheet_audit_reports_a_negative_offset():
    """A negative spacing value is a defect."""
    css = VALID_CSS + (
        ".content .crisp-card {\n"
        "    margin-left: -4px;\n"
        "}\n"
    )
    assert audit_output.NEGATIVE in css_categories(css)


def test_stylesheet_audit_reports_a_section_indent():
    """A left padding inside a note is a defect."""
    css = VALID_CSS + (
        ".crisp-note .grampsstylednote {\n"
        "    padding-left: 12px;\n"
        "}\n"
    )
    assert audit_output.INDENT in css_categories(css)


def test_stylesheet_audit_reports_an_anchor_box():
    """A box on a generic content anchor is a defect."""
    css = VALID_CSS + ".content a {\n    padding: 4px;\n}\n"
    assert audit_output.ANCHOR in css_categories(css)


def test_stylesheet_audit_reports_a_split_record_line():
    """A flexible box on a record line is a defect."""
    css = VALID_CSS + (
        ".content .crisp-place-event-row {\n"
        "    display: flex;\n"
        "}\n"
    )
    assert audit_output.LINE in css_categories(css)


def test_stylesheet_audit_reports_a_shifting_state_rule():
    """A state rule that widens a boundary is a defect."""
    css = VALID_CSS + (
        ".content .crisp-alpha-nav a:hover {\n"
        "    border: 2px solid #cbd5e1;\n"
        "}\n"
    )
    assert audit_output.WOBBLE in css_categories(css)


PAGE_OPEN = (
    "<!DOCTYPE html>\n"
    '<html lang="en">\n'
    "<head>\n"
    "<title>Record</title>\n"
    '<meta name="description" content="Record summary.">\n'
    '<link rel="stylesheet" href="css/crisp.css">\n'
    "</head>\n"
    "<body>\n"
    '<a class="crisp-skip-link" href="#crisp-main">Skip to content</a>\n'
    "<header>\n"
    "<p>Family Tree</p>\n"
    "</header>\n"
    '<main id="crisp-main" tabindex="-1">\n'
    "<h1>Family Tree</h1>\n"
    "<h2>Record</h2>\n"
)

PAGE_CLOSE = (
    "</main>\n"
    "<footer>\n"
    "<p>Footer.</p>\n"
    "</footer>\n"
    "</body>\n"
    "</html>\n"
)


def write_page(folder, name, body):
    """Writes one generated page and returns its path."""
    path = folder / name
    path.write_text(PAGE_OPEN + body + PAGE_CLOSE, encoding="utf-8")
    return path


def page_findings(folder, name, body):
    """Returns the findings that the page audit reports."""
    path = write_page(folder, name, body)
    findings = []
    shared = set()
    audit_output.audit_page(str(folder), str(path), findings, shared)
    return findings


def page_categories(folder, name, body):
    """Returns the categories of the findings of one page."""
    return [finding[0] for finding in page_findings(folder, name, body)]


def test_page_audit_accepts_a_clean_page(tmp_path):
    """A page with the site sheet and a flat outline is clean."""
    assert page_categories(
        tmp_path, "index.html", "<p>Text.</p>\n"
    ) == []


def test_page_audit_reports_a_heading_gap(tmp_path):
    """An outline that skips a level is a defect."""
    categories = page_categories(
        tmp_path, "index.html", "<h4>Deep</h4>\n"
    )
    assert audit_output.HIERARCHY in categories


def test_page_audit_reports_a_broken_link(tmp_path):
    """An anchor whose target is absent is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<a href="missing.html">Missing</a>\n',
    )
    assert audit_output.LINK in categories


def test_page_audit_reports_a_legacy_section(tmp_path):
    """A subsection wrapper of the legacy markup is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<div class="subsection">Text.</div>\n',
    )
    assert audit_output.LEGACY_SECTION in categories


def test_page_audit_reports_a_column_list(tmp_path):
    """A column list of the legacy markup is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<ol class="Col1"><li>Row</li></ol>\n',
    )
    assert audit_output.COLUMN_LIST in categories


def test_page_audit_reports_a_legacy_table(tmp_path):
    """A record table of the legacy markup is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<table class="infolist"><tr><td>C</td></tr></table>\n',
    )
    assert audit_output.LEGACY_BLOCK in categories


def test_page_audit_reports_an_empty_summary(tmp_path):
    """A summary list that states no row is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<dl class="crisp-summary">\n</dl>\n',
    )
    assert audit_output.EMPTY_SUMMARY in categories


def test_page_audit_reports_a_legacy_sheet(tmp_path):
    """A link to a theme stylesheet is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<link rel="stylesheet" href="css/Mainz.css">\n',
    )
    assert audit_output.LEGACY_SHEET in categories


def test_page_audit_reports_an_inline_sheet(tmp_path):
    """A style block of the page is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        "<style>p { margin: 0; }</style>\n",
    )
    assert audit_output.INLINE_SHEET in categories


def test_page_audit_reports_an_unauthorized_token(tmp_path):
    """A colour outside the palette is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<p style="color: #123456">Text.</p>\n',
    )
    assert audit_output.TOKEN in categories


def test_page_audit_reports_a_theme_attribute(tmp_path):
    """A theme colour in a presentation attribute is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<table bgcolor="#aa9977"><tr><td>C</td></tr></table>\n',
    )
    assert audit_output.LEGACY in categories


def test_page_audit_reports_a_column_mismatch(tmp_path):
    """A table row of another width than its header is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        "<table>\n"
        "<thead><tr><th>A</th><th>B</th></tr></thead>\n"
        "<tbody><tr><td>C</td></tr></tbody>\n"
        "</table>\n",
    )
    assert audit_output.COLUMNS in categories


def test_page_audit_reports_a_tooltip(tmp_path):
    """A title attribute on an anchor is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<a href="#top" title="Top">Top</a>\n',
    )
    assert audit_output.TOOLTIP in categories


def test_page_audit_allows_iframe_title(tmp_path):
    """An embedded preview frame keeps its title."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<iframe title="PDF preview"></iframe>\n',
    )
    assert audit_output.TOOLTIP not in categories


def test_page_audit_reports_boilerplate(tmp_path):
    """A description paragraph of the legacy index is a defect."""
    categories = page_categories(
        tmp_path,
        "index.html",
        '<p id="description">Directory</p>\n',
    )
    assert audit_output.BOILERPLATE in categories


def test_page_audit_reports_an_encoding_artifact(tmp_path):
    """A replacement character in page text is a defect."""
    categories = page_categories(
        tmp_path, "index.html", "<p>\ufffd</p>\n"
    )
    assert audit_output.ENCODING in categories


def test_site_sheet_audit_reports_an_absent_sheet(tmp_path):
    """A site that states no sheet file reports the absence."""
    findings = []
    shared = set()
    present = audit_output.audit_site_sheet(
        str(tmp_path), findings, shared
    )
    assert present is False
    assert [finding[0] for finding in findings] == [
        audit_output.MISSING_SHEET
    ]


def test_site_sheet_audit_reads_the_site_sheet(tmp_path):
    """A sheet at the expected address passes the sheet pass."""
    folder = tmp_path / "css"
    folder.mkdir()
    (folder / "crisp.css").write_text(VALID_CSS, encoding="utf-8")
    findings = []
    shared = set()
    present = audit_output.audit_site_sheet(
        str(tmp_path), findings, shared
    )
    assert present is True
    assert findings == []


def build_site(folder, body):
    """States a generated site whose sheet and page are clean."""
    sheet = folder / "css"
    sheet.mkdir()
    (sheet / "crisp.css").write_text(VALID_CSS, encoding="utf-8")
    write_page(folder, "index.html", body)
    return folder


def test_site_audit_accepts_a_clean_site(tmp_path):
    """A site whose sheet and page are clean exits clean."""
    build_site(tmp_path, "<p>Text.</p>\n")
    assert audit_output.main(
        ["audit_output.py", str(tmp_path)]
    ) == 0


def test_site_audit_reports_a_legacy_block(tmp_path):
    """A page that carries a legacy table fails the site audit."""
    build_site(
        tmp_path,
        '<table class="infolist"><tr><td>C</td></tr></table>\n',
    )
    assert audit_output.main(
        ["audit_output.py", str(tmp_path)]
    ) == 1


TOOL_SOURCES = sorted(TOOLS.glob("*.py"))


def test_tools_state_no_line_beyond_the_limit():
    """Every Python source of the tools directory fits the limit."""
    offenders = [
        (path.name, number, len(line))
        for path in TOOL_SOURCES
        for number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), 1
        )
        if len(line) > 79
    ]
    assert offenders == []


def bound_names(node):
    """Returns the names that one binding node states as targets."""
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        targets = [node.target]
    elif isinstance(node, (ast.AsyncFor, ast.For)):
        targets = [node.target]
    elif isinstance(node, ast.comprehension):
        targets = [node.target]
    elif isinstance(node, ast.withitem) and node.optional_vars:
        targets = [node.optional_vars]
    else:
        return []
    return [
        child.id
        for target in targets
        for child in ast.walk(target)
        if isinstance(child, ast.Name)
    ]


def test_tools_bind_no_name_to_the_translation_marker():
    """No tools source binds the translation name as a target."""
    bound = []
    for path in TOOL_SOURCES:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            bound.extend(bound_names(node))
    assert "_" not in bound
