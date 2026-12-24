"""Core logic. It knows nothing about the command line, so it is easy to test and reuse."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TextStats:
    lines: int
    words: int
    characters: int


def count_text(text: str) -> TextStats:
    return TextStats(
        lines=len(text.splitlines()),
        words=len(text.split()),
        characters=len(text),
    )
