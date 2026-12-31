from django.contrib import admin
from django.db.models import Count
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html

from . import feeds
from .models import (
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
    Figure,
    Guide,
    GuidePassage,
    GuideSection,
    Lead,
    LordsPrayer,
    Milestone,
    Passage,
    Person,
    PhotoEssay,
    Prayer,
    Report,
    Source,
    StateLine,
    Story,
    StoryLink,
    WorshipEntry,
    WorshipPage,
    WorshipPassage,
)


class CountryTextInline(admin.StackedInline):
    model = CountryText
    extra = 0
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished", "history_summary"]


class FigureInline(admin.TabularInline):
    model = Figure
    extra = 0


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    search_fields = ["slug", "texts__name"]
    inlines = [CountryTextInline, FigureInline]


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    search_fields = ["title", "publisher"]


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["text", "country", "kind", "language", "source"]
    list_filter = ["kind", "language", "country"]


@admin.register(StateLine)
class StateLineAdmin(admin.ModelAdmin):
    list_display = ["text", "country", "aspect", "language", "source"]
    list_filter = ["aspect", "language", "country"]


class PassageInline(admin.StackedInline):
    model = Passage
    extra = 0


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ["title", "period", "country", "language"]
    list_filter = ["language", "country"]
    inlines = [PassageInline]


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["name", "years", "country", "language", "source"]
    list_filter = ["language", "country"]


@admin.register(Prayer)
class PrayerAdmin(admin.ModelAdmin):
    list_display = ["title", "country", "language", "weekday"]


@admin.register(DayPrayer)
class DayPrayerAdmin(admin.ModelAdmin):
    """To read them in order. They are changed in content/prayer-year.json."""

    list_display = ["place", "name", "title", "text", "language"]
    list_display_links = ["title"]
    search_fields = ["name", "title", "text"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ChildrensFactInline(admin.StackedInline):
    model = ChildrensFact
    extra = 0


@admin.register(ChildrensPage)
class ChildrensPageAdmin(admin.ModelAdmin):
    list_display = ["country", "language", "finished"]
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished"]
    inlines = [ChildrensFactInline]


class GuideSectionInline(admin.TabularInline):
    model = GuideSection
    extra = 0
    fields = ["order", "title"]
    show_change_link = True


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "language", "finished"]
    list_filter = ["kind", "language", "finished"]
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished"]
    inlines = [GuideSectionInline]


class GuidePassageInline(admin.StackedInline):
    model = GuidePassage
    extra = 0


@admin.register(GuideSection)
class GuideSectionAdmin(admin.ModelAdmin):
    list_display = ["title", "guide"]
    inlines = [GuidePassageInline]


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ["name", "when", "parent", "language"]


class ArticleFactInline(admin.TabularInline):
    model = ArticleFact
    extra = 0


class ArticleSectionInline(admin.TabularInline):
    model = ArticleSection
    extra = 0
    show_change_link = True


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "language", "finished"]
    list_filter = ["kind", "language", "finished"]
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished"]
    autocomplete_fields = ["countries"]
    inlines = [ArticleFactInline, ArticleSectionInline]


class ArticlePassageInline(admin.StackedInline):
    model = ArticlePassage
    extra = 0


@admin.register(ArticleSection)
class ArticleSectionAdmin(admin.ModelAdmin):
    list_display = ["title", "article"]
    inlines = [ArticlePassageInline]


