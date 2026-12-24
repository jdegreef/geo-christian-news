"""Everything a deploy does before the new version goes live."""

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Apply migrations, then load the content files."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False)
        call_command("load_content")
