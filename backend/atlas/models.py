"""Countries, and everything we say about them.

Two rules are held by the database, not only by code:

* nothing factual exists without a source (``source`` is never null);
* a news story cannot be published without a named reviewer.

Text is stored one row per language. A language with no row shows nothing;
readers are never given English in place of their own language unannounced.
"""

from django.conf import settings
from django.db import models
from django.db.models import Q


class Source(models.Model):
    key = models.SlugField(unique=True)
    title = models.CharField(max_length=300)
    publisher = models.CharField(max_length=200)
    url = models.URLField(max_length=500)
    terms = models.TextField(blank=True, help_text="What the publisher lets us do with it.")

    class Meta:
        ordering = ["publisher", "title"]

    def __str__(self):
        return f"{self.publisher}: {self.title}"


class Region(models.Model):
    """A part of the world, such as West Africa. Every country is in one."""

    slug = models.SlugField(unique=True)
    order = models.PositiveSmallIntegerField()
    view = models.JSONField(
        help_text="What its map shows: west, south, east and north, in degrees."
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.slug


class RegionText(models.Model):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="texts")
    language = models.CharField(max_length=10)
    name = models.CharField(max_length=100)
    in_sentence = models.CharField(
        max_length=100, help_text='The name after "in", such as "the Caribbean".'
    )
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["region", "language"], name="one_region_text_per_language"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"


class Topic(models.Model):
    """A subject, such as the Bible, that gathers what the site has on it from every country.

    Facts, history lines and prayers name their topics in the content files.
    """

    slug = models.SlugField(unique=True)
    order = models.PositiveSmallIntegerField()
    photo = models.CharField(
        max_length=200, help_text="One of a country's photos, as kenya/file-name, to lead the page."
    )
    measure = models.CharField(
        max_length=30, blank=True, help_text="The ranking to show on the page, if one fits."
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.slug


class TopicText(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="texts")
    language = models.CharField(max_length=10)
    name = models.CharField(max_length=100)
    headline = models.CharField(max_length=200)
    summary = models.TextField()
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["topic", "language"], name="one_topic_text_per_language"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"


class Country(models.Model):
    """A place in the world. It has a page in each language it has a CountryText for."""

    slug = models.SlugField(unique=True)
    iso2 = models.CharField(max_length=2, unique=True)
    region = models.ForeignKey(
        Region, null=True, blank=True, on_delete=models.SET_NULL, related_name="countries"
    )

    class Meta:
        ordering = ["slug"]
        verbose_name_plural = "countries"

    def __str__(self):
        return self.slug


class CountryText(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="texts")
    language = models.CharField(max_length=10)
    name = models.CharField(max_length=100)
    other_names = models.JSONField(
        default=list, blank=True, help_text="A list of other words people search for it by."
    )
    headline = models.CharField(max_length=200, blank=True)
    summary = models.TextField(blank=True)
    history_summary = models.TextField(
        blank=True, help_text="Opens the country's history page, whose chapters carry the sources."
    )
    finished = models.BooleanField(
        default=False,
        help_text="Search engines may list this page. Set in the country's content file.",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["country", "language"], name="one_text_per_language")
        ]

    def __str__(self):
        return f"{self.name} ({self.language})"


class Figure(models.Model):
    class Measure(models.TextChoices):
        CHRISTIANS = "christians", "Number of Christians"
        WEEKLY_CHURCHGOERS = "weekly_churchgoers", "Christians who go to church every week (%)"
        WEEKLY_CATHOLICS = "weekly_catholics", "Catholics who go to church every week (%)"
        WEEKLY_ORTHODOX = "weekly_orthodox", "Orthodox who go to church every week (%)"
        CHRISTIAN_SHARE = "christian_share", "Christian share of population (%)"
        CATHOLIC_SHARE = "catholic_share", "Catholic share of population (%)"
        PROTESTANT_SHARE = "protestant_share", "Protestant share of population (%)"
        ORTHODOX_SHARE = "orthodox_share", "Orthodox share of population (%)"
        MUSLIM_SHARE = "muslim_share", "Muslim share of population (%)"
        CHRISTIAN_GROWTH = "christian_growth", "Growth in Christians, 2010 to 2020 (%)"
        MUSLIM_GROWTH = "muslim_growth", "Growth in Muslims, 2010 to 2020 (%)"
        PRESSURE = "pressure", "Open Doors pressure score (out of 100)"
        POPULATION = "population", "Population"
        CHILD_SHARE = "child_share", "Share of people aged 0 to 14 (%)"
        URBAN_SHARE = "urban_share", "Share of people living in towns and cities (%)"
        INTERNET_SHARE = "internet_share", "Share of people using the internet (%)"
        LITERACY = "literacy", "Adults who can read and write (%)"
        LIFE_EXPECTANCY = "life_expectancy", "Life expectancy at birth (years)"
        POVERTY = "poverty", "Share of people living on less than $3.00 a day (%)"
        PEOPLE_PER_PRIEST = "people_per_priest", "People for each Catholic priest"

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="figures")
    measure = models.CharField(max_length=30, choices=Measure.choices)
    year = models.PositiveSmallIntegerField()
    value = models.DecimalField(max_digits=14, decimal_places=2)
    projection = models.BooleanField(default=False)
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="figures")

    class Meta:
        ordering = ["measure", "year"]
        constraints = [
            # Two sources may disagree about the same year, and both are kept.
            models.UniqueConstraint(
                fields=["country", "measure", "year", "source"], name="one_figure_per_source"
            )
        ]

    def __str__(self):
        return f"{self.country} {self.measure} {self.year}"


