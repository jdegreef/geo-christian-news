import logging
from datetime import timedelta
from urllib.parse import urljoin

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection
from django.db.models import Exists, OuterRef
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import emails
from .feeds import feeds
from .models import (
    Chapter,
    ChildrensPage,
    Country,
    CountryText,
    Entry,
    Figure,
    Guide,
    Milestone,
    Photo,
    PhotoText,
    Story,
    WorldFigure,
)
from .prayer_year import EPOCH, prayers_from
from .search import KINDS, find

logger = logging.getLogger(__name__)


# How many places each ranking shows. Pew's terms allow excerpts, not whole tables.
RANKINGS = {"christians": 20, "christian_growth": 20, "christian_share": 20, "pressure": 50}
NEEDS = ("poverty", "literacy", "internet_share")


def _language(request) -> str:
    return request.query_params.get("language", "en")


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
    return {"label": entry.label, "text": entry.text, "source": _source(entry.source)}


def _lines(country, language, kind) -> list[dict]:
    entries = country.entries.filter(language=language, kind=kind).select_related("source")
    return [_line(e) for e in entries]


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
    texts = (
        PhotoText.objects.filter(photo__in=Photo.objects.filter(country=country), language=language)
        .select_related("photo")
        .order_by("photo__order")
    )
    return [_photo(t) for t in texts]


def _lead_photos(language) -> dict[int, dict]:
    """Each country's first photo, by the country's id."""
    texts = (
        PhotoText.objects.filter(photo__country__isnull=False, language=language)
        .select_related("photo")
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


def _stories(stories, language) -> list[dict]:
    """The published ones among ``stories``, newest first.

    A country with no page in this language has no name here; the website names
    it from its code.
    """
    stories = stories.filter(language=language, status=Story.Status.PUBLISHED).prefetch_related(
        "links", "countries"
    )
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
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
        .order_by("name")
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
            for text in texts
        ]
    )


