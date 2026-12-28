"""What people do together or day by day: courses, quizzes, activity sheets and reading lists.

These follow the same rules as the rest of the site (see atlas/models.py). Nothing factual
exists without a source, and text is stored one row per language.
"""

from django.db import models

from atlas.models import Country, Source


class Course(models.Model):
    """Steps to take in order: days of prayer, weeks for a group, or lessons."""

    class Kind(models.TextChoices):
        JOURNEY = "journey", "Prayer journey, day by day"
        GROUP = "group", "Small group course, week by week"
        LESSONS = "lessons", "Lessons"

    key = models.SlugField()
    language = models.CharField(max_length=10)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField()
    how = models.JSONField(default=list, help_text="How to use it: a list of short paragraphs.")
    photo = models.CharField(
        max_length=100, help_text='A photo we hold, as "ghana/kumasi-wesley" or "home/…".'
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_course_per_language")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class Lesson(models.Model):
    """A day, a week or a lesson. Only its passages state facts, and each has its source."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    number = models.PositiveSmallIntegerField(help_text="Counted from 1.")
    title = models.CharField(max_length=120)
    summary = models.TextField()
    photo = models.CharField(max_length=100, blank=True)
    country = models.ForeignKey(Country, null=True, blank=True, on_delete=models.SET_NULL)
    verse = models.TextField(blank=True, help_text="From the Open Word Bible, word for word.")
    verse_ref = models.CharField(max_length=60, blank=True)
    read = models.CharField(
        max_length=60, blank=True, help_text="A longer Bible reading to look up, such as Acts 2."
    )
    welcome = models.TextField(blank=True, help_text="A question to open a group's evening.")
    questions = models.JSONField(default=list, blank=True)
    prayers = models.JSONField(default=list, blank=True)
    action = models.TextField(blank=True, help_text="One thing to do.")
    leader = models.JSONField(default=list, blank=True, help_text="Notes for a group's leader.")
    books = models.JSONField(default=list, blank=True, help_text="Books to read on Ochorus.")

    class Meta:
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(fields=["course", "number"], name="one_lesson_per_number")
        ]

    def __str__(self):
        return f"{self.course.title} {self.number}: {self.title}"


class LessonPassage(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="passages")
    order = models.PositiveSmallIntegerField()
    heading = models.CharField(
        max_length=120, blank=True, help_text="Only on the first passage of each part."
    )
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="+")
    also = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text[:60]


class Quiz(models.Model):
    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField()

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "quizzes"
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_quiz_per_language")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    order = models.PositiveSmallIntegerField()
    question = models.TextField()
    answers = models.JSONField()
    answer = models.PositiveSmallIntegerField(help_text="The right answer, counted from 0.")
    reply = models.TextField(help_text="What the reader learns once they have answered.")
    photo = models.CharField(max_length=100, blank=True)
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="+")
    lesson = models.OneToOneField(
        Lesson, null=True, blank=True, on_delete=models.CASCADE, related_name="quiz_question"
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.question[:60]


class FamilySheet(models.Model):
    """A page to print and do together. What ``content`` holds depends on its kind."""

    class Kind(models.TextChoices):
        CARDS = "cards", "Cards to cut out"
        DRAW = "draw", "Drawing"
        MAP = "map", "Map to colour"
        MATCH = "match", "Matching"
        MESSAGE = "message", "Secret message"
        PASSPORT = "passport", "Prayer passport"
        TIMELINE = "timeline", "Story to put in order"
        WORDS = "words", "Word search"

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=120)
    summary = models.TextField()
    ages = models.CharField(max_length=40)
    steps = models.JSONField(default=list, help_text="What to do: a list of short sentences.")
    content = models.JSONField()
    talk = models.JSONField(default=list, help_text="Questions to talk about together.")
    sources = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_sheet_per_language")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class ReadingList(models.Model):
    """Free books on Ochorus that go with a subject."""

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField()
    books = models.JSONField(help_text="Each with its slug, title, author and a note.")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_list_per_language")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"
