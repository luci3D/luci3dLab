# Palette drafts

Candidates for a richer, foggier palette, pulled from reference screenshots (dark PCB world, glowing fog, bright green / purple / orange details). **Fogbound was picked and is now `luci3d.gpl`.** These files are kept for reference; edit `luci3d.gpl` directly from now on.

| Draft | Fog | Notes |
|---|---|---|
| `fogbound.gpl` | Teal-green | Closest to the green-fog reference. Boards are teal-black. |
| `nightbloom.gpl` | Indigo-violet | Same accents, cooler night fog. Boards are violet-black. |

Both keep every name from `luci3d.gpl` (retuned) and add 12 colours: `fog deep`, `fog`, `fog mid`, `fog light`, `fog haze`, `mist`, `neon green`, `neon green pale`, `ultraviolet`, `violet pale`, `ember deep`, `neon orange`. 54 colours, organised as ramps that run dark to light; shadows lean blue/violet, highlights lean yellow/mint.

Edit the colours in `brand/tools/make_palette_drafts.py` and run it to rewrite the drafts and `preview/palettes.png`.

To try one: copy it over `brand/palette/luci3d.gpl` and rerun the art scripts. The art scripts don't use the fog ramp yet; `preview/compare-stack.png` shows it applied to the floor of the Stack as a mock-up.
