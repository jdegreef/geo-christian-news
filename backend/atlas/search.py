"""Search across countries, articles, guides, regions, topics, news, facts, history and prayers.

Every search reads the live rows, so a story appears when it is published and
is gone the moment it is taken down. Only the slow, pure step (splitting text
into words) is remembered between searches. The text is a few thousand short
lines, which keeps this quick and lets it forgive typos and half-typed words;
if it ever holds long articles, move the matching to Postgres full-text search.

A word matches as itself or another form of it ("missionary", "missionaries"),
as the start of a longer word ("ethi"), or as a synonym from content/search.json.
A word that matches nothing is corrected to the closest one we have, and the
answer says so. Words are split on spaces and punctuation, so a language written
without spaces needs its own splitting before it is added.
"""

import json
import re
import unicodedata
from dataclasses import dataclass
from difflib import get_close_matches
from functools import lru_cache

import snowballstemmer
from django.conf import settings

from learn.models import Course, FamilySheet, Path, Quiz, ReadingList, Word

from .models import (
    Article,
    Country,
    CountryText,
    DayPrayer,
    Entry,
    EssayPicture,
    Guide,
    LongStory,
    Passage,
    Person,
    Prayer,
    RegionText,
    StateLine,
    Story,
    TopicText,
    WorshipEntry,
)
from .persecution_content import subjects

KINDS = (
    "country",
    "article",
    "guide",
    "worship",
    "essay",
    "lesson",
    "topic",
    "story",
    "fact",
    "history",
    "prayer",
)
MAX_QUERY = 100
MAX_LIMIT = 500
MAX_NAMED = 3

# How much a match is worth, by how it matched and by where.
SAME, START, SYNONYM = 1.0, 0.6, 0.4
TITLE, COUNTRY, BODY = 3, 2, 1

WORD = re.compile(r"\d+(?:[.,]\d+)+|\w+")
STEMMERS = {"en": "english", "fr": "french", "es": "spanish", "pt": "portuguese", "ar": "arabic"}


def fold(word: str) -> str:
    """Lower case, without accents or the commas inside numbers."""
    letters = unicodedata.normalize("NFKD", word.casefold().replace(",", ""))
    return "".join(c for c in letters if not unicodedata.combining(c))


@lru_cache(maxsize=50_000)
def split(text: str) -> tuple[tuple[int, int, str], ...]:
    """Each word of ``text``: where it starts and ends, and its folded form."""
    return tuple((m.start(), m.end(), fold(m.group())) for m in WORD.finditer(text))


def words(text: str) -> list[str]:
    return [word for _, _, word in split(text)]


@lru_cache(maxsize=50_000)
def distinct(text: str) -> frozenset[str]:
    return frozenset(words(text))


@lru_cache(maxsize=50_000)
def stem(word: str, language: str) -> str:
    algorithm = STEMMERS.get(language)
    return snowballstemmer.stemmer(algorithm).stemWord(word) if algorithm else word


@lru_cache(maxsize=1)
def _vocabulary() -> dict:
    return json.loads((settings.BASE_DIR / "content" / "search.json").read_text(encoding="utf-8"))


@dataclass
class Item:
    kind: str
    country: dict | None  # Guides, regions and topics are about no single one.
    slugs: set[str]
    anchor: str
    title: str
    text: str
    searched: list[tuple[int, str]]
    date: object = None
    publisher: str = ""
    # The page under the country's that holds it; empty for the country page. With no country,
    # the page's whole address.
    page: str = ""


def _place(country: Country, text: CountryText | None) -> dict:
    """A country as an answer names it. With no page in this language it has no name here."""
    return {"slug": country.slug, "iso2": country.iso2, "name": text.name if text else None}


