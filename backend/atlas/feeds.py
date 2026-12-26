"""Read the news feeds in content/feeds.json.

Most are RSS. One with ``"page": true`` is an ordinary web page whose links carry
their date in the address, for a publisher with no RSS. One with an
``index`` in place of a ``publisher`` gathers from many, and each headline is
credited to the site it links to.

Only the headline, link and date are taken. The article itself stays with its
publisher: an editor opens it there.
"""

import calendar
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from urllib.parse import urljoin, urlsplit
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
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=25) as response:
        return response.read(MAX_BYTES)


def _published(entry) -> datetime | None:
    if when := entry.get("published_parsed") or entry.get("updated_parsed"):
        return datetime.fromtimestamp(calendar.timegm(when), UTC)
    # The World Council of Churches gives its date only inside the description.
    if inside := re.search(r'<time datetime="([^"]+)"', entry.get("summary", "")):
        when = parse_datetime(inside[1])
        return when if when and when.tzinfo else None
    return None


def _entries(body: bytes, feed: dict) -> list[tuple[str, str, datetime | None]]:
    """Each headline in a feed: its link, title and date."""
    if not feed.get("page"):
        entries = feedparser.parse(body).entries
        return [(e.get("link", ""), e.get("title", ""), _published(e)) for e in entries]
    links = re.findall(
        r'<a\s[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body.decode(errors="replace"), re.S
    )
    found = []
    for link, title in links:
        day = re.search(r"/(\d{4}-\d\d-\d\d)/", re.sub(r"(\d{4})/(\d\d)/(\d\d)", r"\1-\2-\3", link))
        when = parse_datetime(f"{day[1]}T00:00:00Z") if day else None
        found.append((urljoin(feed["url"], html.unescape(link)), title, when))
    return found


def _clean(title: str) -> str:
    title = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", title)).split())
    return re.sub(r"\s+([,.:;?!])", r"\1", title)


def parse(body: bytes, feed: dict) -> list[Lead]:
    """The dated, linked headlines in a feed. Anything else in it is passed over."""
    leads, now = {}, timezone.now()
    for link, title, when in _entries(body, feed):
        title = _clean(title)
        site = urlsplit(link)
        # "#" starts an advert's title in one feed; a page links its pictures with no words.
        if not when or not title or title.startswith("#") or len(link) > 500:
            continue
        if site.scheme not in ("https", "http") or not site.hostname:
            continue
        publisher = feed.get("publisher") or site.hostname.removeprefix("www.")
        # Local papers share stories, so the same headline can come many times.
        leads.setdefault(
            title.casefold(),
            Lead(
                url=link,
                title=title[:300],
                publisher=publisher,
                published_at=min(when, now),  # some feeds round up to a time still to come
            ),
        )
    return list(leads.values())


def find() -> tuple[int, list[str]]:
    """Save new headlines. Returns how many, and what went wrong with which feed."""

    def read(feed):
        name = feed.get("publisher") or urlsplit(feed["url"]).hostname
        try:
            leads = parse(fetch(feed["url"]), feed)
            return leads, "" if leads else f"{name}: no dated headlines"
        except Exception as error:  # one broken feed must not stop the others
            return [], f"{name}: {error}"

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(read, feeds()))

    now = timezone.now()
    oldest = now - timedelta(days=KEEP_DAYS)
    Lead.objects.filter(published_at__lt=oldest).exclude(status=Lead.Status.CHOSEN).delete()
    before = Lead.objects.count()
    Lead.objects.bulk_create(
        [lead for leads, _ in results for lead in leads if lead.published_at >= oldest],
        ignore_conflicts=True,
    )
    return Lead.objects.count() - before, [problem for _, problem in results if problem]
