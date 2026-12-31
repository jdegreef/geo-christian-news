"""Countries on one page, and drawings that explain how something works.

Both are read straight from content/, as the numbers are, so there is nothing to load.
`infographics.json` names the dates and facts that a country's one page has room for.
"""

from functools import cache

from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .management.commands.load_content import read
from .models import CountryText, DayPrayer, Entry, Source
from .views import (
    _chosen_photos,
    _language,
    _lead_photos,
    _source,
    _text_or_404,
    one_page_countries,
)

CONTENT = settings.BASE_DIR / "content"


@cache
def _explainers() -> dict[str, dict]:
    return {path.stem: read(path) for path in sorted((CONTENT / "explainers").glob("*.json"))}


@api_view(["GET"])
def country_infographic(request, slug):
    """Which of a country's lines go on its one page, by their place in its own lists.

    The file names a date by its label and a fact by its first words, both in English. Every
    language has the same lines in the same order, so the places hold for all of them.
    """
    language = _language(request)
    country_text = _text_or_404(slug, language)
    country = country_text.country
    chosen = one_page_countries().get(slug)
    if chosen is None:
        raise Http404
    lines = list(
        country.entries.filter(language="en").values_list("kind", "order", "label", "text")
    )

    def fact(words):
        return next(o for k, o, _, text in lines if k == Entry.Kind.FACT and text.startswith(words))

    prayer = DayPrayer.objects.filter(country=country, language=language).first()
    return Response(
        {
            "in_sentence": prayer.in_sentence if prayer else country_text.name,
            "history": [
                next(o for k, o, label, _ in lines if k == Entry.Kind.HISTORY and label == wanted)
                for wanted in chosen["history"]
            ],
            "facts": [fact(words) for words in chosen["facts"]],
            "note": fact(chosen["note"]) if "note" in chosen else None,
        }
    )


def _card(key, language, photos) -> dict:
    explainer = _explainers()[key]
    words = explainer["languages"][language]
    return {
        "key": key,
        "title": words["title"],
        "summary": words["summary"],
        "finished": words["finished"],
        "photo": photos.get(explainer["photo"]),
    }


@api_view(["GET"])
def infographics(request):
    """Every explainer, and every country with a page to print."""
    language = _language(request)
    found = {k: e for k, e in _explainers().items() if language in e["languages"]}
    photos = _chosen_photos([e["photo"] for e in found.values()], language)
    texts = CountryText.objects.filter(language=language, country__slug__in=one_page_countries())
    leads = _lead_photos(language)
    return Response(
        {
            "explainers": [_card(key, language, photos) for key in found],
            "countries": [
                {
                    "slug": text.country.slug,
                    "name": text.name,
                    "photo": leads.get(text.country_id),
                }
                for text in texts.select_related("country").order_by("name")
            ],
        }
    )


@api_view(["GET"])
def explainer(request, key):
    language = _language(request)
    found = _explainers().get(key)
    if found is None or language not in found["languages"]:
        raise Http404
    words = found["languages"][language]
    keys = {k for step in words["steps"] for p in step["passages"] for k in p["sources"]}
    sources = {s.key: _source(s) for s in Source.objects.filter(key__in=keys)}
    return Response(
        {
            **_card(key, language, _chosen_photos([found["photo"]], language)),
            "drawing": words["drawing"],
            "note": words["note"],
            "guide": found["guide"],
            "steps": [
                {
                    "title": step["title"],
                    "passages": [
                        {"text": p["text"], "sources": [sources[k] for k in p["sources"]]}
                        for p in step["passages"]
                    ],
                }
                for step in words["steps"]
            ],
        }
    )