def _items(language: str, texts: dict[int, CountryText], kinds: dict[str, str]) -> list[Item]:
    """Everything a reader of ``language`` may see. Drafts never enter here."""
    items = [
        Item(
            "country",
            _place(text.country, text),
            {text.country.slug},
            "",
            text.name,
            text.headline,
            [(TITLE, " ".join([text.name, *text.other_names])), (BODY, text.headline)]
            + [(BODY, text.summary)],
        )
        for text in texts.values()
    ]

    # A region answers to all its countries, so a country with no page yet still leads somewhere.
    names = dict(DayPrayer.objects.filter(language=language).values_list("country__slug", "name"))
    regions = RegionText.objects.filter(language=language).select_related("region")
    for r in regions.prefetch_related("region__countries").order_by("region__order"):
        slugs = {c.slug for c in r.region.countries.all()}
        inside = ", ".join(sorted(names[slug] for slug in slugs if slug in names))
        searched = [(TITLE, r.name), (BODY, inside), (BODY, kinds.get("topic", ""))]
        items.append(
            Item(
                *("topic", None, slugs, "", r.name, inside, searched),
                page=f"regions/{r.region.slug}",
            )
        )
    for t in TopicText.objects.filter(language=language).select_related("topic"):
        searched = [(TITLE, t.name), (BODY, f"{t.headline} {t.summary}")]
        items.append(
            Item(
                *("topic", None, set(), "", t.name, t.headline, searched),
                page=f"topics/{t.topic.slug}",
            )
        )

    def add(kind, places, anchor, title, text, extra="", **fields):
        # A story has its own page; any other line is on its country's page, if there is one.
        if not places or (kind != "story" and places[0].pk not in texts):
            return
        named = [texts[p.pk] for p in places if p.pk in texts]
        names = " ".join(" ".join([t.name, *t.other_names]) for t in named)
        searched = [
            (TITLE, title),
            (COUNTRY, names),
            (BODY, text),
            (BODY, extra),
            (BODY, kinds.get(kind, "")),
        ]
        slugs = {p.slug for p in places}
        place = _place(places[0], texts.get(places[0].pk))
        items.append(Item(kind, place, slugs, anchor, title, text, searched, **fields))

    stories = Story.objects.filter(language=language, status=Story.Status.PUBLISHED)
    for s in stories.prefetch_related("countries", "links"):
        publishers = ", ".join(link.publisher for link in s.links.all())
        extra = " ".join([publishers, s.background, s.prayer])
        add(
            *("story", list(s.countries.all()), "", s.headline, s.summary, extra),
            date=s.date,
            publisher=publishers,
            page=f"news/{s.key}",
        )
    # A guide is found by any of its words, but listed once.
    guides = Guide.objects.filter(language=language).prefetch_related("sections__passages")
    for g in guides:
        body = " ".join(
            line
            for section in g.sections.all()
            for line in [section.title, *(f"{p.name} {p.text}" for p in section.passages.all())]
        )
        searched = [(TITLE, g.title), (COUNTRY, g.summary), (BODY, body)]
        searched.append((BODY, kinds.get("guide", "")))
        items.append(
            Item("guide", None, set(), "", g.title, g.summary, searched, page=f"guides/{g.key}")
        )
    for key, _, words in subjects(language):
        told = [p for s in words["sections"] for p in s["passages"]]
        body = " ".join(p["text"] for p in [*told, words["others"], words["thanks"]])
        searched = [(TITLE, words["title"]), (COUNTRY, words["summary"]), (BODY, body)]
        searched.append((BODY, kinds.get("guide", "")))
        items.append(
            Item(
                *("guide", None, set(), "", words["title"], words["summary"], searched),
                page=f"persecution/{key}",
            )
        )
    timelines = LongStory.objects.filter(language=language).prefetch_related("events")
    for t in timelines:
        body = " ".join(event.text for event in t.events.all())
        searched = [(TITLE, t.title), (COUNTRY, t.summary), (BODY, body)]
        searched.append((BODY, kinds.get("guide", "")))
        items.append(
            Item(
                *("guide", None, set(), "", t.title, t.summary, searched),
                page=f"news/timelines/{t.key}",
            )
        )
    articles = Article.objects.filter(language=language).prefetch_related(
        "facts", "sections__passages"
    )
    for a in articles:
        body = " ".join(
            [f"{f.label} {f.text}" for f in a.facts.all()]
            + [p.text for section in a.sections.all() for p in section.passages.all()]
        )
        searched = [(TITLE, " ".join([a.title, *a.names])), (COUNTRY, a.summary), (BODY, body)]
        searched.append((BODY, kinds.get("article", "")))
        items.append(
            Item(
                *("article", None, set(), "", a.title, a.summary, searched),
                page=f"articles/{a.key}",
            )
        )
    customs = WorshipEntry.objects.filter(page__language=language).select_related("page")
    for w in customs.prefetch_related("passages").order_by("page__order", "order"):
        body = " ".join([w.when, w.words_english, *(p.text for p in w.passages.all())])
        searched = [(TITLE, w.title), (COUNTRY, f"{w.place} {w.page.title}"), (BODY, body)]
        searched.append((BODY, kinds.get("worship", "")))
        items.append(
            Item(
                *("worship", None, set(), w.key, w.title, f"{w.page.title}: {w.place}", searched),
                page=f"worship/{w.page.key}",
            )
        )
    pictures = EssayPicture.objects.filter(essay__language=language).select_related("essay")
    for p in pictures.order_by("essay__order", "order"):
        searched = [(TITLE, p.title), (COUNTRY, p.essay.title), (BODY, p.text)]
        searched.append((BODY, kinds.get("essay", "")))
        items.append(
            Item(
                *("essay", None, set(), f"picture-{p.order + 1}", p.title, p.essay.title, searched),
                page=f"photo-essays/{p.essay.key}",
            )
        )
    items += _lessons(language, kinds.get("lesson", ""))
    place, index = None, 0
    entries = Entry.objects.filter(language=language).select_related("source", "country")
    for e in entries.order_by("country__slug", "kind", "order"):
        # A line's anchor is its place in its own list on the country page.
        index = index + 1 if place == (e.country_id, e.kind) else 0
        place = (e.country_id, e.kind)
        source = f"{e.source.publisher} {e.source.title}"
        add(
            *(e.kind, [e.country], f"{e.kind}-{index}", e.label, e.text, source),
            publisher=e.source.publisher,
        )
    # A line on the church today is a fact too, and a match opens its heading.
    today = StateLine.objects.filter(language=language).select_related("source", "country")
    for line in today.order_by("country__slug", "order"):
        source = f"{line.source.publisher} {line.source.title}"
        add(
            *("fact", [line.country], f"state-{line.aspect}", "", line.text, source),
            publisher=line.source.publisher,
        )
    # The history page is searched as history, and a match opens the chapter it is in.
    passages = Passage.objects.filter(chapter__language=language)
    for p in passages.select_related("chapter__country", "source").order_by(
        "chapter__country__slug", "pk"
    ):
        add(
            *("history", [p.chapter.country], f"chapter-{p.chapter.order}"),
            *(p.chapter.period, p.text, p.chapter.title),
            publisher=p.source.publisher,
            page="history",
        )
    for p in Person.objects.filter(language=language).select_related("country", "source"):
        add(
            *("history", [p.country], f"person-{p.order}", p.name, p.text),
            publisher=p.source.publisher,
            page="history",
        )
    prayers = Prayer.objects.filter(language=language).select_related("country")
    for p in prayers.order_by("country__slug", "weekday"):
        add("prayer", [p.country], f"prayer-{p.weekday}", p.title, p.text)
    return items


