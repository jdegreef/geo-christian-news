"""The world church in figures: the pages that draw on content/numbers and on the figures.

Each file there holds numbers and source keys once, and its words by language. They are read
as they are, so there is nothing to load. A source must be in sources.json.
"""

from functools import cache

from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .management.commands.load_content import read
from .models import (
    CountryText,
    Entry,
    Figure,
    Milestone,
    Source,
    WorldFigure,
)
from .views import (
    _history_years,
    _language,
    _lead_photos,
    _line,
    _names,
    _places,
    _source,
    _text_or_404,
)

# World Bank and Agenzia Fides figures may be passed on by anyone (CC BY 4.0). Pew, Open Doors
# and Wycliffe do not allow that, so their figures are never in a file to download.
OPEN_LICENCE = "CC BY 4.0"
OPEN_MEASURES = ("population", "poverty", "literacy", "internet_share")


@cache
def _file(name: str) -> dict:
    return read(settings.BASE_DIR / f"content/numbers/{name}.json")


def _words(name: str, language: str) -> dict:
    """The file's words. A language it has no words in has no such page."""
    words = _file(name)["languages"].get(language)
    if words is None:
        raise Http404
    return words


def _sources(keys) -> dict[str, dict]:
    return {s.key: _source(s) for s in Source.objects.filter(key__in=set(keys))}


def _by_slug(language) -> dict[str, dict]:
    """Each country's name, code and whether it has a page, by its slug."""
    return {
        p["slug"]: {"slug": p["slug"], "iso2": p["iso2"], "name": p["name"]}
        for p in _places(language).values()
    }


def _hundred(key: str, words: dict) -> dict:
    """One picture of the world's Christians as 100 people."""
    data = _file("hundred")["sets"][key]
    text = words[key]
    sources = _sources(data["sources"])
    return {
        "key": key,
        "title": text["title"],
        "year": text["year"],
        "note": text["note"],
        "groups": [
            {"n": n, "label": label}
            for n, label in zip(data["values"], text["labels"], strict=True)
        ],
        "sources": [sources[k] for k in data["sources"]],
    }


@api_view(["GET"])
def hundred(request):
    words = _words("hundred", _language(request))
    return Response([_hundred(key, words) for key in _file("hundred")["sets"]])


def _regions(language) -> dict:
    """Christians in each part of the world, a century ago and now."""
    data, words = _file("then-and-now"), _words("then-and-now", language)
    sources = _sources(data["sources"])
    return {
        "then": data["then"],
        "now": data["now"],
        "sources": [sources[k] for k in data["sources"]],
        "regions": [
            {
                "key": key,
                "name": words[key],
                **{
                    when: {"christians": row[when][0], "share": row[when][1]}
                    for when in ("then", "now")
                },
            }
            for key, row in data["regions"].items()
        ],
    }


@api_view(["GET"])
def then_and_now(request):
    """Each part of the world, and every country with a page."""
    language = _language(request)
    body = _regions(language)
    shares = dict(
        WorldFigure.objects.filter(measure="christian_share").values_list("country_id", "value")
    )
    photos = _lead_photos(language)
    texts = CountryText.objects.filter(language=language).select_related("country")
    body["countries"] = [
        {
            "slug": text.country.slug,
            "name": text.name,
            "share": float(shares[text.country_id]) if text.country_id in shares else None,
            "photo": photos.get(text.country_id),
        }
        for text in texts.order_by("name")
    ]
    return Response(body)


@api_view(["GET"])
def country_then_and_now(request, slug):
    """A country's story up to 1900 and since, with its figures for today."""
    language = _language(request)
    text = _text_or_404(slug, language)
    data = _file("then-and-now")
    years = _history_years(language)
    lines = text.country.entries.filter(language=language, kind=Entry.Kind.HISTORY).select_related(
        "source"
    )
    before, since = [], []
    for line in lines:
        (before if years[line.pk] <= 1900 else since).append(_line(line))
    figures = WorldFigure.objects.filter(
        country=text.country, measure__in=["christian_share", "christians", "population"]
    ).select_related("source")
    then = data["countries"].get(slug)
    return Response(
        {
            "slug": slug,
            "name": text.name,
            "then": then
            and {
                "year": data["then"],
                "christians": then,
                "source": _sources([data["sources"][0]])[data["sources"][0]],
            },
            "figures": [
                {
                    "measure": f.measure,
                    "year": f.year,
                    "value": float(f.value),
                    "source": _source(f.source),
                }
                for f in figures
            ],
            "before": before,
            "since": since,
        }
    )


@api_view(["GET"])
def bible(request):
    """How far Bible translation has come, and when some languages first had it."""
    language = _language(request)
    data, words = _file("bible"), _words("bible", language)
    steps = data["milestones"]
    sources = _sources([data["source"], *(s["source"] for s in steps)])
    places = _by_slug(language)
    counts = ("ladder", "languages_in_the_world", "working", "none_and_no_work", "waiting")
    return Response(
        {
            **{key: data[key] for key in counts},
            "waiting_people": data["waiting_people"],
            "waiting_before": data["waiting_before"],
            "date": words["date"],
            "source": sources[data["source"]],
            "milestones": [
                {
                    "language": name,
                    "when": when,
                    "has": step["has"],
                    "place": places[step["country"]],
                    "article": step.get("article"),
                    "source": sources[step["source"]],
                }
                for step, (name, when) in zip(steps, words["milestones"], strict=True)
            ],
        }
    )


