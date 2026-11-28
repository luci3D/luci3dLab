#!/usr/bin/env python3
"""Tracewinder Labs: logo sketches, set 2: mazes, magic symbols, runes,
electronics that look like ancient artifacts, circuits that look like mazes.

Same kit as make_sketches.py (48 x 48 grid, silkscreen white, gold pads),
plus glow teal for the "magic".

    python3 brand/tools/make_sketches2.py   -> brand/logo/sketches/set2-*
"""
import math
import random

from PIL import Image

from make_sketches import (C, N, OUT, WHITE, SHADE, GOLD, GOLD_HI, COP, COP_D, DARK, BG, HOLE,
                           new, trace, pad, ring, text_pixels)

TEAL, TEAL_D = C["GLOW_TEAL"], C["SIGNAL_TEAL_DEEP"]
GREY, RED = C["IC_GREY"], C["LOGO_RED"]


def maze(cols, rows, seed):
    """A perfect maze (depth-first): returns the set of open links between neighbouring cells."""
    rnd = random.Random(seed)
    seen, links, stack = {(0, 0)}, set(), [(0, 0)]
    while stack:
        x, y = stack[-1]
        nxt = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if 0 <= x + dx < cols and 0 <= y + dy < rows and (x + dx, y + dy) not in seen]
        if not nxt:
            stack.pop()
            continue
        n = rnd.choice(nxt)
        seen.add(n)
        links.add(frozenset(((x, y), n)))
        stack.append(n)
    return links


def draw_maze(d, x0, y0, cols, rows, pitch, w, col, seed):
    """Draw a maze's corridors as traces: each cell a node, each link a run of copper."""
    for a, b in (tuple(l) for l in maze(cols, rows, seed)):
        (ax, ay), (bx, by) = a, b
        d.rectangle([x0 + min(ax, bx) * pitch, y0 + min(ay, by) * pitch,
                     x0 + max(ax, bx) * pitch + w - 1, y0 + max(ay, by) * pitch + w - 1], fill=col)


# ---------------------------------------------------------------- the sketches
def maze_die():
    """A chip with its lid off: the silicon die inside is a maze."""
    im, d = new()
    d.rectangle([8, 8, 39, 39], fill=DARK)
    for k in range(11, 38, 4):                                   # legs on all four sides
        for x, y, w, h in ((k, 4, 1, 3), (k, 41, 1, 3), (4, k, 3, 1), (41, k, 3, 1)):
            d.rectangle([x, y, x + w, y + h], fill=GOLD)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    draw_maze(d, 13, 13, 6, 6, 4, 2, WHITE, 7)
    d.rectangle([11, 13, 12, 14], fill=TEAL)                     # the way in, and the way out
    d.rectangle([35, 33, 36, 34], fill=RED)
    d.point((9, 9), fill=SHADE)                                  # pin-1 dot
    return im


def bindrune():
    """A bindrune of T (tiwaz, the arrow) and W (wunjo, the flag), routed as traces."""
    im, d = new()
    trace(d, [(24, 42), (24, 6)], 3, WHITE)                      # the stave
    trace(d, [(13, 17), (24, 6), (35, 17)], 3, WHITE, 1)         # T: the arrowhead
    trace(d, [(24, 20), (33, 26), (24, 32)], 3, WHITE, 1)        # W: the flag
    for x, y in ((24, 43), (13, 17), (35, 17)):
        pad(d, x, y)
    d.ellipse([22, 4, 26, 8], fill=TEAL)                         # a glowing via at the tip
    return im


def sigil():
    """A summoning circle wired like a board: hexagram traces, vias at the points, runic ticks."""
    im, d = new()
    cx = cy = 24
    ring(d, cx, cy, 22, 2, WHITE)
    ring(d, cx, cy, 17, 1, SHADE)
    for k in range(12):                                          # rune ticks between the rings
        a = math.radians(k * 30)
        x0, y0 = cx + 18.5 * math.cos(a), cy + 18.5 * math.sin(a)
        x1, y1 = cx + 20 * math.cos(a + 0.1 * (k % 3 - 1)), cy + 20 * math.sin(a + 0.1 * (k % 3 - 1))
        d.line([(x0, y0), (x1, y1)], fill=WHITE if k % 2 else SHADE)
    pts = [(cx + 16 * math.cos(math.radians(a)), cy + 16 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    for tri in (pts[0::2], pts[1::2]):
        d.line(tri + [tri[0]], fill=GOLD, width=1)
    for x, y in pts:
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=GOLD)
        d.point((round(x), round(y)), fill=HOLE)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=TEAL)
    d.point((cx - 1, cy - 1), fill=WHITE)
    return im


def labyrinth():
    """A round labyrinth whose walls are copper rings, entered through a pad at the bottom."""
    im, d = new()
    cx = cy = 24
    gaps = {21: 90, 17: 250, 13: 40, 9: 200}                     # each ring's doorway, in degrees
    for r, g in gaps.items():
        d.arc([cx - r, cy - r, cx + r, cy + r], g + 14, g + 346, fill=WHITE if r > 10 else GOLD, width=2)
    for r0, r1, a in ((17, 21, 0), (13, 17, 140), (9, 13, 300), (13, 17, 330)):   # walls between rings
        t = math.radians(a)
        d.line([(cx + r0 * math.cos(t), cy + r0 * math.sin(t)), (cx + r1 * math.cos(t), cy + r1 * math.sin(t))],
               fill=SHADE, width=2)
    pad(d, cx, cy, 3)
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=TEAL)
    trace(d, [(cx, 47), (cx, 44)], 2, SHADE)
    return im


