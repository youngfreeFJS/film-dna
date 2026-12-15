"""Check that the public gallery follows the packaged director cards."""

import json
import unittest

from tools.gallery import DOCS, catalog


class GalleryTest(unittest.TestCase):
    def test_site_catalog(self):
        published = json.loads((DOCS / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(published, list(catalog()), "Run python3 tools/gallery.py")
        self.assertEqual(len({card["id"] for card in published}), 120)
        for card in published:
            key = card["id"]
            with self.subTest(key=key):
                self.assertEqual(card["width"] * 2, card["height"] * 3)
                folder = "top100" if key.startswith("T") else "stills"
                self.assertTrue((DOCS / "images" / folder / f"{key}.webp").is_file())
                if key in ("T001", "T002", "T003", "T004"):
                    self.assertTrue((DOCS / "images/featured" / f"{key}.webp").is_file())
                    self.assertEqual(card["width"], 1536)

    def test_readme_links(self):
        for name in ("README.md", "README.en.md"):
            readme = (DOCS.parent / name).read_text(encoding="utf-8")
            for card in catalog():
                link = f'https://youngfreefjs.github.io/film-dna/#{card["id"]}"'
                self.assertEqual(readme.count(link), 1, (name, link))
