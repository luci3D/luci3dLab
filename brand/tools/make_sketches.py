#!/usr/bin/env python3
"""Tracewinder Labs: quick logo sketches (no snake), to find a direction.

Eight simple ideas on winding traces, electronics and FPV gear, drawn as
silkscreen-white line art with gold pads on a 48 x 48 pixel grid.

    python3 brand/tools/make_sketches.py   -> brand/logo/sketches/
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import palette  # noqa: E402
from font3x5 import text_pixels, text_width  # noqa: E402

P = palette.load()
C = {k.upper().replace(" ", "_"): v for k, v in P.items()}
OUT = HERE.parent / "logo" / "sketches"
OUT.mkdir(parents=True, exist_ok=True)
N = 48
WHITE, SHADE, GOLD, GOLD_HI = C["SILKSCREEN_WHITE"], C["SILKSCREEN_SHADE"], C["ENIG_GOLD"], C["GOLD_HIGHLIGHT"]
COP, COP_D, DARK, BG = C["COPPER"], C["COPPER_SHADOW"], C["IC_DARK"], C["BLACK_MASK"]
HOLE = C["BLACK_MASK_DEEP"]


def new():
    im = Image.new("RGB", (N, N), BG)
    return im, ImageDraw.Draw(im)


def chamfer(pts, c=3):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l0, l1 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
        k = min(c, l0 / 2, l1 / 2)
        out.append((x1 - (x1 - x0) / l0 * k, y1 - (y1 - y0) / l0 * k))
        out.append((x1 + (x2 - x1) / l1 * k, y1 + (y2 - y1) / l1 * k))
    out.append(pts[-1])
    return out


def trace(d, pts, w=2, c=WHITE, ch=3):
    d.line([(round(x), round(y)) for x, y in chamfer(pts, ch)], fill=c, width=w)


def pad(d, x, y, r=3):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)
    d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=HOLE)
    d.point((x - r + 1, y - r + 1), fill=GOLD_HI)


def ring(d, cx, cy, r, w, c):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=w)


# ---------------------------------------------------------------- the sketches
def coil():
    """A planar coil: one trace wound into a square spiral, pad outside, via in the middle."""
    im, d = new()
    pts, l, t, r, b, step = [(6, 44)], 6, 6, 42, 42, 4
    while r - l > 8:
        pts += [(l, t), (r, t), (r, b), (l + step, b)]
        l, t, r, b = l + step, t + step, r - step, b - step
    pts.append((l, t + 2))
    trace(d, pts, 2, WHITE, 2)
    pad(d, 6, 44)
    pad(d, round(pts[-1][0]), round(pts[-1][1]) + 2, 3)
    return im


def monogram():
    """TW written as routed traces: T's bar runs on into the W, every end a pad."""
    im, d = new()
    trace(d, [(4, 10), (24, 10), (24, 30), (29, 38), (34, 30), (34, 18), (34, 30), (39, 38), (44, 30), (44, 8)], 3, WHITE, 3)
    trace(d, [(14, 10), (14, 40)], 3, WHITE)
    for x, y in ((4, 10), (14, 40), (44, 8)):
        pad(d, x, y)
    return im


def spool():
    """A spool of copper wire whose loose end becomes a PCB trace."""
    im, d = new()
    for y in range(13, 35, 2):
        d.line([(9, y), (22, y)], fill=COP if (y // 2) % 2 else GOLD)
    d.rectangle([5, 8, 8, 39], fill=WHITE)
    d.rectangle([23, 8, 26, 39], fill=SHADE)
    trace(d, [(16, 34), (16, 42), (34, 42), (40, 36), (40, 14)], 2, WHITE, 4)
    pad(d, 40, 12)
    return im


def stator():
    """A brushless motor's stator seen from above: twelve wound teeth around the shaft."""
    im, d = new()
    cx = cy = 24
    ring(d, cx, cy, 21, 2, WHITE)
    for k in range(12):
        a = math.radians(k * 30 + 15)
        p = lambda r: (cx + r * math.cos(a), cy + r * math.sin(a))  # noqa: E731
        d.line([p(19), p(8)], fill=WHITE, width=3)
        d.line([p(16), p(11)], fill=COP if k % 2 else GOLD, width=5)
    ring(d, cx, cy, 5, 2, GOLD)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=HOLE)
    return im


def prop_via():
    """A propeller seated in a via: the plated hole becomes the motor bell."""
    im, d = new()
    cx = cy = 24
    ring(d, cx, cy, 19, 6, GOLD)
    d.arc([cx - 19, cy - 19, cx + 19, cy + 19], 200, 300, fill=GOLD_HI, width=2)
    for a0 in (20, 140, 260):                                    # three blades
        a = math.radians(a0)
        tip = (cx + 22 * math.cos(a), cy + 22 * math.sin(a))
        side = math.radians(a0 + 90)
        w0 = 4
        d.polygon([(cx + w0 * math.cos(side), cy + w0 * math.sin(side)),
                   (tip[0] + 2 * math.cos(side), tip[1] + 2 * math.sin(side)),
                   tip, (cx - 1 * math.cos(side), cy - 1 * math.sin(side))], fill=WHITE)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=SHADE)
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=HOLE)
    return im