@api_view(["GET"])
def country(request, slug):
    language = _language(request)
    text = _text_or_404(slug, language)
    place = text.country
    figures = place.figures.select_related("source")

    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "headline": text.headline,
            "summary": text.summary,
            "finished": text.finished,
            "figures": [_figure(f) for f in figures],
            "history": _lines(place, language, Entry.Kind.HISTORY),
            "has_childrens_page": place.childrens_pages.filter(language=language).exists(),
            "has_history_page": place.chapters.filter(language=language).exists(),
            "facts": _lines(place, language, Entry.Kind.FACT),
            "prayers": _prayers(place, language),
            "moments": _moments(place, language),
            "photos": _photos(place, language),
            "stories": _stories(place.stories, language)[:10],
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
    by_file = {photo["file"]: photo for photo in photos}
    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "summary": text.history_summary,
            "finished": text.finished,
            "chapters": [
                {
                    "period": c.period,
                    "title": c.title,
                    "photo": by_file.get(c.photo),
                    "passages": [
                        {
                            "text": p.text,
                            "sources": [_source(s) for s in [p.source, *p.also.all()]],
                        }
                        for p in c.passages.all()
                    ],
                }
                for c in chapters
            ],
            "timeline": _lines(place, language, Entry.Kind.HISTORY),
            "people": [
                {"name": p.name, "years": p.years, "text": p.text, "source": _source(p.source)}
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
    figures = place.figures.filter(
        measure__in=[Figure.Measure.POPULATION, Figure.Measure.CHILD_SHARE]
    )
    return Response(
        {
            "slug": place.slug,
            "name": text.name,
            "finished": page.finished,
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
    return Response(
        [
            {
                "year": e.year,
                "when": e.when,
                "place": e.place,
                "latitude": e.latitude,
                "longitude": e.longitude,
                "faded": e.faded,
                "text": e.text,
                "sources": [_source(s) for s in [e.source, *e.also.all()]],
            }
            for e in milestones
        ]
    )


def _guide_photo(guide) -> dict | None:
    """A guide borrows one of our photos. ``folder`` says where its file is."""
    if not guide.photo:
        return None
    folder, file = guide.photo.split("/")
    texts = PhotoText.objects.filter(language=guide.language, photo__file=file)
    text = (
        texts.filter(photo__country=None)
        if folder == "home"
        else texts.filter(photo__country__slug=folder)
    )
    text = text.select_related("photo").first()
    return {**_photo(text), "folder": folder} if text else None


def _guide_card(guide) -> dict:
    return {
        "key": guide.key,
        "kind": guide.kind,
        "title": guide.title,
        "summary": guide.summary,
        "finished": guide.finished,
        "photo": _guide_photo(guide),
    }


@api_view(["GET"])
def guides(request):
    """Every guide to the world church in this language, in order."""
    found = Guide.objects.filter(language=_language(request))
    return Response([_guide_card(guide) for guide in found])


@api_view(["GET"])
def guide(request, key):
    """One guide in full, every passage and chart with its sources."""
    found = Guide.objects.filter(key=key, language=_language(request)).first()
    if found is None:
        raise Http404
    sections = found.sections.select_related("chart_source").prefetch_related(
        "passages__source", "passages__also"
    )
    return Response(
        {
            **_guide_card(found),
            "sections": [
                {
                    "title": s.title,
                    "passages": [
                        {"text": p.text, "sources": [_source(x) for x in [p.source, *p.also.all()]]}
                        for p in s.passages.all()
                    ],
                    "chart": {
                        "title": s.chart_title,
                        "unit": s.chart_unit,
                        "rows": [{"label": label, "value": value} for label, value in s.chart_rows],
                        "source": _source(s.chart_source),
                    }
                    if s.chart_rows
                    else None,
                }
                for s in sections
            ],
        }
    )


@api_view(["GET"])
def news(request):
    """Published news from the whole world, newest first."""
    return Response(_stories(Story.objects, _language(request)))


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
    """The leading countries by each measure. Equal values share a rank."""
    names = _names(_language(request))
    lists = {measure: [] for measure in RANKINGS}
    sources = {}
    figures = WorldFigure.objects.filter(measure__in=RANKINGS).select_related("country", "source")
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
    return Response(
        [
            {"measure": measure, "source": _source(sources[measure]), "rows": rows}
            for measure, rows in lists.items()
            if rows
        ]
    )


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
            for text in emails.praying_countries(language)
        ]
    )


@api_view(["GET"])
def prayer_days(request):
    """Pray for the world, from the day numbered ``from`` (1 January 1970 is 0; default today).

    Gives ``count`` days, or one whole round of the world.
    """
    language = _language(request)
    first, count = (request.query_params.get(name, "") for name in ("from", "count"))
    # Up to the year 2243, so that no number is too big for a date.
    day = EPOCH + timedelta(int(first)) if _is_short_number(first, 5) else emails.today()
    found = prayers_from(day, int(count) if _is_short_number(count, 2) else None, language)
    photos = _lead_photos(language)
    pages = set(CountryText.objects.filter(language=language).values_list("country_id", flat=True))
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
            }
            for day, prayer in found
        ]
    )


def _is_short_number(text: str, digits: int) -> bool:
    return text.isascii() and text.isdecimal() and len(text) <= digits


@api_view(["GET"])
def moments(request):
    """Every country's mission moments, for the countries that have some in this language."""
    language = _language(request)
    texts = CountryText.objects.filter(language=language).select_related("country").order_by("name")
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "moments": found,
            }
            for text in texts
            if (found := _moments(text.country, language))
        ]
    )


@api_view(["GET", "POST"])
def subscribe(request):
    """Whether readers can sign up for the daily prayer. A POST sends the link that confirms it."""
    if request.method == "GET":
        return Response({"open": emails.is_on()})
    if not emails.is_on():
        raise Http404
    address = str(request.data.get("email", "")).strip()
    try:
        validate_email(address)
    except ValidationError:
        return Response(status=400)
    if len(address) > 254:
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


def _ask_resend(action, address) -> Response:
    try:
        action(address)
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
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "facts": lines[text.country_id],
            }
            for text in texts.select_related("country").order_by("name")
        ]
    )
