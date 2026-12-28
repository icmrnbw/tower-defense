"""Builds tower art: towers/<id>.py -> game/art/towers/<id>/<state>.png + .json + icon_<state>.png.

A tower module has  STATES = {"1": fn, "2": fn, "3": fn, "4a": fn, "5a": fn, "4b": fn, "5b": fn}.
Each fn returns  {"layers": [layer(...), ...], "muzzles": [(x, y), ...]}  (see docs/comic-style.md).

Usage: python3 build_towers.py [id ...]          build
       python3 build_towers.py --sheet OUT.png id  build and make a review sheet
"""
import importlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw

import ink
from ink import GAME_ART

K = 2.5                          # atlas pixels per game unit
BOX = (-90, -130, 180, 180)      # drawing area around the pad centre
ORDER = ["1", "2", "3", "4a", "5a", "4b", "5b"]
IDS = ["bolt", "cannon", "frost", "tesla", "railgun", "inferno", "skyhunter", "venom", "amplifier", "prism", "silo"]


def layer(name, svg, z=0, pivot=(0, 0), parent=None, box=None, **anim):
    """One moving piece. Draw it in place, in rest pose; pivot is its joint / rotation centre.

    anim keywords (all optional, combine freely):
      aim=True          turn toward the target (draw it pointing RIGHT); recoil=px kicks it back on firing
      spin=rad_per_s    constant rotation; spin_fire=x multiplies the speed just after a shot
      bob=px, bob_speed=rad_per_s, bob_phase=rad     floating up and down
      sway=rad, sway_speed=, sway_phase=             rocking around the pivot (banners, vines, chains)
      pulse=0.05, pulse_speed=                       breathing scale
      glow=0.4, glow_speed=                          alpha drops to 0.4 and back; full on firing
      orbit=(rx, ry), orbit_speed=, orbit_phase=     circle around the pivot; far half is drawn behind
      fire_move=(dx, dy), fire_scale=1.15            jolt on firing, eases back
      reload=(dx, dy)   hidden at the shot, slides in from this offset while the tower reloads
    """
    return {"name": name, "svg": svg, "z": z, "pivot": list(pivot), "parent": parent, "box": box, "anim": anim}


def build(tid, sheet=False):
    mod = importlib.import_module(f"towers.{tid}")
    out = os.path.join(GAME_ART, "towers", tid)
    os.makedirs(out, exist_ok=True)
    items, index = [], []
    specs = {}
    for st in ORDER:
        spec = mod.STATES[st]()
        spec["layers"].sort(key=lambda l: l["z"])
        specs[st] = spec
        for l in spec["layers"]:
            items.append((l["svg"], l["box"] or BOX))
            index.append((st, l))
    images = ink.render_many(items, K)
    composites = {}
    by_state = {st: [] for st in ORDER}
    for (st, l), im in zip(index, images):
        by_state[st].append((l, im))
    for st in ORDER:
        crops, meta = [], []
        comp = Image.new("RGBA", (int(BOX[2] * K), int(BOX[3] * K)), (0, 0, 0, 0))
        for l, im in by_state[st]:
            box = l["box"] or BOX
            crop, bb = ink.trim(im)
            if crop is None:
                raise RuntimeError(f"{tid} {st}: layer {l['name']} is empty or outside its box")
            if bb[0] <= 1 or bb[1] <= 1 or bb[2] >= im.width - 1 or bb[3] >= im.height - 1:
                print(f"WARNING {tid} {st}: layer {l['name']} touches the edge of its box and may be cut off")
            crops.append(crop)
            meta.append({"name": l["name"], "parent": l["parent"], "pivot": [round(v, 2) for v in l["pivot"]],
                         "origin": [round(box[0] + bb[0] / K, 2), round(box[1] + bb[1] / K, 2)],
                         "size": [round(crop.width / K, 2), round(crop.height / K, 2)], "anim": l["anim"]})
            comp.alpha_composite(crop, (max(0, int((box[0] - BOX[0]) * K) + bb[0]), max(0, int((box[1] - BOX[1]) * K) + bb[1])))
        atlas, pos = ink.pack(crops)
        for m, c, p in zip(meta, crops, pos):
            m["rect"] = [p[0], p[1], c.width, c.height]
        atlas.save(os.path.join(out, st + ".png"), optimize=True)
        info = {k: v for k, v in specs[st].items() if k != "layers"}
        info["layers"] = meta
        bb = comp.getbbox()
        info["top"] = round(BOX[1] + bb[1] / K, 1)
        with open(os.path.join(out, st + ".json"), "w") as f:
            json.dump(info, f, separators=(",", ":"))
        composites[st] = comp
        side = max(bb[2] - bb[0], bb[3] - bb[1])
        icon = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        icon.alpha_composite(comp.crop(bb), ((side - bb[2] + bb[0]) // 2, side - bb[3] + bb[1]))
        icon.resize((144, 144), Image.LANCZOS).save(os.path.join(out, f"icon_{st}.png"), optimize=True)
    print("built", tid)
    return composites


def sheet(tid, path):
    """Review sheet: every state big, then at real game size on a real battlefield."""
    comps = build(tid)
    view = [int(v * K) for v in (-78 - BOX[0], -112 - BOX[1], 78 - BOX[0], 44 - BOX[1])]
    cw = ch = 390
    bg_path = os.path.join(GAME_ART, "maps", "level_07.webp")
    big = Image.new("RGBA", (cw * 4, ch * 2 + 230), (92, 88, 78, 255))
    d = ImageDraw.Draw(big)
    for i, st in enumerate(ORDER):
        x, y = (i % 4) * cw, (i // 4) * ch
        big.alpha_composite(comps[st].crop(view), (x, y))
        d.text((x + 8, y + 6), f"{tid} {st}", fill="white")
    if os.path.exists(bg_path):  # a stretch of road with pads, shown at 1080p phone scale (1.5 px per unit)
        bg = Image.open(bg_path).convert("RGBA").crop((900, 380, 900 + cw * 4, 610))
        for i, st in enumerate(ORDER):
            im = comps[st].resize((int(BOX[2] * 1.5), int(BOX[3] * 1.5)), Image.LANCZOS)
            bg.alpha_composite(im, (min(i * 190, cw * 4 - im.width), max(0, 230 - im.height)))
        big.paste(bg, (0, ch * 2))
    big.convert("RGB").save(path)
    print("sheet", path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--sheet":
        sheet(args[2], args[1])
    else:
        for t in args or IDS:
            build(t)
