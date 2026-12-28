"""Pages that grow out of the news: the weekly briefing, good news, timelines and more.

Every one is made from what is already published, so nobody has to put a page together, and a
story leaves them all the moment an editor takes it down.
"""

from collections import Counter
from datetime import date, timedelta

from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import emails
from .church_year import falls_in
from .links import Linker
from .models import Anniversary, Feast, LongStory, Story
from .views import (
    _chosen_photos,
    _is_short_number,
    _language,
    _names,
    _passage,
    _published,
    _rankings,
    _source,
    _stories,
)

WEEK = timedelta(7)
# A briefing is read in about five minutes. The rest of the week's stories follow as headlines.
IN_FULL = 8
FROM_ONE_REGION = 2
# A week with fewer stories than this doesn't open the page by itself.
ENOUGH = 4


def _monday(day: date) -> date:
    return day - timedelta(day.weekday())


def _date(text: str | None) -> date | None:
    try:
        return date.fromisoformat(text or "")
    except ValueError:
        return None


def _spread_out(stories) -> list:
    """The week's stories to tell in full, newest first: a turn for each region, then a second."""
    chosen, used = [], Counter()
    for turn in range(1, FROM_ONE_REGION + 1):
        for story in stories:
            regions = {country.region_id for country in story.countries.all()}
            if story in chosen or len(chosen) == IN_FULL:
                continue
            if all(used[region] < turn for region in regions):
                chosen.append(story)
                used.update(regions)
    return chosen


@api_view(["GET"])
def week(request):
    """This week in the world church: the week that holds ``of``, or the latest full one."""
    language = _language(request)
    dates = _published(language).order_by("-date").values_list("date", flat=True)
    weeks = Counter(map(_monday, dates))
    if "of" in request.query_params:
        day = _date(request.query_params["of"])
        monday = _monday(day) if day else None
    else:
        # With no news at all, this week still has its history and its feasts.
        newest = next(iter(weeks), _monday(emails.today()))
        monday = next((m for m, n in weeks.items() if n >= ENOUGH), newest)
    if monday not in weeks and "of" in request.query_params:
        raise Http404
    found = Story.objects.filter(date__range=(monday, monday + timedelta(6)))
    chosen = {s.pk for s in _spread_out(_published(language, found))}
    return Response(
        {
            "monday": monday,
            "weeks": weeks.keys(),
            "stories": _stories(found.filter(pk__in=chosen), language),
            "also": _stories(found.exclude(pk__in=chosen), language),
            "on_this_day": _anniversaries(
                [monday + timedelta(i) for i in range(7)], language, one_a_day=True
            ),
            "coming_up": _feasts(monday + WEEK, monday + 3 * WEEK, language),
        }
    )


@api_view(["GET"])
def good(request):
    """Good news, newest first, and the countries where the church has grown the fastest."""
    language = _language(request)
    return Response(
        {
            "stories": _stories(Story.objects.filter(good_news=True), language),
            "growth": _rankings(["christian_growth"], language)[0],
        }
    )


def _timeline_card(long_story, names) -> dict:
    photos = _chosen_photos([long_story.photo], long_story.language)
    return {
        "key": long_story.key,
        "title": long_story.title,
        "summary": long_story.summary,
        "finished": long_story.finished,
        "photo": photos.get(long_story.photo),
        "countries": [
            {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk)}
            for c in long_story.countries.all()
        ],
    }


@api_view(["GET"])
def timelines(request):
    """The long stories we follow, each with the day of its newest story."""
    language = _language(request)
    names = _names(language)
    dates = dict(_published(language).values_list("key", "date"))
    return Response(
        [
            {
                **_timeline_card(t, names),
                "updated": max((dates[key] for key in t.stories if key in dates), default=None),
            }
            for t in LongStory.objects.filter(language=language).prefetch_related("countries")
        ]
    )


@api_view(["GET"])
def timeline(request, key):
    """One long story: its sourced events, and our published stories in their places among them."""
    language = _language(request)
    found = LongStory.objects.filter(key=key, language=language).first()
    if found is None:
        raise Http404
    linker, seen = Linker(language), set()
    events = [
        {"date": e.date, "when": e.when, "story": None, **_passage(e, linker, seen)}
        for e in found.events.select_related("source").prefetch_related("also")
    ]
    events += [
        {"date": story["date"].isoformat(), "when": "", "story": story, "text": [], "sources": []}
        for story in _stories(Story.objects.filter(key__in=found.stories), language)
    ]
    return Response(
        {
            **_timeline_card(found, _names(language)),
            "events": sorted(events, key=lambda event: event["date"]),
        }
    )


def _anniversaries(days, language, one_a_day=False) -> list[dict]:
    """What happened on each of ``days``, in their order, the oldest first on each."""
    linker, seen = Linker(language), set()
    found = Anniversary.objects.filter(language=language, month__in={d.month for d in days})
    lines = {}
    for line in found.select_related("source").prefetch_related("also"):
        lines.setdefault((line.month, line.day), []).append(line)
    return [
        {
            "date": day,
            "year": line.year,
            "text": linker.runs(line.text, seen),
            "sources": [
                {**_source(line.source), **({"url": line.page} if line.page else {})},
                *map(_source, line.also.all()),
            ],
        }
        for day in days
        for line in lines.get((day.month, day.day), [])[: 1 if one_a_day else None]
    ]


@api_view(["GET"])
def on_this_day(request):
    """What happened on each day from ``from`` (default today), for ``days`` days, up to 31."""
    start = _date(request.query_params.get("from")) or emails.today()
    days = request.query_params.get("days", "")
    count = min(int(days), 31) if _is_short_number(days, 2) else 1
    if start.year > 9000:
        raise Http404
    return Response(
        _anniversaries([start + timedelta(i) for i in range(count)], _language(request))
    )


def _feasts(start, end, language) -> list[dict]:
    """The feasts that begin or go on from ``start`` up to, but not on, ``end``."""
    names = _names(language)
    found = Feast.objects.filter(language=language).select_related("source")
    rows = []
    for feast in found.prefetch_related("also", "countries"):
        for year in range(start.year, end.year + 1):
            falls = falls_in(feast.rule, year)
            if falls and falls[0] < end and falls[1] >= start:
                rows.append(
                    {
                        "key": feast.key,
                        "name": feast.name,
                        "kept_by": feast.kept_by,
                        "text": feast.text,
                        "start": falls[0],
                        "end": falls[1],
                        "countries": [
                            {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk)}
                            for c in feast.countries.all()
                        ],
                        "sources": [_source(s) for s in [feast.source, *feast.also.all()]],
                    }
                )
    return sorted(rows, key=lambda row: (row["start"], row["key"]))


@api_view(["GET"])
def church_calendar(request):
    """The church's year: every feast in the twelve months from ``from`` (default today)."""
    start = _date(request.query_params.get("from")) or emails.today()
    # Our reckoning of the Orthodox Easter is only right in these years.
    if not 1900 < start.year < 2099:
        raise Http404
    return Response(_feasts(start, start + timedelta(365), _language(request)))