def tablet():
    """An ancient stone tablet with gold circuitry inlaid in it and a teal core still glowing."""
    im, d = new()
    d.rectangle([10, 12, 37, 44], fill=GREY)
    d.pieslice([10, 2, 37, 24], 180, 360, fill=GREY)            # rounded top
    d.rectangle([35, 13, 37, 44], fill=DARK)                    # a shaded side
    d.line([(31, 4), (28, 10), (31, 14), (29, 19)], fill=HOLE)  # a crack
    trace(d, [(14, 40), (14, 30), (20, 24), (24, 24)], 1, GOLD, 2)
    trace(d, [(33, 40), (33, 32), (28, 27), (24, 27)], 1, GOLD, 2)
    trace(d, [(19, 40), (19, 33), (22, 30)], 1, COP, 1)
    trace(d, [(24, 8), (24, 19)], 1, GOLD, 1)
    for x in (14, 19, 33):
        d.point((x, 41), fill=GOLD_HI)
    d.ellipse([20, 19, 28, 27], fill=HOLE)
    d.ellipse([22, 21, 26, 25], fill=TEAL)
    d.point((22, 21), fill=WHITE)
    for x in range(14, 34, 3):                                  # glyphs cut along the base
        d.line([(x, 43), (x + 1, 42)], fill=DARK)
    return im


def eye():
    """The all-seeing eye as an FPV camera: lens in a triangle, its pins fanning out as traces."""
    im, d = new()
    trace(d, [(24, 4), (45, 38), (3, 38), (24, 4)], 2, WHITE, 1)
    d.chord([10, 17, 38, 35], 200, 340, fill=SHADE)               # an almond eye
    d.chord([10, 13, 38, 31], 20, 160, fill=SHADE)
    d.ellipse([18, 18, 30, 30], fill=DARK)
    ring(d, 24, 24, 6, 2, GOLD)
    d.ellipse([21, 21, 27, 27], fill=TEAL_D)
    d.ellipse([22, 22, 25, 25], fill=TEAL)
    d.point((22, 22), fill=WHITE)
    for x in (12, 24, 36):
        trace(d, [(x, 38), (x, 44)], 2, GOLD)
    return im


def zine_maze():
    """The zine's own maze language: a square maze with entry and exit triangles, a power-up and an x."""
    im, d = new()
    d.rectangle([3, 3, 44, 44], outline=WHITE, width=2)
    draw_maze(d, 7, 7, 9, 9, 4, 2, SHADE, 21)
    d.rectangle([3, 7, 6, 8], fill=BG)                           # doorways
    d.rectangle([41, 39, 44, 40], fill=BG)
    d.polygon([(0, 5), (4, 8), (0, 11)], fill=TEAL)              # entry
    d.polygon([(43, 37), (47, 40), (43, 43)], fill=RED)          # exit
    ring(d, 23, 23, 3, 1, GOLD)                                  # a power-up
    d.line([(31, 11), (34, 14)], fill=GOLD_HI)                   # an item
    d.line([(34, 11), (31, 14)], fill=GOLD_HI)
    return im


def key():
    """An old key cut like a circuit board: the bow is a coil, the bit is gold edge-connector fingers."""
    im, d = new()
    ring(d, 12, 22, 9, 2, WHITE)
    ring(d, 12, 22, 5, 1, COP)
    d.ellipse([10, 20, 14, 24], fill=TEAL)
    d.rectangle([21, 20, 45, 23], fill=WHITE)                    # the shaft
    d.line([(23, 22), (43, 22)], fill=SHADE)                     # a trace running down it
    d.rectangle([30, 24, 45, 33], fill=DARK)                     # the bit is a little board...
    for x in range(31, 45, 3):                                   # ...with gold fingers along its edge
        d.rectangle([x, 28 if x % 2 else 30, x + 1, 33], fill=GOLD)
        d.point((x, 28 if x % 2 else 30), fill=GOLD_HI)
    for x in (25, 27):                                           # runic notches
        d.line([(x, 17), (x + 1, 19)], fill=GOLD_HI)
    return im


SKETCHES = [("9 MAZE DIE", maze_die), ("10 BINDRUNE", bindrune), ("11 SIGIL", sigil), ("12 LABYRINTH", labyrinth),
            ("13 TABLET", tablet), ("14 EYE", eye), ("15 ZINE MAZE", zine_maze), ("16 KEY", key)]

if __name__ == "__main__":
    S, cols = 5, 4
    cell_w, cell_h = N * S + 40, N * S + 70
    rows = (len(SKETCHES) + cols - 1) // cols
    sheet = Image.new("RGB", (cell_w * cols + 20, cell_h * rows + 20), BG)
    for i, (name, fn) in enumerate(SKETCHES):
        im = fn()
        im.save(OUT / f"set2-sketch-{i + 9}-1x.png")
        x, y = 20 + (i % cols) * cell_w, 20 + (i // cols) * cell_h
        sheet.paste(im.resize((N * S, N * S), Image.NEAREST), (x, y))
        for dx, dy in text_pixels(name, 3):
            sheet.putpixel((x + dx, y + N * S + 16 + dy), WHITE)
    sheet.save(OUT / "set2-sheet.png")
    print("wrote", OUT / "set2-sheet.png")
