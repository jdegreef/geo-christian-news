# /// script
# requires-python = ">=3.12"
# ///
"""Get every country's latest World Bank figures: uv run scripts/update_world_bank.py

Writes backend/content/world/wb-*.json. Figures from before 2010 are left out as too old.
The World Bank has no figures for a few places, such as Taiwan and Vatican City.
"""

import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent / "backend/content"
SINCE = 2010
# Our source key: the World Bank's name for the figure, our name, and decimals to keep.
FIGURES = {
    "wb-population": ("SP.POP.TOTL", "population", 0),
    "wb-poverty": ("SI.POV.DDAY", "poverty", 1),
    "wb-literacy": ("SE.ADT.LITR.ZS", "literacy", 1),
    "wb-internet": ("IT.NET.USER.ZS", "internet_share", 1),
}


def main() -> None:
    slugs = {iso2: slug for slug, iso2 in json.loads((ROOT / "places.json").read_text()).items()}
    for source, (indicator, measure, decimals) in FIGURES.items():
        url = (
            f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
            f"?format=json&per_page=20000&date={SINCE}:2100"
        )
        with urlopen(url, timeout=120) as response:
            about, rows = json.load(response)
        if about["pages"] != 1:
            raise SystemExit(f"{indicator}: the answer has more than one page")
        latest = {}
        for row in rows:
            slug, year = slugs.get(row["country"]["id"]), int(row["date"])
            if slug and row["value"] is not None and year >= latest.get(slug, [0])[0]:
                latest[slug] = [year, round(row["value"], decimals or None)]
        write(source, measure, source, latest)


def write(name: str, measure: str, source: str, values: dict[str, list]) -> None:
    """One country to a line, so that a change is easy to read."""
    lines = ",\n".join(f"    {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(values.items()))
    text = f'{{\n  "measure": "{measure}",\n  "source": "{source}",\n  "values": {{\n{lines}\n  }}\n}}\n'
    (ROOT / "world" / f"{name}.json").write_text(text)
    print(f"{name}: {len(values)} countries")


if __name__ == "__main__":
    main()
