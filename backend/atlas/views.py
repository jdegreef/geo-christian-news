import logging

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection
from django.db.models import Exists, OuterRef
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import emails
from .models import Chapter, CountryText, Entry, Photo, PhotoText, Story
from .search import KINDS, find

logger = logging.getLogger(__name__)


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


def _photos(country, language) -> list[dict]:
    """A country's photos, or the home page's if `country` is None."""
    texts = (
        PhotoText.objects.filter(photo__in=Photo.objects.filter(country=country), language=language)
        .select_related("photo")
        .order_by("photo__order")
    )
    return [
        {
            "file": t.photo.file,
            "width": t.photo.width,
            "height": t.photo.height,
            "focus": t.photo.focus,
            "alt": t.alt,
            "caption": t.caption,
            "credit": t.photo.credit,
            "license": t.photo.license,
            "license_url": t.photo.license_url,
            "source_url": t.photo.source_url,
        }
        for t in texts
    ]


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
    texts = (
        CountryText.objects.filter(language=_language(request))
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
            "photos": _photos(place, language)[:1],
        }
    )


@api_view(["GET"])
def news(request):
    """Published news from the whole world, newest first."""
    return Response(_stories(Story.objects, _language(request)))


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
    return Response(
        [
            {
                "slug": text.country.slug,
                "name": text.name,
                "finished": text.finished,
                "prayers": _prayers(text.country, language),
            }
            for text in emails.praying_countries(language)
        ]
    )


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
