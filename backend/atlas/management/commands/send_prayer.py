from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from atlas import emails


class Command(BaseCommand):
    help = "Email today's prayer to every reader. Safe to run twice: it goes once a day."

    def add_arguments(self, parser):
        parser.add_argument("--preview", action="store_true", help="Print it, and send nothing.")
        parser.add_argument("--to", help="Send it to this one address only, as a test.")

    def handle(self, *args, **options):
        day = emails.today()
        if options["preview"] or options["to"]:
            email = emails.daily_prayer(day, f"{settings.SITE_URL}/pray")
            if email is None:
                raise CommandError(f"There is no prayer for {day}")
        if options["preview"]:
            self.stdout.write(f"{email['subject']}\n\n{email['text']}")
            return
        if not emails.is_on():
            raise CommandError("Set RESEND_API_KEY and RESEND_SEGMENT_ID first")
        try:
            if options["to"]:
                emails.call("POST", "emails", {**email, "to": [options["to"]]})
                self.stdout.write("Test sent")
            elif emails.send_daily_prayer(day):
                self.stdout.write(f"Sent the prayer for {day}")
            else:
                self.stdout.write(f"The prayer for {day} has gone already")
        except emails.ResendError as error:
            raise CommandError(str(error)) from error
