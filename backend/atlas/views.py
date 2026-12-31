import logging
from datetime import timedelta
from functools import cache
from itertools import groupby
from math import ceil
from urllib.parse import urljoin

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection
from django.db.models import Exists, F, OuterRef
from django.http import Http404
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import emails
from .ask import answer
from .feeds import feeds
from .links import Linker
from .management.commands.load_content import read
from .models import (
    Album,
    Article,
    Branch,
    Chapter,
    ChildrensPage,
    Country,
    CountryText,
    DayPrayer,
    Entry,
    Figure,
    Guide,
    LongStory,
    Milestone,
    Photo,
    PhotoEssay,
    PhotoText,
    Prayer,
    RegionText,
    Report,
    Story,
    TopicText,
    WorldFigure,
    WorshipPage,
)
from .photo_wall import Wall
from .prayer_year import EPOCH, prayers_from
from .search import KINDS, find, fold
from .timeline import years_of

logger = logging.getLogger(__name__)


PHOTOS_PER_PAGE = 48
MORE_PHOTOS = 12
# How many places each ranking shows. Pew's terms allow excerpts, not whole tables.
RANKINGS = {"christians": 20, "christian_growth": 20, "christian_share": 20, "pressure": 50}
NEEDS = ("poverty", "literacy", "internet_share")
TRADITIONS = {
    "catholic_share": "catholic",
    "protestant_share": "protestant",
    "orthodox_share": "orthodox",
}


def _language(request) -> str:
    return request.query_params.get("language", "en")


def _languages(rows) -> dict[str, bool]:
    """The languages a page exists in, and whether each one is finished."""
    return dict(rows.values_list("language", "finished"))


def _by_name(texts) -> list:
    """In the order of the alphabet, where "Égypte" comes before "Ghana"."""
    return sorted(texts, key=lambda text: fold(text.name))


def _source(source) -> dict:
    return {
        "key": source.key,
        "title": source.title,
        "publisher": source.publisher,
        "url": source.url,
    }


def _figure(figure) -> dict:
    return {
        "measure": figure.measure,
        "year": figure.year,
        "value": float(figure.value),
        "projection": figure.projection,
        "source": _source(figure.source),
    }


def _line(entry) -> dict:
    return {
        "place": entry.order,
        "label": entry.label,
        "text": entry.text,
        "source": _source(entry.source),
    }


def _lines(country, language, kind) -> list[dict]:
    entries = country.entries.filter(language=language, kind=kind).select_related("source")
    return [_line(e) for e in entries]


def _history_years(language) -> dict[int, int]:
    """The year to sort each history line by, by the line's id."""
    lines = Entry.objects.filter(kind=Entry.Kind.HISTORY, language=language)
    rows = lines.order_by("country_id", "order").values_list("country_id", "pk", "label")
    years = {}
    for _, group in groupby(rows, key=lambda row: row[0]):
        _, ids, labels = zip(*group, strict=True)
        years.update(zip(ids, years_of(labels), strict=True))
    return years


@cache
def one_page_countries() -> dict[str, dict]:
    """The dates and facts chosen for each country's infographic, by its slug."""
    return read(settings.BASE_DIR / "content/infographics.json")


def _text_or_404(slug, language) -> CountryText:
    text = (
        CountryText.objects.select_related("country")
        .filter(country__slug=slug, language=language)
        .first()
    )
    if text is None:
        raise Http404
    return text


def _prayers(country, language) -> list[dict]:
    return list(country.prayers.filter(language=language).values("weekday", "title", "text"))


def _photo(text) -> dict:
    photo = text.photo
    return {
        "folder": photo.folder,
        "file": photo.file,
        "width": photo.width,
        "height": photo.height,
        "focus": photo.focus,
        "alt": text.alt,
        "caption": text.caption,
        "credit": photo.credit,
        "license": photo.license,
        "license_url": photo.license_url,
        "source_url": photo.source_url,
    }


def _photos(country, language) -> list[dict]:
    """A country's photos, or the home page's if `country` is None."""
    place = {"country": country} if country else {"shelf": Photo.Shelf.HOME}
    texts = (
        PhotoText.objects.filter(photo__in=Photo.objects.filter(**place), language=language)
        .select_related("photo__country")
        .order_by("photo__order")
    )
    return [_photo(t) for t in texts]


def _chosen_photos(chosen, language) -> dict[str, dict]:
    """The photos that pages name as "folder/file", by that name, in one search."""
    files = {name.split("/")[1] for name in chosen if name}
    texts = PhotoText.objects.filter(photo__file__in=files, language=language)
    return {text.photo.key: _photo(text) for text in texts.select_related("photo__country")}


def _lead_photos(language) -> dict[int, dict]:
    """Each country's first photo, by the country's id."""
    texts = (
        PhotoText.objects.filter(photo__country__isnull=False, language=language)
        .select_related("photo__country")
        .order_by("photo__order")
    )
    photos = {}
    for text in texts:
        photos.setdefault(text.photo.country_id, text)
    return {country: _photo(text) for country, text in photos.items()}


def _moments(country, language) -> list[dict]:
    """The country's mission moments: a fact, a prayer and a photo that go together."""
    prayers = {p["weekday"]: p for p in _prayers(country, language)}
    photos = {p["file"]: p for p in _photos(country, language)}
    entries = country.entries.filter(
        kind=Entry.Kind.FACT, language=language, moment_prayer__isnull=False
    ).select_related("source")
    return [
        {
            "fact": _line(entry),
            "prayer": prayers[entry.moment_prayer],
            "photo": photos[entry.moment_photo],
        }
        for entry in entries
        if entry.moment_prayer in prayers and entry.moment_photo in photos
    ]


