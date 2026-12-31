"""Answers a reader's question with our own sourced passages, word for word.

Nothing is written for the reader, so nothing can be made up: the answer is the passages that
share the question's rarest words, each with its sources. The opening lines of a guide or an
article count too; they have no sources of their own, because the page below them gives them.
A question that one of our guides asks too gets that guide's answer, and one about whether the
church is growing in a country gets its figures over the years.
When too little of the question is found in any passage, we say that we can't answer it.

How words match is search's (see search.py). The words a question uses for figures, and a few
more words that mean the same, are under "ask" in content/search.json.
"""

import re
from collections import Counter
from functools import lru_cache
from math import log

from .models import (
    Article,
    ArticleFact,
    ArticlePassage,
    CountryText,
    Entry,
    Figure,
    Guide,
    GuidePassage,
    Milestone,
    Passage,
    Person,
    StateLine,
    Story,
)
from .search import SAME, START, _named, _vocabulary, distinct, find, stem, words

MOST = 5
MOST_FROM_ONE_PAGE = 2
# How much of the question, by weight, a passage must hold to count as an answer to it.
ENOUGH = 0.6
HEADING = 0.8  # What a word in the page's or section's title is worth, against one in the text.
# A page about the very thing asked comes before a page that mentions it.
# Its opening lines come first of all, and need less of the question: the page has the rest.
OPENING, SUBJECT, MENTION = 2.2, 1.6, 0.7
ENOUGH_TO_OPEN = 0.4
# Anything much weaker than the best answer is noise beside it.
CLOSE = 0.6
# How much of two questions must be the same words, small ones too, for them to be one question.
SAME_QUESTION = 0.5
MOST_OF_THE_PAGE_ASKED_FOR = 3
COUNTS = ["christian_growth", "christians", "christian_share"]
NUMBER = re.compile(r"\d{2}")


