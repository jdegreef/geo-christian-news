import json
from datetime import UTC, datetime

from django.conf import settings
from django.db import migrations

# On 28 December 2026 James DeGreef, the owner, asked in the project chat for 20 more stories to go
# live at once, without reading each one first. The reviewer on record says so. This is for these
# stories only. Later ones are published in the admin, by the person who read them.
REVIEWER = "james-degreef-asked-in-chat-unread"
ASKED_AT = datetime(2026, 12, 28, 1, 54, 12, tzinfo=UTC)
KEYS = [
    "sudan-old-dongola-church",
    "jesus-film-toba-qomleec",
    "myanmar-pastors-conference",
    "turkey-greek-orthodox-property",
    "ghana-young-professionals-mission",
    "peru-amazon-chapel-full",
    "brazil-former-catholics-survey",
    "tanzania-agape-gospel-band",
    "uganda-incubators-church-clinics",
    "venezuela-earthquake-children-christmas",
    "pakistan-marriage-age-bill",
    "spurgeons-college-new-owner",
    "india-archbishop-menamparampil",
    "christmas-concerts-refugees-europe",
    "alaska-bishop-snowmobile",
    "mongolia-first-nativity-baby",
    "ukraine-christmas-in-a-cellar",
    "australia-redstone-college",
    "mexico-artist-christmas-card",
    "tanzania-nyerere-sainthood",
]


def publish(apps, schema_editor):
    Country = apps.get_model("atlas", "Country")
    Story = apps.get_model("atlas", "Story")
    if not Country.objects.exists():
        return  # A new database. load_content adds the stories as drafts.
    StoryLink = apps.get_model("atlas", "StoryLink")
    Topic = apps.get_model("atlas", "Topic")
    User = apps.get_model(settings.AUTH_USER_MODEL)
    # A name on record, not a login: it has no usable password and is switched off.
    reviewer, _ = User.objects.get_or_create(
        username=REVIEWER, defaults={"password": "!", "is_active": False}
    )
    for key in KEYS:
        path = settings.BASE_DIR / "content" / "news" / f"{key}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        words = ("date", "headline", "summary", "background", "prayer", "reviewer_note")
        story, created = Story.objects.get_or_create(
            key=key,
            language=data["language"],
            defaults={word: data[word] for word in words}
            | {"status": "published", "reviewed_by": reviewer, "reviewed_at": ASKED_AT},
        )
        if created:
            story.countries.set(Country.objects.filter(slug__in=data["countries"]))
            story.topics.set(Topic.objects.filter(slug__in=data["topics"]))
            StoryLink.objects.bulk_create(StoryLink(story=story, **link) for link in data["links"])


class Migration(migrations.Migration):
    dependencies = [
        ("atlas", "0021_article_kinds"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
