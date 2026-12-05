"""Palette-locked fog for the art scripts.

Fog never blends colours freely: every fogged pixel is still a palette colour.
Each colour has a fixed fogged version per fog level (TABLE), like the SHADE
table has a fixed shadow:

  - The void/fog ramp (void deep ... mist) just climbs its own ramp, so dark
    floor patterns and their shadows keep their order as they sink into fog.
  - Every other colour mixes with the fog tone (in OKLab) and then snaps to
    whichever is nearest: itself or a fog ramp colour. So a part keeps its own
    colour in light fog and turns into a fog-coloured silhouette in thick fog,
    never passing through muddy in-between colours. Glowing colours (GLOW) get
    half the fog: lights pierce it.

A scene computes a fog amount per pixel (0 = clear, 1 = deepest fog), from
camera distance (plane_depth + depth_amount for the board cities, room_amount
for the one-point rooms), and calls apply() once the far layers are painted. Between levels an ordered
(Bayer) dither makes the bands step the way pixel art does, not a smooth blur.

    import fog
    fog.apply(arr, amount, mask)          # arr: HxWx3 uint8, amount: HxW float
"""
import numpy as np
from PIL import Image

import palette

P = palette.load()
RAMP = [P[n] for n in ("void deep", "void", "void mid", "fog deep", "fog", "fog mid", "fog light")]   # mist/haze stay for highlights
TONE = P["fog mid"]          # the colour things fade towards
LEVELS = 6                   # fog levels above clear
MAX_MIX = 0.78               # how much of the tone the deepest level mixes in
GLOW = {P[n] for n in ("glow teal", "neon green", "neon green pale", "neon orange", "gold highlight", "signal pink",
                       "ultraviolet", "violet pale", "logo red", "wire yellow", "mist")}

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def _oklab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(c @ m1.T) @ m2.T


def _pack(c):
    return (int(c[0]) << 16) | (int(c[1]) << 8) | int(c[2])


def _build():
    cols = list(dict.fromkeys(P.values()))
    lab = _oklab(cols)
    tone = _oklab([TONE])[0]
    ramp_lab = _oklab(RAMP)
    table = {}
    for i, c in enumerate(cols):
        row = [c]
        for k in range(1, LEVELS + 1):
            if c in RAMP:
                row.append(RAMP[min(RAMP.index(c) + k, len(RAMP) - 1)])
                continue
            w = MAX_MIX * k / LEVELS * (0.5 if c in GLOW else 1.0)
            tgt = lab[i] * (1 - w) + tone * w
            cand = np.vstack([lab[i:i + 1], ramp_lab])
            j = int(np.argmin(((cand - tgt) ** 2).sum(1)))
            row.append(c if j == 0 else RAMP[j - 1])
        table[_pack(c)] = row
    return table


TABLE = _build()


def levels(amount, dither=True):
    """Fog amount (0..1 per pixel) to an integer level 0..LEVELS, Bayer-dithered between levels."""
    h, w = amount.shape
    t = np.clip(amount, 0, 1) * LEVELS
    if dither:
        yy, xx = np.mgrid[0:h, 0:w]
        return np.clip(np.floor(t + BAYER[yy % 4, xx % 4]), 0, LEVELS).astype(int)
    return np.clip(np.round(t), 0, LEVELS).astype(int)


def apply(arr, amount, mask=None, dither=True):
    """Fog arr (HxWx3 uint8, palette colours) in place. amount: HxW floats; mask limits where."""
    lv = levels(amount, dither)
    m = lv > 0 if mask is None else (lv > 0) & mask
    if not m.any():
        return arr
    sub = arr[m].astype(np.int64)
    packed = (sub[:, 0] << 16) | (sub[:, 1] << 8) | sub[:, 2]
    lvm = lv[m]
    out = sub.copy()
    for key in np.unique(packed):
        row = TABLE.get(int(key))
        if row is None:                     # not a palette colour: leave it
            continue
        sel = packed == key
        out[sel] = np.array(row)[lvm[sel]]
    arr[m] = out.astype(np.uint8)
    return arr