def _published(language, stories=Story.objects):
    return stories.filter(language=language, status=Story.Status.PUBLISHED).prefetch_related(
        "links", "countries", "articles", "topics"
    )


def _stories(stories, language) -> list[dict]:
    """The published ones among ``stories``, newest first.

    A country with no page in this language has no name here; the website names
    it from its code.
    """
    stories = _published(language, stories)
    linker = Linker(language)
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
    topics = dict(TopicText.objects.filter(language=language).values_list("topic_id", "name"))
    photos = _chosen_photos([s.photo for s in stories], language)
    explained = list(Guide.objects.filter(language=language).exclude(stories=[]))
    timelines = list(LongStory.objects.filter(language=language))
    return [
        {
            "key": s.key,
            "date": s.date,
            "headline": s.headline,
            "summary": s.summary,
            "background": s.background,
            "prayer": s.prayer,
            "correction": s.correction,
            "countries": [
                {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk)} for c in s.countries.all()
            ],
            "topics": [
                {"slug": t.slug, "name": topics[t.pk]} for t in s.topics.all() if t.pk in topics
            ],
            "photo": photos.get(s.photo),
            "good_news": s.good_news,
            "articles": [{"key": a.key, "title": a.title} for a in linker.for_story(s)],
            "behind": [{"key": g.key, "title": g.title} for g in explained if s.key in g.stories],
            "timelines": [
                {"key": t.key, "title": t.title} for t in timelines if s.key in t.stories
            ],
            "links": [{"publisher": x.publisher, "url": x.url} for x in s.links.all()],
        }
        for s in stories
    ]


@api_view(["GET"])
def health(request):
    connection.ensure_connection()
    return Response({"status": "ok"})


@api_view(["GET"])
def home_photos(request):
    return Response(_photos(None, _language(request)))


def _wall_photo(text, place, names) -> dict:
    """A photo with its folder and the country it was taken in, if we know it."""
    return {
        **_photo(text),
        "folder": text.photo.folder,
        "country": place and {"slug": place.slug, "iso2": place.iso2, "name": names.get(place.pk)},
    }


def _whole_wall(language) -> tuple[Wall, dict]:
    """Every photo we hold with words in this language, and the names of countries with a page.

    The archive's portraits and paintings stay out: the wall shows the church today.
    """
    texts = (
        PhotoText.objects.filter(language=language)
        .exclude(photo__shelf=Photo.Shelf.ARCHIVE)
        .select_related("photo__country__region")
    )
    albums = [a for a in Album.objects.all() if language in a.names]
    wall = Wall(texts, Country.objects.select_related("region"), albums)
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
    return wall, names


@api_view(["GET"])
def photos(request):
    """The photos page: one page of photos, and the albums and places to choose from.

    ``place`` is a region or a country. Each count is of what the reader would see on choosing it.
    """
    language = _language(request)
    wall, names = _whole_wall(language)
    album = request.query_params.get("album", "")
    place = request.query_params.get("place", "")
    chosen = wall.chosen(album, place)
    if not chosen:
        raise Http404
    # The photo of the week opens the page, so the wall leaves it out.
    lead = None if album or place else wall.of_the_week(timezone.localdate())
    shown = [t for t in chosen if not lead or t.photo.source_url != lead.photo.source_url]
    number = request.query_params.get("page", "1")
    number = int(number) if number.isdecimal() else 1
    here = shown[(number - 1) * PHOTOS_PER_PAGE :][:PHOTOS_PER_PAGE] if number else []
    if not here:
        raise Http404

    def card(text):
        return _wall_photo(text, wall.place(text), names)

    regions = dict(RegionText.objects.filter(language=language).values_list("region__slug", "name"))
    counts = wall.places(album)
    return Response(
        {
            "total": len(chosen),
            "pages": ceil(len(shown) / PHOTOS_PER_PAGE),
            "page": number,
            "lead": lead and card(lead),
            "photos": [card(t) for t in here],
            "albums": [
                {
                    "slug": a.slug,
                    "name": a.names[language],
                    "count": len(wall.chosen(a.slug, place)),
                    "cover": card(wall.by_key[a.cover]) if a.cover in wall.by_key else None,
                }
                for a in wall.albums
            ],
            "regions": [
                {
                    "slug": region.slug,
                    "name": regions[region.slug],
                    "count": sum(n for _, n in places),
                    "countries": [
                        {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk), "count": n}
                        for c, n in places
                    ],
                }
                for region, places in counts
                if region.slug in regions
            ],
        }
    )


@api_view(["GET"])
def photo(request, folder, file):
    """One photo, and more from the same country."""
    wall, names = _whole_wall(_language(request))
    text = wall.by_key.get(f"{folder}/{file}")
    if text is None:
        raise Http404
    place = wall.place(text)
    more = [t for t in wall.chosen("", place.slug) if t is not text] if place else []
    # The home page may hold its own copy of a country's photo.
    more = [t for t in more if t.photo.source_url != text.photo.source_url]
    return Response(
        {
            "photo": _wall_photo(text, place, names),
            "more": [_wall_photo(t, place, names) for t in more[:MORE_PHOTOS]],
        }
    )


@api_view(["GET"])
def photo_credit(request, folder, file):
    """What the picture for a shared link needs of any photo we hold, the archive's too."""
    held = Photo.objects.filter(file=file).select_related("country")
    photo = next((p for p in held if p.folder == folder), None)
    if photo is None:
        raise Http404
    names = ("width", "height", "focus", "credit", "license")
    return Response({name: getattr(photo, name) for name in names})


