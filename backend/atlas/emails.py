"""The daily prayer and each country's news by email, sent through Resend (resend.com).

We keep no addresses ourselves. Signing up sends a link that carries the address, signed.
Only when the reader confirms does the address go to Resend, which also handles unsubscribing.

The prayer and the country news are two lists ("segments") at Resend. Which countries a reader
follows is kept there too: each country is a "topic", and its news goes only to readers who
chose that topic. The weekly briefing on the whole world is one more topic on the news list.
"""

import json
import time
from datetime import UTC, date, datetime, timedelta
from html import escape
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.core import signing
from django.core.cache import cache

from .briefing import spread_out
from .models import CountryText, DayPrayer, Story
from .prayer_year import prayers_from

# The emails are written in English, and their list holds English readers. Another language
# needs its own wording here and its own list at Resend.
LANGUAGE = "en"
SALT = "daily-prayer"
NEWS_SALT = "country-news"
DAY = 24 * 60 * 60
LINK_LASTS = 3 * DAY
# Resend's free plan sends 100 single emails a day. The daily prayer itself doesn't count.
CONFIRMATIONS_A_DAY = 90
CONFIRMATIONS_PER_ADDRESS = 3
# The rest of the 100 tell the owner about mistakes readers report.
NOTICES_A_DAY = 10
MOST_FOLLOWED = 20
# Followed like a country, but it is the week's news from everywhere. No country has this slug.
WEEK = "week"
WEEK_TOPIC = "The church this week"
# Resend takes only a few calls a second.
PAUSE = 0.6


class ResendError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def is_on() -> bool:
    return bool(settings.RESEND_API_KEY and settings.RESEND_SEGMENT_ID)


def news_is_on() -> bool:
    return bool(settings.RESEND_API_KEY and settings.RESEND_NEWS_SEGMENT_ID)


def call(method: str, path: str, body: dict | list | None = None) -> dict:
    request = Request(
        f"https://api.resend.com/{path}",
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json",
            # Resend turns away Python's default name.
            "User-Agent": "church-observer",
        },
    )
    try:
        with urlopen(request, timeout=8) as response:
            return json.load(response)
    except HTTPError as error:
        # Not the path: it can hold a reader's address, and this ends up in the logs.
        raise ResendError(f"Resend answered {error.code} to a {method}", error.code) from error
    except (OSError, ValueError) as error:
        raise ResendError(f"Resend can't be reached: {type(error).__name__}") from error


def _page(paragraphs: list[str], footer: str) -> str:
    body = "".join(f'<p style="margin:0 0 16px">{p}</p>' for p in paragraphs)
    return (
        '<div style="max-width:34rem;margin:0 auto;padding:24px;'
        'font:17px/1.6 Georgia,serif;color:#221c15">'
        f'{body}<p style="margin:32px 0 0;font:13px/1.5 sans-serif;color:#6e6358">{footer}</p>'
        "</div>"
    )


def _link(url: str, label: str) -> str:
    return f'<a href="{escape(url)}" style="color:#3f3d9a">{escape(label)}</a>'


def under(key: str, limit: int) -> bool:
    """Counts one more today, and says if that is within the limit.

    Counted in this process's memory, which is enough while the API runs as one process.
    """
    cache.add(key, 0, DAY)
    return cache.incr(key) <= limit


def may_send_confirmation(address: str) -> bool:
    return under(f"confirm:{signing.Signer().signature(address)}", CONFIRMATIONS_PER_ADDRESS) and (
        under("confirm", CONFIRMATIONS_A_DAY)
    )


def send_confirmation(address: str) -> None:
    _send_link(
        address,
        "/pray/confirm",
        signing.dumps(address, salt=SALT),
        "Confirm your daily prayer email",
        "Please confirm that you want one short prayer a day from Church Observer.",
    )


def send_news_confirmation(address: str, slugs: list[str]) -> None:
    if slugs == [WEEK]:
        _send_link(
            address,
            "/news/week/confirm",
            signing.dumps([address, slugs], salt=NEWS_SALT),
            f"Confirm your weekly email: {WEEK_TOPIC}",
            "Please confirm that you want the week’s news of the world church by email from "
            "Church Observer. It comes on Mondays, once a week at most.",
        )
        return
    names = [names.in_sentence for names in _followable().filter(country__slug__in=slugs)]
    _send_link(
        address,
        "/follow/confirm",
        signing.dumps([address, slugs], salt=NEWS_SALT),
        "Confirm the countries you follow",
        "Please confirm that you want news by email from Church Observer about "
        f"{_listed(names)}. Each country sends at most one email a week.",
    )