def noise(h, w, cell=64, seed=1, octaves=2):
    """Smooth value noise in 0..1, for fog banks that drift instead of flat bands."""
    rng = np.random.default_rng(seed)
    acc, amp, tot = np.zeros((h, w)), 1.0, 0.0
    for o in range(octaves):
        c = max(4, cell >> o)
        g = rng.random((h // c + 3, w // c + 3))
        img = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // c + 3) * c, (h // c + 3) * c), Image.BICUBIC)
        acc += np.asarray(img, float)[c:c + h, c:c + w] / 255.0 * amp
        tot += amp
        amp *= 0.5
    return acc / tot


def plane_depth(shape, cam, rv, uv, fv, focal, centre, z):
    """Camera depth of the plane at height z, per screen pixel (inf where the ray misses it).

    Matches the scenes' projection: screen = centre + focal * (d.rv, -d.uv) / d.fv."""
    h, w = shape
    vv, uu = np.mgrid[0:h, 0:w].astype(float)
    a = (uu - centre[0]) / focal
    b = (centre[1] - vv) / focal
    dz = fv[2] + a * rv[2] + b * uv[2]          # ray direction with d.fv = 1
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (z - cam[2]) / dz
    return np.where((dz < 0) & (t > 0), t, np.inf)


def depth_amount(depth, lo, hi, near=None, far=None, gamma=1.0, banks=0.0, seed=1, cell=96):
    """Fog amount from camera depth: lo at `near`, hi at `far` (default: the nearest and farthest
    finite depths on screen); inf depth gets hi. `banks` adds drifting noise of that strength."""
    fin = np.isfinite(depth)
    near = depth[fin].min() if near is None else near
    far = depth[fin].max() if far is None else far
    t = np.where(fin, np.clip((np.where(fin, depth, far) - near) / max(far - near, 1e-6), 0, 1), 1.0) ** gamma
    amt = lo + (hi - lo) * t
    if banks:
        amt = amt + (noise(*depth.shape, cell=cell, seed=seed) - 0.5) * 2 * banks
    return amt


def room_amount(shape, vp, back_wall, lo, hi, gamma=1.0, banks=0.0, seed=1, cell=40):
    """Fog amount in a one-point-perspective room: hi on the back wall, falling to lo at the
    screen edges. vp: vanishing point; back_wall: its rectangle (x0, y0, x1, y1) on screen."""
    h, w = shape
    vv, uu = np.mgrid[0:h, 0:w].astype(float)
    x0, y0, x1, y1 = back_wall
    sx = np.where(uu >= vp[0], (uu - vp[0]) / max(x1 - vp[0], 1), (vp[0] - uu) / max(vp[0] - x0, 1))
    sy = np.where(vv >= vp[1], (vv - vp[1]) / max(y1 - vp[1], 1), (vp[1] - vv) / max(vp[1] - y0, 1))
    s = np.maximum(np.maximum(sx, sy), 1.0)          # 1 on the back wall, larger towards the camera
    inv = 1.0 / s                                    # proportional to depth into the room
    lo_inv = inv.min()
    t = ((inv - lo_inv) / max(1.0 - lo_inv, 1e-6)) ** gamma
    amt = lo + (hi - lo) * t
    if banks:
        amt = amt + (noise(h, w, cell=cell, seed=seed) - 0.5) * 2 * banks
    return amt


def sheet(path):
    """Every palette colour and its fog levels, for checking the table."""
    rows = list(TABLE.values())
    s = 16
    im = Image.new("RGB", ((LEVELS + 1) * s, len(rows) * s))
    a = np.array(im)
    for r, row in enumerate(rows):
        for k, c in enumerate(row):
            a[r * s:(r + 1) * s, k * s:(k + 1) * s] = c
    Image.fromarray(a).save(path)


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1] if len(sys.argv) > 1 else "fog-table.png")
