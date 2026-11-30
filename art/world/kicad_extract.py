#!/usr/bin/env python3
"""Pull what a pixel render needs out of a KiCad board file, into JSON.

    python3 art/world/kicad_extract.py path/to/board.kicad_pcb art/world/data/decoder-v0.2.json

Keeps the top side only: the board outline, F.Cu tracks, vias, every pad that shows on
the top (with its absolute position, size and angle), each footprint's place and courtyard,
and the F.SilkS lines and texts. Coordinates in mm, y down, as in KiCad.
"""
import json
import math
import re
import sys


def parse(text):
    """A small s-expression reader: lists, bare atoms and quoted strings."""
    tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')
    stack, cur = [], []
    for m in tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, stack.pop()
            cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0]


def find(node, key):
    return [n for n in node if isinstance(n, list) and n and n[0] == key]


def one(node, key):
    f = find(node, key)
    return f[0] if f else None


def num(xs):
    return [float(x) for x in xs]


def rot(x, y, deg):
    a = math.radians(-deg)                 # KiCad angles turn counter-clockwise on screen (y down)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def layers_of(node):
    ls = one(node, "layers") or one(node, "layer")
    return ls[1:] if ls else []


def main(pcb, out):
    b = parse(open(pcb, encoding="utf-8").read())
    xs, ys = [], []
    for g in find(b, "gr_line") + find(b, "gr_rect"):
        if "Edge.Cuts" in layers_of(g):
            for k in ("start", "end"):
                x, y = num(one(g, k)[1:3])
                xs.append(x)
                ys.append(y)
    data = {"outline": [min(xs), min(ys), max(xs), max(ys)], "tracks": [], "vias": [], "pads": [],
            "parts": [], "silk_lines": [], "silk_texts": []}
    for s in find(b, "segment"):
        if "F.Cu" in layers_of(s):
            data["tracks"].append(num(one(s, "start")[1:3]) + num(one(s, "end")[1:3]) + [float(one(s, "width")[1])])
    for v in find(b, "via"):
        data["vias"].append(num(one(v, "at")[1:3]) + [float(one(v, "size")[1]), float(one(v, "drill")[1])])
    for g in find(b, "gr_text"):
        if "F.SilkS" in layers_of(g):
            at = num(one(g, "at")[1:])
            size = float(one(one(one(g, "effects"), "font"), "size")[1])
            data["silk_texts"].append(dict(text=g[1], x=at[0], y=at[1], size=size, ref=""))
    for g in find(b, "gr_line"):
        if "F.SilkS" in layers_of(g):
            data["silk_lines"].append(num(one(g, "start")[1:3]) + num(one(g, "end")[1:3]))
    for fp in find(b, "footprint"):
        side = one(fp, "layer")[1]
        at = num(one(fp, "at")[1:])
        X, Y, R = at[0], at[1], at[2] if len(at) > 2 else 0.0
        props = {p[1]: p[2] for p in find(fp, "property")}
        ref = props.get("Reference", "")

        def absolute(x, y):
            dx, dy = rot(x, y, R)
            return X + dx, Y + dy

        crt = []
        for g in find(fp, "fp_line") + find(fp, "fp_rect"):
            ls = layers_of(g)
            if ("F.CrtYd" in ls and side == "F.Cu") or ("B.CrtYd" in ls and side == "B.Cu"):
                for k in ("start", "end"):
                    crt.append(absolute(*num(one(g, k)[1:3])))
            if "F.SilkS" in ls and side == "F.Cu" and g[0] == "fp_line":
                data["silk_lines"].append(list(absolute(*num(one(g, "start")[1:3]))) + list(absolute(*num(one(g, "end")[1:3]))))
        for g in find(fp, "fp_circle"):
            if "F.SilkS" in layers_of(g) and side == "F.Cu":
                cx, cy = absolute(*num(one(g, "center")[1:3]))
                ex, ey = absolute(*num(one(g, "end")[1:3]))
                data["silk_lines"].append([cx, cy, cx, cy, math.hypot(ex - cx, ey - cy)])   # a dot / ring
        bbox = [min(p[0] for p in crt), min(p[1] for p in crt), max(p[0] for p in crt), max(p[1] for p in crt)] if crt else None
        data["parts"].append(dict(ref=ref, fp=one(fp, "footprint") and "" or fp[1].split(":")[-1], value=props.get("Value", ""),
                                  x=X, y=Y, rot=R, side=side, courtyard=bbox))
        for p in find(fp, "pad"):
            ls = layers_of(p)
            if side != "F.Cu" and not any(l in ("*.Cu", "F.Cu") for l in ls):
                continue
            if not any(l in ("*.Cu", "F.Cu", "*.Mask", "F.Mask") for l in ls):
                continue
            pat = num(one(p, "at")[1:])
            px, py = absolute(pat[0], pat[1])
            size = num(one(p, "size")[1:3])
            drill = one(p, "drill")
            data["pads"].append(dict(ref=ref, num=p[1], kind=p[2], shape=p[3], x=px, y=py, w=size[0], h=size[1],
                                     angle=pat[2] if len(pat) > 2 else R, drill=float(drill[1]) if drill and len(drill) > 1 and drill[1] != "oval" else 0.0))
        for t in find(fp, "fp_text") + [q for q in find(fp, "property") if q[1] == "Reference"]:
            if "F.SilkS" not in layers_of(t) or side != "F.Cu" or one(t, "hide") or "hide" in t:
                continue
            tat = num(one(t, "at")[1:3])
            tx, ty = absolute(*tat)
            size = float(one(one(one(t, "effects"), "font"), "size")[1])
            text = t[2] if t[0] == "property" else t[2]
            data["silk_texts"].append(dict(text=text, x=tx, y=ty, size=size, ref=ref))
    json.dump(data, open(out, "w"), indent=0)
    print("%d tracks, %d vias, %d pads, %d parts, %d silk lines, %d silk texts" % (
        len(data["tracks"]), len(data["vias"]), len(data["pads"]), len(data["parts"]),
        len(data["silk_lines"]), len(data["silk_texts"])))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
