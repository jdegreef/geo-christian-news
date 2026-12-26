"""The daily prayer by email, sent through Resend (resend.com).

We keep no addresses ourselves. Signing up sends a link that carries the address, signed.
Only when the reader confirms does the address go to Resend, which also handles unsubscribing.
"""

import json
from datetime import UTC, date, datetime
from html import escape
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.core import signing
from django.core.cache import cache

from .models import CountryText

# The emails are written in English, and their list holds English readers. Another language
# needs its own wording here and its own list at Resend.
LANGUAGE = "en"
SALT = "daily-prayer"
DAY = 24 * 60 * 60
LINK_LASTS = 3 * DAY
# Resend's free plan sends 100 single emails a day. The daily prayer itself doesn't count.
CONFIRMATIONS_A_DAY = 90
CONFIRMATIONS_PER_ADDRESS = 3


class ResendError(Exception):
    pass


def is_on() -> bool:
    return bool(settings.RESEND_API_KEY and settings.RESEND_SEGMENT_ID)


def call(method: str, path: str, body: dict | None = None) -> dict:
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
        raise ResendError(f"Resend answered {error.code} to a {method}") from error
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


def may_send_confirmation(address: str) -> bool:
    """Counted in this process's memory, which is enough while the API runs as one process."""

    def under(key, limit):
        cache.add(key, 0, DAY)
        return cache.incr(key) <= limit

    return under(f"confirm:{signing.Signer().signature(address)}", CONFIRMATIONS_PER_ADDRESS) and (
        under("confirm", CONFIRMATIONS_A_DAY)
    )


def send_confirmation(address: str) -> None:
    token = signing.dumps(address, salt=SALT)
    url = f"{settings.SITE_URL}/pray/confirm?{urlencode({'token': token})}"
    ask = "Please confirm that you want one short prayer a day from Church Observer."
    ignore = "If you didn't ask for this, ignore this email and you won't hear from us again."
    call(
        "POST",
        "emails",
        {
            "from": settings.EMAIL_FROM,
            "to": [address],
            "subject": "Confirm your daily prayer email",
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


def add_reader(address: str) -> None:
    try:
        call("POST", "contacts", {"email": address})
    except ResendError:
        pass  # Perhaps already known. If it is anything worse, the next call fails too.
    # A reader who left and came back is still marked as unsubscribed.
    contact = f"contacts/{quote(address, safe='')}"
    call("PATCH", contact, {"unsubscribed": False})
    call("POST", f"{contact}/segments/{settings.RESEND_SEGMENT_ID}")


def praying_countries(language: str):
    return (
        CountryText.objects.filter(language=language, country__prayers__language=language)
        .select_related("country")
        .distinct()
        .order_by("name")
    )


def prayer_on(day: date):
    """The country and prayer the Pray page shows on this day. Its rule is in prayer.ts."""
    countries = list(praying_countries(LANGUAGE))
    if not countries:
        return None
    text = countries[(day - date(1970, 1, 1)).days % len(countries)]
    prayer = text.country.prayers.filter(language=LANGUAGE, weekday=day.isoweekday() % 7).first()
    return prayer and (text, prayer)


def daily_prayer(day: date, unsubscribe: str) -> dict | None:
    """The day's email, without who it goes to."""
    found = prayer_on(day)
    if not found:
        return None
    text, prayer = found
    country = f"{settings.SITE_URL}/countries/{text.country.slug}"
    pray = f"{settings.SITE_URL}/pray"
    why = "You get this because you asked for one prayer a day from Church Observer."
    postal = settings.EMAIL_POSTAL_ADDRESS
    footer = f'{why}<br><a href="{unsubscribe}" style="color:#6e6358">Unsubscribe</a>'
    return {
        "from": settings.EMAIL_FROM,
        "subject": f"Pray for {text.name}: {prayer.title}",
        "html": _page(
            [
                f"<strong>Pray for {escape(text.name)}</strong><br>{escape(prayer.title)}",
                escape(prayer.text),
                f"{_link(country, f'About {text.name}')} &nbsp; {_link(pray, 'More prayers')}",
            ],
            footer + (f"<br>{escape(postal)}" if postal else ""),
        ),
        "text": f"Pray for {text.name}\n{prayer.title}\n\n{prayer.text}\n\n"
        f"About {text.name}: {country}\nMore prayers: {pray}\n\n"
        f"{why}\nUnsubscribe: {unsubscribe}" + (f"\n{postal}" if postal else ""),
    }


def today() -> date:
    return datetime.now(UTC).date()


def send_daily_prayer(day: date) -> bool:
    """Send the day's prayer to every reader. False if it has gone already."""
    name = f"Daily prayer {day.isoformat()}"
    if any(sent["name"] == name for sent in call("GET", "broadcasts")["data"]):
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