class WorldFigure(models.Model):
    """One of a set of figures from one source, for every country it covers.

    Rankings and world maps use these, because figures from different sources don't compare.
    A country's own page shows its ``Figure`` rows instead, where sources may disagree.
    """

    class Region(models.TextChoices):
        AFRICA = "africa", "Africa"
        AMERICA = "america", "America"
        ASIA = "asia", "Asia"
        EUROPE = "europe", "Europe"
        OCEANIA = "oceania", "Oceania"

    country = models.ForeignKey(
        Country, null=True, blank=True, on_delete=models.CASCADE, related_name="world_figures"
    )
    region = models.CharField(
        max_length=10,
        choices=Region.choices,
        blank=True,
        help_text="For a source that counts by continent. Then there is no country.",
    )
    measure = models.CharField(max_length=30, choices=Figure.Measure.choices)
    year = models.PositiveSmallIntegerField()
    value = models.DecimalField(max_digits=14, decimal_places=2)
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="world_figures")

    class Meta:
        # Where a source ranks countries with equal scores, the file keeps its order.
        ordering = ["measure", "-value", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["measure", "country"], name="one_world_figure_per_country"
            ),
            models.UniqueConstraint(
                fields=["measure", "region"],
                condition=Q(country__isnull=True),
                name="one_world_figure_per_region",
            ),
            models.CheckConstraint(
                condition=Q(country__isnull=False, region="")
                | (Q(country__isnull=True) & ~Q(region="")),
                name="world_figure_has_country_or_region",
            ),
        ]

    def __str__(self):
        return f"{self.country or self.region} {self.measure} {self.year}"


class Entry(models.Model):
    """A sourced line of text on a country page."""

    class Kind(models.TextChoices):
        HISTORY = "history", "History"
        FACT = "fact", "Sermon fact"

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="entries")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    label = models.CharField(max_length=50, blank=True, help_text="The year, for history.")
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="entries")
    # A fact with both of these takes its turn as the weekly mission moment, and
    # gets a slide in its country's pack.
    moment_prayer = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="The weekday of the prayer to show with this fact."
    )
    moment_photo = models.SlugField(
        blank=True, help_text="The file name of the country's photo to show with this fact."
    )
    topics = models.JSONField(default=list, blank=True, help_text="The topics it belongs to.")

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "entries"
        constraints = [
            models.UniqueConstraint(
                fields=["country", "kind", "language", "order"], name="one_entry_per_place"
            )
        ]

    def __str__(self):
        return self.text[:60]


class StateLine(models.Model):
    """A sourced line about a country's church today, under one of four headings."""

    class Aspect(models.TextChoices):
        CHURCHES = "churches", "Main churches"
        GROWTH = "growth", "Growth or decline"
        CHALLENGES = "challenges", "Challenges"
        HOPE = "hope", "Signs of hope"

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="state")
    aspect = models.CharField(max_length=10, choices=Aspect.choices)
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="state_lines")
    also = models.ManyToManyField(Source, blank=True, related_name="also_state_lines")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language", "order"], name="one_state_line_per_place"
            )
        ]

    def __str__(self):
        return self.text[:60]


class Chapter(models.Model):
    """A chapter of a country's Christian history, on its own page."""

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="chapters")
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    period = models.CharField(max_length=50)
    title = models.CharField(max_length=120)
    photo = models.CharField(
        max_length=100,
        blank=True,
        help_text="The file name of one of the country's photos, or one from the archive, "
        'as "archive/martin-luther".',
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language", "order"], name="one_chapter_per_place"
            )
        ]

    def __str__(self):
        return self.title


