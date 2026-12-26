# /// script
# requires-python = ">=3.11"
# dependencies = ["shapely>=2.1"]
# ///
"""Draw the home page's world map: uv run scripts/build_map.py <countries.geojson>

The file is ne_50m_admin_0_countries.geojson from Natural Earth, which is in the public
domain (https://www.naturalearthdata.com/about/terms-of-use/):
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson

Writes frontend/src/lib/map.json: a shape for every country in backend/content/places.json,
the land that belongs to none of them, and the part of the map to show for each region.
Areas are true to size (the Equal Earth projection).
"""

import json
import sys
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import shapely
from shapely import Polygon, affinity, box
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 10_000
# The map's middle. Chosen so that its edge runs through the Bering Strait and cuts no country.
MIDDLE = 11
# How much detail to drop, and the smallest island to draw, in map units.
DETAIL = 7
ISLAND = 150
# A country smaller than this across also gets a dot when it has a page.
SMALL = 60

# Natural Earth draws who holds the ground. Where that differs from the borders the
# United Nations recognises, we follow the United Nations.
CRIMEA = (34.2, 45.3)
PART_OF = {"Somaliland": "SO", "N. Cyprus": "CY"}
REGIONS = {
    "Africa": "africa",
    "Asia": "asia",
    "Europe": "europe",
    "North America": "north-america",
    "South America": "south-america",
    "Oceania": "oceania",
}
# Natural Earth files these under the open ocean.
ISLANDS = {"MV": "asia", "MU": "africa", "SC": "africa"}
# West, south, east, north.
VIEWS = {
    "africa": (-20, -36, 53, 38),
    "asia": (30, -10, 145, 52),
    "europe": (-23, 35, 48, 70),
    "north-america": (-150, 7, -55, 68),
    "south-america": (-83, -55, -34, 13),
    "oceania": (112, -47, 180, 8),
}


def project(lon: float, lat: float) -> tuple[float, float]:
    """Equal Earth (Šavrič, Patterson and Jenny, 2018). Also in frontend/src/lib/project.ts."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    t = asin(sqrt(3) / 2 * sin(radians(lat)))
    slope = 9 * a4 * t**8 + 7 * a3 * t**6 + 3 * a2 * t**2 + a1
    x = 2 * sqrt(3) * radians(lon) * cos(t) / (3 * slope)
    return x, -(a4 * t**9 + a3 * t**7 + a2 * t**3 + a1 * t)


SCALE = WIDTH / 2 / project(180, 0)[0]


def on_map(lon: float, lat: float) -> tuple[float, float]:
    x, y = project((lon - MIDDLE + 180) % 360 - 180, lat)
    return x * SCALE, y * SCALE


def draw(land):
    """Project a shape, after moving what lies past the map's edge to the other side."""
    edge = MIDDLE - 180
    near = land.intersection(box(edge, -90, 180, 90))
    far = affinity.translate(land.intersection(box(-180, -90, edge, 90)), 360)
    land = shapely.union_all([near, far])
    return shapely.transform(
        land,
        lambda points: [[v * SCALE for v in project(lon - MIDDLE, lat)] for lon, lat in points],
    )


def polygons(land) -> list[Polygon]:
    return [p for p in shapely.get_parts(land) if isinstance(p, Polygon)]


def path(land, left: float, top: float) -> str:
    """An SVG path in whole units, each point given as the step from the last."""
    out = []
    for polygon in polygons(land):
        for ring in (polygon.exterior, *polygon.interiors):
            points = [(round(x - left), round(y - top)) for x, y in ring.coords[:-1]]
            points = [p for i, p in enumerate(points) if p != points[i - 1]]
            if len(points) < 3:
                continue
            steps = [f"{x - a} {y - b}" for (a, b), (x, y) in zip(points, points[1:], strict=False)]
            out.append(f"M{points[0][0]} {points[0][1]}l{' '.join(steps)}z".replace(" -", "-"))
    return "".join(out)


def main() -> None:
    places = json.loads((ROOT / "backend/content/places.json").read_text())
    codes = set(places.values())
    lands, labels, regions = {}, {}, {}
    for feature in json.loads(Path(sys.argv[1]).read_text())["features"]:
        about = feature["properties"]
        code = PART_OF.get(about["NAME"], about["ISO_A2_EH"])
        if code == "AQ":
            continue
        # -1 is land outside every country we list.
        key = code if code in codes else -1
        lands.setdefault(key, []).append(shape(feature["geometry"]))
        if key == about["ISO_A2_EH"]:
            labels[key] = on_map(about["LABEL_X"], about["LABEL_Y"])
            regions[key] = ISLANDS.get(key) or REGIONS[about["CONTINENT"]]
    if missing := codes - lands.keys():
        sys.exit(f"Not on the map: {sorted(missing)}")

    parts = {key: polygons(shapely.union_all(shapes)) for key, shapes in lands.items()}
    crimea = [p for p in parts["RU"] if p.contains(shapely.Point(CRIMEA))]
    if len(crimea) != 1:
        sys.exit("Crimea is not a separate shape in this file")
    parts["RU"].remove(crimea[0])
    parts["UA"].append(crimea[0])

    drawn = [draw(shapely.union_all(p)) for p in parts.values()]
    # Simplified together, so neighbours still share their border.
    drawn = dict(zip(parts, shapely.coverage_simplify(drawn, DETAIL), strict=True))
    big = {
        key: shapely.MultiPolygon([p for p in polygons(land) if p.area > ISLAND])
        for key, land in drawn.items()
    }
    left, top, right, bottom = shapely.total_bounds(list(big.values()))

    countries = {}
    for slug, code in sorted(places.items()):
        x, y = labels[code]
        west, north, east, south = drawn[code].bounds
        countries[slug] = {
            "region": regions[code],
            "x": round(x - left),
            "y": round(y - top),
            "small": max(east - west, south - north) < SMALL,
            "d": path(big[code], left, top),
        }
    views = {}
    for region, (w, s, e, n) in VIEWS.items():
        middle = (s + n) / 2
        x1, x2 = on_map(w, middle)[0], on_map(e, middle)[0]
        y1, y2 = on_map(0, n)[1], on_map(0, s)[1]
        views[region] = [round(v) for v in (x1 - left, y1 - top, x2 - x1, y2 - y1)]
    result = {
        "world": [0, 0, round(right - left), round(bottom - top)],
        "views": views,
        # So the site can put any place on the map: see frontend/src/lib/project.ts.
        "projection": {"middle": MIDDLE, "scale": SCALE, "left": left, "top": top},
        "rest": path(big[-1], left, top),
        "countries": countries,
    }
    file = ROOT / "frontend/src/lib/map.json"
    file.write_text(json.dumps(result, indent="\t", ensure_ascii=False) + "\n")
    print(f"{len(countries)} countries, {file.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
