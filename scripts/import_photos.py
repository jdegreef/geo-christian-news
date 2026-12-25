# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Add photos to the site: uv run scripts/import_photos.py <folder> <country slug, or home>

The folder holds full-size photos and a photos.json that lists them in order. Each
entry needs file, credit, license, source_url and languages (alt and caption for
each language), and may have focus, such as "50% 15%", which says what to keep in
view when a wide or narrow screen crops the photo. This makes the two web
sizes and adds the entries to backend/content/photos/<slug>.json. A photo already in
that list is replaced.
"""

import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("focus", "credit", "license", "license_url", "source_url", "languages")
SIZES = (800, 1600)


def srgb(path: Path) -> Image.Image:
    image = Image.open(path)
    profile = image.info.get("icc_profile")
    image = ImageOps.exif_transpose(image)
    if profile:
        source = ImageCms.ImageCmsProfile(BytesIO(profile))
        image = ImageCms.profileToProfile(
            image, source, ImageCms.createProfile("sRGB"), outputMode="RGB"
        )
    return image.convert("RGB")


def main(folder: Path, slug: str) -> None:
    out = ROOT / "frontend/static/photos" / slug
    out.mkdir(parents=True, exist_ok=True)
    listing = ROOT / "backend/content/photos" / f"{slug}.json"
    photos = {p["file"]: p for p in json.loads(listing.read_text())} if listing.exists() else {}
    for entry in json.loads((folder / "photos.json").read_text()):
        name = re.sub(r"[^a-z0-9]+", "-", Path(entry["file"]).stem.lower()).strip("-")[:50]
        image = srgb(folder / entry["file"])
        if image.width < 1200:
            print(f"warning: {name} is only {image.width}px wide")
        for size in SIZES:
            copy = image.copy()
            copy.thumbnail((size, size), Image.Resampling.LANCZOS)
            copy.save(out / f"{name}-{size}.webp", quality=80, method=6)
        photos[name] = {
            "file": name,
            "width": copy.width,
            "height": copy.height,
            **{key: value for key, value in photos.get(name, {}).items() if key == "focus"},
            **{key: entry[key] for key in FIELDS if entry.get(key)},
        }
    listing.write_text(json.dumps(list(photos.values()), ensure_ascii=False, indent=2) + "\n")
    print(f"{len(photos)} photos in {listing.relative_to(ROOT)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
