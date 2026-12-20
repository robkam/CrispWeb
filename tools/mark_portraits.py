#
# CrispWeb portrait marker helper.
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

"""
Marks record portraits in an exported Gramps XML file.

The script reads a .gramps file (gzipped or plain XML) and writes a new
file with a Portrait attribute added to the first image reference of
each record that carries no marker. It uses the Python standard library
alone and never touches a live tree.

Usage:
    python tools/mark_portraits.py input.gramps output.gramps \
        --first-image

    python tools/mark_portraits.py input.gramps output.gramps \
        --pattern portrait

Options:
    --attr NAME      Marker attribute name (default: Portrait)
    --value VALUE    Marker attribute value (default: yes)
    --pattern TEXT   Case-insensitive substring of the media file path
                     or description
    --first-image    Mark the first image reference of each record
    --types LIST     Subset of person,family,event,place,source
    --dry-run        Print the summary without writing output
"""

import argparse
import gzip
import os
import re
import sys
import xml.etree.ElementTree as ET

IMAGE_EXTENSIONS = frozenset(
    (
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".webp",
        ".bmp",
        ".tif",
        ".tiff",
        ".svg",
        ".ico",
        ".heic",
        ".avif",
    )
)

TYPE_TARGETS = {
    "person": ("people", "person"),
    "family": ("families", "family"),
    "event": ("events", "event"),
    "place": ("places", "placeobj"),
    "source": ("sources", "source"),
}

MARKER_LEADING = frozenset(("region", "attribute"))

DEFAULT_TYPES = "person,family,event,place,source"

DOCTYPE_PATTERN = re.compile(r"<!DOCTYPE.*?>", re.IGNORECASE | re.DOTALL)


def local_name(tag):
    """
    Returns the local name of a namespaced element tag.
    """
    if tag.startswith("{"):
        return tag.split("}", 1)[1]
    return tag


