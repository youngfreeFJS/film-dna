<h1 align="center">Film Color Cards</h1>

<p align="center"><strong>One scene, three ways to light it.</strong> A cinematic color skill for Codex.</p>

<p align="center">
  <a href="skills/film-color-cards/SKILL.md"><img src="docs/badges/codex.svg" alt="Codex Skill"></a>
  <a href="#examples"><img src="docs/badges/prompts.svg" alt="Chinese and English prompts"></a>
  <a href="#offline-cli"><img src="docs/badges/python.svg" alt="Optional CLI requires Python 3.9+"></a>
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong>
  <br>
  <a href="#quick-start">Install</a> · <a href="#examples">Examples</a> · <a href="#palettes">Palettes</a> · <a href="#offline-cli">CLI</a> · <a href="#contributing">Contribute</a>
</p>

![A woman waiting by a café window, first in soft snow light, then behind street reflections, then in a red sweater against turquoise tile.](docs/images/window.jpg)

<p align="center"><sub>11 · Love Letter　　12 · Yi Yi　　04 · Volver</sub></p>

> She's waiting for someone by the café window. Move the camera outside, across the street.<br>
> Suddenly you wonder, **what if the person she's waiting for is already here, afraid to walk in?**

Film Color Cards draws on **15 films and five approaches to color**. Give Codex a scene or a reference image to get shot prompts in English or Chinese, alternate looks, or camera directions. You can also ask for a precise revision, like “Make the street colder without turning her lips blue.”

## Quick start

Clone or extract the repository, then run these commands from its root on macOS or Linux.

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
ln -s "$PWD/skills/film-color-cards" "$skills/"
```

Start a new Codex session and try this prompt.

```text
$film-color-cards A woman waits by a café window.
Write one English prompt each for cards 11, 12 and 04.
Keep the character and action the same. Give each shot a different story.
```

The skill works without Python. To render stills, ask for one image per prompt in a session with image generation enabled. The AI-generated triptych above varies wardrobe, set design and framing as well as color.

<details>
<summary>Manual installation, updates and removal</summary>

- **Install manually.** Copy the entire [film-color-cards](skills/film-color-cards) directory into `~/.codex/skills/` or the `skills/` directory under your custom `CODEX_HOME`. On Windows the default is `%USERPROFILE%\.codex\skills\`.
- **Update.** The commands above create a symbolic link. Keep the repository in place and open a new session after updating it. If the link already exists, check where it points before making changes.
- **Remove.** Remove the link from the skills directory, or move the folder out if you installed a copy.

</details>

## Examples

| Task | Add after `$film-color-cards` |
| --- | --- |
| Compare looks | The last train pulls in. A father stands outside the window holding a bag of hot buns. Give me “See you tomorrow” and “The last goodbye.” |
| Regrade an image | Keep the framing, wardrobe and light direction. Cool only the street outside. Give me a one-line edit prompt. |
| Fix a prompt | Resolve the conflict in “Flood the entire frame with blue, keep skin warm.” Change one sentence. |
| Plan a sequence | Break this scene into three shots. Keep the red scarf and key light consistent. Include camera movement. |

<details>
<summary><strong>Sample output</strong> · Two goodbyes through the same window</summary>

**See you tomorrow**<br>
Warm light from the platform kiosk falls across his hands. It shines through the bag, catching the beads of condensation inside. The edges of the window fog up, but his eyes stay clear.

**The last goodbye**<br>
A single cold lamp at the end of the platform. His face recedes into blue-gray shadow. The reflection of a carriage light cuts across the glass between them. Only the bag of buns holds a little warmth.

</details>

## Palettes

[Card library](skills/film-color-cards/references/cards.md) · [Color glossary in Chinese](skills/film-color-cards/references/words.md)

| IDs | Technique | Films | Stills |
| :---: | --- | --- | :---: |
| 01–03 | Dominant color | Three Colors: Blue, Once Upon a Time in the West, Cries and Whispers | [View](docs/images/05.jpg) |
| 04–06 | Color contrast | Volver, Amélie, La La Land | [View](docs/images/06.jpg) |
| 07–09 | Visual cues | Her, Schindler's List, Moonlight | [View](docs/images/07.jpg) |
| 10–12 | Available light | Days of Heaven, Love Letter, Yi Yi | [View](docs/images/08.jpg) |
| 13–15 | Tone and texture | Roma, The Lighthouse, The Assassin | [View](docs/images/09.jpg) |

Each card explores one technique from a film. The library includes prompts and camera directions in both languages. Notes and troubleshooting are in Chinese. Swatches and ratings are creative guides.

## Offline CLI

Run from the repository root with Python 3.9 or newer. Only the standard library is required.

```sh
python3 skills/film-color-cards/scripts/cards.py list
python3 skills/film-color-cards/scripts/cards.py show 11 12 04
python3 skills/film-color-cards/scripts/cards.py prompt 11 12 04 \
  --scene 'A woman waits by a cafe window.' --lang en
```

**Include camera movement and export JSON**

```sh
python3 skills/film-color-cards/scripts/cards.py prompt 12 \
  --scene 'A woman waits by a cafe window.' --lang en --motion --json
```

Use numeric IDs or Chinese film and director names. The CLI appends template text to your scene without translating it, calling a model or rendering images. For a scene-specific adjustment, ask the skill to adapt a card, e.g. “Keep the summer night. Bounce the light off a white wall instead of snow.”

## Contributing

```sh
python3 -m unittest discover -s tests -v
python3 tools/package.py
```

Tests extract the package into a temporary directory. The build writes `dist/film-color-cards.zip`.

To add a card, follow the field format in [cards.md](skills/film-color-cards/references/cards.md). Assign a unique two-digit ID and include bilingual prompts, camera movement and a troubleshooting note. Update the [skill index](skills/film-color-cards/SKILL.md), documentation and [tests](tests/test_cards.py).

## Credits

Inspired by [Miller's article on color in AI cinematography](https://x.com/TuyetloanP81840/status/2125857648683933907). This project uses a different selection of 15 films, with original cards, scripts and AI-generated examples. Each card links to further reading.
