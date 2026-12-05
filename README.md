# luci3dLab

Brand, website, shop and game for **Tracewinder Labs**. luci3D is the founder's pilot handle and the name of the snake in the logo and the game.

| Folder | What |
|---|---|
| [`brand/`](brand/) | Palette (`luci3d.gpl`, load it in Aseprite), the snake logo and the scripts that draw it |
| [`art/`](art/) | [`art/world/`](art/world/): board cities. The Clean Stack (ESC + FC + our DVR, the website hero) and the beaten Stack (the game's first level). [`art/lab/`](art/lab/): the Lab, luci3D's workshop, and the Line, its manufacturing bay. [`art/sprites/`](art/sprites/): the five guild creatures and luci3D the snake (drafts) |
| [`site/`](site/) | The website: home, Products, open-dvr, Store, zine maze game, FAQ ([how to edit and publish](site/README.md)) |
| [`zine/`](zine/) | The original hand-drawn maze zine: proof-of-concept levels and inspiration |
| [`docs/`](docs/) | [The story](docs/story.md), [the workflow](docs/workflow.md) and [the website to-do list](docs/website-todo.md) |

## Style and sizes

- **Flat shapes, no outlines.** Shading is one or two darker tones of the same colour; every shadow uses the next darker palette colour (the `SHADE` table in `art/world/make_stack.py`). Inspired by Hyper Light Drifter's look; all designs are our own.
- **Boards are black solder mask with white silkscreen.**
- **Palette: Fogbound.** A dark, foggy PCB world: teal-black boards in teal fog, lit by small, bright neon green, ultraviolet and ember-orange details. 54 colours in ramps that run dark to light; shadows lean blue/violet, highlights lean yellow/mint. The fog ramp (`fog deep` → `mist`) is in the palette. Earlier candidates are in `brand/palette/drafts/`.
- **Fog.** `brand/tools/fog.py` fogs scenes with palette colours only: each colour has a fixed fogged version per level (like the `SHADE` table), stepped with ordered dithering. The board cities sink everything below the boards into teal fog by camera distance, with drifting banks; the boards stay crisp. The Lab and the Line haze over at the back of the room. Glowing colours (LEDs, neon) cut through. Product close-ups (the kit, the DVR) and the sprites have no fog. `python3 brand/tools/fog.py out.png` draws the fog table.
- **Two views:**
  - *City view*: a whole board city in perspective (`art/world/`). No characters: at this scale a person would be a dot.
  - *Street view* (the game): top-down 3/4, a human is about 32 px tall, screen 480×270 (×4 = 1920×1080).
- **Only colours from `brand/palette/luci3d.gpl`.** Scripts look colours up by name, so keep the names when you edit the palette.

## Scripts

Python 3 with Pillow (`pip install pillow`):

```bash
python3 brand/tools/make_logo.py      # snake logo PNGs
python3 art/world/make_clean.py       # the Clean Stack: website hero + flat plan
python3 art/world/make_stack.py       # the beaten Stack: game art + flat plan
python3 art/world/make_kit.py         # the DIY kit's decoder board, from its PCB (data/decoder-v0.2.json, made by kicad_extract.py)
python3 art/lab/make_lab.py           # the Lab: Store header (and the game's lab)
python3 art/lab/make_factory.py       # the Line: the Lab's manufacturing bay
python3 art/sprites/make_avatars.py   # guild avatars + line-up
```