class Passage(models.Model):
    """A paragraph of a chapter. ``source`` is required; ``also`` holds any further ones."""

    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="passages")
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="passages")
    also = models.ManyToManyField(Source, blank=True, related_name="also_passages")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["chapter", "order"], name="one_passage_per_place")
        ]

    def __str__(self):
        return self.text[:60]


class Person(models.Model):
    """Someone who shaped a country's Christian history."""

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="people")
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    name = models.CharField(max_length=120)
    years = models.CharField(max_length=50, blank=True)
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="people")

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "people"
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language", "order"], name="one_person_per_place"
            )
        ]

    def __str__(self):
        return self.name


class Guide(models.Model):
    """A page that explains the world church: where to start, a tradition, a big question, or
    the stories of its people and movements.

    Its words are in sections of sourced passages, like a history page. Its own
    ``finished`` decides if search engines may list it.
    """

    class Kind(models.TextChoices):
        START = "start", "Where to start"
        TRADITION = "tradition", "Tradition"
        QUESTION = "question", "Big question"
        PRACTICAL = "practical", "Practical help"
        HEADLINE = "headline", "Behind the headline"
        STORIES = "stories", "People and movements"
        FLAGSHIP = "flagship", "In depth"
        COMPARE = "compare", "Side by side"

    key = models.SlugField()
    language = models.CharField(max_length=10)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField(
        help_text="Opens the page; for a question, the short answer. Its sections are sourced."
    )
    photo = models.CharField(
        max_length=100,
        blank=True,
        help_text='A photo we hold, as "ghana/kumasi-wesley", or "home/…" for the home page\'s.',
    )
    stories = models.JSONField(
        default=list,
        blank=True,
        help_text="Behind the headline: the keys of the stories it explains.",
    )
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_guide_per_language"),
            models.UniqueConstraint(fields=["language", "order"], name="one_guide_per_place"),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class GuideSection(models.Model):
    """Part of a guide. A bar chart, a map or a table can stand with its passages."""

    guide = models.ForeignKey(Guide, on_delete=models.CASCADE, related_name="sections")
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    chart_title = models.CharField(max_length=120, blank=True)
    chart_unit = models.CharField(max_length=20, blank=True, help_text='Such as "%" or "million".')
    chart_rows = models.JSONField(
        default=list, blank=True, help_text="A list of [label, number] pairs."
    )
    chart_source = models.ForeignKey(
        Source, null=True, blank=True, on_delete=models.PROTECT, related_name="guide_charts"
    )
    photo = models.CharField(
        max_length=100, blank=True, help_text="A photo we hold, to go with the text."
    )
    columns = models.JSONField(
        default=list, blank=True, help_text="The headings of its table: what is set side by side."
    )
    map_title = models.CharField(max_length=120, blank=True)
    map_countries = models.JSONField(
        default=list, blank=True, help_text="The countries its map picks out, by their slugs."
    )
    map_source = models.ForeignKey(
        Source, null=True, blank=True, on_delete=models.PROTECT, related_name="guide_maps"
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["guide", "order"], name="one_guide_section_per_place"),
            models.CheckConstraint(
                condition=Q(map_countries=[]) | Q(map_source__isnull=False),
                name="guide_map_has_a_source",
            ),
            models.CheckConstraint(
                condition=Q(chart_rows=[]) | Q(chart_source__isnull=False),
                name="guide_chart_has_a_source",
            ),
        ]

    def __str__(self):
        return self.title


class GuidePassage(models.Model):
    """A paragraph of a guide. ``source`` is required; ``also`` holds any further ones.

    A guide to people or movements gives each its own passage, headed by ``name``. In a table
    each cell is a passage: ``name`` is its row and ``column`` its place in the row.
    """

    section = models.ForeignKey(GuideSection, on_delete=models.CASCADE, related_name="passages")
    order = models.PositiveSmallIntegerField()
    name = models.CharField(max_length=120, blank=True, help_text="Who or what it is about.")
    when = models.CharField(
        max_length=120, blank=True, help_text='Under the name: when and where, as "203, Carthage".'
    )
    photo = models.CharField(
        max_length=100, blank=True, help_text="A photo we hold, to show this step or person."
    )
    column = models.PositiveSmallIntegerField(null=True, blank=True)
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="guide_passages")
    also = models.ManyToManyField(Source, blank=True, related_name="also_guide_passages")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["section", "order"], name="one_guide_passage_per_place")
        ]

    def __str__(self):
        return self.text[:60]


