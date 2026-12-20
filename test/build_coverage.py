#
# CrispWeb coverage export builder.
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
Build test/coverage.gramps from test/coverage.ged.

The script runs under the system Python and drives the installed Gramps
executable through its command line interface. It installs the
make_coverage tool into the user plug-in directory, imports the GEDCOM
fixture into a temporary family tree, runs the enrichment tool, runs the
check and repair tool, exports the result, and removes the temporary
tree and the installed plug-in.

Usage:
    python test/build_coverage.py
"""

import gzip
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path


def _resolve_gramps_exe():
    """
    Returns the path to the Gramps executable.
    """
    override = os.environ.get("GRAMPS_EXE")
    if override and Path(override).is_file():
        return Path(override)
    for name in ("gramps", "gramps.exe"):
        found = shutil.which(name)
        if found:
            return Path(found)
    for key in ("ProgramFiles", "ProgramFiles(x86)"):
        root = os.environ.get(key)
        if not root or not Path(root).is_dir():
            continue
        folders = sorted(Path(root).glob("GrampsAIO64-*"), reverse=True)
        for folder in folders:
            candidate = folder / "gramps.exe"
            if candidate.is_file():
                return candidate
    return Path("C:/Program Files/GrampsAIO64-6.0.8/gramps.exe")


def _resolve_plugin_dir():
    """
    Returns the user plug-in directory that receives the tool.
    """
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = Path(appdata) / "gramps" / "gramps60"
    else:
        base = Path.home() / ".local" / "share" / "gramps" / "gramps60"
    return base / "plugins" / "make_coverage"


GRAMPS_EXE = _resolve_gramps_exe()
TREE_NAME = "CrispWeb_Coverage_Build"
PAUSE_SECONDS = 5

TEST_DIR = Path(__file__).resolve().parent
REPO_ROOT = TEST_DIR.parent
GEDCOM_PATH = TEST_DIR / "coverage.ged"
EXPORT_PATH = TEST_DIR / "coverage.gramps"
PLUGIN_FILES = ("make_coverage.py", "make_coverage.gpr.py")
PLUGIN_DIR = _resolve_plugin_dir()
COMPLETE_MARKER = "MAKE_COVERAGE_COMPLETE"

EXPECTED_MARKERS = (
    "Featured",
    "Heatmap-Test",
    "14 Paddington Street",
    "38 Devonshire Street",
    "West Prussia",
    "Main residence during London appointment",
    "Security Clearance",
    "Top Secret",
    "ID-12345-ABC",
    "Hospital",
    "Registration District",
    "Partner",
    "Sheet 4B",
    "1200 DPI",
    "Parish Register",
    "https://example.com/profile",
    "Danzig",
    "Danzig, known as Gdańsk after 1945.",
    "Pomeranian Voivodeship",
    "Cieszyn",
    "Český Těšín",
    "Neudorf",
    "Needs further research.",
    "parish boundary runs between them",
    "Passenger Manifest Index, 1960",
    "Avonham",
    "St Aetherius Parish",
    "St Sebastian Parish",
    "Marienkirche",
    "14 Church Lane",
    "137 Mill Lane",
    "14 Queen's Gate",
    "18 Walton Street",
    "Rue Saint-Denis",
    "Unknown Parish",
    "Autosomal DNA Match Report",
    "Müller-Bennett Cluster",
    "DNA Pseudonym",
    "Kit A",
    "Index to Certificates of Naturalisation",
    "British Army Service Records",
    "England and Wales 1939 National Register",
    "London Gazette Announcements",
    "Diocese of London Marriage Licences",
    "Montréal City Directory, 1965",
    "Canadian Federal Census of 1951",
    "Restricted Personnel Dossier",
    "General Register Office Birth Index, 1960",
    "Kensington and Chelsea Electoral Register, 1990-2024",
    "Berlin Standesamt Marriage Register, 1922",
    "Arthur",
    "Rachel",
    "Confidential",
    "Unknown Connection",
)


class BuildError(Exception):
    """Raised when a build step cannot be completed."""


def running_gramps():
    """
    Returns the tasklist lines of any running Gramps process.
    """
    if sys.platform != "win32":
        return []
    result = subprocess.run(
        ["tasklist"],
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )
    lines = []
    for line in result.stdout.splitlines():
        lowered = line.lower()
        if "gramps.exe" in lowered or "grampsw.exe" in lowered:
            lines.append(line.strip())
    return lines


def run_gramps(args, label):
    """
    Runs one Gramps command line invocation and returns its result.
    """
    command = [str(GRAMPS_EXE)] + list(args)
    print(f"\n[{label}]")
    print("  " + " ".join(command))
    result = subprocess.run(
        command,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )
    for stream in (result.stdout, result.stderr):
        if stream:
            for line in stream.splitlines():
                print(f"  {line}")
    print(f"  exit code: {result.returncode}")
    time.sleep(PAUSE_SECONDS)
    return result


def install_plugin():
    """
    Copies the tool module and its manifest into the user plug-in folder.
    """
    if PLUGIN_DIR.is_dir():
        shutil.rmtree(PLUGIN_DIR)
    PLUGIN_DIR.mkdir(parents=True)
    for name in PLUGIN_FILES:
        shutil.copy2(TEST_DIR / name, PLUGIN_DIR / name)
    print(f"installed plug-in: {PLUGIN_DIR}")


def remove_plugin():
    """
    Removes the user plug-in folder when it is present.
    """
    if PLUGIN_DIR.is_dir():
        shutil.rmtree(PLUGIN_DIR, ignore_errors=True)
        print(f"removed plug-in: {PLUGIN_DIR}")


def remove_tree():
    """
    Removes the temporary family tree when it is present.
    """
    if not GRAMPS_EXE.is_file():
        return
    run_gramps(["-y", "-r", TREE_NAME], "remove temporary tree")


def clean_export():
    """
    Removes a previous export and the backup that Gramps may write.
    """
    for path in (EXPORT_PATH, EXPORT_PATH.with_suffix(".gramps.bak")):
        if path.is_file():
            path.unlink()
            print(f"removed previous export: {path.name}")


def local_name(tag):
    """
    Returns the element name without any XML namespace prefix.
    """
    return tag.rsplit("}", 1)[-1]


EXPECTED_COUNTS = (
    ("people", 40),
    ("families", 16),
    ("sources", 15),
    ("tags", 11),
)


def _load_export_payload():
    """
    Returns the uncompressed bytes and the root element of the export.
    """
    if not EXPORT_PATH.is_file():
        raise BuildError(f"export missing: {EXPORT_PATH}")
    with gzip.open(EXPORT_PATH, "rb") as handle:
        payload = handle.read()
    print(f"\n[validate] {EXPORT_PATH.name} "
          f"({len(payload)} bytes uncompressed)")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as error:
        raise BuildError(f"export is not valid XML: {error}") from error
    return payload, root


def validate_export():
    """
    Reads the exported archive and checks its structure and markers.
    """
    payload, root = _load_export_payload()
    if local_name(root.tag) != "database":
        raise BuildError(f"unexpected root element: {root.tag}")
    counts = {local_name(child.tag): len(child) for child in root}
    print(f"  root element: {local_name(root.tag)}")
    for tag in sorted(counts):
        print(f"  {tag}: {counts[tag]}")
    text = payload.decode("utf-8", "replace")
    missing = [marker for marker in EXPECTED_MARKERS if marker not in text]
    if missing:
        raise BuildError("markers absent from export: " + ", ".join(missing))
    print(f"  markers present: {len(EXPECTED_MARKERS)}")
    leaks = [
        needle
        for needle in ("C:/Users", "C:\\Users", "Henry")
        if needle in text
    ]
    if leaks:
        raise BuildError(
            "export states a host path: " + ", ".join(leaks)
        )
    print("  host paths absent from export")
    for tag, expected in EXPECTED_COUNTS:
        if counts.get(tag) != expected:
            raise BuildError(
                f"{tag} count is {counts.get(tag)}, expected {expected}"
            )


def main():
    """
    Runs the build sequence and returns a process exit code.
    """
    if not GRAMPS_EXE.is_file():
        print(f"FAIL gramps executable not found: {GRAMPS_EXE}")
        return 1
    if not GEDCOM_PATH.is_file():
        print(f"FAIL fixture missing: {GEDCOM_PATH}")
        return 1
    processes = running_gramps()
    if processes:
        print("FAIL Gramps is running, close it first:")
        for line in processes:
            print(f"  {line}")
        return 1

    try:
        install_plugin()
        clean_export()
        remove_tree()
        result = run_gramps(
            ["-y", "-C", TREE_NAME, "-i", str(GEDCOM_PATH), "-f", "ged"],
            "import fixture",
        )
        if result.returncode != 0:
            raise BuildError("import step failed")

        result = run_gramps(
            ["-y", "-O", TREE_NAME, "-a", "tool", "-p", "name=make_coverage"],
            "enrich fixture",
        )
        output = (result.stdout or "") + (result.stderr or "")
        if COMPLETE_MARKER not in output:
            raise BuildError("enrichment tool did not report completion")

        result = run_gramps(
            ["-y", "-O", TREE_NAME, "-a", "tool", "-p", "name=check"],
            "check and repair",
        )
        if result.returncode != 0:
            raise BuildError("check step failed")

        result = run_gramps(
            ["-y", "-O", TREE_NAME, "-e", str(EXPORT_PATH), "-f", "gramps"],
            "export gramps xml",
        )
        if result.returncode != 0:
            raise BuildError("export step failed")

        validate_export()
    except BuildError as error:
        print(f"\nFAIL {error}")
        return 1
    finally:
        try:
            remove_tree()
        finally:
            remove_plugin()

    print("\nResult: coverage.gramps built")
    return 0


if __name__ == "__main__":
    sys.exit(main())
