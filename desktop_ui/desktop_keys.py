from collections.abc import Iterator, Mapping
from dataclasses import dataclass

from protocol import Target, Tool

KEYS = (
    Tool.DESKTOP_1,
    Tool.DESKTOP_2,
    Tool.DESKTOP_3,
    Tool.DESKTOP_4,
    Tool.DESKTOP_5,
)


@dataclass(frozen=True, slots=True)
class DesktopKeys:
    keys: tuple[Tool, ...] = KEYS
    """The keyboard's desktop requests, in the order of the desktops they reach."""

    def __post_init__(self) -> None:
        if len(frozenset(self.keys)) != len(self.keys) or any(
            key not in KEYS for key in self.keys
        ):
            raise ValueError("Desktop shortcuts must be distinct desktop keys.")

    def tool(self, request: Tool) -> Tool | None:
        if request not in KEYS:
            return request
        return next(
            (
                target
                for target, key in zip(KEYS, self.keys, strict=False)
                if key is request
            ),
            None,
        )

    def letters(self, letters: Mapping[Target, str]) -> frozendict[Target, str]:
        translated = (
            (self.tool(target) if isinstance(target, Tool) else target, letter)
            for target, letter in letters.items()
        )
        return frozendict(
            (target, letter)
            for target, letter in translated
            if target is not None
        )

    def hints(self, letters: Mapping[Target, str]) -> Iterator[str | None]:
        return (letters.get(key) for key in self.keys)
