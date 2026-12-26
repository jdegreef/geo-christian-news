"""Look through the news feeds for new headlines. Editors can also do this in the admin."""

from django.core.management.base import BaseCommand

from atlas.feeds import find


class Command(BaseCommand):
    help = "Save new headlines from content/feeds.json as leads for the editors."

    def handle(self, *args, **options):
        found, problems = find()
        self.stdout.write(f"{found} new headlines")
        for problem in problems:
            self.stderr.write(problem)
