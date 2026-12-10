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


@dataclass(frozen=True, slots=True)
class Restored:
    replaced: int
    """The keycode the keyboard held instead."""


@dataclass(frozen=True, slots=True)
class Refused:
    problem: str


def restore(keymap: Keymap, key: FirmwareKey) -> Restored | Refused | None:
    """Writes `key` into the keymap if the keyboard holds another keycode
    there; None when there is nothing to write or no keyboard to write to."""
    match keymap.protocol():
        case None:
            return None
        case version if version != _PROTOCOL:
            return Refused(
                f"The firmware keyboard speaks VIA protocol {version}, not "
                f"{_PROTOCOL}, so Workspace can't check its Apps thumb."
            )
        case _:
            pass
    held = keymap.keycode(key)
    if held is None or held == key.keycode:
        return None
    if keymap.set_keycode(key) == key.keycode:
        return Restored(held)
    return Refused(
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
    """Shows a problem the person must fix."""
    log: Callable[[str], None]
    _reported: Cell[str | None] = field(
        default_factory=lambda: Cell[str | None](None)
    )
    """The last problem reported, so a device broadcast doesn't repeat it."""

    def check(self) -> None:
        problem: str | None = None
        match restore(self.keymap, self.key):
            case Restored(replaced=replaced):
                self.log(
                    "The firmware keyboard had lost its Apps thumb: wrote "
                    f"0x{self.key.keycode:04X} back over 0x{replaced:04X}."
                )
            case Refused(problem=refused):
                problem = refused
            case None:
                pass
        if problem is not None and problem != self._reported.get():
            self.report(problem)
        self._reported.set(problem)
