"""The hub on persecution, as its files hold it.

content/persecution.json holds what the hub's own pages show, and content/persecution/ has a file
for each subject. They are read as they are, so there is nothing to load. A source must be in
sources.json. A passage without one is our own advice, never a fact.
"""

from functools import cache

from django.conf import settings

from .management.commands.load_content import read

CONTENT = settings.BASE_DIR / "content"


@cache
def hub_file() -> dict:
    return read(CONTENT / "persecution.json")


@cache
def subject_file(key: str) -> dict:
    return read(CONTENT / "persecution" / f"{key}.json")


@cache
def profiles() -> dict:
    """The 50 countries on Open Doors' list, by slug."""
    return read(CONTENT / "persecution-countries.json")


def subjects(language: str) -> list[tuple[str, dict, dict]]:
    """Each subject in order: its key, its file and its words in this language."""
    found = ((key, subject_file(key)) for key in hub_file()["order"])
    return [
        (key, data, data["languages"][language])
        for key, data in found
        if language in data["languages"]
    ]
