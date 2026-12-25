from django.contrib import admin
from django.utils import timezone

from .models import (
    Chapter,
    Country,
    CountryText,
    Entry,
    Figure,
    Passage,
    Person,
    Prayer,
    Source,
    Story,
    StoryLink,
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
    inlines = [CountryTextInline, FigureInline]


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    search_fields = ["title", "publisher"]


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["text", "country", "kind", "language", "source"]
    list_filter = ["kind", "language", "country"]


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


class StoryLinkInline(admin.TabularInline):
    model = StoryLink
    extra = 1


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    """Status is changed only through the two actions, so a reviewer is always recorded."""

    list_display = ["headline", "language", "date", "status", "reviewed_by"]
    list_filter = ["status", "language", "countries"]
    readonly_fields = ["status", "reviewed_by", "reviewed_at"]
    inlines = [StoryLinkInline]
    actions = ["publish", "unpublish"]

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