class StoryLinkInline(admin.TabularInline):
    model = StoryLink
    extra = 1


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    """Status is changed only through the two actions, so a reviewer is always recorded."""

    list_display = ["headline", "language", "date", "status", "sources", "reviewed_by"]
    list_filter = ["status", "language", ("countries", admin.RelatedOnlyFieldListFilter)]
    autocomplete_fields = ["countries"]
    filter_horizontal = ["topics", "articles"]
    readonly_fields = ["status", "reviewed_by", "reviewed_at"]
    inlines = [StoryLinkInline]
    actions = ["publish", "unpublish"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(sources=Count("links", distinct=True))

    @admin.display(ordering="sources")
    def sources(self, story):
        return story.sources

    @admin.action(description="I have reviewed these: publish them", permissions=["change"])
    def publish(self, request, queryset):
        drafts = queryset.filter(status=Story.Status.DRAFT)
        ready = drafts.filter(links__isnull=False).distinct().values_list("pk", flat=True)
        skipped = drafts.count() - len(ready)
        done = Story.objects.filter(pk__in=list(ready)).update(
            status=Story.Status.PUBLISHED, reviewed_by=request.user, reviewed_at=timezone.now()
        )
        self.message_user(request, f"Published {done}. Skipped {skipped} with no source link.")

    @admin.action(description="Take these down", permissions=["change"])
    def unpublish(self, request, queryset):
        done = queryset.update(status=Story.Status.DRAFT, reviewed_by=None, reviewed_at=None)
        self.message_user(request, f"Took down {done}.")

    def save_model(self, request, obj, form, change):
        # Editing the words of a published story sends it back for review.
        if change and form.changed_data:
            self._to_draft(obj)
        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        story = form.instance
        links_changed = any(formset.has_changed() for formset in formsets)
        if links_changed and story.status == Story.Status.PUBLISHED:
            self._to_draft(story)
            story.save()

    @staticmethod
    def _to_draft(story):
        story.status = Story.Status.DRAFT
        story.reviewed_by = None
        story.reviewed_at = None


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    """Headlines to look into. Nothing here is ever shown to readers."""

    list_display = ["title", "read", "publisher", "published_at", "status"]
    list_filter = ["status", "publisher"]
    list_editable = ["status"]
    search_fields = ["title"]
    list_per_page = 50
    change_list_template = "admin/atlas/lead/change_list.html"

    def has_add_permission(self, request):
        return False

    @admin.display(description="report")
    def read(self, lead):
        return format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer">Read it</a>', lead.url
        )

    def get_urls(self):
        find = self.admin_site.admin_view(self.find)
        return [path("find/", find, name="atlas_lead_find"), *super().get_urls()]

    def find(self, request):
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        if not self.has_change_permission(request):
            return redirect("admin:index")
        found, problems = feeds.find()
        self.message_user(request, f"New headlines: {found}.")
        for problem in problems:
            self.message_user(request, f"Could not read {problem}", "warning")
        return redirect(reverse("admin:atlas_lead_changelist"))


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """Mistakes readers told us about."""

    list_display = ["text", "page", "sent_at", "status"]
    list_filter = ["status"]
    list_editable = ["status"]
    readonly_fields = ["page", "text", "sent_at"]

    def has_add_permission(self, request):
        return False


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ["when", "place", "text", "language", "source"]
    list_filter = ["language", "faded"]


class WorshipEntryInline(admin.TabularInline):
    model = WorshipEntry
    extra = 0
    fields = ["order", "title", "place"]
    show_change_link = True


@admin.register(WorshipPage)
class WorshipPageAdmin(admin.ModelAdmin):
    list_display = ["title", "language", "finished"]
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished"]
    inlines = [WorshipEntryInline]


class WorshipPassageInline(admin.StackedInline):
    model = WorshipPassage
    extra = 0


@admin.register(WorshipEntry)
class WorshipEntryAdmin(admin.ModelAdmin):
    list_display = ["title", "place", "page"]
    list_filter = ["page"]
    autocomplete_fields = ["countries"]
    inlines = [WorshipPassageInline]


class EssayPictureInline(admin.StackedInline):
    model = EssayPicture
    extra = 0


@admin.register(PhotoEssay)
class PhotoEssayAdmin(admin.ModelAdmin):
    list_display = ["title", "language", "finished"]
    # A deploy would undo a change made here; the content file is where to set it.
    readonly_fields = ["finished"]
    inlines = [EssayPictureInline]


@admin.register(LordsPrayer)
class LordsPrayerAdmin(admin.ModelAdmin):
    list_display = ["name", "own_name", "version", "rights"]
