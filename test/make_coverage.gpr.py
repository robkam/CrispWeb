#
# CrispWeb coverage fixture builder registration.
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

from gramps.gen.const import GRAMPS_LOCALE as glocale
from gramps.gen.plug._pluginreg import *

_ = glocale.translation.gettext

register(
    TOOL,
    id="make_coverage",
    name=_("Make Coverage Fixture"),
    description=_(
        "Enriches the coverage fixture with advanced Gramps capabilities"
    ),
    version="1.0.0",
    gramps_target_version="6.0",
    status=STABLE,
    fname="make_coverage.py",
    category=TOOL_UTILS,
    toolclass="MakeCoverageTool",
    optionclass="MakeCoverageOptions",
    tool_modes=[TOOL_MODE_CLI],
)
