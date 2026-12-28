from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from atlas.links import Linker
from atlas.models import CountryText, PhotoText
from atlas.views import _language, _passage, _photo, _source

from .models import Course, FamilySheet, Quiz, ReadingList


def _photos(language, wanted) -> dict[str, dict]:
    """The photos named ``wanted``, such as "ghana/kumasi-wesley", all in one query."""
    files = {name.split("/")[1] for name in wanted if name}
    texts = PhotoText.objects.filter(language=language, photo__file__in=files)
    photos = {}
    for text in texts.select_related("photo__country"):
        folder = text.photo.country.slug if text.photo.country else "home"
        photos[f"{folder}/{text.photo.file}"] = {**_photo(text), "folder": folder}
    return photos


def _course_card(course, photos) -> dict:
    return {
        "key": course.key,
        "kind": course.kind,
        "title": course.title,
        "summary": course.summary,
        "photo": photos.get(course.photo),
        "count": course.lessons.count(),
    }


@api_view(["GET"])
def everything(request):
    """What there is to do, for the page that leads to all of it."""
    language = _language(request)
    courses = Course.objects.filter(language=language)
    photos = _photos(language, [c.photo for c in courses])
    return Response(
        {
            "courses": [_course_card(c, photos) for c in courses],
            "quizzes": [
                {
                    "key": q.key,
                    "title": q.title,
                    "summary": q.summary,
                    "count": q.questions.count(),
                }
                for q in Quiz.objects.filter(language=language)
            ],
            "sheets": FamilySheet.objects.filter(language=language).values(
                "key", "kind", "title", "summary", "ages"
            ),
            "reading": ReadingList.objects.filter(language=language).values(
                "key", "title", "summary", "books"
            ),
        }
    )


def _question(question, photos) -> dict:
    return {
        "question": question.question,
        "answers": question.answers,
        "answer": question.answer,
        "reply": question.reply,
        "photo": photos.get(question.photo),
        "source": _source(question.source),
    }


@api_view(["GET"])
def course(request, key):
    """A course with every lesson in full, for its own page, each lesson's and the printed one."""
    language = _language(request)
    found = Course.objects.filter(key=key, language=language).first()
    if found is None:
        raise Http404
    lessons = found.lessons.select_related("country", "quiz_question__source").prefetch_related(
        "passages__source", "passages__also"
    )
    photos = _photos(language, [found.photo, *(lesson.photo for lesson in lessons)])
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
    linker = Linker(language)

    def show(lesson):
        seen = set()
        question = getattr(lesson, "quiz_question", None)
        return {
            **{
                field: getattr(lesson, field)
                for field in (
                    *("number", "title", "summary", "verse", "verse_ref", "read", "welcome"),
                    *("questions", "prayers", "action", "leader", "books"),
                )
            },
            "photo": photos.get(lesson.photo),
            "country": {"slug": lesson.country.slug, "name": names[lesson.country_id]}
            if lesson.country_id in names
            else None,
            "passages": [
                {"heading": p.heading, **_passage(p, linker, seen)} for p in lesson.passages.all()
            ],
            # Its photo is already at the top of the lesson.
            "question": _question(question, {}) if question else None,
        }

    return Response(
        {
            **_course_card(found, photos),
            "how": found.how,
            "lessons": [show(lesson) for lesson in lessons],
        }
    )


@api_view(["GET"])
def quiz(request, key):
    language = _language(request)
    found = Quiz.objects.filter(key=key, language=language).first()
    if found is None:
        raise Http404
    questions = found.questions.select_related("source")
    photos = _photos(language, [q.photo for q in questions])
    return Response(
        {
            "key": found.key,
            "title": found.title,
            "summary": found.summary,
            "questions": [_question(q, photos) for q in questions],
        }
    )


@api_view(["GET"])
def sheet(request, key):
    found = FamilySheet.objects.filter(key=key, language=_language(request)).first()
    if found is None:
        raise Http404
    if found.kind == FamilySheet.Kind.PASSPORT:
        stops = found.content["countries"]
        texts = CountryText.objects.filter(
            language=found.language, country__slug__in=[stop["slug"] for stop in stops]
        )
        names = dict(texts.values_list("country__slug", "name"))
        for stop in stops:
            stop["name"] = names[stop["slug"]]
    return Response(
        {
            **{
                field: getattr(found, field)
                for field in ("key", "kind", "title", "summary", "ages", "steps", "content", "talk")
            },
            "sources": [_source(s) for s in found.sources.all()],
        }
    )
