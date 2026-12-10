from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Final, Protocol

from cell import Cell
from keyboard.layout import FirmwareKey, UsbIdentity
from winapi import via

_PROTOCOL: Final = 12
"""The VIA protocol whose keycode encoding `FirmwareKey.keycode` uses."""


class Keymap(Protocol):
    def protocol(self) -> int | None: ...

    def keycode(self, key: FirmwareKey) -> int | None: ...

    def set_keycode(self, key: FirmwareKey) -> int | None: ...


@dataclass(frozen=True, slots=True)
class ViaKeymap:
    firmware: UsbIdentity

    def protocol(self) -> int | None:
        return self.ask(via.protocol_message())

    def keycode(self, key: FirmwareKey) -> int | None:
        return self.ask(via.keycode_message(key.layer, key.row, key.column))

    def set_keycode(self, key: FirmwareKey) -> int | None:
        return self.ask(
            via.keycode_message(key.layer, key.row, key.column, key.keycode)
        )

    def ask(self, message: bytes) -> int | None:
        reply = via.exchange(
            self.firmware.vendor, self.firmware.product, message
        )
        return None if reply is None else via.answer(message, reply)


def restore(keymap: Keymap, key: FirmwareKey) -> str | None:
    """Writes `key` into the keymap if the keyboard holds another keycode
    there, and returns the problem when it can't."""
    match keymap.protocol():
        case None:
            return None
        case version if version != _PROTOCOL:
            return (
                f"The firmware keyboard speaks VIA protocol {version}, not "
                f"{_PROTOCOL}, so Workspace can't check its Apps thumb."
            )
        case _:
            pass
    held = keymap.keycode(key)
    if held is None or held == key.keycode:
        return None
    if keymap.set_keycode(key) == key.keycode:
        return None
    return (
        "The firmware keyboard lost its Apps thumb and refused it back: set "
        f"layer {key.layer}, row {key.row}, column {key.column} to keycode "
        f"0x{key.keycode:04X} in VIA."
    )


@dataclass(frozen=True, slots=True)
class AppsThumb:
    """Keeps the firmware keyboard's Apps thumb in its keymap."""

    keymap: Keymap
    key: FirmwareKey
    report: Callable[[str], None]
    _reported: Cell[str | None] = field(
        default_factory=lambda: Cell[str | None](None)
    )
    """The last problem reported, so a device broadcast doesn't repeat it."""

    def check(self) -> None:
        problem = restore(self.keymap, self.key)
        if problem is not None and problem != self._reported.get():
            self.report(problem)
        self._reported.set(problem)