def _lessons(language: str, extra: str) -> list[Item]:
    """Everything in the learning centre: courses, quizzes, sheets, paths, words and books."""

    def item(page, title, text, body="", anchor=""):
        searched = [(TITLE, title), (COUNTRY, text), (BODY, body), (BODY, extra)]
        return Item("lesson", None, set(), anchor, title, text, searched, page=page)

    found = []
    for course in Course.objects.filter(language=language).prefetch_related("lessons__passages"):
        found.append(item(f"learn/{course.key}", course.title, course.summary))
        for lesson in course.lessons.all():
            body = " ".join(p.text for p in lesson.passages.all())
            page = f"learn/{course.key}/{lesson.number}"
            found.append(item(page, lesson.title, lesson.summary, f"{course.title} {body}"))
    for folder, model in (("quizzes", Quiz), ("family", FamilySheet)):
        for page in model.objects.filter(language=language):
            found.append(item(f"learn/{folder}/{page.key}", page.title, page.summary))
    for path in Path.objects.filter(language=language):
        found.append(item(f"learn/paths/{path.key}", path.title, path.summary))
    for w in Word.objects.filter(language=language):
        found.append(item("glossary", w.word, w.meaning, f"{w.more} {' '.join(w.forms)}", w.key))
    for books in ReadingList.objects.filter(language=language):
        titles = " ".join(f"{b['title']} {b['author']}" for b in books.books)
        found.append(item("learn/reading", books.title, books.summary, titles))
    return found


def _named(query: list[str], texts) -> tuple[list[CountryText], list[str]]:
    """The countries ``query`` spells out in full, and the words left over."""
    spellings = sorted(
        ((words(name), text) for text in texts for name in [text.name, *text.other_names]),
        key=lambda pair: -len(pair[0]),
    )
    places, rest = {}, list(query)
    for spelling, text in spellings:
        size = len(spelling)
        start = 0
        while size and start + size <= len(rest):
            if rest[start : start + size] == spelling:
                places.setdefault(start, text)
                rest[start : start + size] = [None] * size
            start += 1
    in_order = {text.pk: text for _, text in sorted(places.items(), key=lambda pair: pair[0])}
    return list(in_order.values())[:MAX_NAMED], [word for word in rest if word]


def _marked(text: str, hit: set[str]) -> list[dict]:
    """``text`` cut into runs, so the page can mark the matches without any HTML."""
    runs, end = [], 0
    for start, stop, word in split(text):
        if word in hit:
            if start > end:
                runs.append({"text": text[end:start], "mark": False})
            runs.append({"text": text[start:stop], "mark": True})
            end = stop
    if end < len(text):
        runs.append({"text": text[end:], "mark": False})
    return runs


