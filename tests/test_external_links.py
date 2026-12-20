"""
Tests for the external link behaviour of the CrispWeb add-on.

The module loads the external link helpers of the page base without the
Gramps runtime, so each address kind reaches the attribute helper under
both states of the report option, and the markup walk states the
attributes that a footer note and a styled note receive.
"""

import ast
import importlib.util
import textwrap
from pathlib import Path

ADDON = Path(__file__).resolve().parents[1] / "addon"
CRISP_BASE = ADDON / "crisp_base.py"

HELPER_NAMES = {
    "_crisp_is_external_http_url",
    "_crisp_external_anchor_tags",
    "_crisp_apply_ext_links_to_tree",
}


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
    blocks = ["import re"]
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            segment = ast.get_source_segment(source, node)
            blocks.append(textwrap.dedent(segment))
        elif isinstance(node, ast.Assign):
            segment = ast.get_source_segment(source, node)
            if "_CRISP_EXTERNAL_ANCHOR" in segment:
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


def loaded_parts(folder):
    """
    Returns the external link functions of the page base and the method
    that states the attributes of one link.
    """
    module = module_parts(folder, CRISP_BASE, HELPER_NAMES)
    methods = class_parts(
        folder, CRISP_BASE, "CrispBasePage", {"_crisp_ext_link_attrs"}
    )
    methods._crisp_is_external_http_url = module._crisp_is_external_http_url
    return module, methods


class StandInReport:
    """A report that states the external link option and nothing else."""

    def __init__(self, new_tab):
        self.options = {"ext_links_new_tab": new_tab}


class StandInPage:
    """A page that states the report of the generation pass."""

    def __init__(self, new_tab):
        self.report = StandInReport(new_tab)


class FakeHtml(list):
    """A minimal Html node that states its opening tag first."""

    def __init__(self, tag):
        list.__init__(self, [tag])


def bound_page(methods, new_tab):
    """Returns a stand-in page that states the attribute helper."""
    page = StandInPage(new_tab)
    page.link_attrs = methods.Parts._crisp_ext_link_attrs.__get__(
        page, StandInPage
    )
    return page


def test_helper_recognizes_web_addresses(tmp_path):
    """An http or https address is external in either letter case."""
    module, dummy_methods = loaded_parts(tmp_path)
    helper = module._crisp_is_external_http_url
    assert helper("http://example.org")
    assert helper("https://example.org/a.html")
    assert helper("  HTTPS://example.org")
    assert not helper("mailto:someone@example.org")
    assert not helper("ftp://example.org/file")
    assert not helper("images/photo.jpg")
    assert not helper("#sref1")
    assert not helper(None)
    assert not helper(12)


def test_attributes_open_a_new_tab_when_enabled(tmp_path):
    """An external address states a tab and a referrer policy when asked."""
    dummy_module, methods = loaded_parts(tmp_path)
    page = bound_page(methods, True)
    expected = {"target": "_blank", "rel": "noopener noreferrer"}
    assert page.link_attrs("http://example.org") == expected
    assert page.link_attrs("https://example.org/a.html") == expected


def test_attributes_keep_local_addresses_in_the_tab(tmp_path):
    """A mail, file transfer, or relative address states no attribute."""
    dummy_module, methods = loaded_parts(tmp_path)
    page = bound_page(methods, True)
    assert page.link_attrs("mailto:someone@example.org") == {}
    assert page.link_attrs("ftp://example.org/file") == {}
    assert page.link_attrs("images/photo.jpg") == {}
    assert page.link_attrs("#sref1") == {}


def test_attributes_state_nothing_when_the_option_is_off(tmp_path):
    """A site that keeps the current tab states no attribute."""
    dummy_module, methods = loaded_parts(tmp_path)
    page = bound_page(methods, False)
    assert page.link_attrs("http://example.org") == {}
    assert page.link_attrs("https://example.org/a.html") == {}
    assert page.link_attrs("mailto:someone@example.org") == {}
    assert page.link_attrs("ftp://example.org/file") == {}
    assert page.link_attrs("images/photo.jpg") == {}


def test_anchor_markup_states_the_attributes(tmp_path):
    """A raw anchor of a note reaches the page with a tab and a policy."""
    module, dummy_methods = loaded_parts(tmp_path)
    markup = module._crisp_external_anchor_tags(
        '<a href="https://example.org/a.html">a page</a>'
    )
    assert markup == (
        '<a href="https://example.org/a.html" target="_blank"'
        ' rel="noopener noreferrer">a page</a>'
    )


def test_anchor_markup_keeps_local_addresses(tmp_path):
    """An anchor that states a local address keeps its tag alone."""
    module, dummy_methods = loaded_parts(tmp_path)
    tag = '<a href="mailto:someone@example.org">write</a>'
    assert module._crisp_external_anchor_tags(tag) == tag
    local = '<a href="images/photo.jpg">photo</a>'
    assert module._crisp_external_anchor_tags(local) == local


def test_anchor_markup_keeps_a_stated_target(tmp_path):
    """An anchor that states its own tab and policy keeps both."""
    module, dummy_methods = loaded_parts(tmp_path)
    tag = (
        '<a href="http://example.org" target="_self" rel="nofollow">'
        "a page</a>"
    )
    assert module._crisp_external_anchor_tags(tag) == tag


def test_tree_walk_marks_every_external_anchor(tmp_path):
    """A nested tree states the attributes on each external anchor."""
    module, dummy_methods = loaded_parts(tmp_path)
    module.Html = FakeHtml
    inner = FakeHtml('<a href="http://example.org">a page</a>')
    outer = FakeHtml("<div>")
    outer.append(inner)
    outer.append('<a href="images/photo.jpg">photo</a>')
    result = module._crisp_apply_ext_links_to_tree(outer)
    assert result is outer
    assert 'target="_blank"' in inner[0]
    assert 'rel="noopener noreferrer"' in inner[0]
    assert outer[2] == '<a href="images/photo.jpg">photo</a>'
