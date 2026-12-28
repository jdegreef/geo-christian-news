"""Where a history line's date falls, so lines from many countries can share a timeline."""

import re

CENTURY = re.compile(r"(\d+)(?:st|nd|rd|th)\b")
# Other languages write centuries in Roman numerals: "XVIe siècle", "siglo XVI", "século XVI".
ROMAN = re.compile(r"\b([IVX]+)(?:er|e)\b|\b(?:[Ss]iglo|[Ss]éculo)s? ([IVX]+)\b")


def _from_roman(numeral: str) -> int:
    values = [{"I": 1, "V": 5, "X": 10}[letter] for letter in numeral]
    # A smaller letter before a larger one is taken away: IX is nine.
    return sum(-a if a < b else a for a, b in zip(values, [*values[1:], 0], strict=True))


def year_of(label: str) -> int | None:
    """The first year in "About 356", "1500s", "3rd–12th centuries" or "XVIe siècle"."""
    if century := CENTURY.search(label):
        return (int(century[1]) - 1) * 100
    if century := ROMAN.search(label):
        return (_from_roman(century[1] or century[2]) - 1) * 100
    number = re.search(r"\d+", label)
    return int(number[0]) if number else None


def years_of(labels: list[str]) -> list[int]:
    """A year to sort each line of one country's history by.

    The lines are written oldest first, so one with no number in its date, such as
    "Soviet years", goes with the line before it, or the line after if it leads.
    """
    years = [year_of(label) for label in labels]
    last = next((year for year in years if year is not None), 0)
    placed = []
    for year in years:
        last = last if year is None else year
        placed.append(last)
    return placed
