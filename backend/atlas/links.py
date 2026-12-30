"""Links between articles and everything else that mentions them.

Nobody marks links by hand. An article's title and other names are looked for in the site's
text, so a new article is linked from every page that already mentions it, and a page's
"What links here" is always true. Matching is exact: case counts, and only whole words do.
"""

import re

from .models import Article, ArticlePassage, Entry, GuidePassage, Passage, Person, StateLine, Story

# Other names that begin with an article's title. They are never linked.
SOMEONE_ELSE = ["Martin Luther King", "London Missionary Society"]


class Linker:
    """Finds the articles that a language's text mentions."""

    def __init__(self, language: str):
        self.language = language
        self.articles = list(Article.objects.filter(language=language))
        self.by_name = {name: a for a in self.articles for name in [a.title, *a.names]}
        # The longest name first, so that "Francis of Assisi" is never read as "Francis".
        names = sorted([*self.by_name, *SOMEONE_ELSE], key=len, reverse=True)
        self.pattern = re.compile(rf"(?<!\w)(?:{'|'.join(map(re.escape, names))})(?!\w)")

    def _mentions(self, text: str):
        return (m for m in self.pattern.finditer(text) if m.group() in self.by_name)

    def keys(self, text: str) -> set[str]:
        return {self.by_name[found.group()].key for found in self._mentions(text)}

    def runs(self, text: str, seen: set[str]) -> list[dict]:
        """``text`` cut into runs, each with the article it should link to, if any.

        Only the first mention on a page is a link: ``seen`` holds the articles that the page
        has linked to already, starting with its own if it is an article itself.
        """
        runs, end = [], 0
        for found in self._mentions(text):
            key = self.by_name[found.group()].key
            if key in seen:
                continue
            seen.add(key)
            if found.start() > end:
                runs.append({"text": text[end : found.start()], "article": None})
            runs.append({"text": found.group(), "article": key})
            end = found.end()
        if end < len(text):
            runs.append({"text": text[end:], "article": None})
        return runs

    def for_story(self, story: Story) -> list[Article]:
        """The articles that explain a story: those an editor chose, and those it mentions."""
        keys = {a.key for a in story.articles.all()}
        keys |= self.keys(f"{story.summary} {story.background}")
        return [a for a in self.articles if a.key in keys]

    def to(self, key: str) -> dict[str, set]:
        """What mentions an article: articles and guides by key, country pages and histories
        by the country."""
        language = self.language

        def places(rows):
            return {place for place, text in rows if key in self.keys(text)}

        return {
            "articles": places(
                ArticlePassage.objects.filter(section__article__language=language).values_list(
                    "section__article__key", "text"
                )
            )
            - {key},
            "guides": places(
                (key, f"{name}. {text}")
                for key, name, text in GuidePassage.objects.filter(
                    section__guide__language=language
                ).values_list("section__guide__key", "name", "text")
            ),
            "countries": places(
                Entry.objects.filter(kind=Entry.Kind.HISTORY, language=language).values_list(
                    "country", "text"
                )
            )
            | places(StateLine.objects.filter(language=language).values_list("country", "text")),
            "histories": places(
                Passage.objects.filter(chapter__language=language).values_list(
                    "chapter__country", "text"
                )
            )
            | {
                country
                for country, name, text in Person.objects.filter(language=language).values_list(
                    "country", "name", "text"
                )
                if key in self.keys(f"{name}. {text}")
            },
        }