def _listed(names: list[str]) -> str:
    return " and ".join(filter(None, [", ".join(names[:-1]), names[-1]]))


def _send_link(address: str, page: str, token: str, subject: str, ask: str) -> None:
    url = f"{settings.SITE_URL}{page}?{urlencode({'token': token})}"
    ignore = "If you didn't ask for this, ignore this email and you won't hear from us again."
    call(
        "POST",
        "emails",
        {
            "from": settings.EMAIL_FROM,
            "to": [address],
            "subject": subject,
            "html": _page([ask, _link(url, "Confirm my email")], ignore),
            "text": f"{ask}\n\n{url}\n\n{ignore}",
        },
    )


def read_token(token: str) -> str | None:
    """The address in a link we sent, or None if it is too old or not ours."""
    try:
        return signing.loads(token, salt=SALT, max_age=LINK_LASTS)
    except signing.BadSignature:
        return None


def read_news_token(token: str) -> tuple[str, list[str]] | None:
    """The address and countries in a link we sent, or None if it is too old or not ours."""
    try:
        address, slugs = signing.loads(token, salt=NEWS_SALT, max_age=LINK_LASTS)
    except signing.BadSignature:
        return None
    return address, slugs


def add_reader(address: str) -> None:
    _join(address, settings.RESEND_SEGMENT_ID)


def _join(address: str, segment: str) -> bool:
    """Puts the address on a list. True if it had unsubscribed from everything before."""
    contact = f"contacts/{quote(address, safe='')}"
    try:
        left = call("GET", contact).get("unsubscribed", False)
    except ResendError:
        # Not known yet. If it is anything worse, this fails too.
        left = False
        call("POST", "contacts", {"email": address})
    if left:
        # Coming back for one of our emails must not bring back the other.
        for other in {settings.RESEND_SEGMENT_ID, settings.RESEND_NEWS_SEGMENT_ID} - {segment, ""}:
            try:
                call("DELETE", f"{contact}/segments/{other}")
            except ResendError as error:
                # Fine if they were never on it, but any other failure must stop here.
                if error.status != 404:
                    raise
        call("PATCH", contact, {"unsubscribed": False})
    call("POST", f"{contact}/segments/{segment}")
    return left


def _followable():
    """Every country in the world by its name: news can come from one with no page yet."""
    return DayPrayer.objects.filter(language=LANGUAGE).select_related("country").order_by("name")


def followable(slugs: list[str]) -> list[str]:
    """Those of ``slugs`` that a reader can follow, each once. The briefing is chosen by itself."""
    if slugs == [WEEK]:
        return slugs
    return list(
        _followable().filter(country__slug__in=slugs).values_list("country__slug", flat=True)
    )


def _rows(path: str, pages: int = 10) -> list[dict]:
    """The rows of one of Resend's lists, which come 100 at a time."""
    rows, more = [], ""
    for _ in range(pages):
        page = call("GET", f"{path}?limit=100{more}")
        rows += page["data"]
        if not page.get("has_more"):
            break
        more = f"&after={rows[-1]['id']}"
    return rows


def _sent() -> set[str]:
    """The names of the emails sent to a list lately: the newest 300, over a week's worth even
    if every country had news. The whole list would grow for ever."""
    return {broadcast["name"] for broadcast in _rows("broadcasts", pages=3)}


def _topic(country: DayPrayer) -> str:
    """The topic's name at Resend. Readers see it when they unsubscribe."""
    return f"News from {country.in_sentence}"


def follow(address: str, slugs: list[str]) -> None:
    topics = {topic["name"]: topic["id"] for topic in _rows("topics")}
    chosen = [_topic(country) for country in _followable().filter(country__slug__in=slugs)]
    if slugs == [WEEK]:
        chosen = [WEEK_TOPIC]
    for name in chosen:
        if name not in topics:
            # At Resend, "opt_out" means that nobody gets it until they choose it.
            body = {"name": name, "default_subscription": "opt_out"}
            topics[name] = call("POST", "topics", body)["id"]
    came_back = _join(address, settings.RESEND_NEWS_SEGMENT_ID)
    call(
        "PATCH",
        f"contacts/{quote(address, safe='')}/topics",
        [
            {"id": topic, "subscription": "opt_in" if name in chosen else "opt_out"}
            for name, topic in topics.items()
            # A reader adding a country keeps the others. One who had left starts again.
            if name in chosen or came_back
        ],
    )


