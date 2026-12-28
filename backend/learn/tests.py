from itertools import chain

from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import TestCase

from atlas.models import Source

from . import content
from .models import Course, FamilySheet, Lesson, LessonPassage, Quiz, QuizQuestion, ReadingList


class LearnTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_content", verbosity=0)

    def get(self, path="", **params):
        return self.client.get(f"/api/learn/{path}", params)

    def pages(self):
        """Every address the list of things to do leads to."""
        found = self.get().json()
        for folder, cards in (
            ("courses", found["courses"]),
            ("quizzes", found["quizzes"]),
            ("family", found["sheets"]),
        ):
            for card in cards:
                yield card, self.get(f"{folder}/{card['key']}/")

    def test_everything_listed_has_its_page(self):
        pages = list(self.pages())
        self.assertGreaterEqual(len(pages), 16)
        for card, page in pages:
            self.assertEqual(page.status_code, 200, card["key"])
            self.assertEqual(page.json()["title"], card["title"])
            steps = page.json().get("lessons") or page.json().get("questions")
            self.assertEqual(len(steps or []), card.get("count", 0))

    def test_courses_have_the_length_their_titles_promise(self):
        lengths = {c["key"]: (c["kind"], c["count"]) for c in self.get().json()["courses"]}
        self.assertEqual(lengths["thirty-days"], ("journey", 30))
        self.assertEqual(lengths["one-church"], ("group", 4))
        self.assertEqual(lengths["church-history"], ("lessons", 20))

    def test_every_lesson_states_facts_with_sources_and_has_a_verse_and_a_prayer(self):
        for course in Course.objects.all():
            lessons = self.get(f"courses/{course.key}/", language=course.language).json()["lessons"]
            for lesson in lessons:
                self.assertTrue(lesson["passages"], lesson["title"])
                self.assertTrue(all(p["sources"] for p in lesson["passages"]), lesson["title"])
                self.assertTrue(lesson["verse"] and lesson["verse_ref"], lesson["title"])
                self.assertTrue(lesson["prayers"], lesson["title"])

    def test_every_photo_named_is_one_we_hold(self):
        for _, page in self.pages():
            for part in page.json().get("lessons") or page.json().get("questions") or []:
                if "photo" in part and part["photo"]:
                    self.assertTrue(part["photo"]["credit"] and part["photo"]["license"])
        named = chain(
            Course.objects.values_list("photo", flat=True),
            Lesson.objects.values_list("photo", flat=True),
            QuizQuestion.objects.values_list("photo", flat=True),
        )
        for photo in {p for p in named if p}:
            file = settings.BASE_DIR.parent / "frontend/static/photos" / f"{photo}-800.webp"
            self.assertTrue(file.exists(), photo)
        # A photo of a country that has no text in this language would silently vanish.
        for lesson in Lesson.objects.exclude(photo="").select_related("course"):
            page = self.get(f"courses/{lesson.course.key}/").json()
            self.assertIsNotNone(page["lessons"][lesson.number - 1]["photo"], lesson.photo)

    def test_every_question_has_one_right_answer_among_different_ones(self):
        for q in QuizQuestion.objects.all():
            self.assertGreaterEqual(len(q.answers), 3, q)
            self.assertEqual(len(set(q.answers)), len(q.answers), q)
            self.assertLess(q.answer, len(q.answers), q)
            self.assertTrue(q.reply, q)
        for quiz in Quiz.objects.all():
            right = list(quiz.questions.values_list("answer", flat=True))
            self.assertLess(max(right.count(n) for n in right), len(right) * 0.75, quiz)

    def test_the_country_quiz_does_not_give_its_answers_away(self):
        for q in self.get("quizzes/which-country/").json()["questions"]:
            self.assertNotIn(q["answers"][q["answer"]].lower(), q["photo"]["alt"].lower())

    def test_the_history_quiz_asks_one_question_from_each_lesson(self):
        lessons = self.get("courses/church-history/").json()["lessons"]
        quiz = self.get("quizzes/church-history/").json()["questions"]
        self.assertEqual(
            [q["question"] for q in quiz], [lesson["question"]["question"] for lesson in lessons]
        )

    def test_mixed_up_sheets_hold_every_answer_once(self):
        for sheet in FamilySheet.objects.filter(kind__in=["match", "timeline"]):
            items = sheet.content.get("pairs") or sheet.content["events"]
            order = sheet.content["order"]
            self.assertEqual(sorted(order), list(range(len(items))), sheet)
            self.assertNotEqual(order, sorted(order), sheet)

    def test_a_passport_names_each_country(self):
        for stop in self.get("family/prayer-passport/").json()["content"]["countries"]:
            self.assertTrue(stop["name"] and stop["prayer"])

    def test_books_come_with_a_title_and_an_author(self):
        for books in [
            *ReadingList.objects.values_list("books", flat=True),
            *Lesson.objects.values_list("books", flat=True),
        ]:
            self.assertTrue(all(b["slug"] and b["title"] and b["author"] for b in books))

    def test_a_misspelt_book_stops_the_load(self):
        real = content.read

        def read(name):
            found = real(name)
            if name == "reading-lists.json":
                found["en"][0]["books"][0]["slug"] = "atlantis"
            return found

        content.read = read
        try:
            with self.assertRaisesMessage(CommandError, "atlantis"):
                content.load({s.key: s for s in Source.objects.all()})
        finally:
            content.read = real

    def test_loading_again_adds_nothing_twice(self):
        models = (Course, Lesson, LessonPassage, Quiz, QuizQuestion, FamilySheet, ReadingList)
        before = [m.objects.count() for m in models]
        call_command("load_content", verbosity=0)
        self.assertEqual([m.objects.count() for m in models], before)

    def test_no_silent_english(self):
        found = self.get(language="fr").json()
        self.assertFalse(any(found.values()))
        self.assertEqual(self.get("courses/thirty-days/", language="fr").status_code, 404)

    def test_what_does_not_exist_is_not_found(self):
        for path in ("courses/atlantis/", "quizzes/atlantis/", "family/atlantis/"):
            self.assertEqual(self.get(path).status_code, 404)

    def test_search_finds_a_lesson_a_quiz_a_sheet_and_a_list(self):
        for query, page in (
            ("friar who asked for a debate", "learn/church-history/13"),
            ("which country is this", "learn/quizzes/which-country"),
            ("prayer passport", "learn/family/prayer-passport"),
            ("voices of the early church", "learn/reading"),
        ):
            hits = self.client.get("/api/search/", {"q": query, "type": "lesson"}).json()["hits"]
            self.assertIn(page, [hit["page"] for hit in hits], query)
