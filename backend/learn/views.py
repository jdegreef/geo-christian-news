from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from atlas.links import Linker
from atlas.models import CountryText
from atlas.views import _chosen_photos, _language, _passage, _source

from .models import Course, FamilySheet, Path, Quiz, ReadingList, Word


# The photo at the top of the learning centre.
LEAD = "home/ghana-church-members"


def _course_card(course, photos) -> dict:
    return {
        "key": course.key,
        "kind": course.kind,
        "title": course.title,
        "summary": course.summary,
        "photo": photos.get(course.photo),
        "count": course.lessons.count(),
    }


def _path_card(path, photos) -> dict:
    return {
        "key": path.key,
        "title": path.title,
        "summary": path.summary,
        "photo": photos.get(path.photo),
    }


@api_view(["GET"])
def path(request, key):
    language = _language(request)
    found = Path.objects.filter(key=key, language=language).first()
    if found is None:
        raise Http404
    photos = _chosen_photos([found.photo], language)
    return Response({**_path_card(found, photos), "intro": found.intro, "stages": found.stages})


@api_view(["GET"])
def words(request):
    """The whole glossary, in the order of the alphabet."""
    language = _language(request)
    found = Word.objects.filter(language=language).select_related("source").prefetch_related("also")
    return Response(
        [
            {
                **{f: getattr(w, f) for f in ("key", "word", "group", "meaning", "more", "page")},
                "sources": [_source(s) for s in [w.source, *w.also.all()]],
            }
            for w in sorted(found, key=lambda w: w.word.casefold())
        ]
    )


@api_view(["GET"])
def everything(request):
    """What there is to do, for the page that leads to all of it."""
    language = _language(request)
    courses = Course.objects.filter(language=language)
    paths = Path.objects.filter(language=language)
    photos = _chosen_photos([LEAD, *(x.photo for x in [*courses, *paths])], language)
    return Response(
        {
            "photo": photos.get(LEAD) if paths else None,
            "paths": [_path_card(p, photos) for p in paths],
            "words": Word.objects.filter(language=language).count(),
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
    lessons = found.lessons.select_related("country").prefetch_related(
        "passages__source", "passages__also", "dates__source", "quiz_questions__source"
    )
    chosen = [p.photo for lesson in lessons for p in lesson.passages.all()]
    photos = _chosen_photos([found.photo, *(lesson.photo for lesson in lessons), *chosen], language)
    meanings = {w.key: w for w in Word.objects.filter(language=language)}
    names = dict(CountryText.objects.filter(language=language).values_list("country_id", "name"))
    linker = Linker(language)

    def show(lesson):
        seen = set()
        return {
            **{
                field: getattr(lesson, field)
                for field in (
                    *("number", "title", "summary", "verse", "verse_ref", "read", "welcome"),
                    *("questions", "prayers", "action", "leader", "books"),
                    *("aim", "points", "places"),
                )
            },
            "photo": photos.get(lesson.photo),
            "country": {"slug": lesson.country.slug, "name": names[lesson.country_id]}
            if lesson.country_id in names
            else None,
            "passages": [
                {
                    "heading": p.heading,
                    "photo": photos.get(p.photo),
                    **_passage(p, linker, seen),
                }
                for p in lesson.passages.all()
            ],
            "dates": [
                {"when": d.when, "text": d.text, "source": _source(d.source)}
                for d in lesson.dates.all()
            ],
            "words": [
                {"key": key, "word": meanings[key].word, "meaning": meanings[key].meaning}
                for key in lesson.words
            ],
            # The lesson's photo is already at the top of its page.
            "quiz": [_question(q, {}) for q in lesson.quiz_questions.all()],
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
    photos = _chosen_photos([q.photo for q in questions], language)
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
