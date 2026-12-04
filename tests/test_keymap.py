from desktop_ui.desktop_keys import DesktopKeys
from desktop_ui.desktop_pager import pager
from desktop_ui.keymap import KeyboardView, Shortcut
from protocol import Tool
from tests import layouts
from tests.test_desktop_pager import SPEC

VIEW = KeyboardView.of(layouts.LAYOUT, layouts.APPS)
"""The tests' own layout, as the desktop reads it."""


def test_shortcuts_use_physical_keys_the_right_thumb_and_dedicated_voice_first() -> (
    None
):
    assert VIEW.shortcut(Tool.DICTATE) == Shortcut("L", "X")
    assert VIEW.shortcut(Tool.MEETING_TOGGLE) == Shortcut("C", "X")


def test_remapped_shortcuts_and_pager_hints_follow_the_selected_keys_without_cascading() -> (
    None
):
    shifted = VIEW.for_desktops(DesktopKeys((Tool.DESKTOP_2, Tool.DESKTOP_3)))
    assert shifted.shortcut(Tool.DESKTOP_1) == VIEW.shortcut(Tool.DESKTOP_2)
    assert shifted.shortcut(Tool.DESKTOP_2) == VIEW.shortcut(Tool.DESKTOP_3)
    assert shifted.shortcut(Tool.DESKTOP_3) is None
    assert Tool.DESKTOP_3 not in shifted.letters
    assert shifted.shortcut(Tool.DICTATE) == VIEW.shortcut(Tool.DICTATE)
    shown = pager(((), ()), 0, SPEC, shifted.letters, chord=True)
    assert shown.hints.desktops == (
        VIEW.letters[Tool.DESKTOP_2],
        VIEW.letters[Tool.DESKTOP_3],
    )
    assert VIEW.for_desktops(DesktopKeys()) == VIEW