@api_view(["GET"])
def countries(request):
    """Every country with a name in this language, and its figures, for lists and comparisons."""
    language = _language(request)
    photos = _lead_photos(language)
    texts = (
        CountryText.objects.filter(language=language)
        .select_related("country")
        .prefetch_related("country__figures__source")
        .annotate(
            has_history_page=Exists(
                Chapter.objects.filter(country=OuterRef("country"), language=OuterRef("language"))
            )
        )
    )
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "headline": text.headline,
                "finished": text.finished,
                "has_history_page": text.has_history_page,
                "photo": photos.get(text.country_id),
                "figures": [_figure(f) for f in text.country.figures.all()],
            }
            for text in _by_name(texts)
        ]
    )


@api_view(["GET"])
def country(request, slug):
    language = _language(request)
    text = _text_or_404(slug, language)
    place = text.country
    figures = place.figures.select_related("source")
    linker, seen = Linker(language), set()

    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "headline": text.headline,
            "summary": text.summary,
            "finished": text.finished,
            "languages": _languages(place.texts),
            "region": place.region_id
            and place.region.texts.filter(language=language)
            .values("name", slug=F("region__slug"))
            .first(),
            "figures": [_figure(f) for f in figures],
            "state": [
                {"aspect": line.aspect, **_passage(line, linker, seen)}
                for line in place.state.filter(language=language)
                .select_related("source")
                .prefetch_related("also")
            ],
            "history": [
                {**line, "words": linker.runs(line["text"], seen)}
                for line in _lines(place, language, Entry.Kind.HISTORY)
            ],
            "has_childrens_page": place.childrens_pages.filter(language=language).exists(),
            "has_history_page": place.chapters.filter(language=language).exists(),
            "has_infographic": slug in one_page_countries(),
            "facts": _lines(place, language, Entry.Kind.FACT),
            "prayers": _prayers(place, language),
            "moments": _moments(place, language),
            "photos": _photos(place, language),
            "stories": _stories(place.stories, language)[:10],
            "articles": _article_cards(place.articles.filter(language=language), language),
            "worship": place.worship.filter(page__language=language)
            .order_by("page__order", "order")
            .values("key", "title", page_key=F("page__key"), page_title=F("page__title")),
        }
    )


@api_view(["GET"])
def history(request, slug):
    """A country's Christian history in full: chapters, dates and people, every line sourced."""
    language = _language(request)
    text = _text_or_404(slug, language)
    place = text.country
    chapters = place.chapters.filter(language=language).prefetch_related(
        "passages__source", "passages__also"
    )
    if not chapters:
        raise Http404
    photos = _photos(place, language)
    by_name = {photo["file"]: photo for photo in photos}
    by_name |= _chosen_photos([c.photo for c in chapters if "/" in c.photo], language)
    linker, seen = Linker(language), set()
    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "summary": text.history_summary,
            "finished": text.finished,
            "languages": _languages(
                place.texts.filter(language__in=place.chapters.values("language"))
            ),
            "chapters": [
                {
                    "period": c.period,
                    "title": c.title,
                    "photo": by_name.get(c.photo),
                    "passages": [_passage(p, linker, seen) for p in c.passages.all()],
                }
                for c in chapters
            ],
            "timeline": _lines(place, language, Entry.Kind.HISTORY),
            "people": [
                {
                    "name": linker.runs(p.name, set(), words=False),
                    "years": p.years,
                    "text": linker.runs(p.text, seen),
                    "source": _source(p.source),
                }
                for p in place.people.filter(language=language).select_related("source")
            ],
            "photos": photos[:1],
        }
    )


@api_view(["GET"])
def childrens_pages(request):
    """The countries with a page for children, for a list of them."""
    language = _language(request)
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
    photos = _lead_photos(language)
    pages = ChildrensPage.objects.filter(language=language, country__in=names)
    return Response(
        sorted(
            (
                {
                    "slug": page.country.slug,
                    "name": names[page.country_id],
                    "finished": page.finished,
                    "photo": photos.get(page.country_id),
                }
                for page in pages.select_related("country")
            ),
            key=lambda page: page["name"],
        )
    )


@api_view(["GET"])
def childrens_page(request, slug):
    language = _language(request)
    text = _text_or_404(slug, language)
    place = text.country
    page = place.childrens_pages.filter(language=language).select_related("capital_source").first()
    if page is None:
        raise Http404
    by_file = {photo["file"]: photo for photo in _photos(place, language)}
    prayer = place.day_prayers.filter(language=language).first()
    figures = place.figures.filter(
        measure__in=[Figure.Measure.POPULATION, Figure.Measure.CHILD_SHARE]
    )
    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "in_sentence": prayer.in_sentence if prayer else text.name,
            "finished": page.finished,
            "languages": _languages(place.childrens_pages),
            "photo": by_file.get(page.photo),
            "capital": page.capital,
            "capital_source": _source(page.capital_source),
            "figures": [_figure(f) for f in figures.select_related("source")],
            "facts": [
                {
                    "topic": f.topic,
                    "title": f.title,
                    "text": f.text,
                    "photo": by_file.get(f.photo),
                    "source": _source(f.source),
                    "question": f.question,
                    "answers": f.answers,
                    "answer": f.answer,
                }
                for f in page.facts.select_related("source")
            ],
            "prayer": page.prayer,
            "talk": page.talk,
        }
    )


@api_view(["GET"])
def spread(request):
    """How Christianity spread, place by place, for the animated map."""
    milestones = (
        Milestone.objects.filter(language=_language(request))
        .select_related("source")
        .prefetch_related("also")
    )
    return Response([_milestone(e) for e in milestones])


def _milestone(e) -> dict:
    return {
        "year": e.year,
        "when": e.when,
        "place": e.place,
        "latitude": e.latitude,
        "longitude": e.longitude,
        "faded": e.faded,
        "text": e.text,
        "sources": [_source(s) for s in [e.source, *e.also.all()]],
    }


