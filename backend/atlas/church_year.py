"""When the feasts of the church's year fall.

A feast's ``rule`` is one of:

- ``12-25``: the same day every year. ``01-18..01-25``: the same days every year.
- ``easter+39``: days after (or, with a minus, before) Easter in the Western churches.
- ``orthodox-easter+0``: the same, for the Easter that nearly all Orthodox churches keep.
- ``advent``: the first Sunday of Advent, the fourth Sunday before Christmas.
- ``friday-1-03``: the first Friday of March.
- ``ethiopian-01-19``: a day of the Ethiopian calendar, which falls a day later here from
  September to February when that winter leads into a leap year.
- ``2027-08-03..2027-08-08``: once only.
"""

import re
from datetime import date, timedelta
from functools import lru_cache

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
DAY = r"(\d\d)-(\d\d)"


@lru_cache(maxsize=100)
def easter(year: int) -> date:
    """Easter in the Western churches, by the anonymous Gregorian method."""
    a, (b, c) = year % 19, divmod(year, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    n = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * n) // 451
    month, day = divmod(h + n - 7 * m + 114, 31)
    return date(year, month, day + 1)


@lru_cache(maxsize=100)
def orthodox_easter(year: int) -> date:
    """Easter in the Orthodox churches, by Meeus's Julian method, as a date in our calendar."""
    d = (19 * (year % 19) + 15) % 30
    e = (2 * (year % 4) + 4 * (year % 7) - d + 34) % 7
    month, day = divmod(d + e + 114, 31)
    # How far the Julian calendar runs behind ours: 13 days from 1900 to 2099.
    behind = year // 100 - year // 400 - 2
    return date(year, month, day + 1) + timedelta(behind)


def _is_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def falls_in(rule: str, year: int) -> tuple[date, date] | None:
    """The first and last day of the feast in ``year``, or None if it doesn't fall in it."""
    if found := re.fullmatch(r"(orthodox-)?easter([+-]\d+)", rule):
        start = (orthodox_easter if found[1] else easter)(year) + timedelta(int(found[2]))
        return start, start
    if rule == "advent":
        christmas = date(year, 12, 25)
        start = christmas - timedelta(christmas.isoweekday() + 21)
        return start, start
    if found := re.fullmatch(rf"({'|'.join(WEEKDAYS)})-([1-5])-(\d\d)", rule):
        first = date(year, int(found[3]), 1)
        until = (WEEKDAYS.index(found[1]) - first.weekday()) % 7
        start = first + timedelta(until + 7 * (int(found[2]) - 1))
        return start, start
    if found := re.fullmatch(rf"ethiopian-{DAY}", rule):
        start = date(year, int(found[1]), int(found[2]))
        late = _is_leap(year + 1) if start.month >= 9 else start.month <= 2 and _is_leap(year)
        start += timedelta(late)
        return start, start
    if found := re.fullmatch(rf"{DAY}(?:\.\.{DAY})?", rule):
        month, day, last_month, last_day = found.groups()
        start = date(year, int(month), int(day))
        return start, date(year, int(last_month), int(last_day)) if last_month else start
    if found := re.fullmatch(r"(\d{4}-\d\d-\d\d)\.\.(\d{4}-\d\d-\d\d)", rule):
        start, end = map(date.fromisoformat, found.groups())
        return (start, end) if start.year == year else None
    raise ValueError(f"We can't read this rule: {rule}")
