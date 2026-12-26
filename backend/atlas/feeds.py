"""Read the news feeds in content/feeds.json.

Only the headline, link and date are taken. The article itself stays with its
publisher: an editor opens it there.
"""

import calendar
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from urllib.request import Request, urlopen

import feedparser
from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .models import Lead

KEEP_DAYS = 30
MAX_BYTES = 5_000_000
AGENT = "ChurchObserver/1.0 (+https://church.observer/about)"


def feeds() -> list[dict]:
    return json.loads((settings.BASE_DIR / "content" / "feeds.json").read_text(encoding="utf-8"))


def fetch(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=10) as response:
        return response.read(MAX_BYTES)


def _published(entry) -> datetime | None:
    if when := entry.get("published_parsed") or entry.get("updated_parsed"):
        return datetime.fromtimestamp(calendar.timegm(when), UTC)
    # The World Council of Churches gives its date only inside the description.
    if inside := re.search(r'<time datetime="([^"]+)"', entry.get("summary", "")):
        when = parse_datetime(inside[1])
        return when if when and when.tzinfo else None
    return None


def parse(body: bytes, publisher: str) -> list[Lead]:
    """The dated, linked headlines in a feed. Anything else in it is passed over."""
    leads = []
    for entry in feedparser.parse(body).entries:
        when = _published(entry)
        link = entry.get("link", "")
        title = " ".join(html.unescape(re.sub(r"<[^>]+>", "", entry.get("title", ""))).split())
        if when and title and link.startswith(("https://", "http://")) and len(link) <= 500:
            leads.append(
                Lead(
                    url=link,
                    title=title[:300],
                    publisher=publisher,
                    published_at=when,
                )
            )
    return leads


def find() -> tuple[int, list[str]]:
    """Save new headlines. Returns how many, and what went wrong with which feed."""

    def read(feed):
        try:
            leads = parse(fetch(feed["url"]), feed["publisher"])
            return leads, "" if leads else f"{feed['publisher']}: no dated headlines"
        except Exception as error:  # one broken feed must not stop the others
            return [], f"{feed['publisher']}: {error}"

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(read, feeds()))

    now = timezone.now()
    oldest = now - timedelta(days=KEEP_DAYS)
    Lead.objects.filter(published_at__lt=oldest).exclude(status=Lead.Status.CHOSEN).delete()
    before = Lead.objects.count()
    Lead.objects.bulk_create(
        [lead for leads, _ in results for lead in leads if oldest <= lead.published_at <= now],
        ignore_conflicts=True,
    )
    return Lead.objects.count() - before, [problem for _, problem in results if problem]
