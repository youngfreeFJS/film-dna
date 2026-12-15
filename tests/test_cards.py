"""Exercise the archive in an empty directory, without importing the development copy."""

import hashlib
from html import unescape
import json
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from tools.package import build


class TestCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        with zipfile.ZipFile(build(cls.root / "skill.zip")) as package:
            package.extractall(cls.root)
        cls.skill = cls.root / "film-dna"

    def call(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, str(self.skill / "scripts/cards.py"), *args, "--json"],
            text=True,
            capture_output=True,
            cwd=self.root,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_complete(self):
        index = self.call("list")
        self.assertEqual([x["id"] for x in index], [f"{i:02}" for i in range(1, 21)])
        self.assertEqual(len({x["group"] for x in index}), 5)
        self.assertEqual(len({x["director"] for x in index}), 20)
        for path in [
            "LICENSE",
            "SKILL.md",
            "agents/openai.yaml",
            "references/words.md",
            "references/comparisons.md",
        ]:
            self.assertTrue((self.skill / path).is_file())

    def test_selection(self):
        result = self.call("show", "岩井俊二", "《一一》", "4", "阿莫多瓦")
        self.assertEqual([x["id"] for x in result], ["11", "12", "04", "04"])

    def test_english_names_round_trip(self):
        ids = [row["id"] for row in self.call("list")]
        cards = self.call("show", *ids)
        for field in ("director_en", "film_en"):
            self.assertEqual(
                cards, self.call("show", *[c[field].lower() for c in cards])
            )
        rows = self.call("grid", "--lang", "en", "--scene", "Empty library.")
        self.assertEqual(rows[4]["role"], "baseline")
        self.assertEqual(rows[3]["film_en"], "Hero")
        self.assertTrue(all(r["prompt"].startswith("Empty library.") for r in rows))

    def test_mainland_director_and_title_lookups(self):
        names = ["张艺谋", "姜文", "贾樟柯", "毕赣"]
        films = ["英雄", "阳光灿烂的日子", "三峡好人", "地球最后的夜晚"]
        cards = self.call("show", *names)
        self.assertEqual([x["film"] for x in cards], films)
        self.assertEqual(cards, self.call("show", *films))
        self.assertEqual([x["id"] for x in cards], ["16", "18", "19", "20"])
        self.assertEqual(len({x["group"] for x in cards}), 4)

    def test_wes_anderson_in_grid(self):
        aliases = [
            "韦斯安德森",
            "韦斯·安德森",
            "Wes Anderson",
            "布达佩斯大饭店",
            "The Grand Budapest Hotel",
        ]
        matches = self.call("show", *aliases)
        self.assertEqual({row["id"] for row in matches}, {"17"})
        for lang, scene in [
            ("zh", "她独自坐在餐馆窗边。"),
            ("en", "An empty train station."),
        ]:
            row = self.call("grid", "--lang", lang, "--scene", scene)[5]
            self.assertEqual(row["film"], "布达佩斯大饭店")
            self.assertEqual(row["director"], "韦斯·安德森")
            self.assertIn(matches[0]["frame_" + lang], row["prompt"])
            self.assertNotIn(matches[0]["film_en"], row["prompt"])

    def test_drafts_in_both_languages(self):
        ids = [x["id"] for x in self.call("list")]
        cards = self.call("show", *ids)
        for lang, scene in [
            ("zh", "窗边的她没有回头。"),
            ("en", "She waits by the window."),
        ]:
            args = ["prompt", *ids, "--scene", scene, "--lang", lang]
            still = self.call(*args)
            moving = self.call(*args, "--motion")
            self.assertEqual(len({x["prompt"] for x in still}), len(ids))
            for card, a, b in zip(cards, still, moving):
                self.assertTrue(a["prompt"].startswith(scene))
                self.assertIn(card[lang], a["prompt"])
                self.assertNotIn(card["director"], a["prompt"])
                self.assertNotIn(card["motion_" + lang], a["prompt"])
                self.assertTrue(b["prompt"].endswith(card["motion_" + lang]))

    def test_grade_only_preserves_scene_in_both_languages(self):
        ids = [row["id"] for row in self.call("list")]
        cards = self.call("show", *ids)
        for lang, scene, lock in [
            ("zh", "她穿着米色毛衣在窗边等人。", "只调色"),
            ("en", "She waits in a beige sweater.", "same source image"),
        ]:
            args = ["--scene", scene, "--lang", lang]
            rows = self.call("prompt", *ids, *args, "--grade-only")
            self.assertEqual(len(rows), len(cards))
            for card, row in zip(cards, rows):
                prompt = row["prompt"]
                self.assertTrue(prompt.startswith(scene))
                self.assertIn(lock, prompt)
                self.assertIn(card["grade_" + lang], prompt)
                self.assertNotIn(card["motion_" + lang], prompt)
            single = self.call("prompt", "11", *args, "--grade-only")[0]
            self.assertEqual(single, rows[10])
            self.assertIn(
                cards[10][lang], self.call("prompt", "11", *args)[0]["prompt"]
            )

    def test_new_locations_do_not_inherit_example_sets(self):
        ids = [row["id"] for row in self.call("list")]
        for lang, scene, foreign in [
            (
                "zh",
                "深夜，她独自站在空无一人的地铁站台等末班车。",
                "胡杨林|妆镜|餐馆|古亭|戏服|旦角|窗外|咖啡|白天|阳光|树叶|毛衣",
            ),
            (
                "en",
                "An empty underground parking garage at night.",
                r"(?i)poplars|mirror|restaurant|pavilion|costume|opera|window|cafe|daylight|sunlight|sweater|woman",
            ),
        ]:
            rows = self.call(
                "prompt", *ids, "--scene", scene, "--lang", lang, "--motion"
            )
            for row in rows:
                with self.subTest(card=row["id"], lang=lang):
                    self.assertTrue(row["prompt"].startswith(scene))
                    self.assertNotRegex(row["prompt"], foreign)

    def test_camera_and_lighting_are_independent(self):
        for lang, scene in [("zh", "空仓库。"), ("en", "An empty warehouse.")]:
            cards = self.call("show", "16", "17")
            args = ["prompt", "16", "17", "--scene", scene, "--lang", lang]
            free = self.call(*args)
            fixed = self.call(*args, "--fixed-frame")
            graded = self.call(*args, "--grade-only")
            self.assertNotEqual(cards[0]["scale"], cards[1]["scale"])
            for i, card in enumerate(cards):
                framing = card["frame_" + lang]
                self.assertIn(framing, free[i]["prompt"])
                self.assertNotIn(framing, fixed[i]["prompt"])
                self.assertIn(card[lang], fixed[i]["prompt"])
                self.assertNotIn(card[lang], graded[i]["prompt"])
                self.assertNotIn(framing, graded[i]["prompt"])
                self.assertIn(card["grade_" + lang], graded[i]["prompt"])
        self.call(
            "prompt", "16", "--scene", "窗边", "--grade-only", "--motion", ok=False
        )
        self.call(
            "prompt", "16", "--scene", "窗边", "--fixed-frame", "--motion", ok=False
        )

    def test_grid_preserves_scene_and_center(self):
        scene = "她独自坐在餐馆窗边，望向窗外。"
        rows = self.call("grid", "--scene", scene)
        self.assertEqual([r["position"] for r in rows], list(range(1, 10)))
        self.assertEqual(
            [r["id"] for r in rows],
            ["11", "12", "04", "16", None, "17", "19", "20", "18"],
        )
        self.assertTrue(all(r["prompt"].startswith(scene) for r in rows))
        cards = self.call("show", *[r["id"] for r in rows if r["id"]])
        self.assertGreaterEqual(len({c["scale"] for c in cards}), 4)
        self.assertEqual(len({c["frame_zh"] for c in cards}), 8)
        for card in cards:
            self.assertNotIn(card["zh"], rows[4]["prompt"])
        self.assertNotIn("托腮", "".join(r["prompt"] for r in rows))

    def test_custom_grid_and_errors(self):
        ids = ["20", "09", "01", "12", "11", "03", "17", "14"]
        args = ["--scene", "Empty library.", "--lang", "en"]
        grid = self.call("grid", *ids, *args, "--grade-only")
        self.assertEqual([r["id"] for r in grid if r["id"]], ids)
        self.assertEqual(grid[4]["role"], "original")
        self.assertIn("unchanged", grid[4]["prompt"])
        self.assertEqual(
            [r["prompt"] for r in grid if r["id"]],
            [r["prompt"] for r in self.call("prompt", *ids, *args, "--grade-only")],
        )
        self.call("grid", *ids[:-1], *args, ok=False)
        self.call("grid", *ids[:-1], "毕赣", *args, ok=False)

    def test_failure_is_atomic(self):
        self.assertIn("未找到", self.call("show", "11", "99", ok=False))
        self.assertIn("多部影片", self.call("show", "斯", ok=False))
        self.assertIn("不能为空", self.call("prompt", "11", "--scene", "  ", ok=False))

    def test_top100_catalog_and_names(self):
        ids = [f"T{i:03}" for i in range(1, 101)]
        self.assertEqual([c["id"] for c in self.call("list", "--top100")], ids)
        cards = self.call("show", *ids)
        self.assertEqual(
            [c["director"] for c in cards[::99]], ["王家卫", "诺亚·鲍姆巴赫"]
        )
        self.assertEqual(
            [c["director"] for c in cards if " & " in c["director_en"]],
            ["科恩兄弟", "达内兄弟"],
        )
        for field in ("director", "director_en", "film", "film_en"):
            self.assertEqual(
                self.call("show", "--top100", *[c[field] for c in cards]), cards
            )
        self.assertEqual(len({c["director"] for c in cards + self.call("list")}), 111)

    def test_top100_gallery(self):
        root = Path(__file__).resolve().parents[1]
        cards = self.call("show", "--top100", *[str(i) for i in range(1, 101)])
        for filename, suffix in [("README.md", ""), ("README.en.md", "_en")]:
            content = (root / filename).read_text(encoding="utf-8")
            cells = [
                unescape(cell)
                for cell in re.findall(r"<td [^>]+>(.*?)</td>", content, re.S)
                if "docs/images/top100/" in cell
            ]
            self.assertEqual(len(cells), 100)
            for cell, card in zip(cells, cards):
                key = card["id"]
                self.assertIn(f'href="https://youngfreefjs.github.io/film-dna/#{key}"', cell)
                folder = "" if int(key[1:]) <= 10 else "thumbs/"
                self.assertIn(f'src="docs/images/top100/{folder}{key}.webp"', cell)
                self.assertIn(f"references/top100.md#{key.lower()}-", cell)
                self.assertIn(f">{key}</a>", cell)
                self.assertIn(card["director" + suffix], cell)
                self.assertIn(card["film" + suffix], cell)
        for folder in ("", "thumbs"):
            hashes = set()
            for card in cards:
                data = (
                    root / "docs/images/top100" / folder / (card["id"] + ".webp")
                ).read_bytes()
                self.assertEqual(data[:4], b"RIFF")
                self.assertEqual(data[8:12], b"WEBP")
                self.assertEqual(len(data), int.from_bytes(data[4:8], "little") + 8)
                hashes.add(hashlib.sha256(data).digest())
            self.assertEqual(len(hashes), 100)
        self.assertFalse((self.skill / "docs").exists())

    def test_top100_lookup_and_conflicts(self):
        rows = self.call(
            "show",
            "16",
            "t16",
            "诺兰",
            "《花样年华》",
            "Celine Sciamma",
            "韦斯安德森",
            "千禧曼波",
            "侯孝贤",
        )
        self.assertEqual(
            [c["id"] for c in rows],
            ["16", "T016", "T016", "T001", "T009", "17", "T034", "15"],
        )
        rows = self.call(
            "show", "--top100", "16", "宫崎骏", "韦斯安德森", "侯孝贤", "100"
        )
        self.assertEqual(
            [c["id"] for c in rows], ["T016", "T010", "T025", "T034", "T100"]
        )
        for key in ("T000", "T101", "张艺谋", "0", "101", "Anderson"):
            self.call("show", "--top100", "1", key, ok=False)

    def test_top100_drafts(self):
        ids = [c["id"] for c in self.call("list", "--top100")]
        cards = self.call("show", *ids)
        for lang, scene in [
            ("zh", "末班车开走后的空站台。"),
            ("en", "An empty warehouse at night."),
        ]:
            args = ["prompt", *ids, "--scene", scene, "--lang", lang]
            moving = self.call(*args, "--motion")
            fixed = self.call(*args, "--fixed-frame")
            grades = self.call(*args, "--grade-only")
            for rows in [moving, fixed, grades]:
                self.assertEqual(len({r["prompt"] for r in rows}), 100)
                self.assertTrue(all(r["prompt"].startswith(scene) for r in rows))
            for c, m, f, g in zip(cards, moving, fixed, grades):
                self.assertIn(c["frame_" + lang], m["prompt"])
                self.assertTrue(m["prompt"].endswith(c["motion_" + lang]))
                self.assertNotIn(c["frame_" + lang], f["prompt"])
                self.assertIn(c[lang], f["prompt"])
                self.assertNotIn(c[lang], g["prompt"])
                self.assertTrue(g["prompt"].endswith(c["grade_" + lang]))
                self.assertNotRegex(
                    m["prompt"],
                    r"(?i)旅馆|乘客|咖啡|毛衣|woman|actor|passenger|restaurant",
                )

    def test_top100_grids(self):
        args = ["--scene", "空站台。"]
        grid = self.call("grid", "--top100", *args)
        self.assertEqual(grid[4]["role"], "baseline")
        self.assertEqual(
            len({r["id"] for r in grid if (r["id"] or "").startswith("T")}), 8
        )
        mixed = self.call(
            "grid",
            "16",
            "T016",
            "T100",
            "4",
            "T001",
            "T002",
            "T003",
            "17",
            "--fixed-frame",
            *args,
        )
        self.assertEqual(mixed[4]["role"], "original")
        self.assertEqual([r["id"] for r in mixed[:2]], ["16", "T016"])
        self.call(
            "grid",
            "--top100",
            "1",
            "T001",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8",
            *args,
            ok=False,
        )


if __name__ == "__main__":
    unittest.main()
