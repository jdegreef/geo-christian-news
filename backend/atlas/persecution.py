"""The pages of the hub on persecution: subjects, countries, prayers and a history."""

from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .links import Linker
from .models import Article, Guide, LongStory, Topic, WorldFigure
from .numbers import _file, _sources
from .persecution_content import hub_file, profiles, subject_file, subjects
from .views import (
    _article_cards,
    _chosen_photos,
    _guide_card,
    _language,
    _places,
    _source,
    _stories,
)


def _words(data: dict, language: str) -> dict:
    """A language with no words here has no hub."""
    words = data["languages"].get(language)
    if words is None:
        raise Http404
    return words


def _keys(value) -> set[str]:
    """Every source that a piece of content names."""
    if isinstance(value, list):
        return set().union(*map(_keys, value))
    if not isinstance(value, dict):
        return set()
    found = set(value.get("sources", []))
    if "source" in value:
        found.add(value["source"])
    return found.union(*map(_keys, value.values()))


def _cards(language: str) -> list[dict]:
    found = subjects(language)
    photos = _chosen_photos([data["photo"] for _, data, _ in found], language)
    return [
        {
            "key": key,
            "kind": data["kind"],
            "title": words["title"],
            "summary": words["summary"],
            "finished": words["finished"],
            "photo": photos.get(data["photo"]),
        }
        for key, data, words in found
    ]


def _figure(figure: dict, sources: dict) -> dict:
    return {**figure, "source": sources[figure["source"]]}


def _countries(slugs, places: dict) -> list[dict]:
    return [
        {key: places[slug][key] for key in ("slug", "iso2", "name", "has_page")} for slug in slugs
    ]


def _freedom_level(slug: str) -> int | None:
    """Pew's level for a government, from 0 to 3. Its files hold only countries with a page."""
    return _file("freedom")["countries"].get(slug, {}).get("government")


def _sourced(item: dict, sources: dict) -> dict:
    return {**item, "sources": [sources[key] for key in item["sources"]]}


def _timelines(keys, language: str) -> list[dict]:
    found = {t.key: t for t in LongStory.objects.filter(key__in=keys, language=language)}
    return [
        {"key": key, "title": found[key].title, "summary": found[key].summary}
        for key in keys
        if key in found
    ]


@api_view(["GET"])
def hub(request):
    """The front page, the week of prayer and the history."""
    language = _language(request)
    data, words = hub_file(), _words(hub_file(), _language(request))
    sources = _sources(_keys(words))
    places = {p["slug"]: p for p in _places(language).values()}
    linker, seen = Linker(language), set()
    minute = words["minute"]
    photos = _chosen_photos(
        [data[k] for k in ("photo", "pray_photo", "history_photo", "day_photo")], language
    )
    witnesses = {
        card["key"]: card
        for card in _article_cards(
            Article.objects.filter(key__in=data["witnesses"], language=language), language
        )
    }
    topic = Topic.objects.filter(slug="persecution").first()
    return Response(
        {
            "finished": words["finished"],
            "languages": {code: text["finished"] for code, text in data["languages"].items()},
            "photo": photos.get(data["photo"]),
            "pray_photo": photos.get(data["pray_photo"]),
            "history_photo": photos.get(data["history_photo"]),
            "minute": {
                "text": minute["text"],
                "sources": [sources[key] for key in minute["sources"]],
            },
            "figures": [_figure(figure, sources) for figure in words["figures"]],
            "subjects": _cards(language),
            "stories": _stories(topic.stories, language)[:3] if topic else [],
            "timelines": _timelines(data["timelines"], language),
            "week": words["week"],
            "history": [
                {
                    "year": line["year"],
                    "when": line["when"],
                    "place": line["place"],
                    # A link only to a country with a page to go on to.
                    "country": line["country"]
                    if line["country"] and places[line["country"]]["has_page"]
                    else None,
                    "text": linker.runs(line["text"], seen),
                    "sources": [sources[key] for key in line["sources"]],
                }
                for line in words["history"]
            ],
            "witnesses": [witnesses[key] for key in data["witnesses"] if key in witnesses],
        }
    )


@api_view(["GET"])
def countries(request):
    """The 50 countries on Open Doors' list, with Pew's view of each government where we have
    it, and what causes the pressure. The two measures are never added together."""
    language = _language(request)
    words = _words(hub_file(), language)
    freedom = _file("freedom")
    sources = _sources(_keys(words["causes"]) | {freedom["levels_source"]})
    places = _places(language)
    by_slug = {p["slug"]: p for p in places.values()}
    figures = list(WorldFigure.objects.filter(measure="pressure").select_related("source"))
    return Response(
        {
            "year": figures[0].year,
            "source": _source(figures[0].source),
            "freedom_year": freedom["year"],
            "freedom_source": sources[freedom["levels_source"]],
            "countries": [
                {
                    **_countries([places[f.country_id]["slug"]], by_slug)[0],
                    # Open Doors ranks every country apart, by decimals it doesn't publish.
                    "rank": rank,
                    "score": float(f.value),
                    "government": _freedom_level(places[f.country_id]["slug"]),
                }
                for rank, f in enumerate(figures, 1)
            ],
            "causes": [
                {**_sourced(cause, sources), "countries": _countries(cause["countries"], by_slug)}
                for cause in words["causes"]
            ],
        }
    )


