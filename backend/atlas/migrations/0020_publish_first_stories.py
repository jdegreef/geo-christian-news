from datetime import UTC, datetime

from django.conf import settings
from django.db import migrations

# On 27 December 2026 James DeGreef, the owner, asked for these stories to be published. James did
# so in the project chat, not in the admin, so the reviewer on record says exactly that.
# This is for these stories only. Later ones are published in the admin, by the person who read them.
REVIEWER = "james-degreef-approved-in-chat"
APPROVED_AT = datetime(2026, 12, 27, 15, 53, 53, tzinfo=UTC)
APPROVED = [
    "archbishop-makhulu-dies",
    "cuba-churches-of-christ-relief",
    "germany-christmas-survey",
    "haiti-parishes-closed",
    "jerusalem-church-leaders-christmas",
    "kano-christmas-peace",
    "pakistan-blasphemy-acquittal",
    "plateau-arrests",
    "plateau-death-toll",
    "sudan-archbishop-christmas-appeal",
    "switzerland-praisecamp",
    "uganda-religious-policy",
    "us-church-building-spending",
    "zimbabwe-bishop-moyo-dies",
]


def publish(apps, schema_editor):
    Story = apps.get_model("atlas", "Story")
    drafts = Story.objects.filter(language="en", status="draft", key__in=APPROVED)
    if not drafts.exists():
        return
    toll = drafts.filter(key="plateau-death-toll").first()
    if toll:
        toll.summary = toll.summary.replace(
            "EWTN later reported at least 134.",
            "Later reports gave a figure of at least 134, which we could not confirm.",
        )
        toll.save(update_fields=["summary"])
    # A name on record, not a login: it has no usable password and is switched off.
    User = apps.get_model(settings.AUTH_USER_MODEL)
    reviewer, _ = User.objects.get_or_create(
        username=REVIEWER, defaults={"password": "!", "is_active": False}
    )
    ready = drafts.filter(links__isnull=False).values_list("pk", flat=True)
    Story.objects.filter(pk__in=list(ready)).update(
        status="published", reviewed_by=reviewer, reviewed_at=APPROVED_AT
    )


class Migration(migrations.Migration):
    dependencies = [
        ("atlas", "0019_replace_outdated_drafts"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
