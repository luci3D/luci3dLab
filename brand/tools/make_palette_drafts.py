"""Draft palettes from the reference screenshots: write brand/palette/drafts/*.gpl and a swatch sheet.

Try one: copy a draft over brand/palette/luci3d.gpl (names match, plus new fog/neon/ember/ultraviolet
colours) and rerun the art scripts. Every colour stays unique so the SHADE lookups keep working.
"""
from pathlib import Path
from PIL import Image, ImageDraw

def hx(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16) for i in (0,2,4))

# Shared accents (bright green, purple, orange, plus the supporting ramps).
# Each ramp is dark -> light; shadows lean blue/violet, highlights lean yellow/mint.
ACCENTS = [
 ("Neon green", [("mask deep","#06241a"),("mask","#0b3d2b"),("trace","#11633f"),
                 ("trace highlight","#1d9455"),("neon green","#3ef07c"),("neon green pale","#b8ffb0")]),
 ("Mint / teal", [("signal teal deep","#0a6f6a"),("signal teal","#10a48f"),("glow teal","#4ef2c4")]),
 ("Ultraviolet", [("dusk purple","#33204a"),("graffiti purple","#6a2a8e"),("smoke violet","#9a3fd0"),
                  ("ultraviolet","#c070ff"),("violet pale","#e7c2ff")]),
 ("Crimson / magenta", [("oxide red","#4a1026"),("burn red","#8a1838"),("logo red","#e8344a"),("signal pink","#ff3f8e")]),
 ("Ember orange", [("ember deep","#3a1408"),("copper shadow","#6a2c12"),("copper","#b8561c"),
                   ("neon orange","#ff7b1c"),("enig gold","#ffb23a"),("gold highlight","#ffe28c")]),
 ("Wires / flux", [("wire blue deep","#1c2f86"),("wire blue","#3466e6"),("wire yellow","#f6d33a"),("flux","#b3a23c")]),
 ("FR4 edge", [("fr4 shade","#4a4a2e"),("fr4 edge","#8f8a56")]),
 ("Chips (violet slate)", [("ic black","#15121f"),("ic dark","#241f36"),("ic grey","#3a3352")]),
 ("Silkscreen / solder", [("solder shade","#64748a"),("solder","#b4c4cf"),("silkscreen shade","#93b8ad"),("silkscreen white","#e4f7ec")]),
 ("Skin", [("skin deep shade","#522a20"),("skin deep","#82482f"),("skin shade","#b06a4e"),("skin","#e4a882")]),
]

VARIANTS = {
 "fogbound": ("Fogbound: teal fog (from image 3)", [
   ("Void + fog", [("void deep","#06090f"),("void","#0b1c24"),("void mid","#102c34"),("fog deep","#123a40"),
                   ("fog","#155251"),("fog mid","#1b6a63"),("fog light","#2b8a78"),("fog haze","#5aae94"),("mist","#a8d6c4")]),
   ("Black mask (teal-black)", [("black mask deep","#091013"),("black mask","#0f181c"),("black trace","#162427"),("black trace highlight","#1f3936")]),
 ]),
 "nightbloom": ("Nightbloom: indigo fog (from images 1, 4, 5)", [
   ("Void + fog", [("void deep","#08060f"),("void","#120f24"),("void mid","#1a1834"),("fog deep","#211f4a"),
                   ("fog","#2a2f66"),("fog mid","#36448a"),("fog light","#4a5fa6"),("fog haze","#7d8fc4"),("mist","#c3cbe6")]),
   ("Black mask (violet-black)", [("black mask deep","#0b0913"),("black mask","#12101c"),("black trace","#1c192b"),("black trace highlight","#2b2641")]),
 ]),
}

def ramps(v): return VARIANTS[v][1] + ACCENTS

def write_gpl(v, path):
    title, _ = VARIANTS[v]
    lines = ["GIMP Palette", f"Name: luci3D {v}", "Columns: 9", "#",
             f"# {title}.",
             "# Draft from reference screenshots. Ramps run dark to light; shadows lean blue/violet,",
             "# highlights lean yellow/mint. Scripts read colours by the names on the right."]
    seen = {}
    for group, cols in ramps(v):
        lines.append(f"# -- {group}")
        for name, h in cols:
            rgb = hx(h)
            assert rgb not in seen, (name, seen.get(rgb))  # SHADE lookups need unique colours
            seen[rgb] = name
            lines.append(f"{rgb[0]:3d} {rgb[1]:3d} {rgb[2]:3d}\t{name}")
    open(path, "w").write("\n".join(lines) + "\n")
    return len(seen)

def sheet(path):
    S, LW, PAD = 40, 190, 8
    font_h = 14
    vs = list(VARIANTS)
    ngroups = max(len(ramps(v)) for v in vs)
    colw = LW + 9*S + 30
    W, H = colw*len(vs) + PAD, 40 + ngroups*(S+font_h+6) + PAD
    im = Image.new("RGB", (W, H), (10,10,14)); d = ImageDraw.Draw(im)
    for vi, v in enumerate(vs):
        x0 = PAD + vi*colw
        d.text((x0, 10), VARIANTS[v][0], fill=(230,230,230))
        y = 40
        for group, cols in ramps(v):
            d.text((x0, y), group, fill=(150,150,160))
            for k, (name, h) in enumerate(cols):
                d.rectangle([x0+k*S, y+font_h, x0+k*S+S-2, y+font_h+S-2], fill=hx(h))
            y += S + font_h + 6
    im.save(path)

OUT = Path(__file__).resolve().parent.parent / "palette" / "drafts"

if __name__ == "__main__":
    for v in VARIANTS:
        print(v, write_gpl(v, OUT / f"{v}.gpl"), "colours")
    sheet(OUT / "preview" / "palettes.png")
