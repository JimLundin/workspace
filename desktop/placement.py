from fractions import Fraction
from pathlib import Path
from typing import Final

from contracts.members import every_member
from desktop_ui.application_observer import PlacementSpec
from desktop_ui.desktop_keys import DesktopKeys
from desktop_ui.shell_items import PinnedApp, WebApp
from desktop_ui.window_layout import (
    Layout,
    Position,
    Program,
    Region,
    Role,
    Setup,
    Setups,
)
from protocol import Tool
from winapi.shapes import Size

COMPANION: Final = Path(__file__).resolve().parents[2] / "companion"
"""Companion's checkout, beside Workspace's."""


COMPANION_EDGE: Final = (
    "node",
    str(COMPANION / "src" / "process" / "main.ts"),
    "edge",
)
"""Companion opens Outlook and Teams in its own Edge profile, starting it if needed."""

T3_CODE_ID: Final = "127.0.0.1-1E64F4C3_yp5kq77sb9n20!App"
"""The installed T3 Code PWA uses the same ID in Windows AppsFolder and on its windows."""


WEB_APPS: Final = every_member(
    PinnedApp,
    {
        PinnedApp.OUTLOOK: WebApp(
            "Outlook",
            (*COMPANION_EDGE, "https://outlook.cloud.microsoft/mail/"),
            "MSEdge.outlook.cloft_/mail/.EdgeProfile.Default",
            "mail",
        ),
        PinnedApp.TEAMS: WebApp(
            "Teams",
            (*COMPANION_EDGE, "https://teams.cloud.microsoft/"),
            "MSEdge.teams.clouicrosoft_/.EdgeProfile.Default",
            "chat",
        ),
        PinnedApp.T3_CODE: WebApp(
            "T3 Code",
            ("explorer.exe", rf"shell:AppsFolder\{T3_CODE_ID}"),
            T3_CODE_ID,
            "code",
        ),
    },
)


COMPANION_TABS: Final = frozenset({"MSEdge.EdgeProfile.Default"})
"""Companion's own tabs, in the tabbed window of its profile, which it keeps minimized and out of the owner's way."""


TERMINAL, EDGE = (Program("windowsterminal.exe"), Program("msedge.exe"))
"""Ordinary Edge is every Edge window that isn't a pinned web app's."""


CLAUDE: Final = Program("claude.exe")
"""The Claude desktop app."""


FULL = Region(Fraction(0), Fraction(0), Fraction(1), Fraction(1))


SETUPS: Final = Setups(
    externals=frozendict(
        {
            Setup.LAPTOP_ONLY: frozendict(),
            Setup.HOME: frozendict({Size(3840, 2160): Role.MAIN}),
            Setup.WORK: frozendict(
                {Size(2560, 1440): Role.ABOVE, Size(1440, 2560): Role.SIDE}
            ),
        }
    ),
    layouts=frozendict(
        {
            Setup.LAPTOP_ONLY: Layout(
                frozendict(
                    {
                        CLAUDE: (Position(0, Role.LAPTOP, FULL),),
                        PinnedApp.T3_CODE: (Position(1, Role.LAPTOP, FULL),),
                        TERMINAL: (Position(2, Role.LAPTOP, FULL),),
                        EDGE: (Position(3, Role.LAPTOP, FULL),),
                        PinnedApp.TEAMS: (Position(4, Role.LAPTOP, FULL),),
                        PinnedApp.OUTLOOK: (Position(5, Role.LAPTOP, FULL),),
                    }
                ),
                others=Position(6, Role.LAPTOP, FULL),
                side_by_side=2,
            ),
            Setup.HOME: Layout(
                frozendict(
                    {
                        CLAUDE: (Position(0, Role.LAPTOP, FULL),),
                        EDGE: (Position(0, Role.MAIN, FULL),),
                        PinnedApp.T3_CODE: (Position(1, Role.MAIN, FULL),),
                        PinnedApp.TEAMS: (Position(1, Role.LAPTOP, FULL),),
                        PinnedApp.OUTLOOK: (Position(2, Role.LAPTOP, FULL),),
                    }
                ),
                others=Position(2, Role.MAIN, FULL),
            ),
            Setup.WORK: Layout(
                frozendict(
                    {
                        EDGE: (Position(0, Role.ABOVE, FULL),),
                        CLAUDE: (Position(0, Role.LAPTOP, FULL),),
                        PinnedApp.T3_CODE: (Position(0, Role.SIDE, FULL),),
                        PinnedApp.OUTLOOK: (Position(1, Role.ABOVE, FULL),),
                        PinnedApp.TEAMS: (Position(1, Role.LAPTOP, FULL),),
                    }
                ),
                others=Position(1, Role.SIDE, FULL),
                desktop_keys=DesktopKeys((Tool.DESKTOP_2, Tool.DESKTOP_3)),
            ),
        }
    ),
    dark_when_away=frozendict({Setup.HOME: frozenset({Role.MAIN})}),
)
"""Workspace's own setups; startup code passes them in, tests pass their own."""


PLACEMENT: Final = PlacementSpec(
    setups=SETUPS, web_apps=WEB_APPS, kept_away=COMPANION_TABS
)
"""Placement as the desktop is handed it."""
