from django.db import migrations

# James DeGreef, the owner, asked on 29 December 2026 for a second source on stories that rested on
# one. This adds a link to each of these and changes none of their words, so they stay published.
# It is for these links only: in the admin, a changed link still sends a story back for review.
LINKS = {
    "archbishop-makhulu-dies": (
        "Archbishop of Cape Town",
        "https://archbishop.anglicanchurchsa.org/2026/12/the-most-revd-walter-khotso-makhulu.html",
    ),
    "brazil-former-catholics-survey": (
        "A Gazeta (in Portuguese)",
        "https://www.agazeta.com.br/brasil/mais-de-25-dos-evangelicos-sao-ex-catolicos-diz-ibge-1226",
    ),
    "haiti-parishes-closed": (
        "Catholic World Report",
        "https://www.catholicworldreport.com/2026/08/12/haiti-bishop-says-gangs-target-church-as-violence-shuts-parishes-schools/",
    ),
    "india-archbishop-menamparampil": (
        "ThePrint",
        "https://theprint.in/india/archbishop-emeritus-of-guwahati-thomas-menamparampil-dies-at-90-in-hyderabad-hospital/3108340/",
    ),
    "pakistan-marriage-age-bill": (
        "Dawn",
        "https://www.dawn.com/news/2053560/senate-passes-kp-child-marriage-restraint-bill",
    ),
    "plateau-arrests": (
        "Premium Times",
        "https://www.premiumtimesng.com/regional/north-central/932422-breaking-sss-police-arrest-suspected-masterminds-of-barkin-ladi-attacks.html",
    ),
    "plateau-death-toll": (
        "Aid to the Church in Need",
        "https://www.churchinneed.org/nigeria-death-toll-rises-to-134-following-attacks/",
    ),
    "sudan-old-dongola-church": (
        "Archaeology Magazine",
        "https://archaeology.org/news/2026/11/09/archaeologists-uncover-original-floor-of-nubias-largest-medieval-cathedral/",
    ),
    "switzerland-praisecamp": (
        "Bluewin",
        "https://www.bluewin.ch/en/news/major-christian-youth-gathering-praisecamp-in-basel-li.3733749",
    ),
    "tanzania-agape-gospel-band": (
        "The Chanzo",
        "https://thechanzo.com/2026/12/07/grief-as-nine-agape-gospel-band-members-die-in-kilimanjaro-road-crash/",
    ),
    "tanzania-nyerere-sainthood": (
        "EWTN News",
        "https://www.ewtnnews.com/world/africa/beatification-cause-of-tanzania-s-first-president-now-at-witness-interrogation-stage",
    ),
    "turkey-greek-orthodox-property": (
        "Greek City Times",
        "https://greekcitytimes.com/2026/12/15/echr-turkey-greek-orthodox-foundations-property-istanbul/",
    ),
    "uganda-religious-policy": (
        "Daily Monitor",
        "https://www.monitor.co.ug/uganda/news/national/religious-leaders-govt-meet-over-new-policy-5674702",
    ),
    "zimbabwe-bishop-moyo-dies": (
        "The Herald",
        "https://www.heraldonline.co.zw/bishop-ambrose-mavingire-moyo-dies/",
    ),
}


def add_links(apps, schema_editor):
    Story = apps.get_model("atlas", "Story")
    StoryLink = apps.get_model("atlas", "StoryLink")
    for story in Story.objects.filter(language="en", key__in=LINKS):
        publisher, url = LINKS[story.key]
        StoryLink.objects.get_or_create(story=story, url=url, defaults={"publisher": publisher})


class Migration(migrations.Migration):
    dependencies = [
        ("atlas", "0033_state_of_the_church"),
    ]

    operations = [migrations.RunPython(add_links, migrations.RunPython.noop)]
