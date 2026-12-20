#
# Gramps - a GTK+/GNOME based genealogy program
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

MODULE_VERSION = "1.0.0"

register(
    REPORT,
    id="CrispWeb",
    name=_("Crisp Web Site"),
    description=_(
        "Static web site generator providing compact UTF-8 text pedigree "
        "and descendant trees, aligned surname, individual, family, place, "
        "source, event, address book, and statistics directories, and a "
        "keyboard-driven document viewer."
    ),
    version=MODULE_VERSION,
    gramps_target_version="6.0",
    status=BETA,
    fname="CrispWeb.py",
    authors=["Rob Kam"],
    category=CATEGORY_WEB,
    reportclass="CrispWebReport",
    optionclass="CrispWebOptions",
    report_modes=[REPORT_MODE_GUI, REPORT_MODE_CLI],
    require_active=False,
    help_url="https://gramps-project.org/wiki/index.php/Addon:Crisp_Web",
)
