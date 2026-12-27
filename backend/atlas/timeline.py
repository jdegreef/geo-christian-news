"""Where a history line's date falls, so lines from many countries can share a timeline."""

import re

CENTURY = re.compile(r"(\d+)(?:st|nd|rd|th)\b")


def year_of(label: str) -> int | None:
    """The first year in "About 356", "1500s", "1791 to 1866" or "3rd–12th centuries"."""
    if century := CENTURY.search(label):
        return (int(century[1]) - 1) * 100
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
