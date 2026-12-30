"""The fact library: every short sourced line on the site, in one list to search and filter.

It holds the countries' facts, figures and history, the moments of the spread map and the facts
boxes of the articles. Nothing is written for it but the sentences for figures, which are in
content/library.json. Words match as they do in the site's search.
"""

from dataclasses import dataclass, field
from functools import cache
from hashlib import md5

from django.conf import settings
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import emails
from .management.commands.load_content import read
from .models import ArticleFact, DayPrayer, Entry, Figure, Milestone, TopicText
from .search import BODY, COUNTRY, MAX_QUERY, TITLE, Item, _marked, country_texts, match, split
from .views import _by_name, _language, _source

KINDS = ("fact", "number", "history", "moment", "article")
PAGE = 24


@cache
def _words() -> dict:
    return read(settings.BASE_DIR / "content/library.json")


@dataclass
class Fact(Item):
    """A line, where it is on the site, and what it rests on."""

    path: str = ""
    sources: list = field(default_factory=list)
    topics: list[str] = field(default_factory=list)


def _number(figure: Figure) -> str:
    value = float(figure.value)
    return f"{value:,.0f}" if value >= 1000 or value == int(value) else f"{value:g}"


def _facts(language: str, texts: dict, words: dict) -> list[Fact]:
    facts = []

    def add(kind, title, text, path, sources, countries=(), about="", topics=()):
        named = [texts[pk] for pk in countries if pk in texts]
        names = " ".join(" ".join([t.name, *t.other_names]) for t in named)
        published = " ".join(f"{s.publisher} {s.title}" for s in sources)
        facts.append(
            Fact(
                kind=kind,
                country=None,
                slugs={t.country.slug for t in named},
                anchor="",
                title=title,
                text=text,
                searched=[
                    # Every line of an article's box has its title, which must not win each time.
                    (COUNTRY if kind == "article" else TITLE, title),
                    (COUNTRY, f"{text} {about}"),
                    (BODY, names),
                    (BODY, f"{published} {words['kinds'][kind]}"),
                ],
                path=path,
                sources=sources,
                topics=list(topics),
            )
        )

    entries = Entry.objects.filter(language=language, country__in=texts).select_related("source")
    for e in entries.order_by("country__slug", "kind", "order"):
        page = texts[e.country_id]
        path = f"/countries/{page.country.slug}#{e.kind}-{e.order}"
        title = f"{page.name}, {e.label}" if e.label else page.name
        add(e.kind, title, e.text, path, [e.source], [e.country_id], topics=e.topics)

    in_sentence = dict(
        DayPrayer.objects.filter(language=language).values_list("country_id", "in_sentence")
    )
    for f in Figure.objects.filter(country__in=texts).select_related("source", "country"):
        sentence = words["projections" if f.projection else "numbers"].get(f.measure)
        # A fall in number needs other words, and the country's page has none of those.
        if not sentence or f.value < 0:
            continue
        name = texts[f.country_id].name
        place = in_sentence.get(f.country_id) or name
        text = sentence.format(value=_number(f), place=place, year=f.year)
        path = f"/countries/{f.country.slug}#numbers"
        add("number", name, text, path, [f.source], [f.country_id])

    moments = Milestone.objects.filter(language=language).select_related("source")
    for e in moments.prefetch_related("also"):
        title = f"{e.place}, {e.when}"
        add("moment", title, e.text, "/spread", [e.source, *e.also.all()], topics=e.topics)

    boxes = ArticleFact.objects.filter(article__language=language)
    for f in boxes.select_related("article", "source").prefetch_related(
        "also", "article__countries"
    ):
        add(
            *("article", f.article.title, f"{f.label}: {f.text}"),
            *(f"/articles/{f.article.key}#facts", [f.source, *f.also.all()]),
            [c.pk for c in f.article.countries.all()],
            about=" ".join(f.article.names),
        )
    return facts


@api_view(["GET"])
def library(request):
    """A page of facts, and how many there are of each kind for the same search."""
    params = request.query_params
    language = _language(request)
    words = _words().get(language)
    if words is None:
        raise Http404
    texts = country_texts(language)
    facts = _facts(language, texts, words)
    everything = len(facts)

    country, topic, kind = (params.get(key, "") for key in ("country", "topic", "kind"))
    if country:
        facts = [f for f in facts if country in f.slugs]
    if topic:
        facts = [f for f in facts if topic in f.topics]
    query = " ".join(params.get("q", "")[:MAX_QUERY].split())
    corrected, partial, hit = "", False, set()
    if split(query):
        matched = match(query, language, facts, texts, words["kinds"])
        facts, hit = matched.items, matched.hit
        corrected, partial = matched.corrected, matched.partial
    elif not country:
        # Nothing asked for: a new mixture every day, the same on every page of the list.
        day = emails.today().isoformat()
        facts.sort(key=lambda f: md5(f"{day}{f.path}{f.text}".encode()).digest())

    counts = {k: sum(f.kind == k for f in facts) for k in KINDS}
    if kind in KINDS:
        facts = [f for f in facts if f.kind == kind]
    pages = max(1, -(-len(facts) // PAGE))
    asked = params.get("page", "")
    page = min(pages, max(1, int(asked))) if asked.isdecimal() and len(asked) < 5 else 1
    topics = TopicText.objects.filter(language=language).select_related("topic")
    return Response(
        {
            "everything": everything,
            "query": query,
            "corrected": corrected,
            "partial": partial,
            "counts": counts,
            "page": page,
            "pages": pages,
            "found": len(facts),
            "countries": [
                {"slug": t.country.slug, "name": t.name} for t in _by_name(texts.values())
            ],
            "topics": [{"slug": t.topic.slug, "name": t.name} for t in topics.order_by("name")],
            "facts": [
                {
                    "kind": f.kind,
                    "title": _marked(f.title, hit),
                    "text": _marked(f.text, hit),
                    "path": f.path,
                    "sources": [_source(s) for s in f.sources],
                }
                for f in facts[(page - 1) * PAGE : page * PAGE]
            ],
        }
    )
