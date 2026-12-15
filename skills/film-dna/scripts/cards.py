#!/usr/bin/env python3
"""Read the skill's Markdown cards and build offline prompt drafts."""

import argparse
import json
from pathlib import Path
import re

LIBRARY = Path(__file__).resolve().parents[1] / "references" / "cards.md"
FIELDS = {
    "适用": "use",
    "配色": "palette",
    "只调色": "grade_zh",
    "Grade": "grade_en",
    "中文": "zh",
    "English": "en",
    "运镜": "motion_zh",
    "Motion": "motion_en",
    "调整": "fix",
}


def read_cards(path=LIBRARY):
    """Keep cards.md as the only catalog. Reject partial and duplicate entries."""
    cards = []
    group = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            group = line[3:].strip()
        elif line.startswith("### "):
            match = re.fullmatch(r"### (\d{2}) (.+?)《(.+)》", line)
            if not (match and group):
                raise ValueError(f"无效卡片标题 {line}")
            key, director, title = match.groups()
            if any(card["id"] == key for card in cards):
                raise ValueError(f"重复编号 {key}")
            cards.append(dict(id=key, director=director, film=title, group=group))
        elif cards and line.startswith("- "):
            label, _, value = line[2:].partition("　")
            if label in FIELDS:
                cards[-1][FIELDS[label]] = value.strip()
    if not cards:
        raise ValueError("配色库为空")
    for card in cards:
        for label, field in FIELDS.items():
            if not card.get(field):
                raise ValueError(f"{card['id']} 缺少{label}")
    return sorted(cards, key=lambda card: card["id"])


def choose(cards, key):
    query = key.strip().strip("《》").casefold()
    if not query:
        raise ValueError("请输入编号、片名或导演名")
    exact = [
        c
        for c in cards
        if query.zfill(2) == c["id"]
        or query in (c["director"].casefold(), c["film"].casefold())
    ]
    matches = exact or [
        c
        for c in cards
        if query in c["director"].casefold() or query in c["film"].casefold()
    ]
    if len(matches) != 1:
        names = "、".join(c["film"] for c in matches)
        raise ValueError(
            f"匹配到多部影片（{names}），请用编号"
            if names
            else f"未找到 {key}，用 list 查看可用卡片"
        )
    return matches[0]


GRADE_LOCK = {
    "zh": "只调色。以同一张原图为底，锁定人物、姿势、服装、道具、背景、机位、构图、时段和光向，不增删物件。",
    "en": (
        "Color grade the same source image only. Preserve identity, pose, wardrobe, "
        "props, background, camera, framing, time of day and light direction. "
        "Do not add or remove objects."
    ),
}


def compose(card, scene, lang, motion, grade_only=False):
    scene = scene.strip()
    if not scene:
        raise ValueError("场景不能为空")
    if scene[-1] not in "。！？.!?":
        scene += "。" if lang == "zh" else "."
    parts = [scene]
    if grade_only:
        parts.extend([GRADE_LOCK[lang], card["grade_" + lang]])
    else:
        parts.append(card[lang])
    if motion:
        parts.append(card["motion_" + lang])
    return (" " if lang == "en" else "").join(parts)


def main():
    parser = argparse.ArgumentParser(description="电影配色卡 · 离线查卡与提示词草稿")
    subs = parser.add_subparsers(dest="action", required=True)
    for name, help_text in [
        ("list", "列出全部卡片"),
        ("show", "查阅卡片"),
        ("prompt", "按场景拼接草稿"),
    ]:
        sub = subs.add_parser(name, help=help_text)
        sub.add_argument("--json", action="store_true", help="输出 JSON 数组")
        if name != "list":
            sub.add_argument("keys", nargs="+", help="编号、导演名或片名")
        if name == "prompt":
            sub.add_argument(
                "--scene", required=True, help="原样保留场景，语言与所选模板一致"
            )
            sub.add_argument("--lang", choices=["zh", "en"], default="zh")
            mode = sub.add_mutually_exclusive_group()
            mode.add_argument(
                "--grade-only", action="store_true", help="保留原场景，只调色"
            )
            mode.add_argument("--motion", action="store_true", help="附运镜建议")
    args = parser.parse_args()
    try:
        cards = read_cards()
        selected = (
            cards if args.action == "list" else [choose(cards, k) for k in args.keys]
        )
        rows, blocks = [], []
        for card in selected:
            summary = {k: card[k] for k in ("id", "director", "film", "group")}
            heading = "{id}  {director}《{film}》 · {group}".format(**card)
            if args.action == "prompt":
                draft = compose(card, args.scene, args.lang, args.motion, args.grade_only)
                rows.append(dict(summary, prompt=draft))
                blocks.append(f"{heading}\n{draft}")
            elif args.action == "show":
                rows.append(card)
                blocks.append(
                    heading
                    + "\n"
                    + "\n".join(f"{k}　{card[v]}" for k, v in FIELDS.items())
                )
            else:
                rows.append(summary)
                blocks.append(heading)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(("\n" if args.action == "list" else "\n\n").join(blocks))


if __name__ == "__main__":
    main()
