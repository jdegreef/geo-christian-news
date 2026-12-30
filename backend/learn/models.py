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
        COURSE = "course", "Full course, part by part"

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
    aim = models.TextField(blank=True, help_text="What a group should take away. For the leader.")
    points = models.JSONField(
        default=list,
        blank=True,
        help_text="The part in a few short lines, for slides and the handout.",
    )
    words = models.JSONField(
        default=list, blank=True, help_text="Words from the glossary, by their keys."
    )
    places = models.JSONField(
        default=list, blank=True, help_text='For the map: {"name": "Lyon", "at": [45.76, 4.84]}.'
    )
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
    photo = models.CharField(max_length=100, blank=True, help_text="Shown beside the passage.")
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="+")
    also = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text[:60]


class LessonDate(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="dates")
    order = models.PositiveSmallIntegerField()
    when = models.CharField(max_length=40)
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.when}: {self.text[:60]}"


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
    lesson = models.ForeignKey(
        Lesson, null=True, blank=True, on_delete=models.CASCADE, related_name="quiz_questions"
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


class Word(models.Model):
    """A church word in the glossary. The site's text links to it where it is first used."""

    class Group(models.TextChoices):
        BELIEF = "belief", "What Christians believe"
        WORSHIP = "worship", "Worship and prayer"
        PEOPLE = "people", "People and roles"
        CHURCHES = "churches", "Churches and movements"
        HISTORY = "history", "History"
        BIBLE = "bible", "The Bible"
        MISSION = "mission", "Mission and freedom"

    key = models.SlugField()
    language = models.CharField(max_length=10)
    word = models.CharField(max_length=60)
    forms = models.JSONField(
        default=list, blank=True, help_text='Other forms to look for, such as "bishops".'
    )
    group = models.CharField(max_length=10, choices=Group.choices)
    meaning = models.TextField(help_text="One sentence that stands alone.")
    more = models.TextField(blank=True)
    linked = models.BooleanField(
        default=True,
        help_text='Off for a word with an everyday meaning too, such as "mass" or "order".',
    )
    page = models.CharField(
        max_length=100, blank=True, help_text='Where to read more, as "guides/orthodox".'
    )
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="+")
    also = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["word"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_word_per_language")
        ]

    def __str__(self):
        return f"{self.word} ({self.language})"


class Path(models.Model):
    """A way through the learning centre for one kind of reader: pages to take in order."""

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=60, help_text='Who it is for, such as "New Christians".')
    summary = models.TextField()
    photo = models.CharField(max_length=100)
    intro = models.JSONField(default=list)
    stages = models.JSONField(
        help_text='Each with a title and its steps: {"path": "/learn/x", "title": …, "why": …}.'
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_path_per_language")
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"
