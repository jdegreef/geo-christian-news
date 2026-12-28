"""The photos page: every photo we hold, in an order worth scrolling through."""

from collections import defaultdict
from hashlib import md5
from itertools import groupby

# Albums that show people. A country's turn on the wall starts with these.
PEOPLE = {"worship", "singing", "holy-days"}


class Wall:
    """Each photo once, mixed so that neighbours come from different countries."""

    def __init__(self, texts, countries, albums):
        self.albums = albums
        self.by_key = {text.photo.key: text for text in texts}
        self._countries = {country.slug: country for country in countries}
        self._albums = {album.slug: set(album.photos) for album in albums}
        self._people = {
            key for slug, keys in self._albums.items() if slug in PEOPLE for key in keys
        }
        self._place = {key: self._find_place(text.photo) for key, text in self.by_key.items()}
        self._texts = self._each_once()

    def place(self, text):
        return self._place[text.photo.key]

    def _find_place(self, photo):
        """The photo's country. A home page photo's file name starts with its country's."""
        if photo.country:
            return photo.country
        words = photo.file.split("-")
        starts = ("-".join(words[:n]) for n in range(len(words), 0, -1))
        return next((self._countries[s] for s in starts if s in self._countries), None)

    def _each_once(self):
        """A country's own copy of a photo stands for the home page's too, in both their albums."""
        copies = defaultdict(list)
        for key, text in self.by_key.items():
            copies[text.photo.source_url].append(key)
        kept = []
        for keys in copies.values():
            first, *others = sorted(keys, key=lambda key: self.by_key[key].photo.folder == "home")
            kept.append(self.by_key[first])
            for album in self._albums.values():
                if album.intersection(others):
                    album.add(first)
            if self._people.intersection(others):
                self._people.add(first)
        return kept

    def chosen(self, album="", place=""):
        """The photos in an album and a region or country, either of which may be empty."""
        found = [
            text
            for text in self._texts
            if (not album or text.photo.key in self._albums.get(album, ()))
            and (not place or place in self._names_of_place(text))
        ]
        return self._mixed(found)

    def _names_of_place(self, text):
        country = self.place(text)
        if country is None:
            return ()
        return (country.slug, country.region.slug if country.region else None)

    def _mixed(self, texts):
        """Rounds of one photo from each country, shuffled, but the same each time.

        People come first: a country with no photo of them waits for the second round.
        """
        turns = defaultdict(int)
        order = {}
        for text in sorted(texts, key=lambda t: (t.photo.key not in self._people, t.photo.order)):
            place = self.place(text)
            slug = place.slug if place else ""
            if text.photo.key not in self._people:
                turns[slug] = max(turns[slug], 1)
            shuffle = md5(f"{turns[slug]} {slug}".encode()).hexdigest()
            order[text.photo.key] = (turns[slug], shuffle)
            turns[slug] += 1
        return sorted(texts, key=lambda t: order[t.photo.key])

    def of_the_week(self, day):
        """One of the home page's photos: they were chosen to fill a screen."""
        home = sorted(key for key, t in self.by_key.items() if t.photo.folder == "home")
        return self.by_key[home[day.toordinal() // 7 % len(home)]] if home else None

    def places(self, album=""):
        """Each region with photos, in our order, and how many each of its countries has."""
        counts = defaultdict(int)
        for text in self.chosen(album):
            if (country := self.place(text)) and country.region:
                counts[country] += 1
        ranked = sorted(counts.items(), key=lambda item: (item[0].region.order, item[0].slug))
        return [(r, list(group)) for r, group in groupby(ranked, key=lambda i: i[0].region)]
