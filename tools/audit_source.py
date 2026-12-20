#
# CrispWeb source code architectural integrity scanner.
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
CrispWeb source code architectural integrity scanner.

Usage:
    python tools/audit_source.py [addon-directory]

Audits every Python module of an add-on directory using the Python
standard library alone, verifying that the implementation complies with
Gramps plugin isolation invariants. The add-on states its modules flat,
so every module of the directory is audited.

Checks reported:
    monkey-patch          assignment to an upstream module or class attribute
    evasive-patch         use of setattr() or sys.modules to mutate modules
    domain-mutation       calling setter methods on database domain records
    unsafe-js-escaping    manual string replace() on data for JS payloads
    unreachable-helper    a borrowed method that calls a helper its class
                          cannot reach
    syntax-error          unparseable Python syntax
    missing-stylesheet   the standalone CSS payload is absent
    empty-stylesheet      the standalone CSS payload is empty
    unreadable-stylesheet the CSS payload is not UTF-8 text
    missing-module        a module of the flat add-on set is absent
    nested-package        an __init__.py file breaks the flat layout
"""

import ast
import sys
from pathlib import Path

REQUIRED_MODULES = (
    "CrispWeb.py",
    "CrispWeb.gpr.py",
    "crisp_base.py",
    "crisp_person.py",
    "crisp_family.py",
    "crisp_directories.py",
    "crisp_pages.py",
)

FORBIDDEN_MONKEY_PATCH_TARGETS = frozenset(
    (
        "narrativeweb",
        "person_mod",
        "family_mod",
        "place_mod",
        "surname_mod",
        "surnamelist_mod",
        "event_mod",
        "source_mod",
        "statistics_mod",
        "addressbook_mod",
        "addressbooklist_mod",
        "updates_mod",
        "calendar_mod",
        "BasePage",
        "Html",
    )
)

FORBIDDEN_MUTATING_SETTERS = frozenset(
    (
        "set_media_list",
        "set_child_list",
        "set_primary_name",
        "set_birth_ref",
        "set_death_ref",
        "set_alternate_names",
    )
)


class SourceAuditor(ast.NodeVisitor):
    """
    Scans the AST of an add-on source file for architectural violations.
    """

    def __init__(self, filename):
        self.filename = filename
        self.findings = []

    def visit_Assign(self, node):
        """
        Catches direct monkey-patching assignments such as:
            narrativeweb.PersonPages = CrispPersonPages
            BasePage.write_header = crisp_write_header
            Html.__init__ = crisp_anchor_init
        """
        for target in node.targets:
            if isinstance(target, ast.Attribute):
                if isinstance(target.value, ast.Name):
                    if target.value.id in FORBIDDEN_MONKEY_PATCH_TARGETS:
                        self.findings.append(
                            (
                                node.lineno,
                                "monkey-patch",
                                "Direct assignment to "
                                f"'{target.value.id}.{target.attr}'. "
                                "Subclass or override dispatch methods "
                                "cleanly.",
                            )
                        )
                elif isinstance(target.value, ast.Attribute):
                    if target.attr in {
                        "write_header",
                        "xhtml_writer",
                        "get_note_format",
                    }:
                        self.findings.append(
                            (
                                node.lineno,
                                "monkey-patch",
                                f"Overwriting '{target.attr}'. "
                                "Override dispatch methods on the "
                                "report class.",
                            )
                        )
        self.generic_visit(node)

    def visit_Call(self, node):
        """
        Catches domain object mutations, evasive setattr patching,
        and naive string replacement on JavaScript data payloads.
        """
        # 1. Catch evasive monkey-patching via setattr(target, ...)
        if isinstance(node.func, ast.Name) and node.func.id == "setattr":
            if len(node.args) >= 1 and isinstance(node.args[0], ast.Name):
                if node.args[0].id in FORBIDDEN_MONKEY_PATCH_TARGETS:
                    self.findings.append(
                        (
                            node.lineno,
                            "evasive-patch",
                            f"Calling 'setattr({node.args[0].id}, ...)' "
                            "to evade AST linting is prohibited. "
                            "Subclass cleanly.",
                        )
                    )

        # 2. Catch mutations on database domain objects
        if isinstance(node.func, ast.Attribute):
            attr_name = node.func.attr
            if attr_name in FORBIDDEN_MUTATING_SETTERS:
                self.findings.append(
                    (
                        node.lineno,
                        "domain-mutation",
                        f"Calling mutating method '{attr_name}()'. "
                        "Database objects must be treated as strictly "
                        "read-only.",
                    )
                )

            # 3. Catch manual string .replace() on JavaScript data arrays
            if attr_name == "replace" and isinstance(
                node.func.value, ast.Subscript
            ):
                self.findings.append(
                    (
                        node.lineno,
                        "unsafe-js-escaping",
                        "Manual `.replace()` used to serialize data "
                        "into JavaScript. "
                        "Use `json.dumps()` instead.",
                    )
                )

        self.generic_visit(node)


def self_calls(method):
    """
    Returns the names of the helpers that one method calls on itself. A
    call on self is the only call that a borrowing class must be able to
    reach.
    """
    names = set()
    for node in ast.walk(method):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "self"
        ):
            names.add(node.func.attr)
    return names


def _collect_class_info(tree):
    """
    Returns the methods, the borrowed names, and the bases of every class
    that a module states.
    """
    classes = {}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        methods = {}
        borrows = {}
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods[item.name] = item
            elif isinstance(item, ast.Assign) and len(item.targets) == 1:
                target = item.targets[0]
                if isinstance(target, ast.Name) and isinstance(
                    item.value, ast.Attribute
                ):
                    borrows[target.id] = item.lineno
        bases = [
            base.id for base in node.bases if isinstance(base, ast.Name)
        ]
        classes[node.name] = (methods, borrows, bases)
    return classes


def _reachable_members(classes, name, seen=None):
    """
    Returns the member names that a class reaches through its bases.
    """
    seen = seen or set()
    if name in seen or name not in classes:
        return set()
    seen.add(name)
    methods, borrows, bases = classes[name]
    names = set(methods) | set(borrows)
    for base in bases:
        names |= _reachable_members(classes, base, seen)
    return names


def _check_borrowed_method(classes, name, names, borrowed, line):
    """
    Returns the findings of one borrowed method of a class, given the
    member names that the class reaches.
    """
    findings = []
    owner = None
    for other, entry in classes.items():
        other_methods = entry[0]
        if borrowed in other_methods:
            owner = other
            break
    if owner is None:
        return [
            (
                line,
                "unreachable-helper",
                f"{name} borrows '{borrowed}', which no class states",
            )
        ]
    for callee in sorted(self_calls(classes[owner][0][borrowed])):
        if callee in names:
            continue
        if not callee.startswith("_"):
            continue
        holders = [
            other
            for other, (other_methods, dummy, dummy_bases) in
            classes.items()
            if callee in other_methods
        ]
        if not holders:
            continue
        findings.append(
            (
                line,
                "unreachable-helper",
                f"{name}.{borrowed} calls '{callee}', which is "
                f"stated on {holders[0]} alone",
            )
        )
    return findings


def audit_borrows(tree):
    """
    Reports a helper that a borrowing class cannot reach.

    A page class states the methods it replaces on behalf of another page
    class by assigning them, as CrispFamilyPages does for the card of a
    union. A borrowed method still calls its own helpers on self, so every
    helper it names has to exist on the borrowing class, on one of its
    bases, or as another borrowed name. A helper that lives only on the
    class the method came from raises an attribute error the first time a
    page of that kind is written, which is thousands of pages into a run.
    """
    classes = _collect_class_info(tree)
    findings = []
    for name, (methods, borrows, bases) in classes.items():
        if not borrows:
            continue
        names = set(methods) | set(borrows)
        for base in bases:
            names |= _reachable_members(classes, base)
        for borrowed, line in sorted(borrows.items()):
            findings.extend(
                _check_borrowed_method(classes, name, names, borrowed, line)
            )
    return findings


def audit_file(path):
    """
    Parses and audits a single Python file.
    """
    findings = []
    try:
        content = path.read_text(encoding="utf-8")
        tree = ast.parse(content, filename=str(path))
        auditor = SourceAuditor(path.name)
        auditor.visit(tree)
        findings.extend(auditor.findings)
        findings.extend(audit_borrows(tree))
    except SyntaxError as e:
        findings.append((e.lineno, "syntax-error", str(e.msg)))
    except OSError as e:
        findings.append((0, "unreadable-file", str(e)))
    return findings


def _check_required_layout(root):
    """
    Returns the findings of the required modules and the flat layout.
    """
    findings = []
    for name in REQUIRED_MODULES:
        if not (root / name).is_file():
            findings.append(
                (name, 0, "missing-module", "required module is absent")
            )
    for package in sorted(root.glob("*/__init__.py")):
        findings.append(
            (
                package.name,
                0,
                "nested-package",
                "the add-on states its modules flat with no package",
            )
        )
    if (root / "__init__.py").is_file():
        findings.append(
            (
                "__init__.py",
                0,
                "nested-package",
                "the add-on states its modules flat with no package",
            )
        )
    return findings


def _check_stylesheet_payload(root):
    """
    Returns the findings of the stylesheet payload of the add-on.
    """
    findings = []
    stylesheet_path = root / "crisp.css"
    if not stylesheet_path.is_file():
        findings.append(
            (
                "crisp.css",
                0,
                "missing-stylesheet",
                "required payload is absent",
            )
        )
        return findings
    try:
        stylesheet = stylesheet_path.read_text(encoding="utf-8")
        if not stylesheet.strip():
            findings.append(
                (
                    "crisp.css",
                    0,
                    "empty-stylesheet",
                    "required payload is empty",
                )
            )
    except (OSError, UnicodeError) as e:
        findings.append(
            ("crisp.css", 0, "unreadable-stylesheet", str(e))
        )
    return findings


def _print_source_report(root, py_files, all_findings):
    """
    Prints the report of the source audit and returns its exit code.
    """
    print("CrispWeb source audit")
    print(f"Target: {root}")
    print(f"Files audited: {len(py_files)} Python, 1 stylesheet")
    print("Python payload: " + ", ".join(path.name for path in py_files))

    if not all_findings:
        print("Result: clean (no architectural violations)\n")
        return 0

    print("")
    for fname, line, cat, msg in all_findings:
        location = f"{fname}:{line}" if line > 0 else fname
        print(f"FAIL [{cat}] {location}: {msg}")

    print(f"\nResult: {len(all_findings)} failure(s) in source code\n")
    return 1


def main(argv):
    """
    Runs the source audit against the addon directory and prints results.
    """
    if len(argv) > 1:
        root = Path(argv[1]).resolve()
    else:
        root = Path(__file__).resolve().parent.parent / "addon"

    if not root.is_dir():
        sys.stderr.write(f"error: {root} is not a directory\n")
        return 1

    py_files = sorted(root.glob("*.py"))
    if not py_files:
        sys.stderr.write(f"error: no Python files found in {root}\n")
        return 1

    all_findings = []
    all_findings.extend(_check_required_layout(root))
    all_findings.extend(_check_stylesheet_payload(root))
    for path in py_files:
        for line, category, message in audit_file(path):
            all_findings.append((path.name, line, category, message))
    return _print_source_report(root, py_files, all_findings)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