def praying_countries(language: str):
    return (
        CountryText.objects.filter(language=language, country__prayers__language=language)
        .select_related("country")
        .distinct()
        .order_by("name")
    )


def prayer_on(day: date):
    """The country and prayer the Pray page shows on this day."""
    return next((prayer for _, prayer in prayers_from(day, 1, LANGUAGE)), None)


def daily_prayer(day: date, unsubscribe: str) -> dict | None:
    """The day's email, without who it goes to."""
    prayer = prayer_on(day)
    if not prayer:
        return None
    name = prayer.in_sentence
    pray = f"{settings.SITE_URL}/pray"
    links = [("Sources and figures", f"{pray}?day={day.isoformat()}"), ("More prayers", pray)]
    background = [line.text for line in prayer.background.all()]
    if prayer.country.texts.filter(language=LANGUAGE).exists():
        page = f"{settings.SITE_URL}/countries/{prayer.country.slug}"
        links.insert(0, (f"About {name}", page))
    why = "You get this because you asked for one prayer a day from Church Observer."
    postal = settings.EMAIL_POSTAL_ADDRESS
    footer = f'{why}<br><a href="{unsubscribe}" style="color:#6e6358">Unsubscribe</a>'
    return {
        "from": settings.EMAIL_FROM,
        "subject": f"Pray for {name}: {prayer.title}",
        "html": _page(
            [
                f"<strong>Pray for {escape(name)}</strong><br>{escape(prayer.title)}",
                escape(prayer.text),
                "<strong>Pray for</strong>" + "".join(f"<br>• {escape(p)}" for p in prayer.points),
                "<strong>Background</strong><br>" + escape(" ".join(background)),
                " &nbsp; ".join(_link(url, label) for label, url in links),
            ],
            footer + (f"<br>{escape(postal)}" if postal else ""),
        ),
        "text": f"Pray for {name}\n{prayer.title}\n\n{prayer.text}\n\n"
        + "Pray for\n"
        + "".join(f"- {point}\n" for point in prayer.points)
        + "\nBackground\n"
        + " ".join(background)
        + "\n\n"
        + "".join(f"{label}: {url}\n" for label, url in links)
        + "\n"
        + f"{why}\nUnsubscribe: {unsubscribe}"
        + (f"\n{postal}" if postal else ""),
    }


def today() -> date:
    return datetime.now(UTC).date()


def send_daily_prayer(day: date) -> bool:
    """Send the day's prayer to every reader. False if it has gone already."""
    name = f"Daily prayer {day.isoformat()}"
    if name in _sent():
        return False
    email = daily_prayer(day, "{{{RESEND_UNSUBSCRIBE_URL}}}")
    if email is None:
        raise ResendError(f"There is no prayer for {day}")
    call(
        "POST",
        "broadcasts",
        {**email, "name": name, "segment_id": settings.RESEND_SEGMENT_ID, "send": True},
    )
    return True


def _approved_last_week(day: date):
    """The stories a person approved in the week that ended on the last Monday, newest first,
    whatever day the news itself is from."""
    monday = day - timedelta(day.weekday())
    end = datetime(monday.year, monday.month, monday.day, tzinfo=UTC)
    return (
        Story.objects.filter(
            language=LANGUAGE,
            status=Story.Status.PUBLISHED,
            reviewed_at__gte=end - timedelta(7),
            reviewed_at__lt=end,
        )
        .order_by("-date", "key")
        .prefetch_related("countries")
    )


def country_news(day: date, unsubscribe: str) -> list[tuple[str, dict]]:
    """Each country's email for last week, with its topic's name. No news, no email."""
    by_country = {}
    for story in _approved_last_week(day):
        for country in story.countries.all():
            by_country.setdefault(country.pk, []).append(story)
    return [
        (_topic(country), _news_email(country, by_country[country.country_id], unsubscribe))
        for country in _followable().filter(country__in=by_country)
    ]


def _news_email(country: DayPrayer, stories: list[Story], unsubscribe: str) -> dict:
    name = country.in_sentence
    return _stories_email(
        f"{country.name}: {stories[0].headline}",
        [(f"This week’s news from {name}", stories)],
        f"You get this because you follow {name} on Church Observer.",
        unsubscribe,
    )


