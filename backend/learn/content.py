"""Load backend/content/learn into the database. ``load_content`` calls this on every deploy.

The files are the truth: what is stored is replaced each time.
"""

import json

from django.conf import settings
from django.core.management.base import CommandError

from atlas.models import Country

from .models import (
    Course,
    FamilySheet,
    Lesson,
    LessonDate,
    LessonPassage,
    Path,
    Quiz,
    QuizQuestion,
    ReadingList,
    Word,
)

CONTENT = settings.BASE_DIR / "content" / "learn"


def read(name):
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


def files(folder):
    """Each file in a folder, by its name, in the order the files themselves give."""
    found = {path.stem: read(path) for path in (CONTENT / folder).glob("*.json")}
    return sorted(found.items(), key=lambda pair: pair[1]["order"])


def load(sources):
    """``sources`` holds every source by its key."""
    catalogue = read("books.json")

    def with_titles(books, language):
        """A book list names each book once, by its slug on Ochorus."""
        for book in books:
            try:
                book |= catalogue[language][book["slug"]]
            except KeyError:
                raise CommandError(f"No such book in books.json: {book['slug']}") from None
        return books

    for model in (Quiz, Course, FamilySheet, ReadingList, Word, Path):
        model.objects.all().delete()

    for language, words in read("glossary.json").items():
        for key, fields in words.items():
            first, *also = [sources[name] for name in fields.pop("sources")]
            word = Word.objects.create(key=key, language=language, source=first, **fields)
            word.also.set(also)

    for key, data in files("paths"):
        for language, fields in data["languages"].items():
            Path.objects.create(
                key=key, language=language, order=data["order"], photo=data["photo"], **fields
            )

    for key, data in files("courses"):
        for language, fields in data["languages"].items():
            lessons = fields.pop("lessons")
            quiz = None
            if "quiz" in fields:
                quiz = Quiz.objects.create(language=language, **fields.pop("quiz"))
            course = Course.objects.create(
                key=key,
                language=language,
                kind=data["kind"],
                order=data["order"],
                photo=data["photo"],
                **fields,
            )
            for number, lesson in enumerate(lessons, 1):
                lesson["books"] = with_titles(lesson.get("books", []), language)
                _load_lesson(course, number, lesson, quiz, sources)

    for key, data in files("quizzes"):
        for language, fields in data["languages"].items():
            questions = fields.pop("questions")
            quiz = Quiz.objects.create(key=key, language=language, order=data["order"], **fields)
            for order, question in enumerate(questions):
                _load_question(quiz, order, question, sources)

    for key, data in files("family"):
        for language, fields in data["languages"].items():
            used = [sources[name] for name in fields.pop("sources", [])]
            FamilySheet.objects.create(
                key=key, language=language, order=data["order"], kind=data["kind"], **fields
            ).sources.set(used)

    for language, lists in read("reading-lists.json").items():
        for order, fields in enumerate(lists):
            fields["books"] = with_titles(fields["books"], language)
            ReadingList.objects.create(language=language, order=order, **fields)


def _load_lesson(course, number, fields, quiz, sources):
    passages = fields.pop("passages")
    questions = fields.pop("quiz", [])
    dates = fields.pop("dates", [])
    if slug := fields.pop("country", None):
        fields["country"] = Country.objects.get(slug=slug)
    known = Word.objects.filter(language=course.language, key__in=fields.get("words", []))
    if known.count() != len(fields.get("words", [])):
        raise CommandError(f"{course.key} {number} names a word that glossary.json lacks")
    lesson = Lesson.objects.create(course=course, number=number, **fields)
    for order, date in enumerate(dates):
        LessonDate.objects.create(
            lesson=lesson, order=order, **{**date, "source": sources[date["source"]]}
        )
    for order, passage in enumerate(passages):
        first, *also = [sources[key] for key in passage["sources"]]
        LessonPassage.objects.create(
            lesson=lesson,
            order=order,
            heading=passage.get("heading", ""),
            photo=passage.get("photo", ""),
            text=passage["text"],
            source=first,
        ).also.set(also)
    for order, question in enumerate(questions):
        # The first question in the course's own quiz shows the lesson's photo.
        photo = {} if order else {"photo": lesson.photo}
        _load_question(quiz, number * 10 + order, question | photo, sources, lesson)


def _load_question(quiz, order, fields, sources, lesson=None):
    QuizQuestion.objects.create(
        quiz=quiz,
        order=order,
        lesson=lesson,
        **{**fields, "source": sources[fields["source"]]},
    )
