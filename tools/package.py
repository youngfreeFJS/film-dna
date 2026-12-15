"""Build a portable skill ZIP, excluding repository artwork and developer files."""

from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "film-color-cards"


def build(dest):
    paths = [
        SKILL / "SKILL.md",
        SKILL / "agents/openai.yaml",
        SKILL / "scripts/cards.py",
        SKILL / "references/cards.md",
        SKILL / "references/words.md",
    ]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w") as archive:
        for path in paths + [ROOT / "LICENSE"]:
            if path.name == "LICENSE" and not path.exists():
                continue
            relative = (
                path.relative_to(SKILL) if path.parent != ROOT else Path(path.name)
            )
            item = zipfile.ZipInfo((Path(SKILL.name) / relative).as_posix())
            item.external_attr = 0o100644 << 16
            archive.writestr(
                item, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED
            )
    return dest


if __name__ == "__main__":
    print(build(ROOT / "dist/film-color-cards.zip"))
