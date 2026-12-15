"""Exercise the archive in an empty directory, without importing the development copy."""

import json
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
        for path in ["LICENSE", "SKILL.md", "agents/openai.yaml", "references/words.md"]:
            self.assertTrue((self.skill / path).is_file())

    def test_selection(self):
        result = self.call("show", "岩井俊二", "《一一》", "4", "阿莫多瓦")
        self.assertEqual([x["id"] for x in result], ["11", "12", "04", "04"])

    def test_mainland_director_and_title_lookups(self):
        names = ["张艺谋", "陈凯歌", "姜文", "贾樟柯", "毕赣"]
        films = ["英雄", "霸王别姬", "阳光灿烂的日子", "三峡好人", "地球最后的夜晚"]
        cards = self.call("show", *names)
        self.assertEqual([x["film"] for x in cards], films)
        self.assertEqual(cards, self.call("show", *films))
        self.assertEqual([x["id"] for x in cards], ["16", "17", "18", "19", "20"])
        self.assertEqual(len({x["group"] for x in cards}), 5)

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
            self.assertIn(cards[10][lang], self.call("prompt", "11", *args)[0]["prompt"])

    def test_scene_direction_is_distinct_from_grading(self):
        for lang, scene, grove, mirror, gold in [
            ("zh", "她托腮等人", "胡杨林", "妆镜", "旧金"),
            ("en", "She waits", "poplars", "mirror", "antique gold"),
        ]:
            args = ["prompt", "16", "17", "--scene", scene, "--lang", lang]
            hero, farewell = self.call(*args)
            self.assertIn(grove, hero["prompt"])
            self.assertIn(mirror, farewell["prompt"])
            hero, farewell = self.call(*args, "--grade-only")
            self.assertNotIn(grove, hero["prompt"])
            self.assertNotIn(mirror, farewell["prompt"])
            self.assertIn(gold, farewell["prompt"])
        self.call("prompt", "16", "--scene", "窗边", "--grade-only", "--motion", ok=False)

    def test_failure_is_atomic(self):
        self.assertIn("未找到", self.call("show", "11", "99", ok=False))
        self.assertIn("多部影片", self.call("show", "斯", ok=False))
        self.assertIn("不能为空", self.call("prompt", "11", "--scene", "  ", ok=False))


if __name__ == "__main__":
    unittest.main()