def _places(language) -> dict[int, dict]:
    """Every country in the world, with its next day in the round of prayer, by its id.

    ``name`` is null only where the language has neither a page nor a prayer for it.
    """
    pages = _names(language)
    turns = {
        prayer.country_id: (day, prayer)
        for day, prayer in prayers_from(emails.today(), None, language)
    }
    places = {}
    for c in Country.objects.select_related("region"):
        day, prayer = turns.get(c.pk, (None, None))
        places[c.pk] = {
            "slug": c.slug,
            "iso2": c.iso2,
            "name": pages.get(c.pk) or (prayer.name if prayer else None),
            "has_page": c.pk in pages,
            "region": c.region.slug if c.region else None,
            "day": (day - EPOCH).days if day else None,
        }
    return places


@api_view(["GET"])
def places(request):
    """Every country in the world, with what readers can browse by."""
    found = _places(_language(request))
    for place in found.values():
        place |= {"tradition": None, "christians": None, "figures": {}}
    sources = {}
    figures = WorldFigure.objects.filter(
        measure__in=["christians", *TRADITIONS, *NEEDS], country__isnull=False
    )
    for figure in figures.select_related("source"):
        place, value = found[figure.country_id], float(figure.value)
        if figure.measure in TRADITIONS:
            place["tradition"] = TRADITIONS[figure.measure]
            sources["tradition"] = _source(figure.source)
        elif figure.measure == "christians":
            place["christians"] = value
            sources["christians"] = _source(figure.source)
        else:
            place["figures"][figure.measure] = {"year": figure.year, "value": value}
            sources[figure.measure] = _source(figure.source)
    return Response({"places": list(found.values()), "sources": sources})


@api_view(["GET"])
def regions(request):
    texts = RegionText.objects.filter(language=_language(request)).select_related("region")
    return Response(
        [
            {"slug": t.region.slug, "name": t.name, "finished": t.finished}
            for t in texts.order_by("region__order")
        ]
    )


def _passage(passage, linker, seen) -> dict:
    return {
        "text": linker.runs(passage.text, seen),
        "sources": [_source(s) for s in [passage.source, *passage.also.all()]],
    }


def _guide_card(guide, photos) -> dict:
    return {
        "key": guide.key,
        "kind": guide.kind,
        "title": guide.title,
        "summary": guide.summary,
        "finished": guide.finished,
        "photo": photos.get(guide.photo),
        "stories": guide.stories,
    }


@api_view(["GET"])
def guides(request):
    """Every guide to the world church in this language, in order."""
    found = Guide.objects.filter(language=_language(request))
    photos = _chosen_photos([guide.photo for guide in found], _language(request))
    return Response([_guide_card(guide, photos) for guide in found])


def _guide_table(section, linker, seen) -> dict:
    """What a guide sets side by side: each row's name, then one passage for each column."""
    rows = {}
    for cell in section.passages.all():
        if cell.column is not None:
            rows.setdefault(cell.name, []).append(_passage(cell, linker, seen))
    return {
        "columns": section.columns,
        "rows": [{"name": name, "cells": cells} for name, cells in rows.items()],
    }


@api_view(["GET"])
def guide(request, key):
    """One guide in full, every passage and chart with its sources."""
    found = Guide.objects.filter(key=key, language=_language(request)).first()
    if found is None:
        raise Http404
    sections = found.sections.select_related("chart_source", "map_source").prefetch_related(
        "passages__source", "passages__also"
    )
    linker, seen = Linker(found.language), set()
    pictured = [part.photo for s in sections for part in (s, *s.passages.all())]
    photos = _chosen_photos([found.photo, *pictured], found.language)
    mapped = any(s.map_countries for s in sections)
    places = {p["slug"]: p for p in _places(found.language).values()} if mapped else {}
    return Response(
        {
            **_guide_card(found, photos),
            "languages": _languages(Guide.objects.filter(key=key)),
            "sections": [
                {
                    "title": s.title,
                    "photo": photos.get(s.photo),
                    "passages": [
                        # The name comes first on the page, so it takes the link.
                        {
                            "name": linker.runs(p.name, seen, words=False),
                            "when": p.when,
                            "photo": photos.get(p.photo),
                            **_passage(p, linker, seen),
                        }
                        for p in s.passages.all()
                        if p.column is None
                    ],
                    "table": _guide_table(s, linker, seen) if s.columns else None,
                    "chart": {
                        "title": s.chart_title,
                        "unit": s.chart_unit,
                        "rows": [{"label": label, "value": value} for label, value in s.chart_rows],
                        "source": _source(s.chart_source),
                    }
                    if s.chart_rows
                    else None,
                    "map": {
                        "title": s.map_title,
                        "places": [
                            {key: places[slug][key] for key in ("slug", "iso2", "name", "has_page")}
                            for slug in s.map_countries
                        ],
                        "source": _source(s.map_source),
                    }
                    if s.map_countries
                    else None,
                }
                for s in sections
            ],
        }
    )


@api_view(["GET"])
def family_tree(request):
    """The families of churches, each after the one it grew out of."""
    language = _language(request)
    guides = set(Guide.objects.filter(language=language).values_list("key", flat=True))
    branches = Branch.objects.filter(language=language).select_related("source")
    return Response(
        [
            {
                **{k: getattr(b, k) for k in ("key", "joins", "year", "when", "name", "text")},
                "parent": b.parent or None,
                "guide": b.guide if b.guide in guides else None,
                "sources": [_source(s) for s in [b.source, *b.also.all()]],
            }
            for b in branches.prefetch_related("also")
        ]
    )


def _article_cards(found, language) -> list[dict]:
    found = list(found)
    photos = _chosen_photos([article.photo for article in found], language)
    return [_article_card(article, photos) for article in found]


def _article_card(article, photos) -> dict:
    return {
        "key": article.key,
        "kind": article.kind,
        "title": article.title,
        "summary": article.summary,
        "finished": article.finished,
        "photo": photos.get(article.photo),
    }


