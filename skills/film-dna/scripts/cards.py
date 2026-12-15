#!/usr/bin/env python3
"""Read the skill's Markdown cards and build offline prompt drafts."""

import argparse
import json
from pathlib import Path
import re

LIBRARY = Path(__file__).resolve().parents[1] / "references" / "cards.md"
FIELDS = {
    "Director": "director_en",
    "Film": "film_en",
    "适用": "use",
    "景别": "scale",
    "构图": "frame_zh",
    "Framing": "frame_en",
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
                field = FIELDS[label]
                if field in cards[-1]:
                    raise ValueError(f"{cards[-1]['id']} 重复字段 {label}")
                cards[-1][field] = value.strip()
    if not cards:
        raise ValueError("配色库为空")
    for card in cards:
        for label, field in FIELDS.items():
            if not card.get(field):
                raise ValueError(f"{card['id']} 缺少{label}")
    return sorted(cards, key=lambda card: card["id"])


def choose(cards, key):
    def normalize(value):
        return "".join(value.casefold().replace("·", "").split())

    query = normalize(key.strip().strip("《》"))
    if not query:
        raise ValueError("请输入编号、片名或导演名")

    def names(card):
        return (
            normalize(card[k]) for k in ("director", "film", "director_en", "film_en")
        )

    exact = [c for c in cards if query.zfill(2) == c["id"] or query in names(c)]
    matches = exact or [c for c in cards if any(query in value for value in names(c))]
    if len(matches) != 1:
        titles = "、".join(c["film"] for c in matches)
        raise ValueError(
            f"匹配到多部影片（{titles}），请用编号"
            if titles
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


FRAME_LOCK = {
    "zh": "保持原机位、景别、透视及画内布局，仅重设光影、色彩与质感。",
    "en": "Keep the camera, shot size, perspective and layout. Vary lighting, color and texture only.",
}
SCENE_LOCK = {
    "zh": "保留原有地点、时段、主体和动作，以下拍法服从已给条件。",
    "en": "Preserve the location, time, subjects and action. Apply the shot design within those constraints.",
}
NEUTRAL = {
    "zh": "自然呈现现场光线和材质，中性色彩，保持清晰的明暗细节。",
    "en": "Render the available light and materials naturally with neutral colors and clear tonal detail.",
}
GRID = ("11", "12", "04", "16", "17", "19", "20", "18")


def compose(card, scene, lang, motion=False, grade_only=False, fixed_frame=False):
    """Use None for the center frame, which never borrows a film's look."""
    scene = scene.strip()
    if not scene:
        raise ValueError("场景不能为空")
    if scene[-1] not in "。！？.!?":
        scene += "。" if lang == "zh" else "."
    parts = [scene]
    if card is None:
        if fixed_frame or grade_only:
            parts.append(
                "直接使用原图。"
                if lang == "zh"
                else "Use the original image unchanged."
            )
        else:
            parts.append(NEUTRAL[lang])
    elif grade_only:
        parts.extend([GRADE_LOCK[lang], card["grade_" + lang]])
    else:
        parts.append(SCENE_LOCK[lang])
        if fixed_frame:
            parts.append(FRAME_LOCK[lang])
        else:
            if lang == "zh":
                parts.append(card["scale"] + "。")
            parts.append(card["frame_" + lang])
        parts.append(card[lang])
        if motion:
            parts.append(card["motion_" + lang])
    return (" " if lang == "en" else "").join(parts)


def select_cards(cards, args):
    if args.action == "list":
        return cards
    keys = args.keys or GRID
    selected = [choose(cards, key) for key in keys]
    if args.action == "grid":
        if len(selected) != 8 or len({c["id"] for c in selected}) != 8:
            raise ValueError("九宫格请指定 8 张不同的卡，或留空使用默认组合")
        selected.insert(4, None)
    return selected


def main():
    parser = argparse.ArgumentParser(description="FilmDNA · 查卡、设计镜头和九宫格")
    subs = parser.add_subparsers(dest="action", required=True)
    for name, help_text in [
        ("list", "列出全部卡片"),
        ("show", "查阅卡片"),
        ("prompt", "为场景生成镜头草稿"),
        ("grid", "按从左到右、从上到下的顺序生成九宫格草稿"),
    ]:
        sub = subs.add_parser(name, help=help_text)
        sub.add_argument("--json", action="store_true", help="输出 JSON 数组")
        if name != "list":
            sub.add_argument(
                "keys", nargs="*" if name == "grid" else "+", help="编号、导演名或片名"
            )
        if name in ("prompt", "grid"):
            sub.add_argument("--scene", required=True, help="场景原句，语言与模板一致")
            sub.add_argument("--lang", choices=["zh", "en"], default="zh")
            mode = sub.add_mutually_exclusive_group()
            mode.add_argument(
                "--grade-only", action="store_true", help="保留原图，只调色"
            )
            mode.add_argument(
                "--fixed-frame", action="store_true", help="固定构图，重设光色"
            )
            if name == "prompt":
                mode.add_argument("--motion", action="store_true", help="附运镜建议")
    args = parser.parse_args()
    try:
        selected = select_cards(read_cards(), args)
        rows, blocks = [], []
        for position, card in enumerate(selected, start=1):
            if card is None:
                if args.grade_only or args.fixed_frame:
                    heading = "原图" if args.lang == "zh" else "Original"
                else:
                    heading = (
                        "生成基准图"
                        if args.lang == "zh"
                        else "Generated neutral baseline"
                    )
                summary = dict(id=None, director=None, film=None, group=None)
            else:
                summary = {k: card[k] for k in ("id", "director", "film", "group")}
                if getattr(args, "lang", "zh") == "en":
                    heading = "{id}  {director_en} · {film_en}".format(**card)
                    summary.update(
                        director_en=card["director_en"], film_en=card["film_en"]
                    )
                else:
                    heading = "{id}  {director}《{film}》 · {group}".format(**card)
            if args.action in ("prompt", "grid"):
                draft = compose(
                    card,
                    args.scene,
                    args.lang,
                    getattr(args, "motion", False),
                    args.grade_only,
                    args.fixed_frame,
                )
                if args.action == "grid":
                    summary["position"] = position
                    if card is None:
                        summary["role"] = (
                            "original"
                            if args.grade_only or args.fixed_frame
                            else "baseline"
                        )
                    else:
                        summary["role"] = "variant"
                    heading = f"[{position}] {heading}"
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