def weekly_briefing(day: date, unsubscribe: str) -> list[tuple[str, dict]]:
    """Last week's news from everywhere, ending on the good news. Empty if there was none."""
    stories = list(_approved_last_week(day))
    full = spread_out(stories)
    if not full:
        return []
    news = [story for story in full if not story.good_news]
    good = [story for story in full if story.good_news]
    lead = (news or good)[0]
    prayers = [story.prayer for story in full if story.prayer][:3]
    email = _stories_email(
        f"{WEEK_TOPIC}: {lead.headline}",
        [(WEEK_TOPIC, news), ("Good news" if news else WEEK_TOPIC, good)],
        "You get this because you asked for the week’s news from Church Observer.",
        unsubscribe,
        prayers=prayers,
        also=[story for story in stories if story not in full],
    )
    return [(WEEK_TOPIC, email)]


def _stories_email(
    subject: str,
    parts: list[tuple[str, list[Story]]],
    why: str,
    unsubscribe: str,
    prayers: list[str] = (),
    also: list[Story] = (),
) -> dict:
    """An email of stories in brief, each with a link to its page. ``parts``: title and stories."""
    postal = settings.EMAIL_POSTAL_ADDRESS
    change = "Unsubscribe, or change what you get"
    html, text = [], []

    def title(words):
        html.append(f"<strong>{escape(words)}</strong>")
        text.append(words)

    for words, stories in parts:
        if not stories:
            continue
        title(words)
        for story in stories:
            url = f"{settings.SITE_URL}/news/{story.key}"
            html.append(
                f"<strong>{escape(story.headline)}</strong><br>{escape(story.summary)}<br>"
                + _link(url, "Read the story and its sources")
            )
            text.append(f"{story.headline}\n{story.summary}\n{url}")
    if prayers:
        title("Pray with the week’s news")
        html += map(escape, prayers)
        text += prayers
    if also:
        title("Also this week")
        for story in also:
            url = f"{settings.SITE_URL}/news/{story.key}"
            html.append(_link(url, story.headline))
            text.append(f"{story.headline}\n{url}")
    footer = f'{escape(why)}<br><a href="{unsubscribe}" style="color:#6e6358">{change}</a>'
    return {
        "from": settings.EMAIL_FROM,
        "subject": subject,
        "html": _page(html, footer + (f"<br>{escape(postal)}" if postal else "")),
        "text": "\n\n".join(text)
        + f"\n\n{why}\n{change}: {unsubscribe}"
        + (f"\n{postal}" if postal else ""),
    }


def weekly_emails(day: date, unsubscribe: str) -> list[tuple[str, dict]]:
    """Everything that goes out on a Monday: the briefing, then each country's news."""
    return weekly_briefing(day, unsubscribe) + country_news(day, unsubscribe)


def send_country_news(day: date) -> tuple[list[str], list[str]]:
    """Send last week's news to those who chose the briefing or a country.

    Gives what went, and what failed.
    Safe to run again in the same week: what has gone is not sent twice.
    """
    ready = weekly_emails(day, "{{{RESEND_UNSUBSCRIBE_URL}}}")
    topics = {topic["name"]: topic["id"] for topic in _rows("topics")}
    gone = _sent()
    week = (day - timedelta(day.weekday() + 7)).isoformat()
    sent, failed = [], []
    for topic, email in ready:
        name = f"{topic}, week of {week}"
        # Without a topic at Resend, nobody follows the country.
        if topic not in topics or name in gone:
            continue
        time.sleep(PAUSE)
        try:
            call(
                "POST",
                "broadcasts",
                {
                    **email,
                    "name": name,
                    "segment_id": settings.RESEND_NEWS_SEGMENT_ID,
                    "topic_id": topics[topic],
                    "send": True,
                },
            )
            sent.append(topic)
        except ResendError as error:
            failed.append(f"{topic}: {error}")
    return sent, failed


def tell_owner(report) -> None:
    """Email a reader's report of a mistake to whoever looks after them, if that is set up."""
    if not (settings.RESEND_API_KEY and settings.REPORTS_TO):
        return
    if not under("notices", NOTICES_A_DAY):
        return  # It is still in the admin.
    page = f"Page: {settings.SITE_URL}{report.page}" if report.page else "No page named"
    call(
        "POST",
        "emails",
        {
            "from": settings.EMAIL_FROM,
            "to": [settings.REPORTS_TO],
            "subject": "A reader reports a mistake",
            # Plain text only: these are a stranger's words.
            "text": f"{page}\n\n{report.text}\n\nAll reports are in the admin, under Reports.",
        },
    )