@api_view(["GET"])
def subject(request, key):
    """One subject in full."""
    language = _language(request)
    if key not in hub_file()["order"]:
        raise Http404
    data = subject_file(key)
    words = _words(data, language)
    sources = _sources(_keys(words))
    linker, seen = Linker(language), set()

    def passage(p):
        return {
            "text": linker.runs(p["text"], seen),
            "sources": [sources[k] for k in p["sources"]],
        }

    places = {p["slug"]: p for p in _places(language).values()}
    pressure = {
        f.country.slug: float(f.value)
        for f in WorldFigure.objects.filter(measure="pressure").select_related("country")
    }
    guides = {g.key: g for g in Guide.objects.filter(key__in=data["guides"], language=language)}
    articles = Article.objects.filter(key__in=data["articles"], language=language)
    pictures = _chosen_photos([g.photo for g in guides.values()], language)
    cards = _cards(language)
    return Response(
        {
            **next(card for card in cards if card["key"] == key),
            "languages": {code: text["finished"] for code, text in data["languages"].items()},
            "figures": [_figure(figure, sources) for figure in words["figures"]],
            "sections": [
                {"title": s["title"], "passages": [passage(p) for p in s["passages"]]}
                for s in words["sections"]
            ],
            "others": passage(words["others"]),
            "thanks": passage(words["thanks"]),
            "pray": words["pray"],
            "act": words["act"],
            "countries": [
                {**country, "score": pressure.get(country["slug"])}
                for country in _countries(data["countries"], places)
            ],
            "articles": _article_cards(articles, language),
            "guides": [_guide_card(guides[k], pictures) for k in data["guides"] if k in guides],
            "timelines": _timelines(data["timelines"], language),
            "subjects": [
                {"key": card["key"], "title": card["title"], "kind": card["kind"]} for card in cards
            ],
        }
    )


@api_view(["GET"])
def day_of_prayer(request):
    """What a church needs to keep the Day of Prayer in November."""
    language = _language(request)
    data, words = hub_file(), _words(hub_file(), language)
    day = words["day"]
    sources = _sources(_keys(day))
    return Response(
        {
            **day,
            "about": _sourced(day["about"], sources),
            "children": _sourced(day["children"], sources),
            "finished": words["finished"],
            "languages": {code: text["finished"] for code, text in data["languages"].items()},
            "photo": _chosen_photos([data["day_photo"]], language).get(data["day_photo"]),
            "week": words["week"],
        }
    )


@api_view(["GET"])
def organisations(request):
    """Who counts, who speaks up and who helps, in no order of merit."""
    data, words = hub_file(), _words(hub_file(), _language(request))
    found = words["organisations"]
    sources = _sources(_keys(found))
    return Response(
        {
            "finished": words["finished"],
            "languages": {code: text["finished"] for code, text in data["languages"].items()},
            "questions": found["questions"],
            "groups": [
                {"title": g["title"], "items": [_sourced(item, sources) for item in g["items"]]}
                for g in found["groups"]
            ],
        }
    )


@api_view(["GET"])
def country(request, slug):
    """One of the 50 countries: its score and what lies behind it, and what to pray for."""
    language = _language(request)
    hub_words = _words(hub_file(), language)
    places = _places(language)
    by_slug = {p["slug"]: p for p in places.values()}
    figures = list(WorldFigure.objects.filter(measure="pressure").select_related("source"))
    ranks = {places[f.country_id]["slug"]: (n, f) for n, f in enumerate(figures, 1)}
    if slug not in ranks:
        raise Http404
    rank, figure = ranks[slug]
    freedom = _file("freedom")
    profile = profiles()["countries"][slug]
    words = profile["languages"].get(language)
    if words is None:
        raise Http404
    causes = [c["title"] for c in hub_words["causes"] if slug in c["countries"]]
    sources = _sources(_keys(words) | {freedom["levels_source"], profiles()["parts_source"]})
    about = {key for key, data, _ in subjects(language) if slug in data["countries"]}
    return Response(
        {
            **_countries([slug], by_slug)[0],
            "finished": hub_words["finished"],
            "languages": {code: hub_words["finished"] for code in profile["languages"]},
            "year": figure.year,
            "source": _source(figure.source),
            "rank": rank,
            "score": float(figure.value),
            # How the score is made up: private, family, community, national and church life, and
            # violence. Each is out of 16.7.
            "parts": profile.get("parts"),
            "parts_source": sources[profiles()["parts_source"]],
            # Its place on the list of each earlier year. Null: it was not on the list.
            "ranks": profile.get("ranks", []),
            "government": _freedom_level(slug),
            "freedom_year": freedom["year"],
            "freedom_source": sources[freedom["levels_source"]],
            "causes": causes,
            "text": [_sourced(p, sources) for p in words["text"]],
            "pray": words["pray"],
            "subjects": [card for card in _cards(language) if card["key"] in about],
            "before": _neighbour(ranks, by_slug, rank - 1),
            "after": _neighbour(ranks, by_slug, rank + 1),
        }
    )


def _neighbour(ranks: dict, places: dict, rank: int) -> dict | None:
    """The country above or below on the list."""
    return next(
        (
            {"slug": slug, "name": places[slug]["name"]}
            for slug, (n, _) in ranks.items()
            if n == rank
        ),
        None,
    )