@api_view(["GET"])
def articles(request):
    """Every article in this language, the oldest subject first.

    ``?kind=city`` gives one kind only, each with its countries and its tradition.
    """
    language = _language(request)
    found = Article.objects.filter(language=language)
    if not (kind := request.query_params.get("kind")):
        return Response(_article_cards(found, language))
    found = found.filter(kind=kind).prefetch_related("countries")
    names = _names(language)
    return Response(
        [
            {
                **card,
                "countries": _article_countries(article, names),
                "tradition": article.tradition,
            }
            for article, card in zip(found, _article_cards(found, language), strict=True)
        ]
    )


def _article_countries(article, names) -> list[dict]:
    return [
        {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk)} for c in article.countries.all()
    ]


@api_view(["GET"])
def article(request, key):
    """One article in full, what it is about, and everything on the site that mentions it."""
    language = _language(request)
    found = Article.objects.filter(key=key, language=language).first()
    if found is None:
        raise Http404
    linker, seen = Linker(language), {key}
    facts = found.facts.select_related("source").prefetch_related("also")
    sections = found.sections.prefetch_related("passages__source", "passages__also")
    written = [p.text for s in sections for p in s.passages.all()]
    named = linker.keys("\n".join(written)) - {key}
    here = linker.to(key)
    stories = [s.pk for s in _published(language) if found in linker.for_story(s)]
    names = _names(language)
    photos = _chosen_photos([found.photo, *found.gallery, *[s.photo for s in sections]], language)
    return Response(
        {
            **_article_card(found, photos),
            "languages": _languages(Article.objects.filter(key=key)),
            "gallery": [photos[name] for name in found.gallery if name in photos],
            "facts": [
                {
                    "label": f.label,
                    "text": f.text,
                    "sources": [_source(s) for s in [f.source, *f.also.all()]],
                }
                for f in facts
            ],
            "countries": _article_countries(found, names),
            "tradition": Guide.objects.filter(key=found.tradition, language=language)
            .values("key", "title")
            .first(),
            "people": [
                {"key": a.key, "title": a.title}
                for a in linker.articles
                if a.key in named and a.kind == Article.Kind.PERSON
            ],
            "sections": [
                {
                    "title": s.title,
                    "photo": photos.get(s.photo),
                    "passages": [
                        {**_passage(p, linker, seen), "quoted": p.quoted} for p in s.passages.all()
                    ],
                }
                for s in sections
            ],
            "linked_from": {
                "articles": [
                    {"key": a.key, "title": a.title}
                    for a in linker.articles
                    if a.key in here["articles"]
                ],
                "guides": Guide.objects.filter(key__in=here["guides"], language=language).values(
                    "key", "title"
                ),
                **{
                    kind: sorted(
                        CountryText.objects.filter(
                            country__in=here[kind], language=language
                        ).values("name", slug=F("country__slug")),
                        key=lambda place: fold(place["name"]),
                    )
                    for kind in ("countries", "histories")
                },
            },
            "stories": _stories(Story.objects.filter(pk__in=stories), language)[:5],
        }
    )


def _page_card(page, photos) -> dict:
    return {
        "key": page.key,
        "title": page.title,
        "summary": page.summary,
        "finished": page.finished,
        "photo": photos.get(page.photo),
    }


@api_view(["GET"])
def worship(request):
    """The pages on worship around the world, in order."""
    pages = WorshipPage.objects.filter(language=_language(request))
    photos = _chosen_photos([page.photo for page in pages], _language(request))
    return Response([_page_card(page, photos) for page in pages])


@api_view(["GET"])
def worship_page(request, key):
    """One page in full: its entries, every passage sourced, or the Lord's Prayer."""
    page = WorshipPage.objects.filter(key=key, language=_language(request)).first()
    if page is None:
        raise Http404
    linker, seen, names = Linker(page.language), set(), _names(page.language)
    entries = page.entries.select_related("words_source").prefetch_related(
        "countries", "passages__source", "passages__also"
    )
    photos = _chosen_photos([page.photo, *(e.photo for e in entries)], page.language)
    return Response(
        {
            **_page_card(page, photos),
            "entries": [
                {
                    **{name: getattr(e, name) for name in ("key", "group", "title", "place")},
                    "when": e.when,
                    # Only countries with a page of their own to go on to.
                    "countries": [
                        {"slug": c.slug, "name": names[c.pk]}
                        for c in e.countries.all()
                        if c.pk in names
                    ],
                    "photo": photos.get(e.photo),
                    "words": {
                        "text": e.words,
                        "language": e.words_language,
                        "english": e.words_english,
                        "note": e.words_note,
                        "source": _source(e.words_source),
                    }
                    if e.words
                    else None,
                    "passages": [_passage(p, linker, seen) for p in e.passages.all()],
                }
                for e in entries
            ],
            "prayers": [
                {
                    **{name: getattr(p, name) for name in ("tag", "rtl", "name", "own_name")},
                    **{name: getattr(p, name) for name in ("where", "text", "version", "rights")},
                    "source": _source(p.source),
                }
                for p in page.prayers.select_related("source")
            ],
        }
    )


@api_view(["GET"])
def photo_essays(request):
    """The stories told in pictures, in order."""
    essays = PhotoEssay.objects.filter(language=_language(request))
    photos = _chosen_photos([essay.photo for essay in essays], _language(request))
    return Response([_page_card(essay, photos) for essay in essays])


