from django.core.management import call_command
from django.db import connection
from django.test.runner import DiscoverRunner


class ContentRunner(DiscoverRunner):
    """Loads the content folder once, for every test to share. A test's own changes are undone."""

    def setup_databases(self, **kwargs):
        old = super().setup_databases(**kwargs)
        call_command("load_content", verbosity=0)
        # Without fresh statistics, Postgres reads whole tables whenever a test loads it again.
        with connection.cursor() as cursor:
            cursor.execute("ANALYZE")
        return old