class Branch(models.Model):
    """A family of churches, for the family tree: when it became distinct, and from which.

    The tree shows history, not rank: older families do not see themselves as branches.
    """

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    parent = models.SlugField(blank=True, help_text="The key of the family it grew out of.")
    joins = models.JSONField(
        default=dict,
        blank=True,
        help_text='Other families that came together in it, and when: {"lutheran": 1817}.',
    )
    year = models.PositiveSmallIntegerField(help_text="Where it leaves its parent on the drawing.")
    when = models.CharField(max_length=60, help_text="The date as readers see it.")
    name = models.CharField(max_length=80)
    text = models.TextField()
    guide = models.SlugField(blank=True, help_text="The guide to this family, such as lutheran.")
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="branches")
    also = models.ManyToManyField(Source, blank=True, related_name="also_branches")

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "branches"
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_branch_per_language"),
            models.UniqueConstraint(fields=["language", "order"], name="one_branch_per_place"),
        ]

    def __str__(self):
        return self.name


class Article(models.Model):
    """A page about one person, church, event or other subject, as in an encyclopedia.

    Its title and ``names`` are looked for in the site's other text, which then links here
    (see ``links.py``). It keeps its row when content is loaded, because editors may have
    given it to a story. Its own ``finished`` decides if search engines may list it.
    """

    class Kind(models.TextChoices):
        PERSON = "person", "Person"
        CHURCH = "church", "Church or movement"
        EVENT = "event", "Event"
        PLACE = "place", "Place"
        BIBLE = "bible", "Bible translation"
        SOCIETY = "society", "Mission society"
        CITY = "city", "City"
        BUILDING = "building", "Church building"
        SUNDAY = "sunday", "A Sunday with one church"
        DOCUMENT = "document", "Original document"

    key = models.SlugField()
    language = models.CharField(max_length=10)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    year = models.PositiveSmallIntegerField(
        help_text="Only puts articles in order: roughly when the person was born or it began."
    )
    title = models.CharField(max_length=120)
    names = models.JSONField(
        default=list, blank=True, help_text="Other names that mean this and nothing else."
    )
    summary = models.TextField(help_text="Opens the page. Its facts and sections are sourced.")
    countries = models.ManyToManyField(Country, blank=True, related_name="articles")
    tradition = models.SlugField(
        blank=True, help_text="The guide to its family of churches, such as lutheran."
    )
    photo = models.CharField(
        max_length=100, blank=True, help_text='A photo we hold, as "ghana/kumasi-wesley".'
    )
    gallery = models.JSONField(
        default=list, blank=True, help_text="Further photos we hold, shown together on the page."
    )
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        ordering = ["year", "title"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_article_per_language"),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class ArticleFact(models.Model):
    """A line of an article's facts box. ``source`` is required; ``also`` holds further ones."""

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="facts")
    order = models.PositiveSmallIntegerField()
    label = models.CharField(max_length=50)
    text = models.CharField(max_length=200)
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="article_facts")
    also = models.ManyToManyField(Source, blank=True, related_name="also_article_facts")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["article", "order"], name="one_article_fact_per_place")
        ]

    def __str__(self):
        return f"{self.label}: {self.text}"


class ArticleSection(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="sections")
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    photo = models.CharField(
        max_length=100, blank=True, help_text="A photo we hold, to go with the text."
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["article", "order"], name="one_article_section_per_place"
            )
        ]

    def __str__(self):
        return self.title


class ArticlePassage(models.Model):
    """A paragraph of an article. ``source`` is required; ``also`` holds any further ones."""

    section = models.ForeignKey(ArticleSection, on_delete=models.CASCADE, related_name="passages")
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    quoted = models.CharField(
        max_length=200,
        blank=True,
        help_text="If the text is someone's own words, who said it, or where in a document it is.",
    )
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="article_passages")
    also = models.ManyToManyField(Source, blank=True, related_name="also_article_passages")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["section", "order"], name="one_article_passage_per_place"
            )
        ]

    def __str__(self):
        return self.text[:60]


