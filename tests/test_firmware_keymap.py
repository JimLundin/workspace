from dataclasses import dataclass, field

from desktop_ui.firmware_keymap import AppsThumb, Refused, Restored, restore
from keyboard.layout import FirmwareKey
from winapi import via

THUMB = FirmwareKey(layer=0, row=3, column=0, keycode=0x342B)
LAYER_TAP = 0x412B


@dataclass(slots=True)
class Keyboard:
    held: int
    version: int | None = 12
    accepts: bool = True
    writes: list[int] = field(default_factory=list[int])

    def protocol(self) -> int | None:
        return self.version

    def keycode(self, key: FirmwareKey) -> int | None:
        return None if self.version is None else self.held

    def set_keycode(self, key: FirmwareKey) -> int | None:
        self.writes.append(key.keycode)
        if self.accepts:
            self.held = key.keycode
        return self.held


def test_a_keymap_that_lost_its_apps_thumb_gets_it_back() -> None:
    keyboard = Keyboard(held=LAYER_TAP)
    assert restore(keyboard, THUMB) == Restored(LAYER_TAP)
    assert keyboard.held == THUMB.keycode


def test_a_keymap_that_holds_the_apps_thumb_is_not_written_again() -> None:
    keyboard = Keyboard(held=THUMB.keycode)
    restore(keyboard, THUMB)
    assert keyboard.writes == []


def test_another_protocol_is_reported_and_never_written_in_the_wrong_encoding() -> (
    None
):
    keyboard = Keyboard(held=LAYER_TAP, version=9)
    assert isinstance(restore(keyboard, THUMB), Refused)
    assert keyboard.writes == []


def test_a_write_the_keyboard_does_not_take_is_reported() -> None:
    assert isinstance(
        restore(Keyboard(held=LAYER_TAP, accepts=False), THUMB), Refused
    )


def test_an_unplugged_keyboard_is_no_problem() -> None:
    assert restore(Keyboard(held=LAYER_TAP, version=None), THUMB) is None


def test_a_lasting_problem_is_reported_once_across_device_broadcasts() -> None:
    reports: list[str] = []
    thumb = AppsThumb(
        Keyboard(held=LAYER_TAP, accepts=False),
        THUMB,
        reports.append,
        reports.append,
    )
    thumb.check()
    thumb.check()
    assert len(reports) == 1


def test_a_restore_is_logged_once_and_a_held_thumb_logs_nothing() -> None:
    logged: list[str] = []
    problems: list[str] = []
    thumb = AppsThumb(
        Keyboard(held=LAYER_TAP), THUMB, problems.append, logged.append
    )
    thumb.check()
    thumb.check()
    assert (len(logged), problems) == (1, [])


def test_a_reply_about_another_key_is_not_read_as_this_keys_keycode() -> None:
    sent = via.keycode_message(0, 3, 0)
    other = via.keycode_message(0, 3, 1)[:4] + bytes((0x41, 0x2B))
    assert via.answer(sent, other) is None
    assert via.answer(sent, sent[:4] + bytes((0x41, 0x2B))) == LAYER_TAP