def read_source(path):
    """
    Returns the decoded XML text of a .gramps file and a flag that states
    whether the file was gzipped.
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw[:2] == b"\x1f\x8b":
        data = gzip.decompress(raw)
        compressed = True
    else:
        data = raw
        compressed = False
    return data.decode("utf-8-sig"), compressed


def parse_types(text):
    """
    Returns the validated list of record type names.
    """
    chosen = [
        part.strip().lower() for part in text.split(",") if part.strip()
    ]
    if not chosen:
        raise argparse.ArgumentTypeError("no record type selected")
    for name in chosen:
        if name not in TYPE_TARGETS:
            raise argparse.ArgumentTypeError("unknown record type %r" % name)
    return chosen


def collect_media(namespace, root):
    """
    Returns a mapping of media handle to its file path, MIME type, and
    description.
    """
    media = {}
    container = root.find("{%s}objects" % namespace)
    if container is None:
        return media
    for obj in container:
        handle = obj.get("handle")
        if not handle:
            continue
        for child in obj:
            if local_name(child.tag) != "file":
                continue
            media[handle] = (
                child.get("src") or "",
                child.get("mime") or "",
                child.get("description") or "",
            )
            break
    return media


def is_image(mime, path):
    """
    Returns True when a media record states an image file.
    """
    if (mime or "").lower().startswith("image/"):
        return True
    return os.path.splitext(path)[1].lower() in IMAGE_EXTENSIONS


def has_marker(record, target):
    """
    Returns True when a record or one of its gallery references already
    carries the marker attribute.
    """
    target_key = target.casefold()
    for child in record:
        name = local_name(child.tag)
        if name in ("attribute", "srcattribute"):
            if (child.get("type") or "").strip().casefold() == target_key:
                return True
        elif name == "objref":
            for sub in child:
                if local_name(sub.tag) != "attribute":
                    continue
                if (sub.get("type") or "").strip().casefold() == target_key:
                    return True
    return False


def add_marker(objref, namespace, name, value):
    """
    Inserts a marker attribute into a gallery reference after its region
    and existing attributes so the Gramps child order is preserved.
    """
    position = 0
    for child in objref:
        if local_name(child.tag) not in MARKER_LEADING:
            break
        position += 1
    objref.insert(
        position,
        ET.Element(
            "{%s}attribute" % namespace,
            {"type": name, "value": value},
        ),
    )


def choose_reference(record, media, pattern):
    """
    Returns the first gallery reference of a record whose media is an
    image and matches the pattern, together with its file path, or None.
    """
    for child in record:
        if local_name(child.tag) != "objref":
            continue
        info = media.get(child.get("hlink"))
        if info is None:
            continue
        path, mime, description = info
        if not is_image(mime, path):
            continue
        if pattern is not None:
            needle = pattern.casefold()
            if needle not in path.casefold():
                if needle not in description.casefold():
                    continue
        return child, path
    return None


def mark_types(namespace, root, args, types, media):
    """
    Adds the marker to the chosen reference of every qualifying record
    and returns the counts and a sample of the marked records.
    """
    result = {
        "marked": 0,
        "already": 0,
        "no_image": 0,
        "sample": [],
    }
    pattern = args.pattern
    for type_name in types:
        container_tag, record_tag = TYPE_TARGETS[type_name]
        container = root.find(
            "{%s}%s" % (namespace, container_tag)
        )
        if container is None:
            continue
        for record in container:
            if local_name(record.tag) != record_tag:
                continue
            if has_marker(record, args.attr):
                result["already"] += 1
                continue
            chosen = choose_reference(record, media, pattern)
            if chosen is None:
                result["no_image"] += 1
                continue
            objref, path = chosen
            add_marker(objref, namespace, args.attr, args.value)
            result["marked"] += 1
            if len(result["sample"]) < 10:
                result["sample"].append((record.get("id") or "?", path))
    return result


def write_output(path, root, namespace, compressed, doctype):
    """
    Writes the modified tree to a gzipped or plain .gramps file with the
    original declaration and doctype.
    """
    ET.register_namespace("", namespace)
    body = ET.tostring(root, encoding="unicode")
    parts = ['<?xml version="1.0" encoding="UTF-8"?>']
    if doctype:
        parts.append(doctype)
    parts.append(body)
    text = "\n".join(parts) + "\n"
    data = text.encode("utf-8")
    if compressed:
        data = gzip.compress(data)
    with open(path, "wb") as handle:
        handle.write(data)


def build_parser():
    """
    Returns the argument parser of the helper.
    """
    parser = argparse.ArgumentParser(
        description="Mark record portraits in an exported Gramps file."
    )
    parser.add_argument("input", help="input .gramps file")
    parser.add_argument("output", nargs="?", help="output .gramps file")
    parser.add_argument(
        "--output",
        dest="output_option",
        help="output .gramps file (alternative to the positional path)",
    )
    parser.add_argument(
        "--attr",
        default="Portrait",
        help="marker attribute name (default: Portrait)",
    )
    parser.add_argument(
        "--value",
        default="yes",
        help="marker attribute value (default: yes)",
    )
    parser.add_argument(
        "--pattern",
        default=None,
        help="case-insensitive substring of the media path or description",
    )
    parser.add_argument(
        "--first-image",
        action="store_true",
        help="mark the first image reference of each record",
    )
    parser.add_argument(
        "--types",
        default=DEFAULT_TYPES,
        help="subset of person,family,event,place,source",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the summary without writing output",
    )
    return parser


def main(argv=None):
    """
    Runs the helper and returns the exit status.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.pattern is None and not args.first_image:
        parser.error("state --first-image or --pattern")
    try:
        types = parse_types(args.types)
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))

    output = args.output_option or args.output
    if not args.dry_run and not output:
        parser.error("an output path is required unless --dry-run is set")

    text, compressed = read_source(args.input)
    root = ET.fromstring(text)
    namespace = root.tag.split("}", 1)[0].lstrip("{")
    media = collect_media(namespace, root)
    result = mark_types(namespace, root, args, types, media)

    print("CrispWeb portrait marker")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    print("Input: %s" % args.input)
    print("Attribute: %s=%s" % (args.attr, args.value))
    print("Types: %s" % ",".join(types))
    print("Marked: %d" % result["marked"])
    print("Already marked: %d" % result["already"])
    print("No image: %d" % result["no_image"])
    if result["sample"]:
        print("Sample:")
        for record_id, path in result["sample"]:
            print("  %s -> %s" % (record_id, path))

    if args.dry_run:
        print("Result: dry run, no file written")
        return 0

    doctype_match = DOCTYPE_PATTERN.search(text)
    doctype = doctype_match.group(0) if doctype_match else ""
    write_output(output, root, namespace, compressed, doctype)
    print("Output: %s" % output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