class WorshipPage(models.Model):
    """A page on how Christians worship around the world: songs, Christmas, art and so on.

    It holds sourced entries, or, for the Lord's Prayer, the prayer in many languages.
    """

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField()
    photo = models.CharField(
        max_length=100, blank=True, help_text='A photo we hold, as "ghana/kumasi-wesley".'
    )
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_worship_page_a_language"),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class WorshipEntry(models.Model):
    """One song, custom or work of art. Its passages are sourced, like any we publish.

    ``words`` quotes a song. Only words out of copyright, or that we may reuse, belong there,
    and ``words_source`` says where they were checked.
    """

    page = models.ForeignKey(WorshipPage, on_delete=models.CASCADE, related_name="entries")
    key = models.SlugField(help_text="Its anchor on the page.")
    order = models.PositiveSmallIntegerField()
    group = models.CharField(max_length=60, help_text='The heading it sits under, as "Africa".')
    title = models.CharField(max_length=120)
    place = models.CharField(max_length=80, help_text="As readers see it.")
    when = models.CharField(max_length=80, blank=True)
    countries = models.ManyToManyField(Country, blank=True, related_name="worship")
    photo = models.CharField(max_length=100, blank=True, help_text="A photo we hold.")
    words = models.TextField(blank=True)
    words_language = models.CharField(max_length=20, blank=True, help_text='Such as "de".')
    words_english = models.TextField(blank=True, help_text="What they mean, in the page's tongue.")
    words_note = models.CharField(max_length=200, blank=True, help_text="Who wrote or put them so.")
    words_source = models.ForeignKey(
        Source, null=True, blank=True, on_delete=models.PROTECT, related_name="worship_words"
    )

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "worship entries"
        constraints = [
            models.UniqueConstraint(fields=["page", "key"], name="one_worship_entry_per_key"),
            models.UniqueConstraint(fields=["page", "order"], name="one_worship_entry_per_place"),
            models.CheckConstraint(
                condition=Q(words="") | (Q(words_source__isnull=False) & ~Q(words_language="")),
                name="quoted_words_have_a_source_and_language",
            ),
        ]

    def __str__(self):
        return self.title


class WorshipPassage(models.Model):
    """A paragraph of an entry. ``source`` is required; ``also`` holds any further ones."""

    entry = models.ForeignKey(WorshipEntry, on_delete=models.CASCADE, related_name="passages")
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="worship_passages")
    also = models.ManyToManyField(Source, blank=True, related_name="also_worship_passages")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["entry", "order"], name="one_worship_passage_per_place")
        ]

    def __str__(self):
        return self.text[:60]


class PhotoEssay(models.Model):
    """One story told in 10 to 15 pictures, read from top to bottom."""

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField()
    photo = models.CharField(
        max_length=100, help_text='The photo it opens on, one we hold, as "ghana/kumasi-wesley".'
    )
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_essay_a_language"),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class EssayPicture(models.Model):
    """A picture and what it adds to the story. ``source`` is required; ``also`` holds more."""

    essay = models.ForeignKey(PhotoEssay, on_delete=models.CASCADE, related_name="pictures")
    order = models.PositiveSmallIntegerField()
    photo = models.CharField(max_length=100, help_text="A photo we hold.")
    title = models.CharField(max_length=120)
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="essay_pictures")
    also = models.ManyToManyField(Source, blank=True, related_name="also_essay_pictures")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["essay", "order"], name="one_essay_picture_per_place"),
            models.UniqueConstraint(fields=["essay", "photo"], name="one_essay_picture_per_photo"),
        ]

    def __str__(self):
        return self.title


class LordsPrayer(models.Model):
    """The Lord's Prayer in one language, word for word from a Bible we may quote.

    ``tag`` is the language's web code, which tells a browser how to show and speak it.
    """

    page = models.ForeignKey(WorshipPage, on_delete=models.CASCADE, related_name="prayers")
    order = models.PositiveSmallIntegerField()
    tag = models.CharField(max_length=20)
    rtl = models.BooleanField(default=False, help_text="Written from right to left.")
    name = models.CharField(max_length=80)
    own_name = models.CharField(max_length=80, blank=True)
    where = models.CharField(max_length=120, blank=True, help_text="Where it is spoken.")
    text = models.TextField()
    version = models.CharField(max_length=200, help_text="The Bible it is from, and its year.")
    rights = models.CharField(max_length=100, help_text="Why we may quote it.")
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="lords_prayers")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["page", "tag"], name="one_lords_prayer_a_language"),
            models.CheckConstraint(
                condition=~Q(text="") & ~Q(rights=""), name="lords_prayer_has_rights"
            ),
        ]

    def __str__(self):
        return self.name


