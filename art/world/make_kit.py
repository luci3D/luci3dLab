#!/usr/bin/env python3
"""The DIY kit's decoder board (open-dvr decoder v0.2) as a pixel render, built from
the real board: every pad, track, via, hole and silkscreen line comes from the KiCad
file (via kicad_extract.py -> data/decoder-v0.2.json); the parts are blocks sized like
their real packages.

    python3 art/world/kicad_extract.py <open-dvr>/decoder-board/kicad/open-dvr-decoder.kicad_pcb art/world/data/decoder-v0.2.json
    python3 art/world/make_kit.py       -> art/world/out/kit-v0.2.png
"""
import json
import math
from pathlib import Path

from PIL import Image

from citykit import (City, spline, BM, BM_D, TR_HI, ENIG_GOLD, GOLD_HIGHLIGHT, COPPER, COPPER_SHADOW,  # noqa: F401
                     SILKSCREEN_WHITE, SILKSCREEN_SHADE, IC_DARK, IC_BLACK, IC_GREY, SOLDER, SOLDER_SHADE,
                     SHADE, WIRE_YELLOW)

HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / "data" / "decoder-v0.2.json"))
S = 14                                     # plan pixels per mm
M = 5.0                                    # margin around the board, mm
X0, Y0, X1, Y1 = D["outline"]
W, H = round((X1 - X0 + 2 * M) * S), round((Y1 - Y0 + 2 * M) * S)
c = City(W, H, seed=3, height_scale=S, floor=-40)


def P(x, y):
    return ((x - X0 + M) * S, (y - Y0 + M) * S)


