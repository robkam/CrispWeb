#
# CrispWeb add-on archive packager.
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
CrispWeb add-on archive packager.

Usage:
    python tools/package_addon.py [addon-directory] [--output PATH]

Builds a gzip-compressed tar archive of the CrispWeb add-on from the
flat payload set of an add-on directory using the Python standard
library alone. Every archive member lives under a single CrispWeb/
root so that extracting into a Gramps plugins directory produces
plugins/CrispWeb/. The nine payload files and the compiled translation
catalogs are included in deterministic, sorted order with normalized
ownership and permissions. The written archive is reopened and
verified before the member listing is reported.
"""

import argparse
import tarfile
from pathlib import Path

PAYLOAD_FILES = (
    "CrispWeb.py",
    "CrispWeb.gpr.py",
    "crisp_base.py",
    "crisp_person.py",
    "crisp_family.py",
    "crisp_directories.py",
    "crisp_pages.py",
    "crisp.css",
    "README.md",
)

ARCHIVE_ROOT = "CrispWeb"
LOCALE_GLOB = "*/LC_MESSAGES/*.mo"


def _fail(message):
    """Raise a clear packaging error."""
    raise SystemExit("package_addon: " + message)


def _normalize(tarinfo):
    """Normalize ownership and permissions on one archive member."""
    tarinfo.uname = "gramps"
    tarinfo.gname = "gramps"
    tarinfo.uid = 0
    tarinfo.gid = 0
    if tarinfo.isfile():
        tarinfo.mode = 0o644
    return tarinfo


def _collect_entries(source):
    """Return sorted (path, arcname) pairs for the archive payload."""
    missing = [
        name for name in PAYLOAD_FILES
        if not (source / name).is_file()
    ]
    if missing:
        _fail(
            "missing required payload file(s) in {}: {}".format(
                source, ", ".join(missing)
            )
        )

    entries = []
    for name in PAYLOAD_FILES:
        entries.append(
            (source / name, "{}/{}".format(ARCHIVE_ROOT, name))
        )

    locale_dir = source / "locale"
    if locale_dir.is_dir():
        for mo_path in locale_dir.glob(LOCALE_GLOB):
            rel = mo_path.relative_to(source).as_posix()
            entries.append(
                (mo_path, "{}/{}".format(ARCHIVE_ROOT, rel))
            )

    entries.sort(key=lambda item: item[1])
    return entries


def _write_archive(output, entries):
    """Write the gzip-compressed tar archive from collected entries."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(
        str(output), mode="w:gz", encoding="utf-8"
    ) as tar:
        for path, arcname in entries:
            tar.add(
                str(path),
                arcname=arcname,
                recursive=False,
                filter=_normalize,
            )


def _verify_archive(output):
    """Reopen the archive, enforce invariants, and print the listing."""
    forbidden_fragments = ("__pycache__", ".pyc", ".pyo")
    prefix = ARCHIVE_ROOT + "/"
    with tarfile.open(str(output), mode="r:gz") as tar:
        for member in tar.getmembers():
            name = member.name
            if not name.startswith(prefix):
                _fail(
                    "member outside {}/: {}".format(ARCHIVE_ROOT, name)
                )
            if "/po/" in name or name.startswith(prefix + "po/"):
                _fail("forbidden po/ member: {}".format(name))
            for fragment in forbidden_fragments:
                if fragment in name:
                    _fail(
                        "forbidden member ({}): {}".format(
                            fragment, name
                        )
                    )
            print("{}\t{}".format(name, member.size))


def main(argv=None):
    """Parse arguments, build the archive, and verify it."""
    parser = argparse.ArgumentParser(
        description="Build the CrispWeb add-on archive."
    )
    parser.add_argument(
        "source",
        nargs="?",
        default="addon",
        help="add-on source directory (default: addon)",
    )
    parser.add_argument(
        "--output",
        default="scratch/CrispWeb.addon.tgz",
        help="archive path (default: scratch/CrispWeb.addon.tgz)",
    )
    args = parser.parse_args(argv)

    source = Path(args.source)
    if not source.is_dir():
        _fail("source directory not found: {}".format(source))

    output = Path(args.output)
    entries = _collect_entries(source)
    _write_archive(output, entries)
    _verify_archive(output)


if __name__ == "__main__":
    main()
