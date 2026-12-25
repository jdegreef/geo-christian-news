"""Load backend/content into the database. Runs on every deploy.

Country files are the truth: their figures, history, facts and prayers replace
what is stored. Stories are create-only, as drafts, because after that they
belong to the editors, and a deploy must never undo or publish their work.
"""

import json

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from atlas.models import (
    Country,
    CountryText,
    Entry,
    Figure,
    Photo,
    PhotoText,
    Prayer,
    Source,
    Story,
    StoryLink,
)

CONTENT = settings.BASE_DIR / "content"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Load sources, countries and draft stories from the content folder."

    @transaction.atomic
    def handle(self, *args, **options):
        for key, fields in read(CONTENT / "sources.json").items():
            Source.objects.update_or_create(key=key, defaults=fields)
        self.sources = {s.key: s for s in Source.objects.all()}

        # Every country in the world, so news can be about a place with no page yet.
        for slug, iso2 in read(CONTENT / "places.json").items():
            Country.objects.update_or_create(slug=slug, defaults={"iso2": iso2})

        country_files = sorted((CONTENT / "countries").glob("*.json"))
        for path in country_files:
            self.load_country(path.stem, read(path))
            self.load_photos(path.stem, Country.objects.get(slug=path.stem))
        self.load_photos("home", None)

        created = sum(
            self.load_story(path.stem, read(path))
            for path in sorted((CONTENT / "news").glob("*.json"))
        )
        self.stdout.write(f"{len(country_files)} countries, {created} new draft stories")

    def load_country(self, slug, data):
        country, _ = Country.objects.update_or_create(slug=slug, defaults={"iso2": data["iso2"]})
        country.figures.all().delete()
        country.entries.all().delete()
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
                    )
                    for order, line in enumerate(text.get(kind, []))
                )
            Prayer.objects.bulk_create(
                Prayer(country=country, language=language, weekday=day, **prayer)
                for day, prayer in enumerate(text.get("prayers", []))
            )

    def load_photos(self, name, country):
        """Photos of a country, or of the home page if `country` is None."""
        path = CONTENT / "photos" / f"{name}.json"
        Photo.objects.filter(country=country).delete()
        for order, fields in enumerate(read(path) if path.exists() else []):
            texts = fields.pop("languages")
            photo = Photo.objects.create(country=country, order=order, **fields)
            PhotoText.objects.bulk_create(
                PhotoText(photo=photo, language=language, **text)
                for language, text in texts.items()
            )

    def load_story(self, key, data):
        extras = ("background", "prayer", "reviewer_note")
        story, created = Story.objects.get_or_create(
            key=key,
            language=data["language"],
            defaults={k: data[k] for k in ("date", "headline", "summary")}
            | {k: data.get(k, "") for k in extras},
        )
        if created:
            story.countries.set(Country.objects.get(slug=slug) for slug in data["countries"])
            StoryLink.objects.bulk_create(StoryLink(story=story, **link) for link in data["links"])
        return created