def rect_pts(cx, cy, w, h, ang):
    a = math.radians(-ang)
    out = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append(P(cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
    return out


# ---------------------------------------------------------------- the bare board
c.board([P(X0, Y0), P(X1, Y0), P(X1, Y1), P(X0, Y1)], 1.6 * S)
for x0, y0, x1, y1, w in D["tracks"]:
    c.traces.append(([P(x0, y0), P(x1, y1)], max(2, round(w * S))))
c.copper()                                                    # tracks show through the black mask
for x, y, size, drill in D["vias"]:                           # tented vias: bumps under the mask
    cx, cy = P(x, y)
    c.fill(c.disc_m(cx, cy, size * S / 2), TR_HI)
    c.fill(c.disc_m(cx + 0.5, cy + 0.5, drill * S / 2), BM_D)
for ln in D["silk_lines"]:                                    # silkscreen, then the pads clip it
    if len(ln) == 5:
        cx, cy = P(ln[0], ln[1])
        r = max(1.2, ln[4] * S)
        c.fill(c.disc_m(cx, cy, r), SILKSCREEN_WHITE)
    else:
        a, b = P(ln[0], ln[1]), P(ln[2], ln[3])
        c.fill(c.line_m([a, b], 2), SILKSCREEN_WHITE)
for t in D["silk_texts"]:
    cx, cy = P(t["x"], t["y"])
    c.text_c(t["text"], cx, cy - 5, SILKSCREEN_WHITE, 2)
for p in D["pads"]:
    if p["kind"] == "np_thru_hole":
        cx, cy = P(p["x"], p["y"])
        c.holes.append((cx, cy, p["drill"] * S / 2, 1.6 * S))
        continue
    if p["kind"] == "thru_hole":
        cx, cy = P(p["x"], p["y"])
        r = p["w"] * S / 2
        if p["shape"] == "rect":
            c.fill(c.poly_m(rect_pts(p["x"], p["y"], p["w"], p["h"], p["angle"])), ENIG_GOLD)
        else:
            c.fill(c.disc_m(cx, cy, r), ENIG_GOLD)
        c.fill(c.disc_m(cx, cy, r) & ~c.disc_m(cx - 2, cy - 2, r), COPPER)
        c.holes.append((cx, cy, p["drill"] * S / 2, 1.6 * S))
        continue
    pts = rect_pts(p["x"], p["y"], p["w"], p["h"], p["angle"])
    c.fill(c.poly_m(pts), ENIG_GOLD)
    top = min(q[1] for q in pts)
    c.fill(c.poly_m(pts) & c.mask(lambda d, t=top: d.rectangle([0, 0, W, t + 1], fill=255)), GOLD_HIGHLIGHT)

# ---------------------------------------------------------------- the parts
BODY = {   # footprint prefix: (length mm, width mm, height mm, top colour, kind)
    "C_0402": (1.0, 0.5, 0.5, COPPER_SHADOW, "chip"),
    "R_0402": (1.0, 0.5, 0.35, IC_DARK, "chip"),
    "C_0603": (1.6, 0.8, 0.8, COPPER_SHADOW, "chip"),
    "C_0805": (2.0, 1.25, 1.25, COPPER_SHADOW, "chip"),
    "L0603": (1.6, 0.8, 0.8, IC_DARK, "chip"),
    "F0805": (2.0, 1.25, 0.7, COPPER, "chip"),
    "SOT-23-5": (2.9, 1.6, 1.1, IC_DARK, "ic"),
    "SOT-23_": (2.9, 1.3, 1.0, IC_DARK, "ic"),
    "QFN-40": (5.0, 5.0, 0.85, IC_DARK, "qfn"),
    "CRYSTAL": (3.2, 2.5, 0.8, SOLDER, "can"),
    "X1-DFN1006": (1.0, 0.6, 0.4, IC_DARK, "ic"),
    "SOD-123FL": (2.8, 1.8, 1.0, IC_DARK, "diode"),
    "IND-SMD": (2.0, 1.6, 1.0, IC_GREY, "ic"),
    "MIC-SMD": (4.0, 3.0, 1.1, SOLDER, "can"),
}


def block(x0, y0, x1, y1, h, top, side=None, z0=0.0):
    return c.box(x0, y0, x1 - x0, y1 - y0, h, top, side or SHADE.get(top, IC_BLACK), z0=z0)


for part in D["parts"]:
    if part["side"] != "F.Cu":
        continue
    fp, ref = part["fp"], part["ref"]
    spec = next((v for k, v in BODY.items() if fp.startswith(k)), None)
    swap = round(part["rot"]) % 180 == 90
    cx, cy = P(part["x"], part["y"])
    if spec:
        L, Wd, h, top, kind = spec
        w, d = (Wd, L) if swap else (L, Wd)
        x, y = cx - w * S / 2, cy - d * S / 2
        if kind == "chip":
            c.chip(x, y, w * S, d * S, top, h)
        elif kind == "can":                                    # metal lid
            block(x, y, x + w * S, y + d * S, h, top, SOLDER_SHADE)
            c.rect(x, y, w * S, 2, SILKSCREEN_WHITE)
            if fp.startswith("MIC"):
                c.text_c("MIC", cx, cy - 5, SOLDER_SHADE, 2)
        else:
            block(x, y, x + w * S, y + d * S, h, top, IC_BLACK)
            c.rect(x, y, w * S, 2, IC_GREY)
            if kind == "qfn":
                c.fill(c.disc_m(x + 8, y + 8, 3), IC_GREY)
                c.text_c("TP9950", cx, cy - 5, IC_GREY, 2)
            if kind == "diode":                                 # cathode band
                band = (x, y, 6, d * S) if not swap else (x, y, w * S, 6)
                c.rect(*band, SILKSCREEN_SHADE)
            if kind == "ic" and fp.startswith("SOT"):
                c.fill(c.disc_m(x + 5, y + 5, 2), IC_GREY)
    elif fp.startswith("FPC"):                                  # camera FPC connector: cream base, black flip lock
        bx0, by0, bx1, by1 = part["courtyard"]
        (x0, y0), (x1, y1) = P(bx0 + 0.8, by0 + 1.2), P(bx1 - 0.8, by1 - 1.6)
        z = block(x0, y0, x1, y1, 1.0, SILKSCREEN_WHITE, SILKSCREEN_SHADE)
        c.box(x0 + 6, y0 + 4, x1 - x0 - 12, (y1 - y0) * 0.55, 0.5, IC_BLACK, IC_BLACK, z0=z)
    elif fp.startswith("JST_SH"):                               # J2: 3-pin SH1.0, opening toward the board edge
        bx0, by0, bx1, by1 = part["courtyard"]
        (x0, y0), (x1, y1) = P(bx0 + 0.3, by0 + 1.3), P(bx1 - 1.6, by1 - 1.3)
        block(x0, y0, x1, y1, 2.9, SILKSCREEN_WHITE, SILKSCREEN_SHADE)
        for k in range(3):
            c.rect(x0 + 6, y0 + (y1 - y0) * (k + 1) / 4 - 3, (x1 - x0) * 0.5, 6, SILKSCREEN_SHADE)

# ---------------------------------------------------------------- render
out = HERE / "out"
out.mkdir(exist_ok=True)
cxm, cym = P((X0 + X1) / 2, (Y0 + Y1) / 2)
img = c.render(out_size=(480, 400), target=(cxm, cym + 6, 0), pitch=56, dist=3200, focal=2350, screen_cy=0.49,
               fog=False, plan_scale=2)
img.resize((480 * 2, 400 * 2), Image.NEAREST).save(out / "kit-v0.2.png")
c.plan_image().save(out / "kit-v0.2-plan.png")
print("wrote", out / "kit-v0.2.png")