def country_texts(language: str) -> dict[int, CountryText]:
    """Each country page in ``language``, by the country's id."""
    texts = CountryText.objects.filter(language=language).select_related("country")
    return {t.country_id: t for t in texts.order_by("name")}


@dataclass
class Matched:
    """What matched, best first, and how the query was read."""

    items: list[Item]
    hit: set[str]
    named: list[CountryText]
    corrected: str = ""
    partial: bool = False


def match(query: str, language: str, items: list[Item], texts, kinds: dict[str, str]) -> Matched:
    """The ``items`` that ``query`` asks for. A country it names keeps only that country's."""
    typed = split(query)
    settings_for = _vocabulary().get(language, {})
    ignore = set(settings_for.get("ignore", []))
    synonyms = [
        {stem(w, language) for w in words(group)} for group in settings_for.get("synonyms", [])
    ]
    known = set().union(*(distinct(text) for item in items for _, text in item.searched))

    @lru_cache(maxsize=None)
    def matches(word: str) -> dict[str, float]:
        """Every word we hold that ``word`` stands for, and how good a match it is."""
        root = stem(word, language)
        alike = set().union(*(group for group in synonyms if root in group))
        found = {}
        for other in known:
            other_root = stem(other, language)
            if other == word or other_root == root:
                found[other] = SAME
            elif len(word) > 1 and other.startswith(word):
                found[other] = START
            elif other_root in alike:
                found[other] = SYNONYM
        return found

    # Correct a word only when it means nothing here at all.
    meant = set(ignore).union(*(words(text) for text in kinds.values()))
    corrected, asked, partial = query, [], False
    for start, end, word in reversed(typed):
        if len(word) > 3 and word.isalpha() and word not in meant and not matches(word):
            # Few typos are in the first letter: "bibel" means "bible", never "libel".
            alike = sorted(w for w in known if w[0] == word[0])
            close = get_close_matches(word, alike, n=1, cutoff=0.8)
            if close:
                word = close[0]
                corrected = corrected[:start] + word + corrected[end:]
        asked.insert(0, word)

    named, rest = _named(asked, texts.values())
    if named:
        slugs = {text.country.slug for text in named}
        items = [i for i in items if i.kind != "country" and i.slugs & slugs]
    wanted = [w for w in rest if w not in ignore] or ([] if named else rest)
    wanted = list(dict.fromkeys(wanted))

    # Each item with how many of the words it has, and how well it has them.
    scored = []
    meanings = [matches(w) for w in wanted]
    for item in items:
        held = [(weight, distinct(text)) for weight, text in item.searched]
        best = [
            max((weight * how[h] for weight, hs in held for h in hs & how.keys()), default=0)
            for how in meanings
        ]
        scored.append((sum(b > 0 for b in best), sum(best), item))
    full = [row for row in scored if row[0] == len(wanted)]
    if not full and len(wanted) > 1:
        most = max((row[0] for row in scored), default=0)
        full = [row for row in scored if most and row[0] == most]
        partial = bool(full)
    full.sort(key=lambda row: -row[1])  # equals keep their order: newest news first

    return Matched(
        items=[item for _, _, item in full],
        hit=set().union(*meanings),
        named=named,
        corrected=corrected if corrected != query else "",
        partial=partial,
    )


def find(query: str, language: str, kind: str | None = None, limit: int = 5) -> dict:
    query = " ".join(query[:MAX_QUERY].split())
    result = {
        "query": query,
        "corrected": "",
        "partial": False,
        "named": [],
        "counts": dict.fromkeys(KINDS, 0),
        "hits": [],
    }
    if not split(query) or len(query) < 2:
        return result

    kinds = _vocabulary().get(language, {}).get("kinds", {})
    texts = country_texts(language)
    matched = match(query, language, _items(language, texts, kinds), texts, kinds)
    result["corrected"] = matched.corrected
    result["partial"] = matched.partial
    result["named"] = matched.named
    hit = matched.hit
    limit = min(limit, MAX_LIMIT)
    # Two passages of one chapter open the same place, so only the better match is listed.
    places = {}
    for item in matched.items:
        slug = item.country["slug"] if item.country else ""
        places.setdefault((item.kind, slug, item.page, item.anchor), item)
    for name in KINDS:
        rows = [item for item in places.values() if item.kind == name]
        result["counts"][name] = len(rows)
        if kind in (None, name):
            result["hits"] += [
                {
                    "type": item.kind,
                    "country": item.country,
                    "page": item.page,
                    "anchor": item.anchor,
                    "title": _marked(item.title, hit),
                    "text": _marked(item.text, hit),
                    "date": item.date,
                    "publisher": item.publisher,
                }
                for item in rows[:limit]
            ]
    return result