@api_view(["GET"])
def photo_essay(request, key):
    """One story in full: its pictures in order, each with its sourced text."""
    essay = PhotoEssay.objects.filter(key=key, language=_language(request)).first()
    if essay is None:
        raise Http404
    linker, seen, names = Linker(essay.language), set(), _names(essay.language)
    pictures = essay.pictures.select_related("source").prefetch_related("also")
    photos = _chosen_photos([essay.photo, *(p.photo for p in pictures)], essay.language)
    countries = {c.slug: c for c in Country.objects.filter(pk__in=names)}

    def place(name):
        """The country a photo is filed under, if it has a page to go on to."""
        country = countries.get(name.split("/")[0])
        return country and {"slug": country.slug, "name": names[country.pk], "has_page": True}

    return Response(
        {
            **_page_card(essay, photos),
            "pictures": [
                {
                    "title": p.title,
                    "photo": {**photos[p.photo], "country": place(p.photo)},
                    **_passage(p, linker, seen),
                }
                for p in pictures
            ],
        }
    )


@api_view(["GET"])
def region(request, slug):
    """A part of the world: its countries, its figures, and what we have written about it."""
    language = _language(request)
    text = RegionText.objects.filter(region__slug=slug, language=language).first()
    if text is None:
        raise Http404
    all_places = _places(language)
    countries = {pk: p for pk, p in all_places.items() if p["region"] == slug}
    figures = WorldFigure.objects.filter(
        country__in=countries, measure__in=["population", "christians", "pressure", *TRADITIONS]
    ).select_related("source")
    by_measure = {}
    for figure in figures:
        by_measure.setdefault(figure.measure, []).append(figure)

    def total(measure):
        """The sum over the region, and how many of its countries have a figure to add."""
        found = by_measure.get(measure)
        if not found:
            return None
        return {
            "value": float(sum(f.value for f in found)),
            "year": max(f.year for f in found),
            "countries": len(found),
            "source": _source(found[0].source),
        }

    # Open Doors ranks its whole list, so a country's rank counts the world, not the region.
    ranks = {
        row["slug"]: row["rank"]
        for ranking in _rankings(["pressure"], language)
        for row in ranking["rows"]
    }
    milestones = text.region.milestones.filter(language=language)
    return Response(
        {
            "slug": slug,
            "name": text.name,
            "in_sentence": text.in_sentence,
            "finished": text.finished,
            "languages": _languages(text.region.texts),
            "view": text.region.view,
            "places": list(countries.values()),
            "population": total("population"),
            "christians": total("christians"),
            # Pew's terms allow excerpts, not whole tables.
            "largest": [
                countries[f.country_id] | {"value": float(f.value)}
                for f in by_measure.get("christians", [])[:3]
            ],
            "traditions": [
                {
                    "tradition": name,
                    "countries": len(by_measure[measure]),
                    "source": _source(by_measure[measure][0].source),
                }
                for measure, name in TRADITIONS.items()
                if measure in by_measure
            ],
            "pressure": [
                countries[f.country_id]
                | {
                    "value": float(f.value),
                    "rank": ranks[countries[f.country_id]["slug"]],
                    "source": _source(f.source),
                }
                for f in by_measure.get("pressure", [])
            ],
            "milestones": [
                _milestone(e) for e in milestones.select_related("source").prefetch_related("also")
            ],
            "facts": _facts_from(countries, language),
            "prayer": _next_prayer(countries, language),
            "stories": _stories(Story.objects.filter(countries__in=countries).distinct(), language)[
                :10
            ],
        }
    )


def _facts_from(countries, language) -> list[dict]:
    """The first two facts of each country, so that none of them fills the page."""
    entries = Entry.objects.filter(
        country__in=countries, kind=Entry.Kind.FACT, language=language, order__lt=2
    ).select_related("source")
    return [
        {"country": _named(countries[e.country_id]), **_line(e)}
        for e in sorted(
            entries, key=lambda e: (fold(countries[e.country_id]["name"] or ""), e.order)
        )
        if countries[e.country_id]["has_page"]
    ]


def _named(place) -> dict:
    return {"slug": place["slug"], "name": place["name"]}


def _next_prayer(countries, language) -> dict | None:
    """The prayer for the country among these whose day comes first."""
    prayers = DayPrayer.objects.filter(country__in=countries, language=language)
    prayer = min(prayers, key=lambda p: countries[p.country_id]["day"], default=None)
    return prayer and {
        "day": countries[prayer.country_id]["day"],
        "in_sentence": prayer.in_sentence,
        "title": prayer.title,
        "text": prayer.text,
    }


@api_view(["GET"])
def topics(request):
    language = _language(request)
    texts = TopicText.objects.filter(language=language).select_related("topic")
    return Response([_topic(text, language) for text in texts.order_by("topic__order")])


def _topic(text, language) -> dict:
    return {
        "slug": text.topic.slug,
        "name": text.name,
        "headline": text.headline,
        "summary": text.summary,
        "finished": text.finished,
        "photo": _chosen_photos([text.topic.photo], language).get(text.topic.photo),
    }


@api_view(["GET"])
def topic(request, slug):
    """What every country's page, the spread map and the news have on one subject."""
    language = _language(request)
    text = (
        TopicText.objects.select_related("topic")
        .filter(topic__slug=slug, language=language)
        .first()
    )
    if text is None:
        raise Http404
    texts = CountryText.objects.filter(language=language).select_related("country")
    places = {t.country_id: {"slug": t.country.slug, "name": t.name} for t in texts}

    def about(rows):
        """SQLite can't look inside a list, and there are only a few hundred rows."""
        return [row for row in rows.filter(language=language) if slug in row.topics]

    def by_country(rows, show):
        rows = [row for row in about(rows) if row.country_id in places]
        rows.sort(key=lambda row: fold(places[row.country_id]["name"]))
        return [{"country": places[row.country_id], **show(row)} for row in rows]

    entries = Entry.objects.select_related("source")
    years = _history_years(language)
    return Response(
        _topic(text, language)
        | {
            "languages": _languages(text.topic.texts),
            "ranking": next(iter(_rankings([text.topic.measure], language)), None),
            "facts": by_country(entries.filter(kind=Entry.Kind.FACT), _line),
            "history": by_country(
                entries.filter(kind=Entry.Kind.HISTORY),
                lambda e: _line(e) | {"year": years[e.pk]},
            ),
            "milestones": [
                _milestone(e)
                for e in about(Milestone.objects.select_related("source").prefetch_related("also"))
            ],
            "prayers": by_country(Prayer.objects, lambda p: {"title": p.title, "text": p.text}),
            "stories": _stories(text.topic.stories, language)[:10],
        }
    )


