# README image generator

GitHub strips CSS from a README, so every section with its own type, colour
or layout arrives as an image, in a dark and a light version picked by
`<picture>` and `prefers-color-scheme`.

## What is in `../assets`

| File | Made by | Notes |
| --- | --- | --- |
| `banner-*.gif` | by hand | The sayerhs.com dusk scene, cropped, with pixel sakura petals falling. 1200 × 400, 6 s loop. |
| `intro-*.gif` | by hand | Name, place and tagline, with the "imagination." effect recorded from sayerhs.com. Shown at 452 px wide. |
| `sprites/*.png` | by hand | The cast, cut from the sayerhs.com sprite sheets. `build_readme.py` embeds them in `cast-*.svg`. |
| `header-*.svg` | `build_readme.py` | The name line used inside `intro-*.gif`. Not linked from the README. |
| `nav-*.svg` | `build_readme.py` | One per link, each with the divider before it, so each can sit inside its own `<a>`. |
| `about-*.svg`, `building-*.svg`, `label-*.svg`, `card-*.svg`, `cast-*.svg`, `footer-*.svg` | `build_readme.py` | The sections, at 860 px wide, shown at 100%. |

The terminal command is a real Markdown code block, so it can be copied.

## Typefaces

| Style | Face | Used for |
| --- | --- | --- |
| `inter-400`, `inter-500` | [Inter](https://fonts.google.com/specimen/Inter), optical size 14 | body text |
| `disp-400`, `disp-500` | Inter, optical size 32 | name, tagline, links, footer |
| `mono-400` | [JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono) | `[01]` numbers, section labels, status badges |

All SIL Open Font License. Text is converted to outlines, so it looks the
same for everyone with no font to load.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r scripts/requirements.txt
python scripts/fetch_fonts.py        # downloads the faces and cuts the styles above
```

`scripts/fonts/` is gitignored: the fonts are fetched, not committed.

## Run

```bash
python scripts/build_readme.py
```

To change a project, a status or a line of copy, edit the lists near the top
of each section in `build_readme.py` (`BUILDING`, `NAV`, `SPRITES`) and run it
again. Update the matching `alt` text in `README.md` too.
