#
# CrispWeb research task extractor.
#
# Copyright (C) 2026 Rob Kam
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
Extract research tasks from a Gramps XML export and format them as a
print-ready 1-column HTML checklist grouped by repository and sorted
for archival lookup.
"""

import argparse
import gzip
import html
import os
import re
import sys
import xml.etree.ElementTree as ET

# =============================================================================
# USER CONFIGURATION (Defaults)
# =============================================================================

TARGET_NOTE_TYPES = {"research", "to do", "todo"}

TASK_PREFIXES = [
    "RESEARCH TASK:",
    "RESEARCH:",
    "TO DO:",
    "TODO:",
    "TASK:",
]

REPO_DELIMITER = "|"
DEFAULT_REPO_NAME = "General / Unassigned"

# Regex trigger for starting a new paragraph inside unbroken task notes
SECTION_TRIGGER = re.compile(
    r"^(?:"
    r"(?:1[789]\d\d|20\d\d)\s+"
    r"(?:Register|Census|Directory|Electoral|Probate|Tax|Index)|"
    r"(?:Marriage|Birth|Death|Baptism|Burial|Banns|Probate|Will)\s+"
    r"(?:index|register|record|certificate)|"
    r"(?:Outstanding|Also outstanding|Certified copy|Search|Note"
    r"|Finding|Objective):?"
    r")\b",
    re.IGNORECASE,
)

# =============================================================================


def strip_ns(tag):
    """Strips XML namespace prefix from an ElementTree tag name."""
    return tag.split("}")[-1] if "}" in tag else tag


def split_into_paragraphs(text):
    """
    Splits narrative task text into readable paragraphs. Respects existing
    newlines and breaks unbroken sentence blocks before record milestones.
    """
    raw_blocks = [b.strip() for b in re.split(r"\n+", text) if b.strip()]
    paragraphs = []

    for block in raw_blocks:
        sentences = re.split(r"(?<=[.!?])\s+", block)
        if len(sentences) <= 1:
            paragraphs.append(block)
            continue

        current_para = []
        for s in sentences:
            s_clean = s.strip()
            if not s_clean:
                continue

            if current_para and SECTION_TRIGGER.match(s_clean):
                paragraphs.append(" ".join(current_para))
                current_para = [s_clean]
            elif current_para and (
                sum(len(x) for x in current_para) > 350
                or len(current_para) >= 4
            ):
                paragraphs.append(" ".join(current_para))
                current_para = [s_clean]
            else:
                current_para.append(s_clean)

        if current_para:
            paragraphs.append(" ".join(current_para))

    return paragraphs


def _load_xml_root(xml_file):
    """
    Returns the root element of a Gramps XML export, compressed or plain.
    """
    if xml_file.endswith(".gramps"):
        with gzip.open(xml_file, "rb") as handle:
            tree = ET.parse(handle)
    else:
        tree = ET.parse(xml_file)
    return tree.getroot()


def _collect_note_people(root):
    """
    Maps a note handle to the people who reference it.
    """
    note_to_person = {}
    for elem in root.iter():
        if strip_ns(elem.tag) != "person":
            continue
        p_id = elem.attrib.get("id", "")
        surname = ""
        first = ""
        for child in elem.iter():
            ctag = strip_ns(child.tag)
            if ctag == "first" and child.text:
                first = child.text.strip()
            elif ctag == "surname" and child.text and not surname:
                surname = child.text.strip()
            elif ctag == "noteref":
                nhandle = child.attrib.get("hlink")
                if nhandle:
                    note_to_person.setdefault(nhandle, []).append(
                        (surname, first, p_id)
                    )
    return note_to_person


def _match_task_prefix(text, prefixes):
    """
    Returns the task prefix that a note text starts with, or None.
    """
    for prefix in prefixes:
        if text.upper().startswith(prefix.upper()):
            return prefix
    return None


def _extract_task_fields(text, matched_prefix, delimiter, default_repo):
    """
    Returns the repository, the call number, and the task of a note text.
    """
    raw = text
    if matched_prefix and raw.upper().startswith(matched_prefix.upper()):
        raw = raw[len(matched_prefix):].strip()

    if delimiter in raw:
        parts = raw.split(delimiter)
        repo = parts[0].strip()
        task = delimiter.join(parts[1:]).strip()
    else:
        repo = default_repo
        task = raw.strip()

    # Extract call number or reference
    ref_match = re.search(
        r"(?:Call\s*(?:No|#)?\s*(?:/|\s*)\s*Ref|Ref"
        r"|Call\s*(?:No|#)|Piece)\s*:\s*([^,\n;|]+)",
        task,
        re.IGNORECASE,
    )
    call_no = ref_match.group(1).strip() if ref_match else ""

    # If task begins with Call No / Ref: ... | strip it from the narrative
    lead_ref = re.match(
        r"^(?:Call\s*(?:No|#)?\s*(?:/|\s*)\s*Ref|Ref"
        r"|Call\s*(?:No|#)|Piece)\s*:\s*([^|]+)\|\s*",
        task,
        re.IGNORECASE,
    )
    if lead_ref:
        if not call_no:
            call_no = lead_ref.group(1).strip()
        task = task[lead_ref.end():].strip()
    return repo, call_no, task


def _format_note_people(persons):
    """
    Returns the sort key and the display line of the linked people.
    """
    if not persons:
        return ("", "unlinked"), "Unlinked"
    names_display = ", ".join(
        f"{surname}, {first} [{pid}]" if pid else first
        for surname, first, pid in persons
    )
    first_person = (persons[0][0].lower(), persons[0][1].lower())
    return first_person, names_display


def _parse_note_task(
    elem, target_types, prefixes, delimiter, default_repo, note_to_person
):
    """
    Returns one task of a note element, or None when the note states none.
    """
    ntype = elem.attrib.get("type", "").strip().lower()
    nhandle = elem.attrib.get("handle", "")
    nid = elem.attrib.get("id", "")
    text = ""
    for child in elem.iter():
        if strip_ns(child.tag) == "text" and child.text:
            text = child.text.strip()
            break

    if not text:
        return None

    matched_prefix = _match_task_prefix(text, prefixes)

    if ntype not in target_types and not matched_prefix:
        return None

    repo, call_no, task = _extract_task_fields(
        text, matched_prefix, delimiter, default_repo
    )

    person_sort, person_display = _format_note_people(
        note_to_person.get(nhandle, [])
    )

    return {
        "note_id": nid,
        "repo": repo,
        "call_no": call_no,
        "person_sort": person_sort,
        "person_display": person_display,
        "paragraphs": split_into_paragraphs(task),
    }


def parse_tree(xml_file, target_types, prefixes, delimiter, default_repo):
    """
    Parses Gramps XML, grouping tasks by archive repository and mapping
    referenced ancestors.
    """
    root = _load_xml_root(xml_file)
    note_to_person = _collect_note_people(root)

    tasks_by_repo = {}

    for elem in root.iter():
        if strip_ns(elem.tag) != "note":
            continue
        task = _parse_note_task(
            elem,
            target_types,
            prefixes,
            delimiter,
            default_repo,
            note_to_person,
        )
        if task is None:
            continue
        tasks_by_repo.setdefault(task["repo"], []).append(task)

    for _repo, task_list in tasks_by_repo.items():
        task_list.sort(
            key=lambda item: (
                0 if item["call_no"] else 1,
                item["call_no"].lower(),
                item["person_sort"],
            )
        )

    return tasks_by_repo


def write_html(tasks_by_repo, output_html):
    """
    Writes a 1-column print-ready HTML checklist where text flows naturally
    across the page width without narrow columns.
    """
    html_out = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        "<title>Archive Research Tasks</title>",
        "<style>",
        "  body {",
        "    font-family: -apple-system, BlinkMacSystemFont,"
        " 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;",
        "    margin: 20mm 20mm;",
        "    color: #111;",
        "    line-height: 1.45;",
        "  }",
        "  h1 {",
        "    font-size: 18pt;",
        "    border-bottom: 2px solid #222;",
        "    padding-bottom: 6px;",
        "    margin-bottom: 22px;",
        "  }",
        "  .repo-section {",
        "    page-break-after: always;",
        "    margin-bottom: 30px;",
        "  }",
        "  .repo-section:last-child {",
        "    page-break-after: auto;",
        "  }",
        "  h2 {",
        "    font-size: 13pt;",
        "    background: #eee;",
        "    padding: 6px 10px;",
        "    margin: 0 0 16px 0;",
        "    border-left: 5px solid #333;",
        "  }",
        "  .task-item {",
        "    margin-bottom: 18px;",
        "    padding-bottom: 16px;",
        "    border-bottom: 1px solid #ccc;",
        "    page-break-inside: avoid;",
        "  }",
        "  .task-item:last-child {",
        "    border-bottom: none;",
        "  }",
        "  .task-line {",
        "    margin-bottom: 4px;",
        "    font-size: 10.5pt;",
        "  }",
        "  .task-label {",
        "    font-weight: 600;",
        "    color: #111;",
        "  }",
        "  .task-ref-val {",
        "    font-family: ui-monospace, 'Cascadia Mono', Consolas, monospace;",
        "    font-weight: 600;",
        "  }",
        "  .task-body {",
        "    margin-top: 8px;",
        "    font-size: 10pt;",
        "  }",
        "  .task-body p {",
        "    margin: 0 0 8px 0;",
        "    line-height: 1.45;",
        "  }",
        "  .task-body p:last-child {",
        "    margin-bottom: 0;",
        "  }",
        "  @media print {",
        "    body { margin: 12mm 15mm; }",
        "    .repo-section { page-break-after: always; }",
        "    h2 { background: #ddd !important;"
        " -webkit-print-color-adjust: exact;"
        " print-color-adjust: exact; }",
        "    .task-item { page-break-inside: avoid; }",
        "  }",
        "</style>",
        "</head>",
        "<body>",
        "<h1>Pending Archive Research Tasks</h1>",
    ]

    for repo in sorted(tasks_by_repo.keys()):
        tasks = tasks_by_repo[repo]
        html_out.append('<section class="repo-section">')
        html_out.append(f"<h2>{html.escape(repo)} ({len(tasks)} items)</h2>")

        for item in tasks:
            html_out.append('<article class="task-item">')

            # Line 1: Call No / Ref
            if item["call_no"]:
                call_disp = html.escape(item["call_no"])
                html_out.append(
                    '<div class="task-line">'
                    '<span class="task-label">Call No / Ref:</span> '
                    f'<span class="task-ref-val">{call_disp}</span></div>'
                )

            # Line 2: Name(s)
            names_disp = html.escape(item["person_display"])
            html_out.append(
                '<div class="task-line">'
                '<span class="task-label">Name(s):</span> '
                f'{names_disp}</div>'
            )

            # Following Lines: Paragraphs
            html_out.append('<div class="task-body">')
            for p in item["paragraphs"]:
                html_out.append(f"<p>{html.escape(p)}</p>")
            html_out.append("</div>")

            html_out.append("</article>")

        html_out.append("</section>")

    html_out.append("</body></html>")

    os.makedirs(os.path.dirname(os.path.abspath(output_html)), exist_ok=True)
    with open(output_html, "w", encoding="utf-8") as handle:
        handle.write("\n".join(html_out))


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description=(
            "Extract research tasks from a Gramps XML export into a "
            "1-column printable checklist."
        )
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="scratch/tree.gramps",
        help="Path to .gramps or .xml export (default: scratch/tree.gramps)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="scratch/research_tasks.html",
        help="Path to output HTML file (default: scratch/research_tasks.html)",
    )
    parser.add_argument(
        "--delimiter",
        default=REPO_DELIMITER,
        help=(
            "Delimiter separating repository from task "
            f"(default: '{REPO_DELIMITER}')"
        ),
    )
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"File not found: {args.input}")
        print(
            "Export your tree from Gramps: Family Trees -> Export -> "
            "Gramps XML (family tree)"
        )
        print(f"Save as {args.input} and run again.")
        sys.exit(1)

    tasks = parse_tree(
        args.input,
        TARGET_NOTE_TYPES,
        TASK_PREFIXES,
        args.delimiter,
        DEFAULT_REPO_NAME,
    )
    write_html(tasks, args.output)
    total = sum(len(items) for items in tasks.values())
    print(f"Extracted {total} tasks across {len(tasks)} repositories.")
    print(f"Printable report written to: {args.output}")


if __name__ == "__main__":
    main()