class Milestone(models.Model):
    """A moment in the spread of Christianity, for the animated map.

    ``source`` is required; ``also`` holds any further ones.
    """

    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField(
        help_text="Used to divide the map into periods. Readers see `when`, which can be vaguer."
    )
    region = models.ForeignKey(
        Region, null=True, blank=True, on_delete=models.SET_NULL, related_name="milestones"
    )
    topics = models.JSONField(default=list, blank=True, help_text="The topics it belongs to.")
    when = models.CharField(max_length=50)
    place = models.CharField(max_length=80)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(
        null=True, blank=True, help_text="Neither, if this is about the whole world."
    )
    faded = models.BooleanField(
        default=False, help_text="The church here was lost or driven underground."
    )
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="milestones")
    also = models.ManyToManyField(Source, blank=True, related_name="also_milestones")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["language", "order"], name="one_milestone_per_place_in_order"
            ),
            models.CheckConstraint(
                condition=Q(latitude__isnull=True, longitude__isnull=True)
                | Q(
                    latitude__isnull=False,
                    longitude__isnull=False,
                    latitude__range=(-90, 90),
                    longitude__range=(-180, 180),
                ),
                name="milestone_is_on_the_map",
            ),
        ]

    def __str__(self):
        return f"{self.when}: {self.place}"


class Prayer(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="prayers")
    language = models.CharField(max_length=10)
    weekday = models.PositiveSmallIntegerField(help_text="0 is Sunday, 6 is Saturday.")
    title = models.CharField(max_length=120)
    text = models.TextField()
    topics = models.JSONField(default=list, blank=True, help_text="The topics it belongs to.")

    class Meta:
        ordering = ["weekday"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language", "weekday"], name="one_prayer_per_day"
            ),
            models.CheckConstraint(condition=Q(weekday__lte=6), name="weekday_in_week"),
        ]

    def __str__(self):
        return self.title


class DayPrayer(models.Model):
    """A country's prayer in "Pray for the world", which gives every country a day in turn.

    It is for every country in the world, so it carries the name itself: most have no page yet.
    """

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="day_prayers")
    language = models.CharField(max_length=10)
    place = models.PositiveSmallIntegerField(help_text="Its turn, counted from 0.")
    name = models.CharField(max_length=100)
    in_sentence = models.CharField(
        max_length=100, help_text='The name after "Pray for", such as "the Netherlands".'
    )
    title = models.CharField(max_length=120)
    text = models.TextField()
    points = models.JSONField(default=list, help_text="A list of short things to pray for.")

    class Meta:
        ordering = ["place"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language"], name="one_day_prayer_per_country"
            ),
            models.UniqueConstraint(fields=["language", "place"], name="one_day_prayer_per_place"),
        ]

    def __str__(self):
        return f"{self.name}: {self.title}"


class PrayerBackground(models.Model):
    """A sourced line that tells readers why a country's day prayer asks what it asks."""

    prayer = models.ForeignKey(DayPrayer, on_delete=models.CASCADE, related_name="background")
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="prayer_lines")
    also = models.ManyToManyField(Source, blank=True, related_name="also_prayer_lines")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["prayer", "order"], name="one_background_line_per_place"
            )
        ]

    def __str__(self):
        return self.text[:60]


class ChildrensPage(models.Model):
    """A country's page for children: a few sourced facts, a quiz made from them, and a prayer.

    Its own ``finished`` decides if search engines may list it, not the country's.
    """

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="childrens_pages")
    language = models.CharField(max_length=10)
    photo = models.SlugField(
        blank=True, help_text="The file name of one of the country's photos, to lead the page."
    )
    capital = models.CharField(max_length=100)
    capital_source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="capitals")
    prayer = models.TextField(help_text="Short enough for a child to read aloud.")
    talk = models.JSONField(default=list, help_text="A list of questions to talk about together.")
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["country", "language"], name="one_childrens_page_per_language"
            )
        ]

    def __str__(self):
        return f"{self.country} ({self.language})"


class ChildrensFact(models.Model):
    """A fact, and the quiz question it answers, so the quiz rests on the same source."""

    class Topic(models.TextChoices):
        PLACE = "place", "Place"
        NATURE = "nature", "Nature"
        PEOPLE = "people", "People"
        CHURCH = "church", "Church"
        BIBLE = "bible", "Bible"
        PERSON = "person", "Someone to know"

    page = models.ForeignKey(ChildrensPage, on_delete=models.CASCADE, related_name="facts")
    order = models.PositiveSmallIntegerField()
    topic = models.CharField(max_length=10, choices=Topic.choices)
    title = models.CharField(max_length=80)
    text = models.TextField()
    photo = models.SlugField(
        blank=True, help_text="The file name of one of the country's photos, to go with the text."
    )
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="childrens_facts")
    question = models.CharField(max_length=200)
    answers = models.JSONField(help_text="A list of answers to choose from.")
    answer = models.PositiveSmallIntegerField(help_text="Which answer is right, counting from 0.")

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["page", "order"], name="one_childrens_fact_per_place")
        ]

    def __str__(self):
        return self.title


