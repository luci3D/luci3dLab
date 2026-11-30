#!/usr/bin/env python3
"""Copy the art the website uses from the repo into site/img, and build the favicon.

Run after re-rendering any art:
    python3 site/tools/sync_assets.py
"""
import shutil
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.path.insert(0, str(ROOT / "brand" / "tools"))
import palette  # noqa: E402

IMG = SITE / "img"
IMG.mkdir(exist_ok=True)
COPIES = {
    "art/world/out/clean-v1.png": "clean.png",
    "art/world/out/clean-v1-dvr.png": "dvr-board.png",
    "art/lab/out/lab-v1.png": "lab.png",
    "art/lab/out/line-v1.png": "line.png",
    "art/world/out/stack-v2.png": "stack.png",
    "art/world/out/kit-v0.2.png": "kit.png",
    "brand/logo/luci3d-snake-1x.png": "snake-1x.png",      # luci3D, the snake, still talks in the game
    "brand/logo/mazemark/maze-i-48-white-transparent.png": "logo-48.png",
    "brand/logo/mazemark/maze-i-32-white-transparent.png": "logo-32.png",
    **{f"zine/maze-0{i}.png": f"maze-0{i}.png" for i in range(1, 6)},
}
for src, dst in COPIES.items():
    shutil.copyfile(ROOT / src, IMG / dst)

# favicons: the maze-chip mark (maze I), drawn natively at 16, 32 and 48 px, white on black mask.
# The phone home-screen icon is the 48 px mark at 3x with a black border (180 x 180).
MARKS = ROOT / "brand/logo/mazemark"
for size in (16, 32, 48):
    shutil.copyfile(MARKS / f"maze-i-{size}-white-on-black.png", IMG / f"favicon-{size}.png")
P = palette.load()
mark = Image.open(MARKS / "maze-i-48-white-on-black.png").convert("RGB").resize((144, 144), Image.NEAREST)
touch = Image.new("RGB", (180, 180), P["black mask"])
touch.paste(mark, (18, 18))
touch.save(IMG / "apple-touch-icon.png")
for old in ("favicon.png", "logo-1x.png", "logo-8x.png"):
    (IMG / old).unlink(missing_ok=True)
print("synced", sorted(p.name for p in IMG.iterdir()))