def _items(language: str, texts: dict[int, CountryText]) -> list[dict]:
    """Every sourced passage, with the page it is on."""
    items = []

    def add(text, title, path, sources, countries=(), about="", date=None):
        named = [texts[pk] for pk in countries if pk in texts]
        items.append(
            {
                "text": text,
                "title": title,
                "path": path,
                "sources": sources,
                "date": date,
                "heading": f"{title} {about}",
                "countries": {t.country_id for t in named},
            }
        )

    def sources(row):
        return [row.source, *row.also.all()]

    place, index = None, 0
    entries = Entry.objects.filter(language=language, country__in=texts).select_related("source")
    for e in entries.order_by("country__slug", "kind", "order"):
        # A line's anchor is its place in its own list on the country page.
        index = index + 1 if place == (e.country_id, e.kind) else 0
        place = (e.country_id, e.kind)
        page = texts[e.country_id]
        text = f"{e.label}: {e.text}" if e.label else e.text
        path = f"/countries/{page.country.slug}#{e.kind}-{index}"
        add(text, page.name, path, [e.source], [e.country_id])
    today = StateLine.objects.filter(language=language, country__in=texts)
    for line in today.select_related("source").prefetch_related("also"):
        page = texts[line.country_id]
        path = f"/countries/{page.country.slug}#state-{line.aspect}"
        about = line.get_aspect_display()
        add(line.text, page.name, path, sources(line), [line.country_id], about)
    passages = Passage.objects.filter(chapter__language=language, chapter__country__in=texts)
    for p in passages.select_related("chapter", "source").prefetch_related("also"):
        page = texts[p.chapter.country_id]
        path = f"/countries/{page.country.slug}/history#chapter-{p.chapter.order}"
        about = f"{p.chapter.title} {p.chapter.period}"
        add(p.text, page.name, path, sources(p), [p.chapter.country_id], about)
    for p in Person.objects.filter(language=language, country__in=texts).select_related("source"):
        path = f"/countries/{texts[p.country_id].country.slug}/history#person-{p.order}"
        add(p.text, p.name, path, [p.source], [p.country_id], p.years)
    for page in Guide.objects.filter(language=language):
        add(page.summary, page.title, f"/guides/{page.key}", [])
    for page in Article.objects.filter(language=language).prefetch_related("countries"):
        countries = [c.pk for c in page.countries.all()]
        about = " ".join(page.names)
        add(page.summary, page.title, f"/articles/{page.key}", [], countries, about)
    guides = GuidePassage.objects.filter(section__guide__language=language)
    for p in guides.select_related("section__guide", "source").prefetch_related("also"):
        guide = p.section.guide
        path = f"/guides/{guide.key}#part-{p.section.order}"
        add(p.text, guide.title, path, sources(p), about=p.section.title)
    articles = ArticlePassage.objects.filter(section__article__language=language)
    for p in articles.select_related("section__article", "source").prefetch_related(
        "also", "section__article__countries"
    ):
        article = p.section.article
        about = " ".join([p.section.title, *article.names])
        path = f"/articles/{article.key}#part-{p.section.order}"
        countries = [c.pk for c in article.countries.all()]
        text = f"“{p.text}” ({p.quoted})" if p.quoted else p.text
        add(text, article.title, path, sources(p), countries, about)
    facts = ArticleFact.objects.filter(article__language=language)
    for f in facts.select_related("article", "source").prefetch_related(
        "also", "article__countries"
    ):
        countries = [c.pk for c in f.article.countries.all()]
        text, about = f"{f.label}: {f.text}", " ".join(f.article.names)
        add(text, f.article.title, f"/articles/{f.article.key}#facts", sources(f), countries, about)
    milestones = Milestone.objects.filter(language=language).select_related("source")
    for e in milestones.prefetch_related("also"):
        add(f"{e.when}: {e.text}", e.place, "/spread", sources(e))
    stories = Story.objects.filter(language=language, status=Story.Status.PUBLISHED)
    for s in stories.prefetch_related("links", "countries"):
        links = [{"publisher": x.publisher, "title": "", "url": x.url} for x in s.links.all()]
        countries = [c.pk for c in s.countries.all()]
        for text in filter(None, [s.summary, s.background]):
            add(text, s.headline, f"/news/{s.key}", links, countries, date=s.date)
    return items


def _shown(item: dict) -> dict:
    return {key: item[key] for key in ("text", "title", "path", "sources", "date")}


def _page_for(asked: list[str], items: list[dict], pages: dict, ignore: set, alike, language: str):
    """The place on our pages that asks the reader's own question, if there is one: a guide's
    title, one of its headings, or a wording listed in search.json. The words that matter must
    be the same in both, so "in Africa" never finds an answer about the whole world."""

    def meaning(word: str):
        root = stem(word, language)
        return next((i for i, group in enumerate(alike) if root in group), root)

    def telling(said):
        return {meaning(w) for w in said if w not in ignore}

    phrases = [(phrase, path) for path, listed in pages.items() for phrase in listed]
    for item in items:
        if item["path"].startswith("/guides/"):
            # An opening line stands for the page, any other for its own part of it.
            title = item["heading"][len(item["title"]) :] if item["sources"] else item["title"]
            phrases.append((title, item["path"]))
    ours = telling(asked)
    best, path = SAME_QUESTION, None
    for phrase, where in phrases:
        said = words(phrase)
        if not ours or telling(said) != ours:
            continue
        mine, theirs = ({meaning(w) for w in part} for part in (asked, said))
        share = len(mine & theirs) / len(mine | theirs)
        if share > best:
            best, path = share, where
    return path


def _counted(items: list[dict], ids: set, trend: dict[str, str], language: str) -> list[dict]:
    """The country page's own facts on how many Christians there are. Those that say good
    sources disagree come first, so one source's figures never stand as the whole answer."""
    subject, doubt, count = (
        {stem(w, language) for w in words(trend.get(key, ""))}
        for key in ("subject", "doubt", "count")
    )
    found = []
    for item in items:
        if "#fact-" in item["path"] and item["countries"] & ids:
            said = {stem(w, language) for w in distinct(item["text"])}
            if said & subject and said & (doubt | count):
                found.append((not said & doubt, item))
    return [item for _, item in sorted(found, key=lambda pair: pair[0])]


