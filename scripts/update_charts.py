# /// script
# requires-python = ">=3.12"
# ///
"""Get the World Bank figures behind the charts: uv run scripts/update_charts.py

Writes backend/content/charts/: one file for each measure, with every year since 1960 that
it has a figure for, and `ages.json`, the share of people in each age group.
All are CC BY 4.0. The World Bank has no figures for a few places, such as Taiwan.
"""

import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent / "backend/content"
SINCE = 1960
# Our source key: the World Bank's name for the figure, our name, and decimals to keep.
SERIES = {
    "wb-population": ("SP.POP.TOTL", "population", 0),
    "wb-children": ("SP.POP.0014.TO.ZS", "child_share", 1),
    "wb-older": ("SP.POP.65UP.TO.ZS", "older_share", 1),
    "wb-births": ("SP.DYN.TFRT.IN", "births", 1),
    "wb-life-expectancy": ("SP.DYN.LE00.IN", "life_expectancy", 1),
    "wb-urban": ("SP.URB.TOTL.IN.ZS", "urban_share", 1),
    "wb-literacy": ("SE.ADT.LITR.ZS", "literacy", 1),
    "wb-internet": ("IT.NET.USER.ZS", "internet_share", 1),
    "wb-poverty": ("SI.POV.DDAY", "poverty", 1),
}
GROUPS = [f"{a:02}{a + 4:02}" for a in range(0, 80, 5)] + ["80UP"]
# The World Bank's name for the whole world, which the charts compare with.
WORLD = "1W"


def fetch(indicator: str, country: str = "all", dates: str = f"{SINCE}:2100") -> list[dict]:
    url = (
        f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"
        f"?format=json&per_page=20000&date={dates}"
    )
    with urlopen(url, timeout=120) as response:
        about, rows = json.load(response)
    if about["pages"] != 1:
        raise SystemExit(f"{indicator}: the answer has more than one page")
    return [row for row in rows if row["value"] is not None]


def write(name: str, top: dict, values: dict) -> None:
    """One country to a line, so that a change is easy to read."""
    head = "".join(f"  {json.dumps(k)}: {json.dumps(v)},\n" for k, v in top.items())
    lines = ",\n".join(f"    {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(values.items()))
    folder = ROOT / "charts"
    folder.mkdir(exist_ok=True)
    (folder / f"{name}.json").write_text(f'{{\n{head}  "values": {{\n{lines}\n  }}\n}}\n')
    print(f"{name}: {len(values)} places")


def main() -> None:
    slugs = {iso2: slug for slug, iso2 in json.loads((ROOT / "places.json").read_text()).items()}
    slugs[WORLD] = "world"
    for source, (indicator, measure, decimals) in SERIES.items():
        found: dict[str, dict[int, float]] = {}
        for row in fetch(indicator):
            if slug := slugs.get(row["country"]["id"]):
                value = round(row["value"], decimals or None)
                found.setdefault(slug, {})[int(row["date"])] = value
        # The first year, then a figure for each year after it, or null.
        values = {
            slug: [min(years), [years.get(y) for y in range(min(years), max(years) + 1)]]
            for slug, years in found.items()
        }
        write(measure, {"source": source}, values)

    # The World Bank gives each group as a share of its sex, so work out the share of everyone.
    year = max(int(row["date"]) for row in fetch("SP.POP.0004.MA.5Y", WORLD))
    women = {
        slugs[row["country"]["id"]]: row["value"] / 100
        for row in fetch("SP.POP.TOTL.FE.ZS", dates=str(year))
        if row["country"]["id"] in slugs
    }
    ages: dict[str, dict[str, list[float]]] = {slug: {"MA": [], "FE": []} for slug in women}
    for sex in ("MA", "FE"):
        for group in GROUPS:
            for row in fetch(f"SP.POP.{group}.{sex}.5Y", dates=str(year)):
                if (slug := slugs.get(row["country"]["id"])) in women:
                    part = women[slug] if sex == "FE" else 1 - women[slug]
                    ages[slug][sex].append(round(row["value"] * part, 2))
    whole = {
        slug: [sexes["MA"], sexes["FE"]]
        for slug, sexes in ages.items()
        if all(len(groups) == len(GROUPS) for groups in sexes.values())
    }
    write("ages", {"source": "wb-ages", "year": year}, whole)


if __name__ == "__main__":
    main()
