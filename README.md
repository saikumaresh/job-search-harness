# Content brand: cover and image code

Code that draws Sai's post covers and in-article images. Everything is made in code; no image models.

## Current style: Lit Room (from 12 Dec 2026)
- `litroom_report.py`: reference implementation. Dark room, Fraunces headline with a coral turn, a glowing terminal panel as the concept, 3 micro animations, 6 s loop, MP4 + PNG export.
- Rule: the glowing object is the story's concept (test report, query plan, log, diff, chart with one anomaly).

## Older styles (kept for editing past posts)
- `swiss.py`, `bento.py`: Swiss Grid tokens, Playwright renderers, Swiss Motion helpers.
- `photo_covers.py`, `bg_anim.py`: photo poster covers with a live background.
- `litroom_kernels.py`, `kinetic_kernels.py`, `chip_photo.py`: rejected experiments, kept for reference.

## Setup
```
pip install playwright opencv-python pillow numpy && playwright install chromium
mkdir -p fonts && cd fonts && npm i @fontsource-variable/fraunces @fontsource-variable/bricolage-grotesque @fontsource/ibm-plex-mono @fontsource/archivo
```
Font and path constants at the top of each script point at `/home/claude/brand`; change them if you run elsewhere.