@api_view(["GET"])
def news(request):
    """Published news from the whole world, newest first."""
    return Response(_stories(Story.objects, _language(request)))


@api_view(["GET"])
def story(request, key):
    """One published story. A draft is not found, like a story that doesn't exist."""
    found = _stories(Story.objects.filter(key=key), _language(request))
    if not found:
        raise Http404
    # A story has no "finished" switch: none of them is in search engines yet.
    published = Story.objects.filter(key=key, status=Story.Status.PUBLISHED)
    languages = dict.fromkeys(published.values_list("language", flat=True), False)
    return Response(found[0] | {"languages": languages})


@api_view(["GET"])
def news_sources(request):
    """Where the news desk looks for headlines, for the page on how stories are checked."""
    return Response(
        [
            {
                "name": feed.get("publisher") or feed["index"],
                "url": feed.get("home") or urljoin(feed["url"], "/"),
                "is_index": "index" in feed,
            }
            for feed in feeds()
        ]
    )


def _names(language) -> dict[int, str]:
    """The countries with a page in this language. The website names the others by code."""
    return dict(CountryText.objects.filter(language=language).values_list("country", "name"))


@api_view(["GET"])
def rankings(request):
    return Response(_rankings(RANKINGS, _language(request)))


def _rankings(measures, language) -> list[dict]:
    """The leading countries by each measure. Equal values share a rank."""
    names = _names(language)
    lists = {measure: [] for measure in measures}
    sources = {}
    figures = WorldFigure.objects.filter(measure__in=measures).select_related("country", "source")
    for figure in figures:
        rows = lists[figure.measure]
        sources[figure.measure] = figure.source
        value = float(figure.value)
        rank = len(rows) + 1
        # Open Doors ranks every country apart, by decimals it doesn't publish.
        if rows and rows[-1]["value"] == value and figure.measure != "pressure":
            rank = rows[-1]["rank"]
        if rank > RANKINGS[figure.measure]:
            continue
        rows.append(
            {
                "rank": rank,
                "slug": figure.country.slug,
                "iso2": figure.country.iso2,
                "name": names.get(figure.country_id),
                "year": figure.year,
                "value": value,
            }
        )
    return [
        {"measure": measure, "source": _source(sources[measure]), "rows": rows}
        for measure, rows in lists.items()
        if rows
    ]


@api_view(["GET"])
def needs(request):
    """Every country's figures for poverty, reading and internet use, and church workers
    by continent. A figure we don't have is left out."""
    names = _names(_language(request))
    places = {
        c.pk: {"slug": c.slug, "iso2": c.iso2, "name": names.get(c.pk), "figures": {}}
        for c in Country.objects.all()
    }
    sources, regions = {}, {}
    figures = WorldFigure.objects.filter(measure__in=[*NEEDS, "people_per_priest"])
    for figure in figures.select_related("source"):
        sources[figure.measure] = _source(figure.source)
        shown = {"year": figure.year, "value": float(figure.value)}
        if figure.country_id:
            places[figure.country_id]["figures"][figure.measure] = shown
        else:
            regions[figure.region] = shown
    return Response({"places": list(places.values()), "regions": regions, "sources": sources})


@api_view(["GET"])
def search(request):
    """Countries the query names, with their figures, then everything else that matches."""
    params = request.query_params
    kind = params.get("type")
    limit = params.get("limit", "")
    found = find(
        params.get("q", ""),
        _language(request),
        kind=kind if kind in KINDS else None,
        limit=int(limit) if limit.isdecimal() and len(limit) < 5 else 5,
    )
    found["named"] = [
        {
            "slug": text.country.slug,
            "name": text.name,
            "headline": text.headline,
            "finished": text.finished,
            "figures": [_figure(f) for f in text.country.figures.select_related("source")],
        }
        for text in found["named"]
    ]
    return Response(found)


@api_view(["GET"])
def prayers(request):
    """Each country's week of prayer, for the countries that have one in this language."""
    language = _language(request)
    photos = _lead_photos(language)
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "photo": photos.get(text.country_id),
                "prayers": _prayers(text.country, language),
            }
            for text in _by_name(emails.praying_countries(language))
        ]
    )


@api_view(["GET"])
def prayer_days(request):
    """Pray for the world, from the day numbered ``from`` (1 January 1970 is 0; default today).

    Gives ``count`` days, or one whole round of the world. ``full=1`` adds each country's
    background and figures. It needs a ``count``: Pew lets us show its figures, not its whole table.
    """
    language = _language(request)
    first, count = (request.query_params.get(name, "") for name in ("from", "count"))
    # Up to the year 2243, so that no number is too big for a date.
    day = EPOCH + timedelta(int(first)) if _is_short_number(first, 5) else emails.today()
    found = prayers_from(day, int(count) if _is_short_number(count, 2) else None, language)
    photos = _lead_photos(language)
    pages = set(CountryText.objects.filter(language=language).values_list("country_id", flat=True))
    full = request.query_params.get("full") == "1" and _is_short_number(count, 1)
    return Response(
        [
            {
                "day": (day - EPOCH).days,
                "slug": prayer.country.slug,
                "name": prayer.name,
                "in_sentence": prayer.in_sentence,
                "title": prayer.title,
                "text": prayer.text,
                "has_page": prayer.country_id in pages,
                "photo": photos.get(prayer.country_id),
                **(_behind(prayer) if full else {}),
            }
            for day, prayer in found
        ]
    )