def _trend(wanted: set[str], named, trend: dict[str, str], language: str) -> list:
    """For "Is the church growing in Iran?": the figures for each year we have, oldest first.
    Only when the church is all that is asked about, never for "Is Islam growing in Iran?"."""
    moving, subject = (
        {stem(w, language) for w in words(trend.get(key, ""))} for key in ("moving", "subject")
    )
    if not wanted & moving or not wanted & subject or wanted - moving - subject:
        return []
    found = []
    for text in named:
        rows = Figure.objects.filter(
            country=text.country, measure__in=COUNTS, projection=False
        ).select_related("source")
        rows = sorted(rows, key=lambda f: (COUNTS.index(f.measure), f.year))
        # One year alone shows no change.
        if any(f.measure == "christian_growth" for f in rows) or any(
            len({f.year for f in rows if f.measure == measure}) > 1 for measure in COUNTS[1:]
        ):
            found += [(text.name, f) for f in rows]
    return found


def _figures(asked: set[str], wanted: set[str], named, own: dict, language: str):
    """The newest figures the question asks for, of the countries it names, and the words that
    asked for them. `wanted` leaves out the countries' names and the words we ignore."""
    found = _trend(wanted, named, own.get("trend", {}), language)
    if found:
        return found, wanted
    wanted, said = [], set()
    for measure, phrases in own.get("measures", {}).items():
        for phrase in phrases:
            stems = {stem(w, language) for w in words(phrase)}
            if stems <= asked:
                wanted.append(measure)
                said |= stems
                break
    found = []
    for text in named:
        rows = Figure.objects.filter(country=text.country, measure__in=wanted, projection=False)
        newest = {}
        for figure in rows.select_related("source"):  # Oldest first. Sources may disagree.
            kept = newest.setdefault(figure.measure, [])
            if kept and kept[0].year < figure.year:
                kept.clear()
            kept.append(figure)
        found += [(text.name, f) for measure in wanted for f in newest.get(measure, [])]
    return found, said


