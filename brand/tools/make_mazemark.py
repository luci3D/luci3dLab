#!/usr/bin/env python3
"""Tracewinder Labs: the maze-chip mark (outline version), in one colour.

Four maze iterations, each drawn pixel by pixel at four sizes (48, 32, 24 and
16 px, not scaled down), in white on black and black on white, plus
transparent PNGs for silkscreen on a board.

The 48, 32 and 24 px marks share one 6 x 6 maze; 16 px is too small for it,
so it gets its own 4 x 4 maze picked the same way.

    python3 brand/tools/make_mazemark.py   -> brand/logo/mazemark/
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_sketches import C, text_pixels  # noqa: E402
from make_sketches2 import maze  # noqa: E402
from make_mazechip import solve  # noqa: E402

OUT = HERE.parent / "logo" / "mazemark"
OUT.mkdir(parents=True, exist_ok=True)
WHITE, BLACK = C["SILKSCREEN_WHITE"], C["BLACK_MASK"]

# size: maze cells, cell pitch, corridor width, leg length, leg gap, outline width, margin inside the outline
SIZES = {
    48: dict(cols=6, p=4, w=2, L=4, g=1, t=2, m=3),
    32: dict(cols=6, p=3, w=2, L=3, g=1, t=1, m=2),
    24: dict(cols=6, p=2, w=1, L=3, g=1, t=1, m=1),
    16: dict(cols=4, p=2, w=1, L=2, g=0, t=1, m=1),
}


# ---------------------------------------------------------------- the four mazes
def dead_ends(links, cols):
    deg = {}
    for l in links:
        for c in l:
            deg[c] = deg.get(c, 0) + 1
    return sum(1 for x in range(cols) for y in range(cols) if deg.get((x, y), 0) == 1)


def meander(cols):
    """One trace winding down and up the columns, no dead ends: a serpentine."""
    links = set()
    for x in range(cols):
        for y in range(cols - 1):
            links.add(frozenset(((x, y), (x, y + 1))))
        if x < cols - 1:
            y = cols - 1 if x % 2 == 0 else 0
            links.add(frozenset(((x, y), (x + 1, y))))
    return links


def mazes(cols):
    """Returns [(name, links, entry, exit)]. Entry/exit: (side, index) of the leg the route runs through."""
    seeds = range(400)
    longest = max(seeds, key=lambda s: len(solve(maze(cols, cols, s), cols, cols)))
    calm = min((x for x in seeds if x not in (7, longest)), key=lambda s: (dead_ends(maze(cols, cols, s), cols), -len(solve(maze(cols, cols, s), cols, cols))))
    corner = (("left", 0), ("right", cols - 1))
    return [
        ("I ORIGINAL", maze(cols, cols, 7), *corner),
        ("II LONG ROUTE", maze(cols, cols, longest), *corner),
        ("III FEW DEAD ENDS", maze(cols, cols, calm), *corner),
        ("IV MEANDER", meander(cols), ("top", 0), ("top", cols - 1)),
    ]


# ---------------------------------------------------------------- drawing
def mark(size, links, entry, exit_, fg=1, bg=0, mode="1"):
    s = SIZES[size]
    cols, p, w, L, g, t, m = (s[k] for k in ("cols", "p", "w", "L", "g", "t", "m"))
    span = (cols - 1) * p + w
    used = 2 * (L + g + t + m) + span
    e = (size - used) // 2
    o0, o1 = e + L + g, e + L + g + 2 * t + 2 * m + span - 1      # the package outline
    mx = o0 + t + m                                               # the maze's first cell
    im = Image.new(mode, (size, size), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([o0, o0, o1, o1], outline=fg, width=t)
    for i in range(cols):                                         # one leg per maze row / column
        k = mx + i * p
        d.rectangle([k, e, k + w - 1, e + L - 1], fill=fg)
        d.rectangle([k, o1 + g + 1, k + w - 1, o1 + g + L], fill=fg)
        d.rectangle([e, k, e + L - 1, k + w - 1], fill=fg)
        d.rectangle([o1 + g + 1, k, o1 + g + L, k + w - 1], fill=fg)
    for (ax, ay), (bx, by) in (tuple(l) for l in links):          # corridors
        x0, y0 = mx + min(ax, bx) * p, mx + min(ay, by) * p
        x1, y1 = mx + max(ax, bx) * p + w - 1, mx + max(ay, by) * p + w - 1
        d.rectangle([x0, y0, x1, y1], fill=fg)
    for side, i in (entry, exit_):                                # the way in and out runs through a leg
        k = mx + i * p
        last = mx + (cols - 1) * p
        if side == "left":
            d.rectangle([e, k, mx, k + w - 1], fill=fg)
        elif side == "right":
            d.rectangle([last, k, o1 + g + L, k + w - 1], fill=fg)
        elif side == "top":
            d.rectangle([k, e, k + w - 1, mx], fill=fg)
    if m >= 2:                                                    # pin-1 mark in the corner
        d.point((o0 + t, o0 + t), fill=fg)
        if m >= 3:
            d.line([(o0 + t, o0 + t), (o0 + t + 1, o0 + t)], fill=fg)
            d.point((o0 + t, o0 + t + 1), fill=fg)
    return im


def coloured(m1, fg, bg):
    return Image.composite(Image.new("RGB", m1.size, fg), Image.new("RGB", m1.size, bg), m1.convert("L"))


def transparent(m1, fg):
    im = Image.new("RGBA", m1.size, (0, 0, 0, 0))
    im.paste(Image.new("RGBA", m1.size, tuple(fg) + (255,)), (0, 0), m1.convert("L"))
    return im


# ---------------------------------------------------------------- sheets
def sheet(fg, bg, table):
    Z, pad = 4, 28
    col_w = [48 * Z + pad, 32 * Z + pad, 24 * Z + pad, 16 * Z + pad]
    row_h = 48 * Z + 48 + 40
    W = 20 + sum(col_w) + sum(SIZES) + 8 * len(SIZES) + 20
    H = 20 + 30 + row_h * len(table)
    out = Image.new("RGB", (W, H), bg)

    def write(s, x, y, scale=2):
        for dx, dy in text_pixels(s, scale):
            out.putpixel((x + dx, y + dy), fg)

    x = 20
    for size, cw in zip(SIZES, col_w):
        write(f"{size} PX", x, 20)
        x += cw
    write("ACTUAL SIZE", x, 20)
    for r, (name, by_size) in enumerate(table):
        y = 50 + r * row_h
        x = 20
        for size, cw in zip(SIZES, col_w):
            out.paste(coloured(by_size[size], fg, bg).resize((size * Z, size * Z), Image.NEAREST), (x, y))
            x += cw
        ax = x                                                     # the real pixels, side by side
        for size in SIZES:
            out.paste(coloured(by_size[size], fg, bg), (ax, y))
            ax += size + 8
        write(name, 20, y + 48 * Z + 14, 3)
    return out


if __name__ == "__main__":
    big, small = mazes(6), mazes(4)
    table = []
    for (name, links6, en6, ex6), (_, links4, en4, ex4) in zip(big, small):
        by_size = {}
        for size in SIZES:
            links, en, ex = (links4, en4, ex4) if SIZES[size]["cols"] == 4 else (links6, en6, ex6)
            by_size[size] = mark(size, links, en, ex)
        table.append((name, by_size))
        key = name.split()[0].lower()
        for size, m1 in by_size.items():
            coloured(m1, WHITE, BLACK).save(OUT / f"maze-{key}-{size}-white-on-black.png")
            coloured(m1, BLACK, WHITE).save(OUT / f"maze-{key}-{size}-black-on-white.png")
            transparent(m1, WHITE).save(OUT / f"maze-{key}-{size}-white-transparent.png")
            transparent(m1, BLACK).save(OUT / f"maze-{key}-{size}-black-transparent.png")
    sheet(WHITE, BLACK, table).save(OUT / "sheet-white-on-black.png")
    sheet(BLACK, WHITE, table).save(OUT / "sheet-black-on-white.png")
    print("wrote", OUT)
