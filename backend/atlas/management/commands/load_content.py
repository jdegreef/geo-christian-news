"""Load backend/content into the database. Runs on every deploy.

Country files are the truth: their figures, history, facts and prayers replace
what is stored. Stories are create-only, as drafts, because after that they
belong to the editors, and a deploy must never undo or publish their work.
"""

import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from atlas.church_year import falls_in
from atlas.models import (
    Album,
    Anniversary,
    Article,
    ArticleFact,
    ArticlePassage,
    ArticleSection,
    Branch,
    Chapter,
    ChildrensFact,
    ChildrensPage,
    Country,
    CountryText,
    DayPrayer,
    Entry,
    EssayPicture,
    Feast,
    Figure,
    Guide,
    GuidePassage,
    GuideSection,
    LongStory,
    LongStoryEvent,
    LordsPrayer,
    Milestone,
    Passage,
    Person,
    Photo,
    PhotoEssay,
    PhotoText,
    Prayer,
    PrayerBackground,
    Region,
    RegionText,
    Source,
    StateLine,
    Story,
    StoryLink,
    Topic,
    TopicText,
    WorldFigure,
    WorshipEntry,
    WorshipPage,
    WorshipPassage,
)
from learn import content as learn

CONTENT = settings.BASE_DIR / "content"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Load sources, countries, histories and draft stories from the content folder."

    @transaction.atomic
    def handle(self, *args, **options):
        for key, fields in read(CONTENT / "sources.json").items():
            Source.objects.update_or_create(key=key, defaults=fields)
        self.sources = {s.key: s for s in Source.objects.all()}

        # Every country in the world, so news can be about a place with no page yet.
        for slug, iso2 in read(CONTENT / "places.json").items():
            Country.objects.update_or_create(slug=slug, defaults={"iso2": iso2})

        self.load_regions(read(CONTENT / "regions.json"))
        self.load_topics(read(CONTENT / "topics.json"))
        self.load_world()

        country_files = sorted((CONTENT / "countries").glob("*.json"))
        for path in country_files:
            self.load_country(path.stem, read(path))
            country = Country.objects.get(slug=path.stem)
            self.load_history(path.stem, country)
            self.load_childrens_page(path.stem, country)
        self.load_photos()
        self.load_albums(read(CONTENT / "photo-albums.json"))
        self.load_prayer_year(read(CONTENT / "prayer-year.json"))
        self.load_milestones(read(CONTENT / "spread.json"))
        self.load_guides()
        self.load_family_tree(read(CONTENT / "family-tree.json"))
        self.load_articles()
        learn.load(self.sources)
        self.load_worship()
        self.load_photo_essays()

        created = sum(
            self.load_story(path.stem, read(path))
            for path in sorted((CONTENT / "news").glob("*.json"))
        )
        self.load_long_stories()
        self.load_anniversaries(read(CONTENT / "on-this-day.json"))
        self.load_feasts(read(CONTENT / "church-calendar.json"))
        self.check_topics()
        self.check_story_keys()
        self.stdout.write(f"{len(country_files)} countries, {created} new draft stories")

    def load_regions(self, regions):
        """The parts of the world, in the order we list them, and the countries in each."""
        Region.objects.exclude(slug__in=regions).delete()
        Country.objects.update(region=None)
        for order, (slug, data) in enumerate(regions.items()):
            region, _ = Region.objects.update_or_create(
                slug=slug, defaults={"order": order, "view": data["view"]}
            )
            Country.objects.filter(slug__in=data["countries"]).update(region=region)
            region.texts.all().delete()
            RegionText.objects.bulk_create(
                RegionText(
                    region=region, language=language, **{"in_sentence": text["name"], **text}
                )
                for language, text in data["languages"].items()
            )

    def load_topics(self, topics):
        # A topic keeps its row, because editors may have given it to a story.
        Topic.objects.exclude(slug__in=topics).delete()
        for order, (slug, data) in enumerate(topics.items()):
            topic, _ = Topic.objects.update_or_create(
                slug=slug,
                defaults={
                    "order": order,
                    "photo": data["photo"],
                    "measure": data.get("measure", ""),
                },
            )
            topic.texts.all().delete()
            TopicText.objects.bulk_create(
                TopicText(topic=topic, language=language, **text)
                for language, text in data["languages"].items()
            )

    def check_topics(self):
        """A misspelt topic would quietly leave a line off its page."""
        known = set(Topic.objects.values_list("slug", flat=True))
        for model in (Entry, Prayer, Milestone):
            for line in model.objects.exclude(topics=[]):
                if unknown := set(line.topics) - known:
                    raise CommandError(f"No such topic: {', '.join(unknown)}, in “{line}”")

    def load_world(self):
        """The figures behind the rankings and the needs map: one file for each measure."""
        countries = {c.slug: c for c in Country.objects.all()}
        figures = [
            WorldFigure(**{**f, "source": self.sources[f["source"]]})
            for f in read(CONTENT / "world/regions.json")
        ]
        for path in sorted((CONTENT / "world").glob("*.json")):
            if path.stem == "regions":
                continue
            data = read(path)
            figures += [
                WorldFigure(
                    country=countries[slug],
                    measure=data["measure"],
                    year=year,
                    value=value,
                    source=self.sources[data["source"]],
                )
                for slug, (year, value) in data["values"].items()
            ]
        WorldFigure.objects.all().delete()
        WorldFigure.objects.bulk_create(figures)

    def load_country(self, slug, data):
        country, _ = Country.objects.update_or_create(slug=slug, defaults={"iso2": data["iso2"]})
        country.figures.all().delete()
        country.entries.all().delete()
        country.state.all().delete()
        country.prayers.all().delete()
        Figure.objects.bulk_create(
            Figure(country=country, **{**f, "source": self.sources[f["source"]]})
            for f in data["figures"]
        )
        country.texts.exclude(language__in=data["languages"]).delete()
        for language, text in data["languages"].items():
            CountryText.objects.update_or_create(
                country=country,
                language=language,
                defaults={
                    **{k: text.get(k, "") for k in ("name", "headline", "summary")},
                    "other_names": text.get("other_names", []),
                    "finished": text.get("finished", False),
                },
            )
            for kind in Entry.Kind.values:
                Entry.objects.bulk_create(
                    Entry(
                        country=country,
                        kind=kind,
                        language=language,
                        order=order,
                        label=line.get("label", ""),
                        text=line["text"],
                        source=self.sources[line["source"]],
                        moment_prayer=line.get("moment", {}).get("prayer"),
                        moment_photo=line.get("moment", {}).get("photo", ""),
                        topics=line.get("topics", []),
                    )
                    for order, line in enumerate(text.get(kind, []))
                )
            for order, line in enumerate(text.get("state", [])):
                if line["aspect"] not in StateLine.Aspect.values:
                    raise CommandError(f"{slug}: no heading called {line['aspect']}")
                first, *also = [self.sources[key] for key in line["sources"]]
                StateLine.objects.create(
                    country=country,
                    language=language,
                    order=order,
                    aspect=line["aspect"],
                    text=line["text"],
                    source=first,
                ).also.set(also)
            Prayer.objects.bulk_create(
                Prayer(country=country, language=language, weekday=day, **prayer)
                for day, prayer in enumerate(text.get("prayers", []))
            )

    def load_prayer_year(self, data):
        """A prayer for each country in turn. A language may cover only some of them so far."""
        countries = {c.slug: c for c in Country.objects.all()}
        DayPrayer.objects.all().delete()
        for language, prayers in data["languages"].items():
            written = [slug for slug in data["order"] if slug in prayers]
            for place, slug in enumerate(written):
                fields = {"in_sentence": prayers[slug]["name"], **prayers[slug]}
                background = fields.pop("background", [])
                prayer = DayPrayer.objects.create(
                    country=countries[slug], language=language, place=place, **fields
                )
                for order, line in enumerate(background):
                    first, *also = (self.sources[key] for key in line["sources"])
                    PrayerBackground.objects.create(
                        prayer=prayer, order=order, text=line["text"], source=first
                    ).also.set(also)

    def load_photos(self):
        """Every country's photos, with or without a page, then the two shelves."""
        Photo.objects.all().delete()
        countries = {c.slug: c for c in Country.objects.all()}
        for path in sorted((CONTENT / "photos").glob("*.json")):
            if path.stem in Photo.Shelf.values:
                self.load_shelf(path, shelf=path.stem)
            else:
                self.load_shelf(path, country=countries[path.stem])

    def load_shelf(self, path, **place):
        for order, fields in enumerate(read(path)):
            texts = fields.pop("languages")
            photo = Photo.objects.create(order=order, **place, **fields)
            PhotoText.objects.bulk_create(
                PhotoText(photo=photo, language=language, **text)
                for language, text in texts.items()
            )

    def load_albums(self, albums):
        """The albums on the photos page, in order. A misspelt photo would quietly go missing."""
        known = {photo.key for photo in Photo.objects.select_related("country")}
        Album.objects.all().delete()
        for order, (slug, data) in enumerate(albums.items()):
            if unknown := {data["cover"], *data["photos"]} - known:
                raise CommandError(f"Album {slug} names photos we don't hold: {sorted(unknown)}")
            Album.objects.create(
                slug=slug,
                order=order,
                names=data["languages"],
                cover=data["cover"],
                photos=data["photos"],
            )

    def load_history(self, name, country):
        """The country's history page: chapters of sourced passages, and people."""
        path = CONTENT / "histories" / f"{name}.json"
        country.chapters.all().delete()
        country.people.all().delete()
        country.texts.update(history_summary="")
        for language, history in (read(path) if path.exists() else {}).items():
            country.texts.filter(language=language).update(history_summary=history["summary"])
            for order, fields in enumerate(history["chapters"]):
                passages = fields.pop("passages")
                chapter = Chapter.objects.create(
                    country=country, language=language, order=order, **fields
                )
                for place, passage in enumerate(passages):
                    first, *also = [self.sources[key] for key in passage["sources"]]
                    Passage.objects.create(
                        chapter=chapter, order=place, text=passage["text"], source=first
                    ).also.set(also)
            Person.objects.bulk_create(
                Person(
                    country=country,
                    language=language,
                    order=order,
                    **{**person, "source": self.sources[person["source"]]},
                )
                for order, person in enumerate(history["people"])
            )

    def load_milestones(self, milestones):
        """The animated map of how Christianity spread, in the order it is told."""
        Milestone.objects.all().delete()
        regions = {r.slug: r for r in Region.objects.all()}
        for order, fields in enumerate(milestones):
            latitude, longitude = fields["at"] or (None, None)
            first, *also = [self.sources[key] for key in fields["sources"]]
            for language, text in fields["languages"].items():
                Milestone.objects.create(
                    language=language,
                    order=order,
                    year=fields["year"],
                    latitude=latitude,
                    longitude=longitude,
                    faded=fields.get("faded", False),
                    region=regions[fields["region"]] if "region" in fields else None,
                    topics=fields.get("topics", []),
                    source=first,
                    **text,
                ).also.set(also)

    def load_guides(self):
        """The guides to the world church, in the order their list gives."""
        Guide.objects.all().delete()
        self.places = set(Country.objects.values_list("slug", flat=True))
        for order, key in enumerate(read(CONTENT / "guides.json")):
            data = read(CONTENT / "guides" / f"{key}.json")
            for language, fields in data["languages"].items():
                sections = fields.pop("sections")
                guide = Guide.objects.create(
                    key=key,
                    language=language,
                    kind=data["kind"],
                    order=order,
                    photo=data.get("photo", ""),
                    stories=data.get("stories", []),
                    **fields,
                )
                for place, section in enumerate(sections):
                    self.load_guide_section(guide, place, section)

    def load_guide_section(self, guide, order, fields):
        chart, spot, table = (fields.get(part) for part in ("chart", "map", "table"))
        extras = {}
        if chart:
            extras |= {f"chart_{name}": chart[name] for name in ("title", "unit", "rows")}
            extras["chart_source"] = self.sources[chart["source"]]
        if spot:
            if missing := set(spot["countries"]) - self.places:
                raise CommandError(f"{guide.key} maps unknown places: {', '.join(missing)}")
            extras |= {f"map_{name}": spot[name] for name in ("title", "countries")}
            extras["map_source"] = self.sources[spot["source"]]
        if table:
            extras["columns"] = table["columns"]
        section = GuideSection.objects.create(
            guide=guide,
            order=order,
            title=fields["title"],
            photo=fields.get("photo", ""),
            **extras,
        )
        passages = list(fields.get("passages", []))
        for row in table["rows"] if table else []:
            if len(row["cells"]) != len(table["columns"]):
                raise CommandError(f"{guide.key}: “{row['name']}” does not fill its table")
            for column, cell in enumerate(row["cells"]):
                passages.append({"name": row["name"], "column": column, **cell})
        for place, passage in enumerate(passages):
            first, *also = [self.sources[key] for key in passage["sources"]]
            GuidePassage.objects.create(
                section=section,
                order=place,
                source=first,
                **{name: value for name, value in passage.items() if name != "sources"},
            ).also.set(also)

    def load_worship(self):
        """Worship around the world: its pages in order, and what each one holds."""
        countries = {c.slug: c for c in Country.objects.all()}
        WorshipPage.objects.all().delete()
        for order, (key, data) in enumerate(read(CONTENT / "worship.json").items()):
            rows = read(CONTENT / "worship" / f"{key}.json")
            for language, fields in data["languages"].items():
                page = WorshipPage.objects.create(
                    key=key, language=language, order=order, photo=data["photo"], **fields
                )
                load = self.load_lords_prayer if key == "lords-prayer" else self.load_worship_entry
                for place, row in enumerate(r for r in rows if language in r["languages"]):
                    load(page, place, row, countries)

    def load_worship_entry(self, page, order, row, countries):
        text = dict(row["languages"][page.language])
        passages, words = text.pop("passages"), row.get("words", {})
        entry = WorshipEntry.objects.create(
            page=page,
            key=row["key"],
            order=order,
            photo=row.get("photo", ""),
            words=words.get("text", ""),
            words_language=words.get("language", ""),
            words_source=self.sources[words["source"]] if words else None,
            **text,
        )
        entry.countries.set([countries[slug] for slug in row["countries"]])
        for place, passage in enumerate(passages):
            first, *also = [self.sources[key] for key in passage["sources"]]
            WorshipPassage.objects.create(
                entry=entry, order=place, text=passage["text"], source=first
            ).also.set(also)

    def load_photo_essays(self):
        """Stories in pictures, in order. Each picture must be one that we hold."""
        held = {photo.key for photo in Photo.objects.select_related("country")}
        PhotoEssay.objects.all().delete()
        for order, (key, data) in enumerate(read(CONTENT / "photo-essays.json").items()):
            pictures = read(CONTENT / "photo-essays" / f"{key}.json")
            if missing := {data["photo"], *(p["photo"] for p in pictures)} - held:
                raise CommandError(f"{key}: we hold no photo {', '.join(sorted(missing))}")
            if not 10 <= len(pictures) <= 15:
                raise CommandError(f"{key} has {len(pictures)} pictures, not 10 to 15")
            for language, fields in data["languages"].items():
                essay = PhotoEssay.objects.create(
                    key=key, language=language, order=order, photo=data["photo"], **fields
                )
                for place, picture in enumerate(pictures):
                    first, *also = [self.sources[key] for key in picture["sources"]]
                    EssayPicture.objects.create(
                        essay=essay,
                        order=place,
                        photo=picture["photo"],
                        source=first,
                        **picture["languages"][language],
                    ).also.set(also)

    def load_lords_prayer(self, page, order, row, countries):
        LordsPrayer.objects.create(
            page=page,
            order=order,
            source=self.sources[row["source"]],
            **{
                name: value
                for name, value in row.items()
                if name in ("tag", "rtl", "own_name", "text", "version", "rights")
            },
            **row["languages"][page.language],
        )

    def load_family_tree(self, branches):
        """The family tree of the churches, in the order it is drawn, each after its parent."""
        Branch.objects.all().delete()
        placed = set()
        for order, fields in enumerate(branches):
            if missing := {fields.get("parent", ""), *fields.get("joins", {})} - {"", *placed}:
                raise CommandError(f"{fields['key']} comes before {', '.join(missing)}")
            placed.add(fields["key"])
            first, *also = [self.sources[key] for key in fields["sources"]]
            for language, text in fields["languages"].items():
                Branch.objects.create(
                    key=fields["key"],
                    language=language,
                    order=order,
                    parent=fields.get("parent", ""),
                    joins=fields.get("joins", {}),
                    year=fields["year"],
                    guide=fields.get("guide", ""),
                    source=first,
                    **text,
                ).also.set(also)

    def load_articles(self):
        """Articles on people, churches, places and more: one file for each."""
        countries = {c.slug: c for c in Country.objects.all()}
        kept = []
        for path in sorted((CONTENT / "articles").glob("*.json")):
            data = read(path)
            for language, fields in data["languages"].items():
                facts, sections = fields.pop("facts"), fields.pop("sections")
                # An article keeps its row, because editors may have given it to a story.
                article, _ = Article.objects.update_or_create(
                    key=path.stem,
                    language=language,
                    defaults={
                        "kind": data["kind"],
                        "year": data["year"],
                        "tradition": data.get("tradition", ""),
                        "photo": data.get("photo", ""),
                        "gallery": data.get("gallery", []),
                        **fields,
                    },
                )
                kept.append(article.pk)
                article.countries.set(countries[slug] for slug in data["countries"])
                article.facts.all().delete()
                article.sections.all().delete()
                for order, fact in enumerate(facts):
                    first, *also = [self.sources[key] for key in fact["sources"]]
                    ArticleFact.objects.create(
                        article=article,
                        order=order,
                        label=fact["label"],
                        text=fact["text"],
                        source=first,
                    ).also.set(also)
                for order, section in enumerate(sections):
                    part = ArticleSection.objects.create(
                        article=article,
                        order=order,
                        title=section["title"],
                        photo=section.get("photo", ""),
                    )
                    for place, passage in enumerate(section["passages"]):
                        first, *also = [self.sources[key] for key in passage["sources"]]
                        ArticlePassage.objects.create(
                            section=part,
                            order=place,
                            text=passage["text"],
                            quoted=passage.get("quoted", ""),
                            source=first,
                        ).also.set(also)
        Article.objects.exclude(pk__in=kept).delete()

    def load_childrens_page(self, name, country):
        """The country's page for children, in each language that has one."""
        path = CONTENT / "children" / f"{name}.json"
        country.childrens_pages.all().delete()
        for language, fields in (read(path) if path.exists() else {}).items():
            facts = fields.pop("facts")
            fields["capital_source"] = self.sources[fields["capital_source"]]
            page = ChildrensPage.objects.create(country=country, language=language, **fields)
            ChildrensFact.objects.bulk_create(
                ChildrensFact(
                    page=page, order=order, **{**fact, "source": self.sources[fact["source"]]}
                )
                for order, fact in enumerate(facts)
            )

    def load_long_stories(self):
        """The timelines of news that goes on for years, in the order their list gives."""
        countries = {c.slug: c for c in Country.objects.all()}
        LongStory.objects.all().delete()
        for order, key in enumerate(read(CONTENT / "timelines.json")):
            data = read(CONTENT / "timelines" / f"{key}.json")
            for language, fields in data["languages"].items():
                events = fields.pop("events")
                long_story = LongStory.objects.create(
                    key=key,
                    language=language,
                    order=order,
                    photo=data.get("photo", ""),
                    stories=data["stories"],
                    **fields,
                )
                long_story.countries.set(countries[slug] for slug in data["countries"])
                for event in events:
                    first, *also = [self.sources[k] for k in event.pop("sources")]
                    LongStoryEvent.objects.create(
                        long_story=long_story, source=first, **event
                    ).also.set(also)

    def load_anniversaries(self, days):
        """What happened on each day of the year."""
        Anniversary.objects.all().delete()
        for language, lines in days.items():
            for line in lines:
                month, day = map(int, line["day"].split("-"))
                first, *also = [self.sources[k] for k in line["sources"]]
                Anniversary.objects.create(
                    language=language,
                    month=month,
                    day=day,
                    year=line["year"],
                    text=line["text"],
                    page=line.get("page", ""),
                    source=first,
                ).also.set(also)

    def load_feasts(self, feasts):
        """The church's year: feasts, fasts and gatherings, and the rule for when each falls."""
        countries = {c.slug: c for c in Country.objects.all()}
        Feast.objects.all().delete()
        for key, data in feasts.items():
            falls_in(data["rule"], 2027)  # A rule we can't read stops the deploy here.
            first, *also = [self.sources[k] for k in data["sources"]]
            for language, text in data["languages"].items():
                feast = Feast.objects.create(
                    key=key, language=language, rule=data["rule"], source=first, **text
                )
                feast.also.set(also)
                feast.countries.set(countries[slug] for slug in data.get("countries", []))

    def check_story_keys(self):
        """A misspelt key would quietly leave a story off its timeline or explainer."""
        known = set(Story.objects.values_list("key", flat=True))
        for page in [*LongStory.objects.all(), *Guide.objects.exclude(stories=[])]:
            if unknown := set(page.stories) - known:
                raise CommandError(f"No such story: {', '.join(unknown)}, in “{page}”")

    def load_story(self, key, data):
        extras = ("background", "prayer", "reviewer_note")
        story, created = Story.objects.get_or_create(
            key=key,
            language=data["language"],
            defaults={k: data[k] for k in ("date", "headline", "summary")}
            | {k: data.get(k, "") for k in extras}
            | {"good_news": data.get("good_news", False)},
        )
        if created:
            story.countries.set(Country.objects.get(slug=slug) for slug in data["countries"])
            StoryLink.objects.bulk_create(StoryLink(story=story, **link) for link in data["links"])
        # A draft with no topics yet takes them from its file, even if it was loaded before.
        if story.status == Story.Status.DRAFT and not story.topics.exists():
            story.topics.set(Topic.objects.get(slug=slug) for slug in data.get("topics", []))
        # The same goes for the articles that explain it.
        if story.status == Story.Status.DRAFT and not story.articles.exists():
            story.articles.set(
                Article.objects.get(key=name, language=story.language)
                for name in data.get("articles", [])
            )
        # A photo isn't the editors' words, so the file decides it even after publication.
        photo = data.get("photo", "")
        if photo and photo != story.photo:
            folder, file = photo.split("/")
            country = None if folder == "home" else Country.objects.get(slug=folder)
            if not Photo.objects.filter(country=country, file=file).exists():
                raise CommandError(f"No such photo: {photo}, in the story “{key}”")
            story.photo = photo
            story.save(update_fields=["photo"])
        return created
