"""The figures behind the charts: content/charts, and the same measures in WorldFigure.

Each file there holds one measure from one source, for every country it covers. They are read
as they are, so there is nothing to load. World Bank files come from scripts/update_charts.py.
"""

from functools import cache

from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .management.commands.load_content import read
from .models import Source, WorldFigure
from .views import _language, _places, _source, _text_or_404

WORLD = "world"
# In the order a reader is offered them.
MEASURES = (
    "christian_share",
    "muslim_share",
    "no_religion_share",
    "pressure",
    "population",
    "child_share",
    "older_share",
    "births",
    "life_expectancy",
    "urban_share",
    "literacy",
    "internet_share",
    "poverty",
)
# Pew Research Center's, by their place in each row of religions.json.
RELIGIONS = {"christian_share": 0, "muslim_share": 1, "no_religion_share": 2}
# What a country is set beside its neighbours by, and followed since 1960 by.
BESIDE = ("christian_share", "child_share", "life_expectancy", "births")
SINCE = ("life_expectancy", "births", "population")
# More lines than this can't be told apart.
MOST = 5


@cache
def _file(name: str) -> dict:
    return read(settings.BASE_DIR / f"content/charts/{name}.json")


def _series(measure: str, slugs: list[str]) -> dict[str, list[dict]]:
    """Every figure we hold for each place, oldest first. A place with none is left out.

    ``value`` is None where Pew Research Center says only "less than 0.1%".
    """
    found = {}
    if measure in RELIGIONS:
        place = RELIGIONS[measure]
        rows = _file("religions")["values"]
        for slug in slugs:
            if slug in rows:
                found[slug] = [
                    {"year": int(year), "value": row[place]}
                    for year, row in sorted(rows[slug].items())
                ]
    elif measure != "pressure":
        for slug in slugs:
            if row := _file(measure)["values"].get(slug):
                first, values = row
                found[slug] = [
                    {"year": first + i, "value": value}
                    for i, value in enumerate(values)
                    if value is not None
                ]
    if measure in ("christian_share", "pressure"):
        others = WorldFigure.objects.filter(
            measure=measure, country__slug__in=set(slugs) - {*found}
        )
        for slug, year, value in others.values_list("country__slug", "year", "value"):
            found[slug] = [{"year": year, "value": float(value)}]
    return found


def _source_keys(measure: str) -> list[str]:
    if measure in RELIGIONS:
        return list(dict.fromkeys(_file("religions")["sources"].values()))
    if measure == "pressure":
        return ["open-doors-2026"]
    return [_file(measure)["source"]]


def _sources(measure: str) -> list[dict]:
    keys = _source_keys(measure)
    held = {s.key: _source(s) for s in Source.objects.filter(key__in=keys)}
    return [held[key] for key in keys]


def _named(language) -> dict[str, dict]:
    """Every place the language has a name for, by its slug."""
    return {
        p["slug"]: {"slug": p["slug"], "name": p["name"], "has_page": p["has_page"]}
        for p in _places(language).values()
        if p["name"]
    }


def _latest(points: list[dict], until: int = 2030) -> dict:
    """The newest figure that is not a projection."""
    return [p for p in points if p["year"] < until][-1]


@api_view(["GET"])
def chart(request):
    """One measure for the places asked for, in the order they were asked for."""
    measure = request.query_params.get("measure", "")
    if measure not in MEASURES:
        raise Http404
    names = _named(_language(request))
    names[WORLD] = {"slug": WORLD, "name": "", "has_page": False}
    asked = [
        slug
        for slug in dict.fromkeys(request.query_params.get("places", "").split(","))
        if slug in names
    ]
    places = [slug for slug in asked if slug != WORLD][:MOST] + [s for s in asked if s == WORLD]
    found = _series(measure, places)
    return Response(
        {
            "measure": measure,
            "measures": MEASURES,
            "sources": _sources(measure),
            "series": [{**names[slug], "points": found[slug]} for slug in places if slug in found],
            # Asked for, and the source has nothing on them.
            "missing": [names[slug]["name"] for slug in places if slug not in found],
        }
    )


@api_view(["GET"])
def country_charts(request, slug):
    """A country's own charts: its religions, its ages, its neighbours and its last 60 years."""
    language = _language(request)
    text = _text_or_404(slug, language)
    names = _named(language)
    religions, ages = _file("religions"), _file("ages")
    held = {s.key: _source(s) for s in Source.objects.filter(key__in=[ages["source"]])}
    beside = [slug, *_file("neighbours")["values"].get(slug, [])]
    neighbours = {}
    for measure in BESIDE:
        rows = [
            {**names[place], **_latest(points)}
            for place, points in _series(measure, beside).items()
            if place in names
        ]
        if len(rows) > 1:
            neighbours[measure] = {
                "rows": sorted(rows, key=lambda row: -(row["value"] or 0)),
                "sources": _sources(measure)[:1],
            }
    since = {}
    for measure in SINCE:
        series = _series(measure, [slug, WORLD])
        if slug in series:
            since[measure] = {
                "country": series[slug],
                "world": series.get(WORLD, []),
                "sources": _sources(measure),
            }
    return Response(
        {
            "slug": slug,
            "name": text.name,
            "religions": slug in religions["values"]
            and {
                "names": religions["religions"],
                "years": [
                    {"year": int(year), "values": values}
                    for year, values in sorted(religions["values"][slug].items())
                ],
                "sources": _sources("christian_share"),
            }
            or None,
            "ages": slug in ages["values"]
            and {
                "year": ages["year"],
                "men": ages["values"][slug][0],
                "women": ages["values"][slug][1],
                "world": {
                    "men": ages["values"][WORLD][0],
                    "women": ages["values"][WORLD][1],
                },
                "sources": [held[ages["source"]]],
            }
            or None,
            "neighbours": neighbours,
            "since": since,
        }
    )
