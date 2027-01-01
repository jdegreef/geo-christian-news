import json
import re
from datetime import UTC, date, datetime, timedelta
from email.utils import format_datetime
from io import StringIO
from itertools import pairwise
from unittest.mock import patch
from urllib.parse import unquote

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import signing
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import church_year, emails, feeds
from .links import Linker
from .management.commands import load_content
from .models import (
    Anniversary,
    Article,
    ArticlePassage,
    ArticleSection,
    Branch,
    Chapter,
    ChildrensPage,
    Country,
    CountryText,
    DayPrayer,
    Entry,
    Figure,
    Guide,
    GuidePassage,
    GuideSection,
    Lead,
    LongStory,
    Milestone,
    Passage,
    Photo,
    PhotoEssay,
    Prayer,
    Region,
    Report,
    Source,
    StateLine,
    Story,
    Topic,
    WorldFigure,
    WorshipEntry,
)
from .prayer_year import prayers_from
from .timeline import years_of
from .views import one_page_countries


class ContentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_superuser("editor", password="x")

    def nigeria(self, **params):
        return self.client.get("/api/countries/nigeria/", params)

    def publish(self, **filters):
        Story.objects.filter(**filters).update(
            status="published", reviewed_by=self.editor, reviewed_at=timezone.now()
        )

    def test_country_page_carries_a_source_for_every_claim(self):
        body = self.nigeria().json()
        claims = body["figures"] + body["history"] + body["facts"]
        self.assertTrue(claims)
        self.assertTrue(all(c["source"]["url"].startswith("https://") for c in claims))
        self.assertEqual(len(body["prayers"]), 7)

    def test_the_country_list_carries_each_lead_photo(self):
        for country in self.client.get("/api/countries/").json():
            page = self.client.get(f"/api/countries/{country['slug']}/").json()
            self.assertEqual(country["photo"], page["photos"][0])
            self.assertTrue(country["photo"]["credit"] and country["photo"]["license"])
        Photo.objects.all().delete()
        self.assertIsNone(self.client.get("/api/countries/").json()[0]["photo"])

    def finished_countries(self):
        listed = self.client.get("/api/countries/").json()
        return {c["slug"] for c in listed if c["finished"]}

    def test_search_engines_may_list_only_the_countries_the_owner_opened(self):
        first = "nigeria ethiopia dr-congo kenya ghana united-states united-kingdom brazil"
        then = "philippines india south-korea mexico egypt italy south-africa"
        self.assertEqual(self.finished_countries(), {*first.split(), *then.split()})

    def test_search_engines_may_list_only_the_guides_and_articles_the_owner_opened(self):
        guides = (
            "new-here catholic orthodox oriental-orthodox catholic-and-protestant "
            "women-who-shaped-the-church martyrs-and-witnesses great-revivals "
            "diaspora-churches mission-trips"
        )
        articles = (
            "augustine-of-hippo athanasius-of-alexandria council-of-nicaea east-west-schism "
            "francis-of-assisi catherine-of-siena lalibela the-reformation martin-luther "
            "john-calvin william-tyndale matteo-ricci john-wesley william-carey "
            "samuel-ajayi-crowther sojourner-truth pandita-ramabai azusa-street-revival "
            "albert-luthuli desmond-tutu"
        )
        for path, opened in (("guides", guides), ("articles", articles)):
            cards = self.client.get(f"/api/{path}/").json()
            self.assertEqual({c["key"] for c in cards if c["finished"]}, set(opened.split()), path)

    def test_a_page_is_unfinished_until_its_file_says_otherwise(self):
        before = self.finished_countries()
        command = load_content.Command()
        command.sources = {}
        text = {"name": "Testland", "finished": True}
        command.load_country(
            "testland",
            {"iso2": "XX", "figures": [], "languages": {"en": text, "fr": {"name": "T"}}},
        )
        self.assertEqual(self.finished_countries() - before, {"testland"})
        french = self.client.get("/api/countries/testland/?language=fr").json()
        self.assertIs(french["finished"], False)

    def test_a_translation_keeps_every_line_and_source_and_stays_out_of_search_engines(self):
        """The owner opens a translation only after a person has checked it."""
        entries = Entry.objects.order_by("country", "kind", "order")
        lines = ("country__slug", "kind", "order", "source", "topics", "moment_photo")
        passages = Passage.objects.order_by("chapter__country", "chapter__order", "order")
        cited = ("chapter__country__slug", "chapter__order", "order", "source")
        translated = CountryText.objects.exclude(language="en")
        for language in ("fr", "es", "pt"):
            self.assertEqual(translated.filter(language=language).count(), 15)
        self.assertFalse(translated.filter(finished=True).exists())
        for language in translated.values_list("language", flat=True).distinct():
            places = translated.filter(language=language).values("country")
            with self.subTest(language=language):
                ours = entries.filter(country__in=places)
                self.assertEqual(
                    list(ours.filter(language=language).values_list(*lines)),
                    list(ours.filter(language="en").values_list(*lines)),
                )
                ours = passages.filter(chapter__country__in=places)
                self.assertEqual(
                    list(ours.filter(chapter__language=language).values_list(*cited)),
                    list(ours.filter(chapter__language="en").values_list(*cited)),
                )

    def test_a_page_says_which_languages_it_is_in(self):
        for path in ("countries/kenya", "countries/kenya/history"):
            languages = self.client.get(f"/api/{path}/").json()["languages"]
            self.assertEqual(languages, {"en": True, "fr": False, "es": False, "pt": False})
        uganda = self.client.get("/api/countries/uganda/").json()
        self.assertEqual(uganda["languages"], {"en": False})

    def test_accents_do_not_change_the_order_of_countries(self):
        for path in ("countries", "prayers", "facts", "moments"):
            slugs = [c["slug"] for c in self.client.get(f"/api/{path}/?language=fr").json()]
            self.assertLess(slugs.index("ethiopia"), slugs.index("ghana"), path)

    def test_every_country_is_in_one_region_and_a_region_page_adds_up(self):
        self.assertFalse(Country.objects.filter(region=None).exists())
        listed = self.client.get("/api/regions/").json()
        self.assertFalse(any(r["finished"] for r in listed))
        pages = [self.client.get(f"/api/regions/{r['slug']}/").json() for r in listed]
        places = [p["slug"] for page in pages for p in page["places"]]
        self.assertEqual(len(places), len(set(places)))
        self.assertEqual(len(places), Country.objects.count())
        self.assertTrue(all(page["prayer"] and page["population"] for page in pages))

        africa = next(page for page in pages if page["slug"] == "west-africa")
        inside = {p["slug"] for p in africa["places"]}
        figures = WorldFigure.objects.filter(measure="christians", country__slug__in=inside)
        self.assertEqual(africa["christians"]["value"], float(sum(f.value for f in figures)))
        self.assertEqual(africa["christians"]["countries"], figures.count())
        self.assertEqual([p["slug"] for p in africa["largest"]][:2], ["nigeria", "ghana"])
        ranks = {r["measure"]: r["rows"] for r in self.client.get("/api/rankings/").json()}
        world = {row["slug"]: row["rank"] for row in ranks["pressure"]}
        self.assertEqual({p["slug"]: p["rank"] for p in africa["pressure"]}["nigeria"], 7)
        self.assertTrue(all(world[p["slug"]] == p["rank"] for p in africa["pressure"]))
        self.assertEqual(
            {f["country"]["slug"] for f in africa["facts"]}, {"nigeria", "ghana", "senegal"}
        )
        self.assertEqual(self.client.get("/api/regions/atlantis/").status_code, 404)
        self.assertEqual(self.client.get("/api/regions/west-africa/?language=xx").status_code, 404)

    def test_a_topic_gathers_sourced_lines_and_only_published_news(self):
        for listed in self.client.get("/api/topics/").json():
            with self.subTest(topic=listed["slug"]):
                self.assertIs(listed["finished"], False)
                self.assertTrue(listed["photo"]["credit"] and listed["photo"]["license"])
                body = self.client.get(f"/api/topics/{listed['slug']}/").json()
                lines = body["facts"] + body["history"]
                # A page with little on it is not worth a reader's visit.
                self.assertGreaterEqual(len(lines) + len(body["prayers"]), 15)
                self.assertTrue(all(x["source"]["url"].startswith("https://") for x in lines))
                self.assertTrue(all(x["country"]["name"] for x in lines))
                self.assertEqual(body["stories"], [])
        self.publish(key="plateau-arrests")
        body = self.client.get("/api/topics/persecution/").json()
        self.assertEqual([s["key"] for s in body["stories"]], ["plateau-arrests"])
        self.assertEqual(body["ranking"]["rows"][0]["slug"], "north-korea")
        self.assertEqual(self.client.get("/api/topics/persecution/?language=xx").status_code, 404)

    def test_every_history_line_can_be_placed_on_a_timeline(self):
        self.assertEqual(
            years_of(
                ["1st century", "About 66", "3rd–12th centuries", "1917–1918", "Soviet years"]
            ),
            [0, 66, 200, 1917, 1917],
        )
        self.assertEqual(years_of(["Middle Ages", "1500s"]), [1500, 1500])
        french = ["Ier siècle", "Vers 294", "IXe–XIe siècles", "XVIe siècle", "Années 1700"]
        self.assertEqual(years_of(french), [0, 294, 800, 1500, 1700])
        spanish = ["Siglo I", "Hacia 294", "Siglos IX a XI", "Siglo XVI", "Década de 1700"]
        self.assertEqual(years_of(spanish), [0, 294, 800, 1500, 1700])
        portuguese = ["Século I", "Cerca de 294", "Séculos IX a XI", "Século XVI"]
        self.assertEqual(years_of(portuguese), [0, 294, 800, 1500])
        # A line with no number in its date borrows its neighbour's, so each country's
        # lines must be in order. "16th century" may still follow "1517".
        for country in Country.objects.all():
            for language in country.texts.values_list("language", flat=True):
                with self.subTest(country=country.slug, language=language):
                    lines = country.entries.filter(kind=Entry.Kind.HISTORY, language=language)
                    years = years_of([line.label for line in lines])
                    self.assertTrue(all(b > a - 100 for a, b in pairwise(years)), years)
        history = self.client.get("/api/topics/persecution/").json()["history"]
        soviet = next(line for line in history if line["label"] == "Soviet years")
        self.assertEqual(soviet["year"], 1917)

    def test_an_editors_choice_of_topics_outlives_a_deploy(self):
        story = Story.objects.get(key="plateau-arrests")
        story.topics.set(Topic.objects.filter(slug="care"))
        call_command("load_content", verbosity=0)
        self.assertEqual([t.slug for t in story.topics.all()], ["care"])

    def test_a_misspelt_topic_stops_the_load(self):
        Prayer.objects.filter(pk=Prayer.objects.first().pk).update(topics=["bibel"])
        with self.assertRaisesMessage(CommandError, "bibel"):
            load_content.Command().check_topics()

    def test_places_can_be_browsed_by_tradition_size_and_need(self):
        body = self.client.get("/api/places/").json()
        places = {p["slug"]: p for p in body["places"]}
        self.assertEqual(len(places), Country.objects.count())
        self.assertEqual(places["ethiopia"]["tradition"], "orthodox")
        self.assertIsNone(places["somalia"]["tradition"])
        self.assertTrue(places["kenya"]["has_page"])
        self.assertFalse(places["benin"]["has_page"])
        self.assertEqual(places["senegal"]["name"], "Senegal")
        self.assertTrue(all(p["day"] for p in places.values()))
        self.assertTrue(all(s["url"].startswith("https://") for s in body["sources"].values()))

    def test_every_line_of_a_history_page_has_a_source(self):
        countries = self.client.get("/api/countries/").json()
        written = [c for c in countries if c["has_history_page"]]
        self.assertEqual(len(written), 65)
        for country in written:
            body = self.client.get(f"/api/countries/{country['slug']}/history/").json()
            self.assertIs(body["finished"], country["finished"])
            passages = [p for c in body["chapters"] for p in c["passages"]]
            sources = [s for p in passages for s in p["sources"]]
            sources += [line["source"] for line in body["timeline"] + body["people"]]
            self.assertTrue(passages and all(p["sources"] for p in passages))
            self.assertTrue(all(s["url"].startswith("https://") for s in sources))
            self.assertFalse(any("wikipedia" in s["url"] for s in sources))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Chapter.objects.first().passages.create(order=99, text="Unsourced")

    def test_the_church_today_covers_every_heading_with_sources(self):
        described = set(StateLine.objects.values_list("country__slug", flat=True))
        self.assertGreaterEqual(len(described), 10)
        for slug in described:
            lines = self.client.get(f"/api/countries/{slug}/").json()["state"]
            self.assertEqual({line["aspect"] for line in lines}, set(StateLine.Aspect.values))
            sources = [s for line in lines for s in line["sources"]]
            self.assertTrue(all(line["sources"] for line in lines))
            self.assertTrue(all(s["url"].startswith("https://") for s in sources))
            self.assertFalse(any("wikipedia" in s["url"] for s in sources))
        self.assertEqual(self.nigeria(language="xx").json().get("state", []), [])

    def test_every_mission_moment_finds_its_prayer_and_photo(self):
        marked = Entry.objects.filter(language="en", moment_prayer__isnull=False)
        body = self.client.get("/api/moments/").json()
        self.assertEqual(sum(len(c["moments"]) for c in body), marked.count())
        for country in body:
            page = self.client.get(f"/api/countries/{country['slug']}/").json()
            self.assertEqual(country["moments"], page["moments"])
            for moment in country["moments"]:
                self.assertIn(moment["fact"], page["facts"])
                self.assertIn(moment["prayer"], page["prayers"])
                self.assertTrue(moment["photo"]["credit"] and moment["photo"]["license"])
        self.assertEqual(self.client.get("/api/moments/?language=xx").json(), [])

    def test_every_photo_a_page_names_is_one_we_hold(self):
        held = {photo.key for photo in Photo.objects.select_related("country")}
        chosen = {
            c.photo if "/" in c.photo else f"{c.country.slug}/{c.photo}"
            for c in Chapter.objects.exclude(photo="").select_related("country")
        }
        for model in (Guide, GuideSection, GuidePassage, Article, ArticleSection):
            chosen |= set(model.objects.exclude(photo="").values_list("photo", flat=True))
        self.assertTrue(any(name.startswith("archive/") for name in chosen))
        self.assertLessEqual(chosen, held)

    def test_history_chapters_show_the_countrys_photos_and_the_archives(self):
        body = self.client.get("/api/countries/germany/history/").json()
        shown = {c["photo"]["folder"] for c in body["chapters"] if c["photo"]}
        self.assertEqual(shown, {"germany", "archive"})

    def test_the_archive_stays_off_the_photos_page(self):
        archived = Photo.objects.filter(shelf=Photo.Shelf.ARCHIVE).first()
        self.assertEqual(self.client.get(f"/api/photos/{archived.key}/").status_code, 404)
        shown = Photo.objects.exclude(shelf=Photo.Shelf.ARCHIVE).first()
        self.assertEqual(self.client.get(f"/api/photos/{shown.key}/").status_code, 200)

    def test_parts_of_guides_and_articles_carry_photos(self):
        for page in ("guides/lutheran", "articles/china-inland-mission"):
            with self.subTest(page=page):
                sections = self.client.get(f"/api/{page}/").json()["sections"]
                photos = [section["photo"] for section in sections if section["photo"]]
                self.assertTrue(photos and all(p["credit"] and p["license"] for p in photos))

    def test_childrens_pages_are_sourced_and_their_quiz_can_be_answered(self):
        listed = self.client.get("/api/children/").json()
        self.assertTrue(listed)
        for card in listed:
            with self.subTest(country=card["slug"]):
                self.assertIs(card["finished"], False)
                body = self.client.get(f"/api/countries/{card['slug']}/children/").json()
                self.assertTrue(body["photo"] and body["capital"] and body["prayer"])
                self.assertEqual(len(body["figures"]), 2)
                self.assertGreaterEqual(len(body["facts"]), 5)
                places = {fact["answer"] for fact in body["facts"]}
                self.assertGreater(len(places), 1, "The right answer is always in the same place")
                for fact in body["facts"]:
                    self.assertTrue(fact["source"]["url"].startswith("https://"))
                    self.assertEqual(len(set(fact["answers"])), 3)
                    self.assertLess(fact["answer"], 3)
        own = set(Photo.objects.values_list("country__slug", "file"))
        for page in ChildrensPage.objects.select_related("country"):
            chosen = {page.photo, *page.facts.exclude(photo="").values_list("photo", flat=True)}
            self.assertLessEqual({(page.country.slug, file) for file in chosen}, own)

    def test_childrens_pages_name_the_country_as_a_sentence_does(self):
        names = {
            slug: self.client.get(f"/api/countries/{slug}/children/").json()["in_sentence"]
            for slug in ("philippines", "kenya")
        }
        self.assertEqual(names, {"philippines": "the Philippines", "kenya": "Kenya"})

    def test_no_childrens_page_in_a_language_without_one(self):
        self.assertEqual(self.client.get("/api/children/?language=xx").json(), [])
        response = self.client.get("/api/countries/nigeria/children/?language=xx")
        self.assertEqual(response.status_code, 404)

    def test_every_line_and_chart_of_a_guide_has_a_source(self):
        cards = self.client.get("/api/guides/").json()
        self.assertEqual({c["kind"] for c in cards}, set(Guide.Kind.values))
        for card in cards:
            with self.subTest(guide=card["key"]):
                body = self.client.get(f"/api/guides/{card['key']}/").json()
                self.assertTrue(body["title"] and body["summary"] and body["sections"])
                for section in body["sections"]:
                    rows = section["table"]["rows"] if section["table"] else []
                    lines = [*section["passages"], *(cell for r in rows for cell in r["cells"])]
                    self.assertTrue(lines and all(line["sources"] for line in lines))
                    for figure in filter(None, (section["chart"], section["map"])):
                        self.assertTrue(figure["source"]["url"].startswith("https://"))
                    for row in section["chart"]["rows"] if section["chart"] else []:
                        self.assertIsInstance(row["value"], int | float)
        section = Guide.objects.first().sections.first()
        with self.assertRaises(IntegrityError), transaction.atomic():
            section.passages.create(order=99, text="Unsourced")
        with self.assertRaises(IntegrityError), transaction.atomic():
            section.guide.sections.create(order=99, title="x", chart_rows=[["Unsourced", 1]])
        with self.assertRaises(IntegrityError), transaction.atomic():
            section.guide.sections.create(order=99, title="x", map_countries=["kenya"])

    def test_a_guides_table_gives_every_row_a_cell_for_each_column(self):
        for card in self.client.get("/api/guides/").json():
            if card["kind"] != Guide.Kind.COMPARE:
                continue
            with self.subTest(guide=card["key"]):
                sections = self.client.get(f"/api/guides/{card['key']}/").json()["sections"]
                tables = [section["table"] for section in sections if section["table"]]
                self.assertTrue(tables)
                for table in tables:
                    sizes = {len(row["cells"]) for row in table["rows"]}
                    self.assertEqual(sizes, {len(table["columns"])})

    def test_every_guide_file_is_listed_and_finds_its_photo(self):
        folder = settings.BASE_DIR / "content" / "guides"
        listed = load_content.read(folder.with_suffix(".json"))
        self.assertEqual(sorted(listed), sorted(path.stem for path in folder.glob("*.json")))
        cards = {card["key"]: card for card in self.client.get("/api/guides/").json()}
        self.assertEqual(list(cards), listed)
        for guide in Guide.objects.exclude(photo=""):
            photo = cards[guide.key]["photo"]
            self.assertEqual(f"{photo['folder']}/{photo['file']}", guide.photo)
            self.assertTrue(photo["credit"] and photo["license"])

    def test_a_guide_to_people_heads_each_passage_and_links_the_name(self):
        guide = self.client.get("/api/guides/martyrs-and-witnesses/").json()
        passages = [p for section in guide["sections"] for p in section["passages"]]
        luwum = next(p for p in passages if p["name"][0]["text"] == "Janani Luwum")
        self.assertEqual(luwum["name"][0]["article"], "janani-luwum")
        self.assertIn("Uganda", luwum["when"])
        about = self.client.get("/api/articles/janani-luwum/").json()
        self.assertIn("martyrs-and-witnesses", [g["key"] for g in about["linked_from"]["guides"]])
        found = self.client.get("/api/search/?q=Rasalama&type=guide").json()
        pages = [hit["page"] for hit in found["hits"]]
        self.assertIn("guides/martyrs-and-witnesses", pages)

    def test_every_branch_of_the_family_tree_has_a_source_and_follows_its_parent(self):
        branches = self.client.get("/api/family-tree/").json()
        placed = {}
        for branch in branches:
            with self.subTest(branch=branch["key"]):
                self.assertTrue(branch["name"] and branch["when"] and branch["text"])
                self.assertTrue(branch["sources"])
                if branch["parent"]:
                    self.assertGreater(branch["year"], placed[branch["parent"]])
                for key, year in branch["joins"].items():
                    self.assertGreater(year, placed[key])
                placed[branch["key"]] = branch["year"]
        # Every guide that the file names is there to be read.
        self.assertEqual(
            {b["key"]: b["guide"] for b in branches},
            {b.key: b.guide or None for b in Branch.objects.all()},
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Branch.objects.create(key="x", language="en", order=99, year=1, name="x", text="x")
        self.assertEqual(self.client.get("/api/family-tree/?language=fr").json(), [])

    def test_every_worship_page_is_sourced_and_finds_its_photos(self):
        folder = settings.BASE_DIR / "content" / "worship"
        listed = load_content.read(folder.with_suffix(".json"))
        self.assertEqual(sorted(listed), sorted(path.stem for path in folder.glob("*.json")))
        cards = self.client.get("/api/worship/").json()
        self.assertEqual([card["key"] for card in cards], list(listed))
        for card in cards:
            with self.subTest(page=card["key"]):
                self.assertIs(card["finished"], False)
                self.assertTrue(card["photo"]["credit"] and card["photo"]["license"])
                body = self.client.get(f"/api/worship/{card['key']}/").json()
                self.assertTrue(body["entries"] or body["prayers"])
                for entry in body["entries"]:
                    self.assertTrue(
                        entry["passages"] and all(p["sources"] for p in entry["passages"])
                    )
                    self.assertTrue(entry["words"] is None or entry["words"]["note"])
        chosen = {e.pk: e.photo for e in WorshipEntry.objects.exclude(photo="")}
        held = {photo.key for photo in Photo.objects.all()}
        self.assertEqual(set(chosen.values()) - held, set())
        entry = WorshipEntry.objects.first()
        with self.assertRaises(IntegrityError), transaction.atomic():
            entry.passages.create(order=99, text="Unsourced")
        with self.assertRaises(IntegrityError), transaction.atomic():
            WorshipEntry.objects.filter(pk=entry.pk).update(words="Unsourced", words_source=None)

    def test_every_photo_essay_is_sourced_and_credited(self):
        folder = settings.BASE_DIR / "content" / "photo-essays"
        listed = load_content.read(folder.with_suffix(".json"))
        self.assertEqual(sorted(listed), sorted(path.stem for path in folder.glob("*.json")))
        cards = self.client.get("/api/photo-essays/").json()
        self.assertEqual([card["key"] for card in cards], list(listed))
        for card in cards:
            with self.subTest(essay=card["key"]):
                self.assertIs(card["finished"], False)
                pictures = self.client.get(f"/api/photo-essays/{card['key']}/").json()["pictures"]
                self.assertTrue(10 <= len(pictures) <= 15)
                for picture in pictures:
                    self.assertTrue(picture["title"] and picture["text"] and picture["sources"])
                    photo = picture["photo"]
                    self.assertTrue(photo["alt"] and photo["credit"] and photo["license"])
        essay = PhotoEssay.objects.first()
        with self.assertRaises(IntegrityError), transaction.atomic():
            essay.pictures.create(order=99, photo="x", title="x", text="Unsourced")
        self.assertEqual(self.client.get("/api/photo-essays/?language=fr").json(), [])
        self.assertEqual(self.client.get("/api/photo-essays/atlantis/").status_code, 404)
        found = self.client.get("/api/search/?q=lalibela&type=essay").json()["hits"]
        self.assertEqual(found[0]["page"], "photo-essays/churches-cut-from-rock")
        self.assertRegex(found[0]["anchor"], r"^picture-\d+$")

    def test_the_persecution_hub_is_sourced_and_holds_together(self):
        folder = settings.BASE_DIR / "content" / "persecution"
        hub = self.client.get("/api/persecution/").json()
        order = load_content.read(folder.with_suffix(".json"))["order"]
        self.assertEqual(sorted(order), sorted(path.stem for path in folder.glob("*.json")))
        self.assertEqual([card["key"] for card in hub["subjects"]], order)
        self.assertIs(hub["finished"], False)
        self.assertEqual(len(hub["week"]), 7)
        self.assertTrue(hub["photo"] and hub["pray_photo"] and hub["history_photo"])
        for line in [*hub["history"], hub["minute"]]:
            self.assertTrue(line["sources"], line)
        for figure in hub["figures"]:
            self.assertTrue(figure["source"] and figure["topic"] in order)
        for prayer in hub["week"]:
            self.assertIn(prayer["topic"], order)
        for key in order:
            with self.subTest(subject=key):
                subject = self.client.get(f"/api/persecution/{key}/").json()
                self.assertIs(subject["finished"], False)
                self.assertTrue(subject["photo"] and subject["pray"] and subject["act"])
                self.assertTrue(subject["others"]["sources"] and subject["thanks"]["sources"])
                # A passage with no source is our own advice. It belongs only on some pages.
                if subject["kind"] == "pressure":
                    for section in subject["sections"]:
                        for passage in section["passages"]:
                            self.assertTrue(passage["sources"], passage)
        self.assertEqual(self.client.get("/api/persecution/atlantis/").status_code, 404)
        self.assertEqual(self.client.get("/api/persecution/?language=fr").status_code, 404)
        found = self.client.get("/api/search/?q=forgive+persecutors").json()["hits"]
        self.assertTrue(any(hit["page"].startswith("persecution/") for hit in found))

    def test_every_country_on_the_list_has_a_profile(self):
        listed = self.client.get("/api/persecution/countries/").json()["countries"]
        self.assertEqual(len(listed), 50)
        for country in listed:
            with self.subTest(country=country["slug"]):
                profile = self.client.get(f"/api/persecution/countries/{country['slug']}/").json()
                self.assertTrue(profile["pray"] and profile["text"])
                self.assertTrue(all(passage["sources"] for passage in profile["text"]))
                # Open Doors' own total is the sum of the six parts, each rounded here.
                self.assertEqual(len(profile["parts"]), 6)
                self.assertAlmostEqual(sum(profile["parts"]), country["score"], delta=0.9)
                self.assertEqual(
                    profile["ranks"][-1], {"year": profile["year"], "rank": country["rank"]}
                )
        self.assertEqual(self.client.get("/api/persecution/countries/kenya/").status_code, 404)
        day = self.client.get("/api/persecution/day-of-prayer/").json()
        self.assertTrue(day["about"]["sources"] and day["children"]["sources"] and day["photo"])
        groups = self.client.get("/api/persecution/organisations/").json()["groups"]
        self.assertTrue(all(item["sources"] for group in groups for item in group["items"]))

    def test_the_lords_prayer_is_in_a_hundred_languages_we_may_quote(self):
        prayers = self.client.get("/api/worship/lords-prayer/").json()["prayers"]
        self.assertEqual(len({prayer["name"] for prayer in prayers}), 100)
        for prayer in prayers:
            with self.subTest(language=prayer["name"]):
                self.assertTrue(prayer["text"] and prayer["version"])
                self.assertRegex(prayer["rights"], r"CC0|CC BY|[Pp]ublic domain")
                self.assertNotIn("NC", prayer["rights"])
                # Jesus's words are cut from a longer quotation, so its closing mark must go too.
                self.assertNotRegex(prayer["text"], r"[.!?۔]['’‘](\s|$)|[\x7f-\x9f]")
                self.assertTrue(prayer["source"]["url"].startswith("https://"))

    def test_worship_is_found_by_country_and_by_search_but_only_in_its_language(self):
        here = self.client.get("/api/countries/fiji/").json()["worship"]
        self.assertIn("songs", {entry["page_key"] for entry in here})
        found = self.client.get("/api/search/?q=khachkar&type=worship").json()
        self.assertEqual([hit["page"] for hit in found["hits"]][:1], ["worship/art"])
        self.assertEqual(self.client.get("/api/worship/?language=fr").json(), [])
        self.assertEqual(self.client.get("/api/worship/songs/?language=fr").status_code, 404)

    def test_no_guides_in_a_language_without_them(self):
        self.assertEqual(self.client.get("/api/guides/?language=xx").json(), [])
        self.assertEqual(self.client.get("/api/guides/catholic/?language=xx").status_code, 404)

    def test_every_line_of_an_article_has_a_source(self):
        cards = self.client.get("/api/articles/").json()
        self.assertEqual({c["kind"] for c in cards}, set(Article.Kind.values))
        for card in cards:
            with self.subTest(article=card["key"]):
                body = self.client.get(f"/api/articles/{card['key']}/").json()
                self.assertGreaterEqual(len(body["facts"]), 3)
                self.assertTrue(body["sections"])
                # Nobody knows where some of the oldest documents were written.
                if card["kind"] != Article.Kind.DOCUMENT:
                    self.assertTrue(body["countries"])
                lines = [p for section in body["sections"] for p in section["passages"]]
                self.assertTrue(all(line["sources"] for line in [*body["facts"], *lines]))
        found = Article.objects.first()
        with self.assertRaises(IntegrityError), transaction.atomic():
            found.sections.first().passages.create(order=99, text="Unsourced")
        with self.assertRaises(IntegrityError), transaction.atomic():
            found.facts.create(order=99, label="x", text="Unsourced")

    # These have a page that lists them all, so readers find them without a mention elsewhere.
    IN_COLLECTIONS = {
        Article.Kind.CITY,
        Article.Kind.BUILDING,
        Article.Kind.SUNDAY,
        Article.Kind.SOCIETY,
    }

    def test_every_article_is_joined_to_the_rest_of_the_site(self):
        names = [n for a in Article.objects.all() for n in [a.title, *a.names]]
        self.assertEqual(len(names), len(set(names)), "One name can't mean two articles")
        guides = set(Guide.objects.values_list("key", flat=True))
        for article in Article.objects.all():
            with self.subTest(article=article.key):
                self.assertIn(article.tradition, {"", *guides})
                body = self.client.get(f"/api/articles/{article.key}/").json()
                self.assertEqual(bool(body["photo"]), bool(article.photo))
                if article.kind not in self.IN_COLLECTIONS:
                    self.assertTrue(any(body["linked_from"].values()), "Nothing mentions it")
                runs = [run for s in body["sections"] for p in s["passages"] for run in p["text"]]
                links = [run["article"] for run in runs if run["article"]]
                self.assertEqual(len(links), len(set(links)), "Only a first mention is a link")
                self.assertNotIn(article.key, links)

    def test_a_collection_shows_each_page_with_a_photo_and_its_countries(self):
        everything = self.client.get("/api/articles/").json()
        self.assertNotIn("countries", everything[0])
        for kind in sorted(self.IN_COLLECTIONS):
            cards = self.client.get("/api/articles/", {"kind": kind}).json()
            self.assertGreaterEqual(len(cards), 5)
            self.assertEqual(
                [c["key"] for c in cards], [c["key"] for c in everything if c["kind"] == kind]
            )
            for card in cards:
                with self.subTest(article=card["key"]):
                    self.assertTrue(card["countries"])
                    if kind == Article.Kind.SOCIETY:
                        self.assertTrue(card["tradition"], "It decides the group it is shown in")
                    else:
                        self.assertTrue(card["photo"])

    def test_every_photo_an_article_names_for_its_gallery_is_shown(self):
        for article in Article.objects.exclude(gallery=[]):
            with self.subTest(article=article.key):
                body = self.client.get(f"/api/articles/{article.key}/").json()
                shown = [f"{p['folder']}/{p['file']}" for p in body["gallery"]]
                self.assertEqual(shown, article.gallery)
                self.assertNotIn(article.photo, shown)

    def test_quotations_say_whose_words_they_are(self):
        self.assertEqual(Article.objects.get(key="didache").kind, Article.Kind.DOCUMENT)
        quoted = ArticlePassage.objects.exclude(quoted="")
        for article in Article.objects.filter(kind=Article.Kind.DOCUMENT):
            self.assertTrue(quoted.filter(section__article=article).exists(), article.key)
        for passage in quoted:
            wrapped = passage.text.startswith("“") and passage.text.endswith("”")
            self.assertFalse(wrapped, passage.text)

    def test_mentions_become_links_and_answer_what_links_here(self):
        body = self.client.get("/api/articles/john-wesley/").json()
        runs = [r for s in body["sections"] for p in s["passages"] for r in p["text"]]
        self.assertIn({"text": "Martin Luther", "article": "martin-luther"}, runs)
        self.assertIn("martin-luther", [p["key"] for p in body["people"]])
        here = self.client.get("/api/articles/martin-luther/").json()["linked_from"]
        self.assertIn({"key": "john-wesley", "title": "John Wesley"}, here["articles"])
        self.assertIn("lutheran", [g["key"] for g in here["guides"]])
        people = self.client.get("/api/countries/nigeria/history/").json()["people"]
        self.assertIn(
            "samuel-ajayi-crowther", [run["article"] for p in people for run in p["name"]]
        )
        histories = self.client.get("/api/articles/samuel-ajayi-crowther/").json()["linked_from"]
        self.assertIn("nigeria", [h["slug"] for h in histories["histories"]])
        countries = self.client.get("/api/countries/germany/").json()["articles"]
        self.assertIn("martin-luther", [a["key"] for a in countries])

    def test_a_name_must_match_whole_and_the_longest_name_wins(self):
        linker = Linker("en")
        self.assertEqual(
            linker.keys("Copts, Mosaic law and Nommensens"), {"coptic-orthodox-church"}
        )
        self.assertEqual(linker.keys("Pope John Paul II"), {"john-paul-ii"})
        self.assertEqual(linker.keys("Martin Luther King Jr. led the boycott."), set())
        text = "In 1521 Martin Luther spoke. Martin Luther wrote."
        runs = linker.runs(text, set())
        self.assertEqual("".join(run["text"] for run in runs), text)
        self.assertEqual([run["article"] for run in runs], [None, "martin-luther", None])
        self.assertEqual(Linker("fr").runs(text, set()), [{"text": text, "article": None}])

    def test_news_and_the_articles_that_explain_it_link_both_ways(self):
        story = Story.objects.get(key="archbishop-makhulu-dies")
        chosen = story.articles.get()
        story.background += " The Council of Nicaea met in 325."
        story.save()
        path = "/api/articles/council-of-nicaea/"
        self.assertEqual(self.client.get(path).json()["stories"], [], "Drafts stay hidden")
        story.reviewed_by = get_user_model().objects.create(username="checker")
        story.reviewed_at, story.status = timezone.now(), Story.Status.PUBLISHED
        story.save()
        call_command("load_content", stdout=StringIO())
        self.assertEqual(story.articles.get(), chosen, "A deploy keeps what editors chose")
        shown = next(s for s in self.client.get("/api/news/").json() if s["key"] == story.key)
        self.assertEqual(
            {a["key"] for a in shown["articles"]}, {"desmond-tutu", "council-of-nicaea"}
        )
        self.assertEqual(self.client.get(path).json()["stories"][0]["key"], story.key)

    def test_no_articles_in_a_language_without_them(self):
        self.assertEqual(self.client.get("/api/articles/?language=xx").json(), [])
        response = self.client.get("/api/articles/martin-luther/?language=xx")
        self.assertEqual(response.status_code, 404)

    def test_no_history_page_in_a_language_without_one(self):
        self.assertEqual(
            self.client.get("/api/countries/nigeria/history/?language=xx").status_code, 404
        )

    def test_every_moment_on_the_animated_map_has_a_source(self):
        moments = self.client.get("/api/spread/").json()
        self.assertGreater(len(moments), 60)
        self.assertTrue(all(m["sources"] and m["text"] and m["when"] for m in moments))
        years = [m["year"] for m in moments]
        self.assertEqual(years, sorted(years))
        # A church can only fade, or return, where the map has already shown one.
        shown = set()
        for m in moments:
            place = (m["latitude"], m["longitude"])
            self.assertTrue(place in shown or not m["faded"], m["place"])
            shown.add(place)
        self.assertEqual(self.client.get("/api/spread/?language=xx").json(), [])
        fields = {"language": "en", "year": 1, "when": "1", "place": "x", "text": "x"}
        with self.assertRaises(IntegrityError), transaction.atomic():
            Milestone.objects.create(order=998, **fields)
        source = Source.objects.first()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Milestone.objects.create(order=999, latitude=1, source=source, **fields)

    def test_photos_come_with_credit_in_the_readers_language_only(self):
        fields = {
            "country": Country.objects.get(slug="nigeria"),
            "order": 100,
            "file": "lagos",
            "width": 1600,
            "height": 1000,
            "credit": "A Photographer",
            "license": "CC BY 4.0",
            "source_url": "https://example.org/lagos",
        }
        photo = Photo.objects.create(**fields)
        photo.texts.create(language="en", alt="A street", caption="Lagos")
        self.assertEqual(self.nigeria().json()["photos"][-1]["credit"], "A Photographer")
        self.assertEqual(self.client.get("/api/home-photos/?language=xx").json(), [])
        with self.assertRaises(IntegrityError), transaction.atomic():
            Photo.objects.create(**{**fields, "order": 101, "credit": ""})
        with self.assertRaises(IntegrityError), transaction.atomic():
            Photo.objects.create(**{**fields, "order": 101, "country": None})

    def test_home_photos_are_not_a_countrys(self):
        home = self.client.get("/api/home-photos/").json()
        self.assertTrue(home)
        self.assertTrue(all(p["credit"] and p["license"] and p["alt"] for p in home))

    def test_every_photo_has_its_files(self):
        folder = settings.BASE_DIR.parent / "frontend/static/photos"
        for photo in Photo.objects.select_related("country"):
            for size in (800, 1600):
                file = folder / photo.folder / f"{photo.file}-{size}.webp"
                self.assertTrue(file.exists(), photo)

    def test_the_photos_page_shows_each_photo_once_a_page_at_a_time(self):
        first = self.client.get("/api/photos/").json()
        self.assertEqual(first["lead"]["folder"], "home")
        seen = [first["lead"]]
        for number in range(1, first["pages"] + 1):
            page = self.client.get(f"/api/photos/?page={number}").json()
            seen += page["photos"]
        self.assertEqual(len(seen), first["total"])
        addresses = {photo["source_url"] for photo in seen}
        self.assertEqual(len(addresses), len(seen))
        shown = Photo.objects.exclude(shelf=Photo.Shelf.ARCHIVE)
        self.assertEqual(addresses, set(shown.values_list("source_url", flat=True)))
        self.assertTrue(all(photo["country"] for photo in seen))
        for wrong in ("page=99", "page=0", "album=nonsense", "place=nonsense"):
            self.assertEqual(self.client.get(f"/api/photos/?{wrong}").status_code, 404, wrong)

    def test_the_photos_page_counts_what_a_choice_would_show(self):
        def total(**choice):
            return self.client.get("/api/photos/", choice).json()["total"]

        page = self.client.get("/api/photos/").json()
        for album in page["albums"]:
            self.assertEqual(album["count"], total(album=album["slug"]))
            self.assertTrue(album["cover"])
        page = self.client.get("/api/photos/?album=singing").json()
        for region in page["regions"]:
            self.assertEqual(region["count"], total(album="singing", place=region["slug"]))
            country = region["countries"][0]
            self.assertEqual(country["count"], total(album="singing", place=country["slug"]))
        # One address names either, so no two may share a name.
        self.assertFalse(Region.objects.filter(slug__in=Country.objects.values("slug")).exists())

    def test_one_photo_and_more_from_its_country(self):
        body = self.client.get("/api/photos/home/kenya-communion/").json()
        self.assertEqual(body["photo"]["country"]["name"], "Kenya")
        self.assertTrue(body["more"])
        self.assertTrue(all(photo["country"]["slug"] == "kenya" for photo in body["more"]))
        self.assertEqual(self.client.get("/api/photos/kenya/nonsense/").status_code, 404)

    def test_every_country_has_sourced_facts_and_valid_figures(self):
        for country in Country.objects.filter(texts__language="en"):
            with self.subTest(country=country.slug):
                facts = country.entries.filter(kind=Entry.Kind.FACT, language="en")
                self.assertGreaterEqual(facts.count(), 10)
                self.assertGreaterEqual(facts.values("source").distinct().count(), 4)
        measures = set(Figure.objects.values_list("measure", flat=True))
        self.assertLessEqual(measures, set(Figure.Measure.values))
        shares = Figure.objects.filter(measure__endswith="_share")
        self.assertFalse(shares.exclude(value__range=(0, 100)).exists())

    def test_rankings_run_from_the_top_with_one_source_each(self):
        found = {r["measure"]: r for r in self.client.get("/api/rankings/").json()}
        self.assertEqual(
            list(found), ["christians", "christian_growth", "christian_share", "pressure"]
        )
        self.assertEqual(found["christians"]["rows"][0]["slug"], "united-states")
        for ranking in found.values():
            values = [row["value"] for row in ranking["rows"]]
            self.assertEqual(values, sorted(values, reverse=True))
            self.assertTrue(ranking["source"]["url"].startswith("https://"))
        # Equal values share a rank, and the next one skips.
        shares = [row["rank"] for row in found["christian_share"]["rows"]]
        self.assertEqual(shares[:3], [1, 1, 3])
        # Open Doors ranks countries with equal scores apart.
        pressure = found["pressure"]["rows"]
        self.assertEqual([row["rank"] for row in pressure], list(range(1, 51)))
        self.assertEqual([row["slug"] for row in pressure[4:6]], ["eritrea", "syria"])

    def test_needs_cover_every_country_and_leave_gaps_open(self):
        body = self.client.get("/api/needs/").json()
        places = {p["slug"]: p for p in body["places"]}
        self.assertEqual(len(places), Country.objects.count())
        self.assertNotIn("poverty", places["afghanistan"]["figures"])
        self.assertEqual(places["nigeria"]["name"], "Nigeria")
        self.assertIsNone(places["afghanistan"]["name"])
        self.assertEqual(set(body["regions"]), {"africa", "america", "asia", "europe", "oceania"})
        measures = {m for p in body["places"] for m in p["figures"]} | {"people_per_priest"}
        self.assertEqual(measures, set(body["sources"]))

    def test_world_figures_agree_with_country_pages(self):
        """Same measure, source and year: the two files must not drift apart."""
        checked = 0
        for world in WorldFigure.objects.filter(country__isnull=False):
            for figure in Figure.objects.filter(
                country=world.country, measure=world.measure, source=world.source, year=world.year
            ):
                checked += 1
                self.assertEqual(world.value, figure.value, world)
        self.assertGreater(checked, 10)

    def test_every_source_states_its_terms_and_none_is_wikipedia(self):
        self.assertFalse(Source.objects.filter(url__icontains="wikipedia").exists())
        # These four came with the first version, before terms were recorded.
        unrecorded = {"missio-nexus", "dacb-townsend", "bu-crowther", "wycliffe-crowther"}
        self.assertEqual(
            set(Source.objects.filter(terms="").values_list("key", flat=True)), unrecorded
        )

    def test_drafts_are_not_public(self):
        self.assertTrue(Story.objects.exists())
        self.assertEqual(self.nigeria().json()["stories"], [])

    def test_a_story_cannot_be_published_without_a_reviewer(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Story.objects.update(status="published")

    def test_admin_publish_records_the_reviewer(self):
        self.client.force_login(self.editor)
        story = Story.objects.get(key="plateau-arrests")
        self.client.post(
            reverse("admin:atlas_story_changelist"),
            {"action": "publish", "_selected_action": [story.pk]},
        )
        story.refresh_from_db()
        self.assertEqual(story.reviewed_by, self.editor)
        self.assertEqual([s["key"] for s in self.nigeria().json()["stories"]], ["plateau-arrests"])

    def test_admin_does_not_publish_a_story_with_no_link(self):
        self.client.force_login(self.editor)
        story = Story.objects.get(key="plateau-arrests")
        story.links.all().delete()
        self.client.post(
            reverse("admin:atlas_story_changelist"),
            {"action": "publish", "_selected_action": [story.pk]},
        )
        story.refresh_from_db()
        self.assertEqual(story.status, "draft")

    def edit(self, story, **changes):
        link = story.links.first()
        data = {
            "key": story.key,
            "language": story.language,
            "countries": [c.pk for c in story.countries.all()],
            "date": story.date,
            "headline": story.headline,
            "summary": story.summary,
            "links-TOTAL_FORMS": 1,
            "links-INITIAL_FORMS": 1,
            "links-0-id": link.pk,
            "links-0-story": story.pk,
            "links-0-publisher": link.publisher,
            "links-0-url": link.url,
        } | changes
        response = self.client.post(reverse("admin:atlas_story_change", args=[story.pk]), data)
        self.assertEqual(response.status_code, 302)
        story.refresh_from_db()
        return story.status

    def test_editing_a_published_story_sends_it_back_for_review(self):
        self.client.force_login(self.editor)
        story = Story.objects.get(key="plateau-arrests")
        for change in ({"summary": "New"}, {"links-0-url": "https://example.org/other"}):
            self.publish(pk=story.pk)
            story.refresh_from_db()
            self.assertEqual(self.edit(story, **change), "draft")
        self.publish(pk=story.pk)
        story.refresh_from_db()
        self.assertEqual(self.edit(story), "published")

    def test_a_correction_shows_once_a_person_has_checked_the_story_again(self):
        self.client.force_login(self.editor)
        story = Story.objects.get(key="plateau-arrests")
        self.publish(pk=story.pk)
        note = "3 January 2027: we first said nine arrests. It was seven."
        self.assertEqual(self.edit(story, correction=note), "draft")
        self.assertEqual(self.client.get("/api/news/").json(), [])
        self.publish(pk=story.pk)
        self.assertEqual(self.client.get("/api/news/").json()[0]["correction"], note)

    def test_the_news_sources_are_named_with_a_link_to_their_front_page(self):
        sources = self.client.get("/api/news/sources/").json()
        self.assertEqual(len(sources), len(feeds.feeds()))
        self.assertIn(
            {
                "name": "Agenzia Fides",
                "url": "https://www.fides.va/",
                "is_index": False,
            },
            sources,
        )
        self.assertEqual([s["name"] for s in sources if s["is_index"]], ["The GDELT Project"])

    def test_reloading_keeps_editors_work_and_adds_nothing_twice(self):
        self.publish(key="plateau-arrests")
        Story.objects.filter(key="plateau-arrests").update(headline="Edited")
        figures = Figure.objects.count()
        call_command("load_content", verbosity=0)
        self.assertEqual(Figure.objects.count(), figures)
        story = Story.objects.get(key="plateau-arrests")
        self.assertEqual((story.status, story.headline), ("published", "Edited"))

    def test_no_silent_english_for_other_languages(self):
        self.assertEqual(self.nigeria(language="xx").status_code, 404)
        self.assertEqual(self.client.get("/api/countries/?language=xx").json(), [])

    def test_prayers_list_only_countries_that_have_them(self):
        body = self.client.get("/api/prayers/").json()
        self.assertEqual(len(body), 65)
        for country in body:
            self.assertEqual([p["weekday"] for p in country["prayers"]], list(range(7)))
        self.assertEqual(self.client.get("/api/prayers/?language=xx").json(), [])

    def test_world_news_holds_only_published_stories_even_from_places_with_no_page(self):
        self.assertEqual(self.client.get("/api/news/").json(), [])
        story = Story.objects.get(key="plateau-arrests")
        story.countries.set(Country.objects.filter(slug__in=["nigeria", "iraq"]))
        self.publish(pk=story.pk)
        body = self.client.get("/api/news/").json()
        self.assertEqual([s["key"] for s in body], ["plateau-arrests"])
        self.assertEqual(
            {c["slug"]: c["name"] for c in body[0]["countries"]},
            {"nigeria": "Nigeria", "iraq": None},
        )
        self.assertNotIn("reviewer_note", body[0])
        self.assertEqual(self.client.get("/api/news/?language=xx").json(), [])

    def test_a_story_has_its_own_page_only_while_published(self):
        path = "/api/news/plateau-arrests/"
        self.assertEqual(self.client.get(path).status_code, 404)
        self.publish(key="plateau-arrests")
        story = self.client.get(path).json()
        self.assertEqual(story.pop("languages"), {"en": False})
        self.assertEqual(story, self.client.get("/api/news/").json()[0])
        self.assertEqual(self.client.get(f"{path}?language=xx").status_code, 404)
        self.assertEqual(self.client.get("/api/news/no-such-story/").status_code, 404)
        Story.objects.filter(key="plateau-arrests").update(status="draft")
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_every_story_has_a_credited_photo_and_names_its_topics(self):
        self.publish()
        body = self.client.get("/api/news/").json()
        self.assertEqual(len(body), Story.objects.count())
        for story in body:
            with self.subTest(story=story["key"]):
                photo = story["photo"]
                self.assertTrue(photo["credit"] and photo["license"] and photo["alt"])
                stored = Story.objects.get(key=story["key"])
                self.assertEqual(f"{photo['folder']}/{photo['file']}", stored.photo)
                self.assertEqual(
                    {t["slug"] for t in story["topics"]}, {t.slug for t in stored.topics.all()}
                )

    def test_a_published_story_takes_a_new_photo_from_its_file_and_stays_published(self):
        self.publish(key="plateau-arrests")
        Story.objects.filter(key="plateau-arrests").update(photo="")
        self.assertIsNone(self.client.get("/api/news/plateau-arrests/").json()["photo"])
        call_command("load_content", verbosity=0)
        story = self.client.get("/api/news/plateau-arrests/").json()
        self.assertEqual(story["photo"]["folder"], "nigeria")

    def test_facts_come_from_every_country_with_their_sources(self):
        body = self.client.get("/api/facts/").json()
        self.assertEqual(len(body), 65)
        for country in body:
            page = self.client.get(f"/api/countries/{country['slug']}/").json()
            self.assertEqual(country["facts"], page["facts"])
            self.assertTrue(all(f["source"]["url"] for f in country["facts"]))
        self.assertEqual(self.client.get("/api/facts/?language=xx").json(), [])

    def test_countries_list_and_health(self):
        self.assertEqual(len(self.client.get("/api/countries/").json()), 65)
        self.assertEqual(self.client.get("/api/health/").status_code, 200)


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_superuser("editor", password="x")

    def search(self, q, **params):
        return self.client.get("/api/search/", {"q": q, **params}).json()

    def texts(self, q, **params):
        return ["".join(run["text"] for run in h["text"]) for h in self.search(q, **params)["hits"]]

    def names(self, q):
        return [c["name"] for c in self.search(q)["named"]]

    def test_a_named_country_leads_with_its_sourced_figures(self):
        self.assertEqual(self.names("christians in Kenya"), ["Kenya"])
        self.assertEqual(self.names("kenya vs Ghana"), ["Kenya", "Ghana"])
        self.assertEqual(self.names("the Democratic Republic of the Congo"), ["DR Congo"])
        figures = self.search("ghanaian")["named"][0]["figures"]
        self.assertTrue(figures and all(f["source"]["url"] for f in figures))

    def test_half_typed_words_other_forms_and_synonyms(self):
        self.assertEqual(self.search("ethi")["hits"][0]["country"]["slug"], "ethiopia")
        self.assertTrue(any("missionaries" in t for t in self.texts("missionary", limit="99")))
        for text in self.texts("missionaries", limit="99"):
            self.assertTrue("evangelical" not in text or "mission" in text, text)
        self.assertTrue(any("killed" in t for t in self.texts("persecution", limit="99")))
        self.assertTrue(self.texts("4849"))

    def test_typos_are_corrected_and_said(self):
        found = self.search("yoruba bibel")
        self.assertEqual(found["corrected"], "yoruba bible")
        self.assertTrue(found["hits"])
        self.assertEqual(self.names("nigera"), ["Nigeria"])
        self.assertEqual(self.search("nigeria news")["corrected"], "")

    def test_no_place_is_listed_twice(self):
        # The results page can't draw two results with one address: it shows an error instead.
        for q in ("Augustine", "Luther", "Bible"):
            with self.subTest(q=q):
                found = self.search(q, limit="500")
                places = [
                    (h["type"], (h["country"] or {}).get("slug"), h["page"], h["anchor"])
                    for h in found["hits"]
                ]
                self.assertTrue(places)
                self.assertEqual(len(places), len(set(places)))
                self.assertEqual(len(places), sum(found["counts"].values()))

    def test_closest_matches_are_labelled(self):
        self.assertFalse(self.search("yoruba bible")["partial"])
        self.assertTrue(self.search("yoruba airplane")["partial"])
        self.assertEqual(self.search("xqzzt")["hits"], [])

    def test_matches_are_marked(self):
        hit = self.search("iwe")["hits"][0]
        self.assertEqual([r["text"] for r in hit["text"] if r["mark"]], ["Iwe"])

    def test_drafts_are_found_only_while_published(self):
        story = Story.objects.get(key="plateau-arrests")

        def stories():  # "plateau" also finds the River Plate, on Argentina's page
            hits = self.search("plateau")["hits"]
            return [h["page"] for h in hits if h["type"] == "story"]

        self.assertEqual(stories(), [])
        self.assertEqual(self.search("rebuilding suspects", type="story")["hits"], [])
        Story.objects.filter(pk=story.pk).update(
            status="published", reviewed_by=self.editor, reviewed_at=timezone.now()
        )
        self.assertEqual(stories(), ["news/plateau-arrests"])
        Story.objects.filter(pk=story.pk).update(status="draft")
        self.assertEqual(stories(), [])

    def test_a_history_page_match_opens_its_chapter(self):
        hits = self.search("Lalibela pilgrims", type="history")["hits"]
        self.assertEqual((hits[0]["page"], hits[0]["anchor"]), ("history", "chapter-1"))

    def test_news_from_a_place_with_no_page_is_found(self):
        story = Story.objects.get(key="plateau-arrests")
        story.countries.set(Country.objects.filter(slug="iraq"))
        Story.objects.filter(pk=story.pk).update(
            status="published", reviewed_by=self.editor, reviewed_at=timezone.now()
        )
        hit = self.search("plateau", type="story")["hits"][0]
        self.assertEqual(hit["country"], {"slug": "iraq", "iso2": "IQ", "name": None})

    def test_a_guide_is_found_by_its_title_or_any_word_in_it_and_is_listed_once(self):
        found = self.search("is christianity growing", type="guide")
        self.assertEqual(found["hits"][0]["page"], "guides/is-christianity-growing")
        self.assertIsNone(found["hits"][0]["country"])
        pages = [hit["page"] for hit in self.search("Azusa", type="guide")["hits"]]
        six = "guides/six-protestant-families"
        self.assertEqual(pages, ["guides/pentecostal", six, "guides/great-revivals"])
        self.assertEqual(self.search("nigeria pentecostal", type="guide")["hits"], [])

    def test_a_timeline_is_found_with_the_guides(self):
        pages = [hit["page"] for hit in self.search("Yelwa", type="guide")["hits"]]
        self.assertIn("news/timelines/plateau-violence", pages)

    def test_an_article_is_found_by_any_of_its_names(self):
        found = self.search("karol wojtyla", type="article")
        self.assertEqual(found["hits"][0]["page"], "articles/john-paul-ii")

    def test_a_country_with_no_page_leads_to_its_region(self):
        hit = self.search("senegal")["hits"][0]
        self.assertEqual((hit["type"], hit["page"]), ("topic", "regions/west-africa"))
        self.assertIsNone(hit["country"])
        pages = [h["page"] for h in self.search("bible", type="topic")["hits"]]
        self.assertEqual(pages, ["topics/bible"])

    def test_type_and_limit(self):
        found = self.search("nigeria", type="prayer", limit="6")
        self.assertEqual({h["type"] for h in found["hits"]}, {"prayer"})
        self.assertEqual((len(found["hits"]), found["counts"]["prayer"]), (6, 7))

    def test_odd_input_is_harmless(self):
        for q in ("", " ", "a", "<b>", "%", "()", "\x00", "x" * 5000):
            self.assertEqual(self.search(q, limit="-1", type="nope")["hits"], [])

    def test_no_silent_english(self):
        self.assertEqual(self.search("nigeria", language="xx")["named"], [])
        self.assertEqual(self.search("nigeria", language="xx")["hits"], [])


class NewsFeatureTests(TestCase):
    """The weekly briefing, good news, timelines, On this day and the church's year."""

    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user("editor")

    def publish(self, *keys, **changes):
        Story.objects.filter(key__in=keys).update(
            status="published", reviewed_by=self.editor, reviewed_at=timezone.now(), **changes
        )

    def get(self, path, **params):
        return self.client.get(f"/api/{path}/", params)

    def test_easter_east_and_west(self):
        for year, west, east in [
            (2024, (3, 31), (5, 5)),
            (2025, (4, 20), (4, 20)),
            (2026, (4, 5), (4, 12)),
            (2027, (3, 28), (5, 2)),
        ]:
            self.assertEqual(church_year.easter(year), date(year, *west))
            self.assertEqual(church_year.orthodox_easter(year), date(year, *east))

    def test_the_week_opens_on_the_newest_full_one_and_holds_only_published_news(self):
        empty = self.get("news/week").json()
        self.assertEqual((empty["stories"], empty["also"], empty["weeks"]), ([], [], []))
        keys = list(Story.objects.order_by("key").values_list("key", flat=True)[:13])
        self.publish(*keys[:12], date="2026-12-16")
        self.publish(keys[12], date="2026-12-21")  # One story does not make a week.
        found = self.get("news/week").json()
        self.assertEqual(found["monday"], "2026-12-14")
        self.assertEqual(found["weeks"], ["2026-12-21", "2026-12-14"])
        self.assertLessEqual(len(found["stories"]), 8)
        both = [s["key"] for s in found["stories"] + found["also"]]
        self.assertEqual(sorted(both), keys[:12])
        days = [line["date"] for line in found["on_this_day"]]
        self.assertEqual(days, sorted(set(days)))
        self.assertEqual(self.get("news/week", of="2026-12-27").json()["monday"], "2026-12-21")
        for wrong in ["2026-11-02", "soon", ""]:
            self.assertEqual(self.get("news/week", of=wrong).status_code, 404, wrong)

    def test_good_news_holds_only_published_stories_marked_as_good(self):
        good = Story.objects.filter(good_news=True).values_list("key", flat=True)
        self.assertTrue(good)
        self.assertEqual(self.get("news/good").json()["stories"], [])
        self.publish(good[0], "plateau-arrests")
        found = self.get("news/good").json()
        self.assertEqual([s["key"] for s in found["stories"]], [good[0]])
        self.assertTrue(found["growth"]["source"]["url"])

    def test_a_story_joins_its_timeline_and_explainer_when_it_is_published(self):
        page = "news/timelines/plateau-violence"

        def told():
            events = self.get(page).json()["events"]
            self.assertEqual(events, sorted(events, key=lambda e: e["date"]))
            for event in events:
                self.assertTrue(event["story"] or event["sources"], event)
            return [e["story"]["key"] for e in events if e["story"]]

        self.assertEqual(told(), [])
        self.publish("plateau-arrests")
        self.assertEqual(told(), ["plateau-arrests"])
        card = next(t for t in self.get("news/timelines").json() if t["key"] in page)
        self.assertEqual(card["updated"], "2026-12-16")
        story = self.get("news/plateau-arrests").json()
        self.assertIn("plateau-violence", [t["key"] for t in story["timelines"]])
        self.assertIn("why-plateau-is-attacked", [g["key"] for g in story["behind"]])
        self.assertEqual(self.get("news/timelines/nowhere").status_code, 404)

    def test_every_timeline_file_is_listed_and_finds_its_photo(self):
        files = {path.stem for path in (load_content.CONTENT / "timelines").glob("*.json")}
        found = self.get("news/timelines").json()
        self.assertEqual({t["key"] for t in found}, files)
        self.assertTrue(all(t["photo"] and t["countries"] for t in found))

    def test_a_misspelt_story_stops_the_load(self):
        LongStory.objects.update(stories=["no-such-story"])
        with self.assertRaisesMessage(CommandError, "no-such-story"):
            load_content.Command().check_story_keys()

    def test_every_anniversary_is_a_real_day_with_a_source(self):
        seen = set()
        for line in Anniversary.objects.all():
            date(2028, line.month, line.day)  # Fails on a day like 31 June.
            self.assertNotIn((line.language, line.month, line.day, line.text), seen)
            seen.add((line.language, line.month, line.day, line.text))
        month = self.get("on-this-day", **{"from": "2028-02-01", "days": "29"}).json()
        self.assertTrue(month)
        self.assertTrue(all(e["sources"][0]["url"].startswith("http") for e in month))
        self.assertEqual({e["date"][:7] for e in month}, {"2028-02"})
        self.assertEqual(self.get("on-this-day", **{"from": "9999-12-31"}).status_code, 404)

    def test_the_churchs_year_has_each_feast_on_its_day(self):
        year = {f["key"]: f for f in self.get("church-calendar", **{"from": "2027-01-01"}).json()}
        self.assertEqual(year["easter"]["start"], "2027-03-28")
        self.assertEqual(year["orthodox-easter"]["start"], "2027-05-02")
        self.assertTrue(all(f["sources"] and f["kept_by"] for f in year.values()))
        self.assertEqual(self.get("church-calendar", **{"from": "2150-01-01"}).status_code, 404)

    def test_no_silent_english(self):
        for path in ["news/timelines", "on-this-day", "church-calendar"]:
            self.assertEqual(self.get(path, language="fr").json(), [], path)


class PrayerYearTests(TestCase):
    def days(self, **params):
        return self.client.get("/api/prayers/days/", params).json()

    def test_every_country_in_the_world_has_one_day_in_a_round(self):
        slugs = [d["slug"] for d in self.days()]
        self.assertEqual(len(slugs), Country.objects.count())
        self.assertEqual(set(slugs), set(Country.objects.values_list("slug", flat=True)))

    def test_the_round_starts_on_new_years_day_and_starts_again(self):
        first = DayPrayer.objects.get(place=0).country.slug
        last = DayPrayer.objects.last().country.slug
        start = (date(2027, 1, 1) - date(1970, 1, 1)).days
        round_ = DayPrayer.objects.count()
        for day in (start, start + round_, start - round_):
            before, on = self.days(**{"from": day - 1, "count": 2})
            self.assertEqual((before["slug"], on["slug"], on["day"]), (last, first, day))

    def test_a_country_with_a_page_has_the_same_name_there(self):
        for text in CountryText.objects.filter(language="en"):
            prayer = DayPrayer.objects.get(country=text.country, language="en")
            self.assertEqual(prayer.name, text.name)

    def test_each_prayer_is_short_and_its_own(self):
        prayers = DayPrayer.objects.all()
        for field in ("name", "title", "text"):
            self.assertEqual(len({getattr(p, field) for p in prayers}), len(prayers))
        for prayer in prayers:
            self.assertLessEqual(len(prayer.text.split()), 50, prayer.name)

    def test_odd_numbers_and_other_languages(self):
        for odd in ("-1", "x", "999999999", "²", ""):
            self.assertEqual(self.days(**{"from": odd, "count": 1}), self.days(count=1))
        self.assertEqual(len(self.days(**{"from": "99999", "count": 1})), 1)
        self.assertEqual(self.days(language="xx"), [])


@override_settings(RESEND_API_KEY="key", RESEND_SEGMENT_ID="list")
class EmailTests(TestCase):
    def setUp(self):
        cache.clear()
        patcher = patch("atlas.emails.call", return_value={"data": []})
        self.resend = patcher.start()
        self.addCleanup(patcher.stop)

    def post(self, path, **body):
        response = self.client.post(f"/api/{path}", body, content_type="application/json")
        return response.status_code

    def sent(self):
        return [call.args[:2] for call in self.resend.call_args_list]

    def test_an_address_joins_the_list_only_after_its_owner_confirms(self):
        self.assertEqual(self.post("subscribe/", email="ann+pray@example.org"), 204)
        self.assertEqual(self.sent(), [("POST", "emails")])
        email = self.resend.call_args.args[2]
        self.assertEqual(email["to"], ["ann+pray@example.org"])
        token = unquote(re.search(r"token=(\S+)", email["text"])[1])
        self.resend.reset_mock()
        self.assertEqual(self.post("subscribe/confirm/", token=token), 204)
        contact = "contacts/ann%2Bpray%40example.org"
        self.assertEqual(
            self.sent(),
            [("GET", contact), ("POST", f"{contact}/segments/list")],
        )

    def test_old_and_forged_links_are_refused(self):
        with patch("time.time", return_value=0):
            old = signing.dumps("ann@example.org", salt=emails.SALT)
        other = signing.dumps("ann@example.org", salt="something-else")
        for token in (old, other, "", "nonsense"):
            self.assertEqual(self.post("subscribe/confirm/", token=token), 400)
        self.resend.assert_not_called()

    def test_bad_addresses_and_floods_are_refused(self):
        for bad in ("", "ann", "a@b.org, c@d.org", "a@b.org\nBcc: c@d.org"):
            self.assertEqual(self.post("subscribe/", email=bad), 400)
        answers = [self.post("subscribe/", email=e) for e in ["a@b.org", "A@b.org"] * 2]
        self.assertEqual(answers, [204, 204, 204, 429])
        with patch.object(emails, "CONFIRMATIONS_A_DAY", 4):
            self.assertEqual(self.post("subscribe/", email="c@d.org"), 204)
            self.assertEqual(self.post("subscribe/", email="e@f.org"), 429)

    def test_a_failure_at_resend_is_reported_to_the_reader(self):
        self.resend.side_effect = emails.ResendError("down")
        with self.assertLogs("atlas.views", "ERROR") as logs:
            self.assertEqual(self.post("subscribe/", email="ann@example.org"), 503)
            token = signing.dumps("ann@example.org", salt=emails.SALT)
            self.assertEqual(self.post("subscribe/confirm/", token=token), 503)
        self.assertNotIn("ann@", "".join(logs.output))

    def test_everything_is_off_without_a_key(self):
        self.assertEqual(self.client.get("/api/subscribe/").json(), {"open": True})
        with override_settings(RESEND_API_KEY=""):
            self.assertEqual(self.client.get("/api/subscribe/").json(), {"open": False})
            self.assertEqual(self.post("subscribe/", email="ann@example.org"), 404)
            self.assertEqual(self.post("subscribe/confirm/", token="x"), 404)
            with self.assertRaises(CommandError):
                call_command("send_prayer")
        self.resend.assert_not_called()

    def test_the_prayer_goes_to_the_list_once_a_day(self):
        call_command("send_prayer", verbosity=0, stdout=StringIO())
        self.assertEqual(self.sent(), [("GET", "broadcasts?limit=100"), ("POST", "broadcasts")])
        email = self.resend.call_args.args[2]
        self.assertEqual((email["segment_id"], email["send"]), ("list", True))
        for part in ("html", "text"):
            self.assertIn("{{{RESEND_UNSUBSCRIBE_URL}}}", email[part])
        self.resend.reset_mock()
        self.resend.return_value = {"data": [{"name": email["name"]}]}
        call_command("send_prayer", verbosity=0, stdout=StringIO())
        self.assertEqual(self.sent(), [("GET", "broadcasts?limit=100")])

    def test_the_email_and_the_pray_page_agree_on_the_day(self):
        page = self.client.get("/api/prayers/days/", {"count": 1}).json()[0]
        email = emails.daily_prayer(emails.today(), "https://x.example")
        self.assertEqual(email["subject"], f"Pray for {page['in_sentence']}: {page['title']}")
        self.assertIn(page["text"], email["text"])

    def test_the_email_links_only_to_a_country_page_that_exists(self):
        with_page = set(CountryText.objects.values_list("country__slug", flat=True))
        for day, prayer in prayers_from(date(2027, 1, 1), None, "en"):
            email = emails.daily_prayer(day, "https://x.example")
            for part in ("html", "text"):
                self.assertEqual("/countries/" in email[part], prayer.country.slug in with_page)


def feed(*items):
    entries = "".join(
        f"<item><title>{title}</title><link>{link}</link><pubDate>{format_datetime(when)}</pubDate>"
        "<description>The whole article.</description></item>"
        for title, link, when in items
    )
    return f"<rss version='2.0'><channel>{entries}</channel></rss>".encode()


@override_settings(RESEND_API_KEY="key", RESEND_SEGMENT_ID="list", RESEND_NEWS_SEGMENT_ID="news")
class FollowTests(TestCase):
    """Following countries by email, with a stand-in for Resend that remembers what it is told."""

    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_superuser("editor", password="x")

    def setUp(self):
        cache.clear()
        self.calls, self.topics, self.broadcasts, self.contacts = [], [], [], {}
        for patcher in (patch("atlas.emails.call", self.resend), patch("atlas.emails.PAUSE", 0)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def resend(self, method, path, body=None):
        self.calls.append((method, path, body))
        if (method, path) == ("POST", "topics"):
            self.topics.append({"id": f"t{len(self.topics)}", "name": body["name"]})
            return self.topics[-1]
        if (method, path) == ("POST", "broadcasts"):
            self.broadcasts.append({"id": str(len(self.broadcasts)), **body})
        if method == "GET":
            name = path.split("?")[0]
            if name.startswith("contacts/"):
                if name not in self.contacts:
                    raise emails.ResendError("unknown", 404)
                return self.contacts[name]
            # Two to a page, to see that every page is read.
            rows = {"topics": self.topics, "broadcasts": self.broadcasts}[name]
            after = path.partition("&after=")[2]
            start = next((i + 1 for i, r in enumerate(rows) if r["id"] == after), 0)
            return {"data": rows[start : start + 2], "has_more": start + 2 < len(rows)}
        return {}

    def post(self, path, **body):
        response = self.client.post(f"/api/{path}", body, content_type="application/json")
        return response.status_code

    def follow(self, *slugs):
        self.calls.clear()
        self.assertEqual(self.post("follow/", email="ann@example.org", countries=slugs), 204)
        (_, path, email), *others = self.calls
        self.assertEqual((path, others), ("emails", []))
        token = unquote(re.search(r"token=(\S+)", email["text"])[1])
        self.calls.clear()
        self.assertEqual(self.post("follow/confirm/", token=token), 204)
        return email

    def publish(self, key, reviewed_at):
        Story.objects.filter(key=key).update(
            status="published", reviewed_by=self.editor, reviewed_at=reviewed_at
        )

    def test_a_reader_follows_countries_once_they_confirm(self):
        email = self.follow("kenya", "netherlands", "atlantis")
        self.assertIn("Kenya and the Netherlands.", email["text"])
        self.assertEqual(
            [t["name"] for t in self.topics], ["News from Kenya", "News from the Netherlands"]
        )
        contact = "contacts/ann%40example.org"
        self.assertIn(("POST", f"{contact}/segments/news", None), self.calls)
        self.assertEqual(
            self.calls[-1],
            (
                "PATCH",
                f"{contact}/topics",
                [{"id": "t0", "subscription": "opt_in"}, {"id": "t1", "subscription": "opt_in"}],
            ),
        )
        # Nobody gets a country's news until they choose it.
        created = [
            body for method, path, body in self.calls if (method, path) == ("POST", "topics")
        ]
        self.assertEqual({body["default_subscription"] for body in created}, {"opt_out"})
        # Another country is added to those they follow, and no topic is made twice.
        self.contacts[contact] = {"unsubscribed": False}
        self.follow("kenya", "ghana")
        self.assertEqual(len(self.topics), 3)
        self.assertEqual(
            self.calls[-1][2],
            [{"id": "t0", "subscription": "opt_in"}, {"id": "t2", "subscription": "opt_in"}],
        )

    def test_coming_back_brings_back_only_what_was_asked_for(self):
        self.follow("kenya", "ghana")
        contact = "contacts/ann%40example.org"
        self.contacts[contact] = {"unsubscribed": True}
        self.follow("ghana")
        self.assertIn(("DELETE", f"{contact}/segments/list", None), self.calls)
        self.assertIn(("PATCH", contact, {"unsubscribed": False}), self.calls)
        by_id = {t["id"]: t["name"] for t in self.topics}
        self.assertEqual(
            {by_id[row["id"]]: row["subscription"] for row in self.calls[-1][2]},
            {"News from Ghana": "opt_in", "News from Kenya": "opt_out"},
        )

    def test_bad_requests_and_forged_links_are_refused(self):
        self.assertEqual(self.post("follow/", email="ann", countries=["kenya"]), 400)
        for bad in ([], ["atlantis"], "kenya", ["kenya"] * 21):
            self.assertEqual(self.post("follow/", email="ann@example.org", countries=bad), 400)
        prayer = signing.dumps("ann@example.org", salt=emails.SALT)
        for token in ("", "nonsense", prayer):
            self.assertEqual(self.post("follow/confirm/", token=token), 400)
        self.assertEqual(self.calls, [])
        with override_settings(RESEND_NEWS_SEGMENT_ID=""):
            self.assertEqual(self.client.get("/api/follow/").json(), {"open": False})
            self.assertEqual(self.post("follow/", email="a@b.org", countries=["kenya"]), 404)
            with self.assertRaises(CommandError):
                call_command("send_country_news")

    def test_each_country_goes_once_a_week_to_its_own_readers(self):
        monday = date(2027, 1, 11)
        story, other = Story.objects.exclude(countries=None)[:2]
        country, elsewhere = Country.objects.filter(slug__in=["kenya", "ghana"]).order_by("-slug")
        story.countries.set([country, elsewhere])
        other.countries.set([country])
        reviewed = datetime(2027, 1, 10, 23, 59, tzinfo=UTC)
        self.publish(story.key, reviewed)
        self.publish(other.key, reviewed + timedelta(minutes=1))  # The next week's.
        self.follow("kenya", "netherlands")
        self.assertEqual(emails.send_country_news(monday), (["News from Kenya"], []))
        (sent,) = self.broadcasts
        self.assertEqual((sent["segment_id"], sent["topic_id"]), ("news", "t0"))
        self.assertIn(story.headline, sent["subject"])
        self.assertIn(f"/news/{story.key}", sent["html"])
        self.assertNotIn(other.headline, sent["text"])
        self.assertIn("{{{RESEND_UNSUBSCRIBE_URL}}}", sent["html"])
        self.assertEqual(emails.send_country_news(monday + timedelta(6)), ([], []))
        self.assertEqual(emails.send_country_news(monday + timedelta(7)), (["News from Kenya"], []))
        self.assertIn(other.headline, self.broadcasts[-1]["subject"])

    def test_the_weekly_briefing_goes_to_those_who_ask_for_it(self):
        email = self.follow("week")
        self.assertIn("/news/week/confirm?token=", email["text"])
        self.assertEqual([t["name"] for t in self.topics], [emails.WEEK_TOPIC])
        # It is asked for by itself: beside a country, it is only a name we don't know.
        self.follow("kenya", "week")
        self.assertEqual(self.calls[-1][2], [{"id": "t1", "subscription": "opt_in"}])

        monday = date(2027, 1, 11)
        reviewed = datetime(2027, 1, 8, tzinfo=UTC)
        news, good = Story.objects.exclude(countries=None).order_by("key")[:2]
        for story in (news, good):
            self.publish(story.key, reviewed)
        Story.objects.filter(pk=news.pk).update(good_news=False, prayer="Pray for them.")
        Story.objects.filter(pk=good.pk).update(good_news=True)
        self.assertIn(emails.WEEK_TOPIC, emails.send_country_news(monday)[0])
        sent = self.broadcasts[0]
        self.assertEqual((sent["segment_id"], sent["topic_id"]), ("news", "t0"))
        self.assertIn(news.headline, sent["subject"])
        text = sent["text"]
        self.assertLess(text.index(news.headline), text.index("Good news"))
        self.assertLess(text.index("Good news"), text.index(good.headline))
        self.assertIn("Pray for them.", text)
        self.assertIn("{{{RESEND_UNSUBSCRIBE_URL}}}", sent["html"])
        self.assertNotIn(emails.WEEK_TOPIC, emails.send_country_news(monday)[0])
        # A week in which nothing was approved has no briefing.
        self.assertEqual(emails.weekly_briefing(monday + timedelta(7), ""), [])

    def test_drafts_are_never_sent(self):
        self.follow("kenya")
        Story.objects.update(reviewed_at=datetime(2027, 1, 10, tzinfo=UTC))
        self.assertEqual(emails.weekly_emails(date(2027, 1, 11), ""), [])


class ReportTests(TestCase):
    def setUp(self):
        cache.clear()
        patcher = patch("atlas.emails.call", return_value={})
        self.resend = patcher.start()
        self.addCleanup(patcher.stop)

    def send(self, text="The year of the census is wrong.", page="/countries/kenya"):
        body = {"text": text, "page": page}
        response = self.client.post("/api/reports/", body, content_type="application/json")
        return response.status_code

    def test_a_report_is_kept_and_nobody_is_emailed_until_an_address_is_set(self):
        self.assertEqual(self.send(), 204)
        report = Report.objects.get()
        self.assertEqual((report.page, report.status), ("/countries/kenya", "new"))
        self.resend.assert_not_called()

    @override_settings(RESEND_API_KEY="key", REPORTS_TO="owner@example.org")
    def test_the_owner_hears_of_the_first_reports_each_day(self):
        with patch.object(emails, "NOTICES_A_DAY", 2):
            self.assertEqual([self.send() for _ in range(3)], [204] * 3)
        self.assertEqual(self.resend.call_count, 2)
        self.assertEqual(self.resend.call_args.args[2]["to"], ["owner@example.org"])
        self.resend.side_effect = emails.ResendError("down")
        cache.clear()
        with self.assertLogs("atlas.views", "ERROR"):
            self.assertEqual(self.send(), 204)
        self.assertEqual(Report.objects.count(), 4)

    def test_empty_long_and_flooding_reports_are_refused(self):
        self.assertEqual([self.send(text) for text in ("", "short", "x" * 3001)], [400] * 3)
        with patch("atlas.views.REPORTS_A_DAY", 1):
            self.assertEqual([self.send(), self.send()], [204, 429])

    def test_a_page_on_another_site_is_not_kept(self):
        for page in ("https://example.org", "//example.org/x", "/" + "x" * 300):
            self.send(page=page)
        self.assertEqual(set(Report.objects.values_list("page", flat=True)), {""})


class SharePictureTests(TestCase):
    def test_every_photo_gives_its_credit_whichever_shelf_it_is_on(self):
        for key in ("kenya/kericho-sacred-heart", "archive/desmond-tutu"):
            found = self.client.get(f"/api/photos/{key}/credit/").json()
            self.assertTrue(found["credit"] and found["license"], key)
        for key in ("ghana/kericho-sacred-heart", "kenya/none"):
            self.assertEqual(self.client.get(f"/api/photos/{key}/credit/").status_code, 404)


class AskTests(TestCase):
    def ask(self, question, language="en"):
        response = self.client.get("/api/ask/", {"q": question, "language": language})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_a_question_is_answered_in_our_own_words_with_sources(self):
        found = self.ask("What happened at the Azusa Street revival?")["answers"]
        self.assertEqual(found[0]["path"], "/articles/azusa-street-revival")
        for item in found:
            # Only the opening lines of a guide or article may stand without a source.
            self.assertTrue(item["sources"] or "#" not in item["path"], item)
        self.assertTrue(any(item["sources"] for item in found))

    def test_every_answer_leads_to_a_page_that_exists(self):
        for question in ("Tell me about Ghana", "Who was William Seymour?", "Bible translation"):
            for item in self.ask(question)["answers"]:
                path = item["path"].split("#")[0]
                self.assertEqual(self.client.get(f"/api{path}/").status_code, 200, path)

    def test_a_question_about_a_number_gets_the_sourced_figure(self):
        (figure,) = self.ask("How many people live in Ethiopia?")["figures"]
        self.assertEqual((figure["country"], figure["measure"]), ("Ethiopia", "population"))
        self.assertTrue(figure["source"]["url"])

    def test_a_named_country_keeps_to_that_country(self):
        for item in self.ask("Tell me about Ghana")["answers"]:
            self.assertTrue("ghana" in item["path"] or "Ghana" in item["text"], item)

    def test_what_we_do_not_know_is_not_answered(self):
        for question in ("Who won the World Cup in 1998?", "best pizza recipe", "", "?", "the"):
            found = self.ask(question)
            self.assertEqual((found["answers"], found["figures"]), ([], []), question)

    def test_whether_the_church_is_growing_gets_figures_over_time_and_other_counts(self):
        found = self.ask("Is the church growing in Iran?")
        shares = [f["year"] for f in found["figures"] if f["measure"] == "christian_share"]
        self.assertEqual(shares, [2010, 2020])
        # Counts for Iran are far apart, and the answer has to say so.
        self.assertIn("far apart", found["answers"][0]["text"])
        self.assertEqual(self.ask("Is Islam growing in Iran?")["figures"], [])

    def test_a_question_one_of_our_guides_asks_gets_its_answer(self):
        for question, page in {
            "How many Christians are there in the world?": "/guides/how-many-christians",
            "Which country has the most Christians?": "/guides/where-do-christians-live",
            "Is the church growing?": "/guides/is-christianity-growing",
            "What do Orthodox Christians believe?": "/guides/orthodox",
        }.items():
            answers = self.ask(question)["answers"]
            self.assertEqual({a["path"].split("#")[0] for a in answers}, {page}, question)
            self.assertTrue(any(a["sources"] for a in answers), question)
        # An answer about the world is not one about a continent.
        africa = self.ask("How many Christians are there in Africa?")["answers"]
        self.assertNotEqual(africa[0]["path"], "/guides/how-many-christians")

    def test_every_page_listed_for_a_question_exists(self):
        listed = json.loads((settings.BASE_DIR / "content" / "search.json").read_text())
        for path, questions in listed["en"]["ask"]["pages"].items():
            for question in questions:
                paths = [a["path"] for a in self.ask(question)["answers"]]
                self.assertIn(path, paths, question)

    def test_draft_news_is_never_an_answer(self):
        story = Story.objects.exclude(summary="").first()
        paths = [item["path"] for item in self.ask(story.headline)["answers"]]
        self.assertNotIn(f"/news/{story.key}", paths)
        editor = get_user_model().objects.create_superuser("editor", password="x")
        Story.objects.filter(pk=story.pk).update(
            status="published", reviewed_by=editor, reviewed_at=timezone.now()
        )
        paths = [item["path"] for item in self.ask(story.headline)["answers"]]
        self.assertIn(f"/news/{story.key}", paths)

    def test_no_silent_english(self):
        self.assertEqual(self.ask("Tell me about Ghana", "fr")["answers"], [])


class FindNewsTests(TestCase):
    real_feeds = staticmethod(feeds.feeds)

    def setUp(self):
        self.now = timezone.now() - timedelta(minutes=1)
        self.feeds = {
            "https://a.example/rss": feed(
                ("Church &amp;amp; state", "https://a.example/1", self.now),
                ("Old", "https://a.example/2", self.now - timedelta(days=40)),
                ("Bad link", "javascript:alert(1)", self.now),
            ),
            "https://b.example/rss": OSError("down"),
        }
        listed = [{"publisher": url[8], "url": url} for url in self.feeds]
        for name, value in (("feeds", lambda: listed), ("fetch", self.fetch)):
            patcher = patch(f"atlas.feeds.{name}", value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def fetch(self, url):
        if isinstance(self.feeds[url], Exception):
            raise self.feeds[url]
        return self.feeds[url]

    def look(self):
        self.client.force_login(
            get_user_model().objects.get_or_create(
                username="editor", is_staff=True, is_superuser=True
            )[0]
        )
        return self.client.post(reverse("admin:atlas_lead_find"), follow=True)

    def test_an_editor_looks_for_news_and_a_broken_feed_does_not_stop_it(self):
        page = self.look()
        self.assertContains(page, "New headlines: 1.")
        self.assertContains(page, "Could not read b: down")
        lead = Lead.objects.get()
        self.assertEqual((lead.title, lead.url), ("Church & state", "https://a.example/1"))
        self.assertContains(page, "Read it")

    def test_looking_again_keeps_what_editors_decided(self):
        self.look()
        Lead.objects.update(status="dismissed")
        self.assertContains(self.look(), "New headlines: 0.")
        self.assertEqual(Lead.objects.get().status, "dismissed")

    def test_a_date_inside_the_description_counts(self):
        self.feeds["https://b.example/rss"] = (
            b"<rss version='2.0'><channel><item><title>T</title><link>https://b.example/1</link>"
            b"<description>&lt;time datetime=&quot;%b&quot;&gt;Today&lt;/time&gt;</description>"
            b"</item></channel></rss>" % self.now.isoformat().encode()
        )
        self.look()
        self.assertEqual(Lead.objects.get(publisher="b").published_at, self.now)

    def test_a_page_with_dates_in_its_links_can_stand_in_for_a_feed(self):
        day = f"{self.now:%Y/%m/%d}"
        body = (
            f'<a class="x" href="/news/{day}/one.html"><img src="a.jpg"></a>'
            f'<a href="/news/{day}/one.html">One &amp;\n two</a><a href="/about">About</a>'
        )
        listed = {"publisher": "P", "url": "https://p.example/news", "page": True}
        (lead,) = feeds.parse(body.encode(), listed)
        self.assertEqual(
            (lead.title, lead.url), ("One & two", f"https://p.example/news/{day}/one.html")
        )

    def test_a_gathered_feed_credits_each_site_and_drops_repeats_and_adverts(self):
        later = timezone.now() + timedelta(hours=9)
        body = feed(
            ("Peace , they said", "https://www.one.example/a", later),
            ("Peace , they said", "https://two.example/a", later),
            ("#ADVERT#", "https://two.example/b", later),
        )
        (lead,) = feeds.parse(body, {"url": "https://g.example"})
        self.assertEqual((lead.title, lead.publisher), ("Peace, they said", "one.example"))
        self.assertLessEqual(lead.published_at, timezone.now())

    def test_every_feed_states_its_terms(self):
        for listed in self.real_feeds():
            self.assertTrue(listed["terms"], listed["url"])
            self.assertTrue(listed["url"].startswith("https://"))

    def test_only_an_editor_can_look(self):
        self.client.post(reverse("admin:atlas_lead_find"))
        self.assertFalse(Lead.objects.exists())


class ExplainerTests(TestCase):
    """Countries on one page, and the drawings that explain things."""

    def get(self, path, **params):
        response = self.client.get(f"/api/{path}/", params)
        self.assertEqual(response.status_code, 200, path)
        return response.json()

    def test_each_infographic_names_lines_its_country_has_once(self):
        for slug, chosen in one_page_countries().items():
            lines = Entry.objects.filter(country__slug=slug, language="en")
            facts = [*chosen["facts"], *([chosen["note"]] if "note" in chosen else [])]
            for label in chosen["history"]:
                self.assertEqual(
                    lines.filter(kind="history", label=label).count(), 1, (slug, label)
                )
            for words in facts:
                found = lines.filter(kind="fact", text__startswith=words)
                self.assertEqual(found.count(), 1, (slug, words))
            self.assertEqual((len(chosen["history"]), len(chosen["facts"])), (6, 3), slug)

    def test_every_infographic_opens_and_is_in_order(self):
        listed = self.get("infographics")["countries"]
        self.assertEqual({c["slug"] for c in listed}, set(one_page_countries()))
        for country in listed:
            self.assertTrue(self.get(f"countries/{country['slug']}")["has_infographic"])
            self.assertTrue(country["photo"], country["slug"])
            history = self.get(f"countries/{country['slug']}/infographic")["history"]
            self.assertEqual(history, sorted(history), country["slug"])
        self.assertFalse(self.get("countries/rwanda")["has_infographic"])
        self.assertEqual(self.client.get("/api/countries/rwanda/infographic/").status_code, 404)

    def test_every_step_of_an_explainer_has_a_source(self):
        cards = self.get("infographics")["explainers"]
        self.assertTrue(cards)
        for card in cards:
            self.assertTrue(card["photo"], card["key"])
            page = self.get(f"infographics/{card['key']}")
            self.get(f"guides/{page['guide']}")
            for step in page["steps"]:
                self.assertTrue(step["passages"])
                self.assertTrue(all(p["sources"] for p in step["passages"]), step["title"])

    def test_no_explainers_in_a_language_without_them(self):
        self.assertEqual(self.get("infographics", language="fr")["explainers"], [])
        path = "/api/infographics/orthodox-church/?language=fr"
        self.assertEqual(self.client.get(path).status_code, 404)


class NumbersTests(TestCase):
    """The world church in figures: content/numbers, and the files to download."""

    def get(self, path, **params):
        response = self.client.get(f"/api/{path}/", params)
        self.assertEqual(response.status_code, 200, path)
        return response.json()

    def test_every_hundred_people_are_a_hundred(self):
        for picture in self.get("hundred"):
            self.assertEqual(sum(g["n"] for g in picture["groups"]), 100, picture["key"])
            self.assertTrue(picture["sources"])

    def test_the_parts_of_the_world_add_up(self):
        regions = {r["key"]: r for r in self.get("then-and-now")["regions"]}
        world = regions.pop("world")
        for when in ("then", "now"):
            total = sum(r[when]["christians"] for r in regions.values())
            self.assertAlmostEqual(total, world[when]["christians"], delta=20_000)

    def test_every_country_page_has_its_own_then_and_now_and_freedom(self):
        for country in self.get("then-and-now")["countries"]:
            slug = country["slug"]
            page = self.get(f"then-and-now/{slug}")
            lines = self.get(f"countries/{slug}")["history"]
            self.assertEqual(len(page["before"]) + len(page["since"]), len(lines))
            freedom = self.get(f"freedom/{slug}")
            # Pew Research Center does not score North Korea.
            self.assertEqual(len(freedom["answers"]), 0 if slug == "north-korea" else 10, slug)
        self.assertEqual(self.client.get("/api/freedom/atlantis/").status_code, 404)

    def test_each_language_is_counted_once_on_the_bible_page(self):
        bible = self.get("bible")
        self.assertEqual(sum(bible["ladder"].values()), bible["languages_in_the_world"])
        for step in bible["milestones"]:
            if step["article"]:
                self.get(f"articles/{step['article']}")

    def test_a_language_with_no_words_has_no_such_page(self):
        for path in ("hundred", "then-and-now", "bible", "missionaries", "freedom"):
            self.assertEqual(self.client.get(f"/api/{path}/?language=sw").status_code, 404)

    def test_downloads_hold_only_what_may_be_passed_on(self):
        for file in self.get("downloads"):
            header, *rows = self.get(f"downloads/{file['key']}")
            self.assertEqual(len(rows), file["rows"])
            self.assertTrue(rows and all(len(row) == len(header) for row in rows))
            if "licence" in header:
                source = header.index("source")
                for row in rows:
                    self.assertTrue(row[source].startswith(("World Bank,", "Agenzia Fides,")))
        finished = CountryText.objects.filter(finished=True).values_list("name", flat=True)
        timelines = self.get("downloads/country-timelines")[1:]
        self.assertEqual({row[0] for row in timelines}, set(finished))
        self.assertEqual(self.client.get("/api/downloads/pew/").status_code, 404)


class ChartTests(TestCase):
    """The charts on country pages and in the chart builder: content/charts."""

    def read(self, name):
        return load_content.read(settings.BASE_DIR / f"content/charts/{name}.json")

    def test_every_country_page_has_its_charts(self):
        for slug in CountryText.objects.filter(language="en").values_list(
            "country__slug", flat=True
        ):
            with self.subTest(slug):
                data = self.client.get(f"/api/countries/{slug}/charts/").json()
                for year in data["religions"]["years"]:
                    total = sum(value or 0 for value in year["values"])
                    # Pew rounds, and gives no figure under 0.1%.
                    self.assertAlmostEqual(total, 100, delta=0.6)
                self.assertEqual(
                    [y["year"] for y in data["religions"]["years"]], [2010, 2020, 2070]
                )
                ages = data["ages"]
                self.assertAlmostEqual(sum(ages["men"] + ages["women"]), 100, delta=0.6)
                self.assertTrue(data["since"]["life_expectancy"]["country"])
                for chart in data["neighbours"].values():
                    self.assertIn(slug, [row["slug"] for row in chart["rows"]])
                    self.assertTrue(all(row["year"] < 2030 for row in chart["rows"]))
                    self.assertTrue(chart["sources"])

    def test_religions_agree_with_the_figures_on_the_page(self):
        figures = Figure.objects.filter(measure="christian_share", year__in=[2010, 2020])
        shares = self.read("religions")["values"]
        for figure in figures.select_related("country", "source"):
            if figure.source.key.startswith("pew-") and figure.country.slug in shares:
                share = shares[figure.country.slug][str(figure.year)][0]
                self.assertAlmostEqual(float(figure.value), share, places=1, msg=figure)

    def test_neighbours_are_real_places_and_never_the_country_itself(self):
        places = set(Country.objects.values_list("slug", flat=True)) | {
            p["slug"] for p in self.client.get("/api/places/").json()["places"]
        }
        for slug, beside in self.read("neighbours")["values"].items():
            self.assertNotIn(slug, beside)
            self.assertLessEqual({slug, *beside}, places)

    def chart(self, **params):
        return self.client.get("/api/chart/", params)

    def test_a_chart_has_five_countries_at_most_and_the_world_last(self):
        places = "world,kenya,ghana,italy,japan,peru,brazil,kenya,atlantis"
        data = self.chart(measure="births", places=places).json()
        found = [place["slug"] for place in data["series"]]
        self.assertEqual(found, ["kenya", "ghana", "italy", "japan", "peru", "world"])
        years = [point["year"] for point in data["series"][0]["points"]]
        self.assertEqual(years, sorted(years))
        self.assertEqual(data["sources"][0]["publisher"], "World Bank")

    def test_a_chart_says_what_its_source_leaves_out(self):
        data = self.chart(measure="pressure", places="nigeria,brazil").json()
        self.assertEqual([place["slug"] for place in data["series"]], ["nigeria"])
        self.assertEqual(data["missing"], ["Brazil"])
        self.assertEqual(self.chart(measure="nonsense", places="kenya").status_code, 404)


class LibraryTests(TestCase):
    """The fact library: every sourced line on the site in one list."""

    def library(self, **params):
        return self.client.get("/api/library/", params).json()

    def test_every_fact_has_a_source_and_a_place(self):
        page, seen = 1, 0
        while True:
            data = self.library(page=page)
            for fact in data["facts"]:
                self.assertTrue(fact["sources"], fact)
                self.assertTrue(fact["path"].startswith("/"), fact)
                self.assertNotIn("{", "".join(run["text"] for run in fact["text"]))
            seen += len(data["facts"])
            if page == data["pages"] or page == 20:
                break
            page += 1
        self.assertEqual(seen, min(data["everything"], 20 * 24))
        self.assertEqual(sum(data["counts"].values()), data["everything"])

    def test_words_and_choices_narrow_it(self):
        data = self.library(q="kenya christians")
        self.assertIn("Kenya", data["facts"][0]["title"][0]["text"])
        self.assertTrue(any(run["mark"] for run in data["facts"][0]["text"]))
        numbers = self.library(country="kenya", kind="number")
        self.assertEqual({f["kind"] for f in numbers["facts"]}, {"number"})
        self.assertEqual({f["path"] for f in numbers["facts"]}, {"/countries/kenya#numbers"})
        self.assertEqual(self.library(q="zzzzqqq")["found"], 0)
        self.assertEqual(self.library(page="nonsense")["page"], 1)

    def test_only_in_the_languages_it_is_written_in(self):
        self.assertEqual(self.client.get("/api/library/", {"language": "fr"}).status_code, 404)