class Photo(models.Model):
    """A country's photo or, if it has no country, one of the home page's or the archive's.

    The archive holds pictures of the people, places and events that our articles and
    histories tell of. The files are in frontend/static/photos/<folder>/.
    """

    class Shelf(models.TextChoices):
        HOME = "home", "Home page"
        ARCHIVE = "archive", "Archive"

    country = models.ForeignKey(
        Country, null=True, blank=True, on_delete=models.CASCADE, related_name="photos"
    )
    shelf = models.CharField(
        max_length=10, choices=Shelf.choices, blank=True, help_text="Only if it has no country."
    )
    order = models.PositiveSmallIntegerField()
    file = models.SlugField(help_text="The file name, without its size and ending.")
    width = models.PositiveSmallIntegerField()
    height = models.PositiveSmallIntegerField()
    focus = models.CharField(
        max_length=20,
        default="50% 15%",
        help_text="What to keep in view when the photo is cropped: across, then down.",
    )
    credit = models.CharField(max_length=200)
    license = models.CharField(max_length=100)
    license_url = models.URLField(max_length=500, blank=True)
    source_url = models.URLField(max_length=500)

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(fields=["country", "order"], name="one_photo_per_place"),
            models.UniqueConstraint(
                fields=["shelf", "order"],
                condition=Q(country__isnull=True),
                name="one_shelved_photo_per_place",
            ),
            models.CheckConstraint(
                condition=Q(country__isnull=True, shelf__in=["home", "archive"])
                | Q(country__isnull=False, shelf=""),
                name="photo_has_a_country_or_a_shelf",
            ),
            models.CheckConstraint(
                condition=~Q(credit="") & ~Q(license="") & ~Q(source_url=""),
                name="photo_has_credit_and_licence",
            ),
        ]

    def __str__(self):
        return self.key

    @property
    def folder(self) -> str:
        return self.country.slug if self.country else self.shelf

    @property
    def key(self) -> str:
        return f"{self.folder}/{self.file}"


class PhotoText(models.Model):
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name="texts")
    language = models.CharField(max_length=10)
    alt = models.CharField(max_length=300, help_text="What the photo shows, for a blind reader.")
    caption = models.CharField(max_length=300)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["photo", "language"], name="one_photo_text_per_language"
            )
        ]

    def __str__(self):
        return self.caption


class Album(models.Model):
    """A kind of photo to browse on the photos page, such as people at worship."""

    slug = models.SlugField(unique=True)
    order = models.PositiveSmallIntegerField()
    names = models.JSONField(help_text="Its name in each language it is shown in.")
    cover = models.CharField(max_length=200, help_text="One of its photos, as kenya/file-name.")
    photos = models.JSONField(help_text="Its photos, each as kenya/file-name or home/file-name.")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.slug


class Story(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    key = models.SlugField(max_length=100)
    language = models.CharField(max_length=10)
    countries = models.ManyToManyField(Country, related_name="stories")
    topics = models.ManyToManyField(Topic, blank=True, related_name="stories")
    articles = models.ManyToManyField(
        Article,
        blank=True,
        related_name="stories",
        help_text="Articles that explain this story. Any it mentions by name are added for you.",
    )
    photo = models.CharField(
        max_length=200,
        blank=True,
        help_text='A photo we hold, as "ghana/kumasi-wesley". Readers are told it is not from the '
        "event. If the story's file names a photo, change it there.",
    )
    date = models.DateField()
    headline = models.CharField(max_length=200)
    summary = models.TextField(help_text="What happened, and who says so.")
    background = models.TextField(
        blank=True,
        help_text="Why it matters: the history and numbers behind it, all from the links.",
    )
    prayer = models.TextField(blank=True, help_text="One sentence on how to pray.")
    good_news = models.BooleanField(
        default=False,
        help_text="Show it with the good news: answered prayer, growth, care, reconciliation.",
    )
    correction = models.TextField(
        blank=True,
        help_text="For a mistake readers may have seen: the date, what was wrong, what is right. "
        "It shows on the story.",
    )
    reviewer_note = models.TextField(
        blank=True, help_text="What to check before publishing. Readers never see this."
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="reviewed_stories",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-date", "key"]
        verbose_name_plural = "stories"
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_story_per_language"),
            models.CheckConstraint(
                condition=~Q(status="published")
                | Q(reviewed_by__isnull=False, reviewed_at__isnull=False),
                name="published_story_was_reviewed",
            ),
        ]

    def __str__(self):
        return self.headline


class StoryLink(models.Model):
    """A report a story rests on. We link to it and never copy it."""

    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="links")
    publisher = models.CharField(max_length=200)
    url = models.URLField(max_length=500)

    def __str__(self):
        return self.publisher