# The figures beside a prayer, in the order a reader sees them.
PRAYER_FIGURES = ["population", "christian_share", "poverty", "pressure"]


def _behind(prayer) -> dict:
    """What stands behind a day's prayer: why we pray, some figures and what to pray for."""
    figures = prayer.country.world_figures.filter(measure__in=PRAYER_FIGURES)
    return {
        "background": [
            {"text": line.text, "sources": [_source(s) for s in [line.source, *line.also.all()]]}
            for line in prayer.background.select_related("source").prefetch_related("also")
        ],
        "points": prayer.points,
        "figures": [
            {
                "measure": f.measure,
                "year": f.year,
                "value": float(f.value),
                "source": _source(f.source),
            }
            for f in sorted(
                figures.select_related("source"), key=lambda f: PRAYER_FIGURES.index(f.measure)
            )
        ],
    }


def _is_short_number(text: str, digits: int) -> bool:
    return text.isascii() and text.isdecimal() and len(text) <= digits


@api_view(["GET"])
def moments(request):
    """Every country's mission moments, for the countries that have some in this language."""
    language = _language(request)
    texts = CountryText.objects.filter(language=language).select_related("country")
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "moments": found,
            }
            for text in _by_name(texts)
            if (found := _moments(text.country, language))
        ]
    )


def _address(request) -> str | None:
    """The email address in the request, if it is one."""
    address = str(request.data.get("email", "")).strip()
    try:
        validate_email(address)
    except ValidationError:
        return None
    return address if len(address) <= 254 else None


@api_view(["GET", "POST"])
def subscribe(request):
    """Whether readers can sign up for the daily prayer. A POST sends the link that confirms it."""
    if request.method == "GET":
        return Response({"open": emails.is_on()})
    if not emails.is_on():
        raise Http404
    address = _address(request)
    if address is None:
        return Response(status=400)
    if not emails.may_send_confirmation(address.lower()):
        return Response(status=429)
    return _ask_resend(emails.send_confirmation, address)


@api_view(["POST"])
def confirm(request):
    """The reader pressed the button on the page our link opens."""
    if not emails.is_on():
        raise Http404
    address = emails.read_token(str(request.data.get("token", "")))
    if address is None:
        return Response(status=400)
    return _ask_resend(emails.add_reader, address)


@api_view(["GET", "POST"])
def follow(request):
    """Whether readers can follow countries by email. A POST sends the link that confirms it."""
    if request.method == "GET":
        return Response({"open": emails.news_is_on()})
    if not emails.news_is_on():
        raise Http404
    address, asked = _address(request), request.data.get("countries")
    if address is None or not isinstance(asked, list) or len(asked) > emails.MOST_FOLLOWED:
        return Response(status=400)
    slugs = emails.followable([str(slug) for slug in asked])
    if not slugs:
        return Response(status=400)
    if not emails.may_send_confirmation(address.lower()):
        return Response(status=429)
    return _ask_resend(emails.send_news_confirmation, address, slugs)


@api_view(["POST"])
def confirm_follow(request):
    """The reader pressed the button on the page our link opens."""
    if not emails.news_is_on():
        raise Http404
    found = emails.read_news_token(str(request.data.get("token", "")))
    if found is None:
        return Response(status=400)
    return _ask_resend(emails.follow, *found)


# More than this in a day is somebody's program, not readers.
REPORTS_A_DAY = 200


@api_view(["POST"])
def report(request):
    """A reader tells us about a mistake. We keep their words and the page, nothing about them."""
    text = str(request.data.get("text", "")).strip()
    page = str(request.data.get("page", "")).strip()
    if not 10 <= len(text) <= 3000:
        return Response(status=400)
    if not emails.under("reports", REPORTS_A_DAY):
        return Response(status=429)
    # Only an address on this site: "//" would lead to another one.
    ours = page.startswith("/") and not page.startswith("//") and len(page) <= 300
    saved = Report.objects.create(page=page if ours else "", text=text)
    try:
        emails.tell_owner(saved)
    except emails.ResendError as error:
        # The report is safe in the admin, so the reader has nothing to do again.
        logger.error("tell_owner failed: %s", error)
    return Response(status=204)


@api_view(["GET"])
def ask(request):
    """Passages of ours that answer a question, word for word, with their sources."""
    found = answer(request.query_params.get("q", ""), _language(request))
    return Response(
        found
        | {
            "figures": [
                {"country": name, **_figure(figure)} for name, figure in found.pop("figures")
            ],
            "answers": [
                item | {"sources": [_source(s) if hasattr(s, "key") else s for s in sources]}
                for item in found.pop("answers")
                for sources in [item["sources"]]
            ],
        }
    )


def _ask_resend(action, *details) -> Response:
    try:
        action(*details)
    except emails.ResendError as error:
        logger.error("%s failed: %s", action.__name__, error)
        return Response(status=503)
    return Response(status=204)


@api_view(["GET"])
def facts(request):
    """Every country's sermon facts, for the countries that have some in this language."""
    language = _language(request)
    lines = {}
    entries = Entry.objects.filter(kind=Entry.Kind.FACT, language=language)
    for entry in entries.select_related("source"):
        lines.setdefault(entry.country_id, []).append(_line(entry))
    texts = CountryText.objects.filter(language=language, country__in=lines)
    photos = _lead_photos(language)
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "photo": photos.get(text.country_id),
                "facts": lines[text.country_id],
            }
            for text in _by_name(texts.select_related("country"))
        ]
    )