@api_view(["GET"])
def missionaries(request):
    """Where missionaries come from and go to."""
    language = _language(request)
    data, words = _file("missionaries"), _words("missionaries", language)
    sent = data["sent"]
    counts = [data["world"], *data["usa"].values()]
    sources = _sources(
        [sent["source"]]
        + [key for years in counts for _, key in years.values()]
        + [key for fact in words["facts"] for key in fact["sources"]]
    )
    places = _by_slug(language)

    def by_year(years):
        return [
            {"year": int(year), "n": n, "source": sources[key]} for year, (n, key) in years.items()
        ]

    return Response(
        {
            "year": sent["year"],
            "source": sources[sent["source"]],
            "senders": [{**places[slug], "n": n} for slug, n in sent["countries"].items()],
            "world": by_year(data["world"]),
            "usa": {way: by_year(years) for way, years in data["usa"].items()},
            "facts": [
                {**fact, "sources": [sources[key] for key in fact["sources"]]}
                for fact in words["facts"]
            ],
        }
    )


def _pressure() -> dict[int, dict]:
    figures = WorldFigure.objects.filter(measure="pressure").select_related("source")
    return {
        f.country_id: {"year": f.year, "value": float(f.value), "source": _source(f.source)}
        for f in figures
    }


@api_view(["GET"])
def freedom(request):
    """Religious freedom in each country with a page, by how much its government restricts it."""
    language = _language(request)
    data, words = _file("freedom"), _words("freedom", language)
    sources = _sources(
        [data["source"], data["levels_source"], data["article"]]
        + [line["source"] for line in data["world"]]
    )
    texts = CountryText.objects.filter(language=language).select_related("country")
    return Response(
        {
            "year": data["year"],
            "article": sources[data["article"]],
            "source": sources[data["levels_source"]],
            "world": [
                {
                    "n": line["n"],
                    "text": words["world"][line["key"]],
                    "source": sources[line["source"]],
                }
                for line in data["world"]
            ],
            "countries": [
                {
                    "slug": text.country.slug,
                    "name": text.name,
                    # None where Pew could not learn enough, as in North Korea.
                    "government": data["countries"].get(text.country.slug, {}).get("government"),
                }
                for text in texts.order_by("name")
            ],
        }
    )


@api_view(["GET"])
def country_freedom(request, slug):
    """What a country's laws and officials allow, question by question."""
    language = _language(request)
    text = _text_or_404(slug, language)
    data, words = _file("freedom"), _words("freedom", language)
    found = data["countries"].get(slug)
    sources = _sources([data["source"], data["levels_source"]])
    return Response(
        {
            "slug": slug,
            "name": text.name,
            "year": data["year"],
            "source": sources[data["source"]],
            "levels_source": sources[data["levels_source"]],
            "government": found and found["government"],
            "society": found and found["society"],
            "answers": [
                {
                    "key": key,
                    "ask": question["ask"],
                    "answer": question["answers"][found["answers"][key]],
                }
                for key, question in words["questions"].items()
            ]
            if found
            else [],
            "pressure": _pressure().get(text.country_id),
        }
    )


def _world_bank(language):
    places = _places(language)
    figures = WorldFigure.objects.filter(measure__in=OPEN_MEASURES, country__isnull=False)
    yield ["country", "iso2", "measure", "year", "value", "source", "source_url", "licence"]
    for f in figures.select_related("country", "source").order_by("country__slug", "measure"):
        yield [
            places[f.country_id]["name"],
            f.country.iso2,
            Figure.Measure(f.measure).label,
            f.year,
            # As a person would write it: 43844111 and 16.1, not 43844111.00.
            float(f.value) if f.value % 1 else int(f.value),
            f"{f.source.publisher}, {f.source.title}",
            f.source.url,
            OPEN_LICENCE,
        ]


def _priests(language):
    yield ["continent", "measure", "year", "value", "source", "source_url", "licence"]
    figures = WorldFigure.objects.filter(measure="people_per_priest").select_related("source")
    for f in figures.order_by("region"):
        yield [
            f.get_region_display(),
            f.get_measure_display(),
            f.year,
            int(f.value),
            f"{f.source.publisher}, {f.source.title}",
            f.source.url,
            OPEN_LICENCE,
        ]


def _country_timelines(language):
    """Only from countries whose page a person has reviewed: a file can't be corrected later."""
    names = _names(language)
    finished = CountryText.objects.filter(language=language, finished=True)
    lines = Entry.objects.filter(
        kind=Entry.Kind.HISTORY,
        language=language,
        country__in=finished.values("country"),
    ).select_related("source", "country")
    yield ["country", "date", "event", "source", "source_url"]
    for line in lines.order_by("country__slug", "order"):
        yield [
            names[line.country_id],
            line.label,
            line.text,
            f"{line.source.publisher}, {line.source.title}",
            line.source.url,
        ]


def _world_timeline(language):
    yield ["date", "place", "event", "source", "source_url"]
    for moment in Milestone.objects.filter(language=language).select_related("source"):
        yield [moment.when, moment.place, moment.text, str(moment.source), moment.source.url]


def _source_list(language):
    yield ["publisher", "title", "url", "terms"]
    yield from Source.objects.values_list("publisher", "title", "url", "terms")


DOWNLOADS = {
    "life-by-country": _world_bank,
    "people-for-each-priest": _priests,
    "country-timelines": _country_timelines,
    "world-timeline": _world_timeline,
    "sources": _source_list,
}


@api_view(["GET"])
def downloads(request):
    """The files to download, and how many lines each has."""
    language = _language(request)
    return Response(
        [
            {"key": key, "rows": sum(1 for _ in rows(language)) - 1}
            for key, rows in DOWNLOADS.items()
        ]
    )


@api_view(["GET"])
def download(request, key):
    """One file's lines. The first holds the names of the columns."""
    if key not in DOWNLOADS:
        raise Http404
    return Response(list(DOWNLOADS[key](_language(request))))
