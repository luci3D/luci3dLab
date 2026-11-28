#!/usr/bin/env python3
"""Tracewinder Labs: versions of the "maze die" mark (sketch 9): a chip whose
silicon is a maze.

    python3 brand/tools/make_mazechip.py   -> brand/logo/mazechip/
"""
import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_sketches import C, N, WHITE, SHADE, GOLD, GOLD_HI, COP, DARK, BG, HOLE, new, trace, pad, text_pixels  # noqa: E402
from make_sketches2 import maze  # noqa: E402

OUT = HERE.parent / "logo" / "mazechip"
OUT.mkdir(parents=True, exist_ok=True)
TEAL, TEAL_D, RED, GREY = C["GLOW_TEAL"], C["SIGNAL_TEAL_DEEP"], C["LOGO_RED"], C["IC_GREY"]


def solve(links, cols, rows, a=None, b=None):
    a, b = a or (0, 0), b or (cols - 1, rows - 1)
    prev, q = {a: None}, deque([a])
    while q:
        c = q.popleft()
        for l in links:
            if c in l:
                n = next(iter(l - {c}))
                if n not in prev:
                    prev[n] = c
                    q.append(n)
    path, c = [], b
    while c is not None:
        path.append(c)
        c = prev[c]
    return path[::-1]


class Maze:
    def __init__(self, cols, rows, seed, x0, y0, pitch=4, w=2):
        self.cols, self.rows, self.x0, self.y0, self.p, self.w = cols, rows, x0, y0, pitch, w
        self.links = maze(cols, rows, seed)
        self.path = solve(self.links, cols, rows)

    def cell(self, c):
        return self.x0 + c[0] * self.p, self.y0 + c[1] * self.p

    def run(self, d, a, b, col):
        (ax, ay), (bx, by) = self.cell(a), self.cell(b)
        d.rectangle([min(ax, bx), min(ay, by), max(ax, bx) + self.w - 1, max(ay, by) + self.w - 1], fill=col)

    def draw(self, d, col):
        for l in self.links:
            self.run(d, *tuple(l), col)

    def draw_path(self, d, col):
        for a, b in zip(self.path, self.path[1:]):
            self.run(d, a, b, col)


def qfp(d, body=DARK, legs=GOLD, n=6, x0=13, pitch=4, lo=8, hi=39):
    """A square chip with n legs a side, lined up with the maze's rows and columns."""
    d.rectangle([lo, lo, hi, hi], fill=body)
    for i in range(n):
        k = x0 + i * pitch
        for box in ((k, lo - 4, k + 1, lo - 1), (k, hi + 1, k + 1, hi + 4), (lo - 4, k, lo - 1, k + 1), (hi + 1, k, hi + 4, k + 1)):
            d.rectangle(box, fill=legs)


# ---------------------------------------------------------------- versions
def classic():
    """The sketch, tidied: maze corridors line up with the legs, and the way in and out run through a leg."""
    im, d = new()
    qfp(d)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    m = Maze(6, 6, 7, 13, 13)
    m.draw(d, WHITE)
    d.rectangle([4, 13, 12, 14], fill=TEAL)                      # in, through the first left leg
    d.rectangle([35, 33, 43, 34], fill=RED)                      # out, through the last right leg
    d.point((9, 9), fill=SHADE)
    return im


def solved():
    """The route through the maze is lit in gold: one trace winding from leg to leg."""
    im, d = new()
    qfp(d, legs=SHADE)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    m = Maze(6, 6, 7, 13, 13)
    m.draw(d, C["BLACK_TRACE_HIGHLIGHT"])
    m.draw_path(d, GOLD)
    d.rectangle([4, 13, 12, 14], fill=GOLD)
    d.rectangle([35, 33, 43, 34], fill=GOLD)
    d.point((13, 13), fill=GOLD_HI)
    return im


def outline():
    """Silkscreen style: the package is only an outline, the maze is gold copper."""
    im, d = new()
    d.rectangle([8, 8, 39, 39], outline=WHITE, width=2)
    for i in range(6):
        k = 13 + i * 4
        for box in ((k, 3, k + 1, 6), (k, 41, k + 1, 44), (3, k, 6, k + 1), (41, k, 44, k + 1)):
            d.rectangle(box, fill=WHITE)
    m = Maze(6, 6, 7, 13, 13)
    m.draw(d, GOLD)
    d.line([(10, 10), (11, 10), (10, 11)], fill=WHITE)            # pin-1 corner
    d.rectangle([3, 13, 12, 14], fill=GOLD)
    d.rectangle([35, 33, 44, 34], fill=GOLD)
    return im


