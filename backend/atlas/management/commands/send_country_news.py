from django.core.management.base import BaseCommand, CommandError

from atlas import emails


class Command(BaseCommand):
    help = "Email last week's news, of the world and of each country. Safe to run twice in a week."

    def add_arguments(self, parser):
        parser.add_argument("--preview", action="store_true", help="Print it, and send nothing.")

    def handle(self, *args, **options):
        day = emails.today()
        if options["preview"]:
            for topic, email in emails.weekly_emails(day, "(link)"):
                self.stdout.write(f"{topic}\n{email['subject']}\n\n{email['text']}\n\n")
            return
        if not emails.news_is_on():
            raise CommandError("Set RESEND_API_KEY and RESEND_NEWS_SEGMENT_ID first")
        try:
            sent, failed = emails.send_country_news(day)
        except emails.ResendError as error:
            raise CommandError(str(error)) from error
        self.stdout.write(f"Sent: {', '.join(sent) or 'nothing new'}")
        if failed:
            raise CommandError(f"Not sent: {'; '.join(failed)}")
