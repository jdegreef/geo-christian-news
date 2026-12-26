"""Pray for the world: every country has a day in turn, and then the round starts again.

This is the only place that decides whose day it is. The website and the daily email both ask here.
"""

from datetime import date, timedelta

from .models import DayPrayer

EPOCH = date(1970, 1, 1)
# The day the first country in content/prayer-year.json has its turn.
FIRST_DAY = date(2027, 1, 1)


def prayers_from(day: date, count: int | None, language: str) -> list[tuple[date, DayPrayer]]:
    """The prayer for each of ``count`` days, or for one whole round of the world."""
    prayers = list(DayPrayer.objects.filter(language=language).select_related("country"))
    if not prayers:
        return []
    days = [day + timedelta(n) for n in range(len(prayers) if count is None else count)]
    return [(d, prayers[(d - FIRST_DAY).days % len(prayers)]) for d in days]