def answer(question: str, language: str) -> dict:
    # Search tidies the question and corrects a misspelt word.
    searched = find(question, language, limit=0)
    question = searched["query"]
    result = {
        "question": question,
        "corrected": searched["corrected"],
        "figures": [],
        "answers": [],
    }
    asked = words(searched["corrected"] or question)
    if len(question) < 2 or not asked:
        return result
    vocabulary = _vocabulary().get(language, {})
    own = vocabulary.get("ask", {})
    ignore = {*vocabulary.get("ignore", []), *own.get("ignore", [])}
    alike = [
        {stem(w, language) for w in words(group)}
        for group in [*vocabulary.get("synonyms", []), *own.get("synonyms", [])]
    ]
    texts = {
        t.country_id: t
        for t in CountryText.objects.filter(language=language)
        .select_related("country")
        .order_by("name")
    }
    named, rest = _named(asked, texts.values())
    stems = {stem(w, language) for w in asked}
    wanted = list(dict.fromkeys(w for w in rest if w not in ignore))
    result["figures"], said = _figures(
        stems, {stem(w, language) for w in wanted}, named, own, language
    )

    items = _items(language, texts)
    path = _page_for(asked, items, own.get("pages", {}), ignore, alike, language)
    if path:
        page = path.split("#")[0]
        # Its short answer, then the part that has the rest.
        found = [i for i in items if i["path"] == page]
        rest_of_it = [i for i in items if i["path"] == path and i not in found]
        if not rest_of_it:
            rest_of_it = [i for i in items if i["path"].startswith(f"{page}#")]
        result["answers"] = [_shown(i) for i in [*found, *rest_of_it][:MOST_OF_THE_PAGE_ASKED_FOR]]
        return result
    ids = {t.country_id for t in named}
    if named:
        spelt = [set(words(name)) for t in named for name in [t.name, *t.other_names]]
        items = [
            i for i in items if i["countries"] & ids or any(s <= distinct(i["text"]) for s in spelt)
        ]
    if not items or not (wanted or named):
        return result
    if not wanted:
        # Only a country's name: its own pages, not others that mention it.
        items = [i for i in items if i["countries"] & ids]
    most = MOST
    if result["figures"] and all(stem(w, language) in said for w in wanted):
        if any(f.measure in COUNTS for _, f in result["figures"]):
            for pk in ids:
                facts = _counted(items, {pk}, own.get("trend", {}), language)
                result["answers"] += [_shown(i) for i in facts[:MOST_FROM_ONE_PAGE]]
            if result["answers"]:
                return result
        # The figures are the answer. At most, add a line or two from the same country page.
        items = [i for i in items if "#fact-" in i["path"] and i["countries"] & ids]
        most = 2

    @lru_cache(maxsize=None)
    def worth(word: str, other: str) -> float:
        """How well a word of ours stands for a word of the question."""
        root, other_root = stem(word, language), stem(other, language)
        if word == other or root == other_root:
            return SAME
        if any(root in group and other_root in group for group in alike):
            return 0.8
        return START if len(word) > 4 and other.startswith(word) else 0

    held = [(distinct(i["text"]), distinct(i["heading"])) for i in items]
    ours = set().union(*(text | heading for text, heading in held))
    meanings = {w: {o: v for o in ours if (v := worth(w, o))} for w in wanted}

    def quality(word, text, heading):
        means = meanings[word]
        in_text = max((means[o] for o in text & means.keys()), default=0)
        return max(in_text, HEADING * max((means[o] for o in heading & means.keys()), default=0))

    matched = [{w: quality(w, *pair) for w in wanted} for pair in held]
    # A word few passages have says more about the question than one that most have.
    common = Counter(w for row in matched for w, q in row.items() if q)
    weight = {w: log(1 + len(items) / (common[w] or 0.5)) for w in wanted}
    whole = sum(weight.values())
    # Words such as "church" and "people" are in most titles, and say little about the subject.
    plain = {
        o for w in own.get("plain", []) for o in ours if stem(o, language) == stem(w, language)
    }
    telling = [w for w in wanted if w not in plain]

    def is_subject(item: dict) -> bool:
        """Whether the question is about the very thing the page is."""
        title = [w for w in words(item["title"]) if w not in ignore and w not in plain]
        met = [any(worth(a, w) == SAME for a in telling) for w in title]
        # The opening lines of a page are about all that its title names.
        return any(met) if not item["sources"] else bool(met) and all(met)

    counting = bool(set(asked) & set(own.get("numbers", [])))

    scored = []
    for item, row in zip(items, matched, strict=True):
        subject = is_subject(item)
        opens = subject and not item["sources"]
        enough = ENOUGH_TO_OPEN if opens else ENOUGH
        if whole and sum(weight[w] for w, q in row.items() if q) < enough * whole:
            continue
        score = sum(weight[w] * q for w, q in row.items())
        if counting and NUMBER.search(item["text"]):
            score *= 1.25
        if subject:
            score *= OPENING if opens else SUBJECT
        if ids and not item["countries"] & ids:
            score *= MENTION
        scored.append((score, item))
    scored.sort(key=lambda pair: -pair[0])  # Equals keep their order: country pages first.

    pages, seen = Counter(), set()
    for score, item in scored:
        if score < CLOSE * scored[0][0]:
            break
        page = item["path"].split("#")[0]
        if pages[page] == MOST_FROM_ONE_PAGE or item["text"] in seen:
            continue
        pages[page] += 1
        seen.add(item["text"])
        result["answers"].append(_shown(item))
        if len(result["answers"]) == most:
            break
    return result
