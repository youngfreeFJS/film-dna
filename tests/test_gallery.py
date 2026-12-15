"""Check that the public gallery follows the packaged director cards."""

import gzip
import json
import unittest

from tools.gallery import DOCS, catalog, homepage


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
                    self.assertTrue(
                        (DOCS / "images/featured" / f"{key}.webp").is_file()
                    )
                    self.assertEqual(card["width"], 1536)

    def test_readme_links(self):
        for name in ("README.md", "README.en.md"):
            readme = (DOCS.parent / name).read_text(encoding="utf-8")
            for card in catalog():
                link = f'https://youngfreefjs.github.io/film-dna/#{card["id"]}"'
                self.assertEqual(readme.count(link), 1, (name, link))

    def test_first_screen_is_self_contained(self):
        html = (DOCS / "index.html").read_text(encoding="utf-8")
        self.assertEqual(
            html, homepage(list(catalog())), "Run python3 tools/gallery.py"
        )
        self.assertNotIn('src="gallery.js', html)
        self.assertNotIn('href="gallery.css', html)
        self.assertNotIn("catalog.json", html)
        self.assertIn('data-id="T001" src="data:image/webp;base64,', html)
        self.assertEqual(html.count("data:image/webp;base64,"), 6)
        self.assertLess(len(gzip.compress(html.encode())), 96 * 1024)

    def test_native_gallery_sizes(self):
        for card in catalog():
            key = card["id"]
            directory = "featured" if key in ("T001", "T002", "T003", "T004") else "hd"
            with self.subTest(key=key):
                self.assertEqual((card["width"], card["height"]), (1536, 1024))
                data = (DOCS / "images" / directory / f"{key}.webp").read_bytes()
                self.assertEqual(data[8:16], b"WEBPVP8 ")
                self.assertEqual(len(data), int.from_bytes(data[4:8], "little") + 8)
                self.assertEqual(int.from_bytes(data[26:28], "little") & 16383, 1536)
                self.assertEqual(int.from_bytes(data[28:30], "little") & 16383, 1024)
                self.assertLess(len(data), 300 * 1024)
