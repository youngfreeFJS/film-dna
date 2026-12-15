"""Rebuild the static gallery index with python3 tools/gallery.py."""

import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def catalog():
    library = runpy.run_path(str(ROOT / "skills/film-dna/scripts/cards.py"))
    read = library["read_cards"]
    fields = (
        "id",
        "director",
        "director_en",
        "film",
        "film_en",
        "frame_zh",
        "frame_en",
        "zh",
        "en",
        "motion_zh",
        "motion_en",
        "grade_zh",
        "grade_en",
    )
    for card in read(library["TOP100"]) + read():
        path = DOCS / "images/originals" / (card["id"] + ".webp")
        with path.open("rb") as f:
            header = f.read(25)
        if header[8:16] != b"WEBPVP8L" or header[20] != 0x2F:
            raise ValueError(f"Expected lossless WebP: {path}")
        size = int.from_bytes(header[21:25], "little")
        yield dict(
            ((field, card[field]) for field in fields),
            width=(size & 16383) + 1,
            height=((size >> 14) & 16383) + 1,
        )


if __name__ == "__main__":
    rows = [json.dumps(row, ensure_ascii=False) for row in catalog()]
    (DOCS / "catalog.json").write_text(
        "[\n" + ",\n".join(rows) + "\n]\n", encoding="utf-8"
    )
