from django.db import migrations

OUTDATED = {
    # The church has since held two rival synods and has two presidents.
    "gabon-church-leadership-dispute": "Rival groups in the Evangelical Church of Gabon held",
    # The camp opens on 27 December. load_content brings the draft back with new words.
    "switzerland-praisecamp": "Young people aged 13 to 25 will gather in Basel",
}


def remove(apps, schema_editor):
    """Take out two drafts that events overtook. One an editor reworded or published stays."""
    Story = apps.get_model("atlas", "Story")
    for key, opening in OUTDATED.items():
        Story.objects.filter(
            key=key, language="en", status="draft", summary__startswith=opening
        ).delete()


class Migration(migrations.Migration):
    dependencies = [("atlas", "0018_articles")]

    operations = [migrations.RunPython(remove, migrations.RunPython.noop)]