def quadchip():
    """A quad whose frame is a chip: the IC is the body, four pins become arms and motors."""
    im, d = new()
    d.rectangle([17, 17, 31, 31], fill=DARK, outline=WHITE)
    d.point((20, 20), fill=SHADE)
    for k in (20, 24, 28):
        for (x, y) in ((k, 15), (k, 33), (15, k), (33, k)):
            d.line([(x, y), (x + (0 if y in (15, 33) else 1), y + (1 if y in (15, 33) else 0))], fill=GOLD)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.line([(24 + sx * 7, 24 + sy * 7), (24 + sx * 15, 24 + sy * 15)], fill=WHITE, width=3)
        ring(d, 24 + sx * 16, 24 + sy * 16, 6, 1, GOLD)
        d.ellipse([24 + sx * 16 - 2, 24 + sy * 16 - 2, 24 + sx * 16 + 2, 24 + sy * 16 + 2], fill=WHITE)
    return im


def cloverleaf():
    """The cloverleaf antenna of analog FPV, its lobes drawn as trace loops."""
    im, d = new()
    cx, cy = 24, 20
    for a0 in (45, 135, 225, 315):
        a = math.radians(a0)
        ox, oy = cx + 9 * math.cos(a), cy + 9 * math.sin(a)
        ring(d, ox, oy, 7, 2, WHITE)
    pad(d, cx, cy, 3)
    d.line([(cx, cy + 4), (cx, 40)], fill=SHADE, width=3)       # coax down to the connector
    d.polygon([(cx - 5, 40), (cx + 5, 40), (cx + 6, 43), (cx + 5, 46), (cx - 5, 46), (cx - 6, 43)], fill=GOLD)
    return im


def goggles():
    """FPV goggles drawn as one routed trace, the lenses as pads, antennas on top."""
    im, d = new()
    trace(d, [(6, 16), (42, 16), (42, 34), (30, 34), (26, 28), (22, 28), (18, 34), (6, 34), (6, 16)], 2, WHITE, 3)
    for x in (16, 32):
        ring(d, x, 25, 5, 2, GOLD)
        d.point((x - 2, 23), fill=GOLD_HI)
    for x, top in ((14, 6), (34, 6)):                             # antennas
        trace(d, [(x, 16), (x, top + 3)], 2, SHADE)
        pad(d, x, top + 1, 2)
    trace(d, [(6, 25), (2, 25)], 2, SHADE)                       # strap stubs
    trace(d, [(42, 25), (46, 25)], 2, SHADE)
    return im


SKETCHES = [("1 COIL", coil), ("2 TW TRACE", monogram), ("3 SPOOL", spool), ("4 STATOR", stator),
            ("5 PROP VIA", prop_via), ("6 QUADCHIP", quadchip), ("7 CLOVERLEAF", cloverleaf), ("8 GOGGLES", goggles)]

if __name__ == "__main__":
    S, cols = 5, 4
    cell_w, cell_h = N * S + 40, N * S + 70
    rows = (len(SKETCHES) + cols - 1) // cols
    sheet = Image.new("RGB", (cell_w * cols + 20, cell_h * rows + 20), BG)
    for i, (name, fn) in enumerate(SKETCHES):
        im = fn()
        im.save(OUT / f"sketch-{i + 1}-1x.png")
        big = im.resize((N * S, N * S), Image.NEAREST)
        x, y = 20 + (i % cols) * cell_w, 20 + (i // cols) * cell_h
        sheet.paste(big, (x, y))
        for dx, dy in text_pixels(name, 3):
            sheet.putpixel((x + dx, y + N * S + 16 + dy), WHITE)
    sheet.save(OUT / "sketches-sheet.png")
    print("wrote", OUT)