class LongStory(models.Model):
    """News that goes on for years, told as a timeline.

    Its events come from its content file. The published stories it names join them by
    their own dates, so a new story reaches the timeline when an editor publishes it.
    """

    key = models.SlugField()
    language = models.CharField(max_length=10)
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120)
    summary = models.TextField(help_text="Opens the page. Every event below it is sourced.")
    countries = models.ManyToManyField(Country, related_name="long_stories")
    photo = models.CharField(max_length=100, blank=True, help_text="Like a guide's photo.")
    stories = models.JSONField(default=list, blank=True, help_text="The keys of its stories.")
    finished = models.BooleanField(
        default=False, help_text="Search engines may list this page. Set in its content file."
    )

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "long stories"
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_long_story_per_language"),
        ]

    def __str__(self):
        return f"{self.title} ({self.language})"


class LongStoryEvent(models.Model):
    """One event on a timeline. ``source`` is required; ``also`` holds any further ones."""

    long_story = models.ForeignKey(LongStory, on_delete=models.CASCADE, related_name="events")
    date = models.CharField(
        max_length=10, help_text='As exact as we know it, to sort by: "2001", "2001-09".'
    )
    when = models.CharField(max_length=60, help_text='As readers see it: "September 2001".')
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="long_story_events")
    also = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["date", "pk"]

    def __str__(self):
        return f"{self.when}: {self.text}"


class Anniversary(models.Model):
    """Something that happened on this day in the history of the church."""

    language = models.CharField(max_length=10)
    month = models.PositiveSmallIntegerField()
    day = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    text = models.TextField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="anniversaries")
    also = models.ManyToManyField(Source, blank=True, related_name="+")
    page = models.URLField(
        blank=True, max_length=500, help_text="The exact page, if the source has one for each day."
    )

    class Meta:
        ordering = ["month", "day", "year"]
        verbose_name_plural = "anniversaries"
        constraints = [
            models.CheckConstraint(
                condition=Q(month__range=(1, 12), day__range=(1, 31)),
                name="anniversary_is_a_day",
            ),
        ]

    def __str__(self):
        return f"{self.day}/{self.month} {self.year}: {self.text}"


class Feast(models.Model):
    """A feast, a fast or a gathering in the church's year. ``rule`` says when it falls."""

    key = models.SlugField()
    language = models.CharField(max_length=10)
    rule = models.CharField(max_length=40, help_text="See church_year.py for the ways to write it.")
    name = models.CharField(max_length=120)
    kept_by = models.CharField(max_length=120, help_text="Which churches keep it.")
    text = models.TextField()
    countries = models.ManyToManyField(Country, blank=True, related_name="feasts")
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="feasts")
    also = models.ManyToManyField(Source, blank=True, related_name="+")

    class Meta:
        ordering = ["key"]
        constraints = [
            models.UniqueConstraint(fields=["key", "language"], name="one_feast_per_language"),
        ]

    def __str__(self):
        return self.name


class Report(models.Model):
    """A mistake a reader told us about. Never public, and holds nothing about the reader."""

    class Status(models.TextChoices):
        NEW = "new", "New"
        FIXED = "fixed", "Fixed"
        DISMISSED = "dismissed", "Not a mistake"

    page = models.CharField(max_length=300, blank=True, help_text="The page's address on our site.")
    text = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-sent_at"]

    def __str__(self):
        return self.text[:60]


class Lead(models.Model):
    """A headline found by ``find_news``: something an editor might look into.

    Never public. It holds the headline and the link, and none of the article.
    """

    class Status(models.TextChoices):
        NEW = "new", "New"
        CHOSEN = "chosen", "Chosen"
        DISMISSED = "dismissed", "Not for us"

    url = models.URLField(max_length=500, unique=True)
    title = models.CharField(max_length=300)
    publisher = models.CharField(max_length=200)
    published_at = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title