def walls():
    """A bare silicon die: wide light corridors and thin dark walls, like a printed maze."""
    im, d = new()
    qfp(d, body=DARK, legs=GOLD)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    m = Maze(8, 8, 3, 12, 12, pitch=3, w=2)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    m.draw(d, SHADE)
    m.draw_path(d, WHITE)
    d.rectangle([9, 12, 11, 13], fill=WHITE)
    d.rectangle([33, 33, 38, 34], fill=WHITE)
    return im


def chunky():
    """Fewer, fatter corridors: a QFN-style chip that still reads at favicon size."""
    im, d = new()
    d.rectangle([5, 5, 42, 42], fill=DARK)
    for i in range(5):                                           # flat pads along the edges, no legs
        k = 9 + i * 7
        for box in ((k, 3, k + 2, 5), (k, 42, k + 2, 44), (3, k, 5, k + 2), (42, k, 44, k + 2)):
            d.rectangle(box, fill=GOLD)
    d.rectangle([8, 8, 39, 39], fill=HOLE)
    m = Maze(5, 5, 11, 10, 10, pitch=6, w=4)
    m.draw(d, WHITE)
    d.rectangle([3, 10, 9, 13], fill=TEAL)
    d.rectangle([38, 34, 44, 37], fill=RED)
    return im


def runaway():
    """The maze's exit doesn't stop at the leg: the trace keeps winding off across the board to a via."""
    im, d = new()
    qfp(d, n=5, x0=10, pitch=4, lo=5, hi=31)
    d.rectangle([8, 8, 28, 28], fill=HOLE)
    m = Maze(5, 5, 5, 10, 10)
    m.draw(d, WHITE)
    d.rectangle([1, 10, 9, 11], fill=TEAL)
    trace(d, [(27, 27), (34, 27), (34, 40), (42, 40), (42, 34)], 2, WHITE, 3)
    pad(d, 42, 32)
    d.point((6, 6), fill=SHADE)
    return im


def dip():
    """An old through-hole DIP chip, the kind in vintage gear, with the maze running its length."""
    im, d = new()
    d.rectangle([13, 3, 34, 44], fill=DARK)
    d.pieslice([20, 0, 27, 6], 0, 180, fill=BG)                   # the notch at the top
    for i in range(6):
        y = 8 + i * 6
        d.rectangle([8, y, 12, y + 2], fill=GOLD)
        d.rectangle([35, y, 39, y + 2], fill=GOLD)
    d.rectangle([16, 7, 31, 40], fill=HOLE)
    m = Maze(4, 8, 17, 17, 9, pitch=4, w=2)
    m.draw(d, WHITE)
    d.rectangle([24, 4, 25, 8], fill=TEAL)                       # in at the notch...
    d.rectangle([29, 38, 30, 42], fill=RED)                      # ...out at the bottom
    return im


def glow():
    """The chip powered up: dark corridors, the solved route glowing teal like a signal running through."""
    im, d = new()
    qfp(d, body=C["BLACK_TRACE"], legs=GOLD)
    d.rectangle([11, 11, 36, 36], fill=HOLE)
    m = Maze(6, 6, 7, 13, 13)
    m.draw(d, TEAL_D)
    m.draw_path(d, TEAL)
    d.rectangle([4, 13, 12, 14], fill=TEAL)
    d.rectangle([35, 33, 43, 34], fill=TEAL)
    for x, y in ((13, 13), (33, 33)):
        d.point((x, y), fill=WHITE)
    return im


VERSIONS = [("A CLASSIC", classic), ("B SOLVED", solved), ("C OUTLINE", outline), ("D WALLS", walls),
            ("E CHUNKY QFN", chunky), ("F RUNAWAY", runaway), ("G DIP", dip), ("H GLOW", glow)]

if __name__ == "__main__":
    S, cols = 5, 4
    cell_w, cell_h = N * S + 40, N * S + 110
    rows = (len(VERSIONS) + cols - 1) // cols
    sheet = Image.new("RGB", (cell_w * cols + 20, cell_h * rows + 20), BG)
    for i, (name, fn) in enumerate(VERSIONS):
        im = fn()
        key = name.split()[0].lower()
        im.save(OUT / f"mazechip-{key}-1x.png")
        im.resize((N * 8, N * 8), Image.NEAREST).save(OUT / f"mazechip-{key}-8x.png")
        x, y = 20 + (i % cols) * cell_w, 20 + (i // cols) * cell_h
        sheet.paste(im.resize((N * S, N * S), Image.NEAREST), (x, y))
        for dx, dy in text_pixels(name, 3):
            sheet.putpixel((x + dx, y + N * S + 14 + dy), WHITE)
        # actual sizes underneath: a 16 px favicon and the 48 px original
        fav = im.resize((16, 16), Image.BOX)
        sheet.paste(fav, (x, y + N * S + 48))
        sheet.paste(im, (x + 28, y + N * S + 48))
    sheet.save(OUT / "mazechip-sheet.png")
    print("wrote", OUT / "mazechip-sheet.png")
