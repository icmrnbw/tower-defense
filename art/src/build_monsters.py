"""Builds rigged monsters: monsters/<id>.py -> game/art/monsters/<id>.png + .json (atlas + rig).

A monster module has  def monster() -> dict(id, style, height, r, fit, motion, parts, ...)
Draw it in side view facing RIGHT, feet at (0, 0), up is negative y, in free units: `height` is
its height in those units. On screen it is r * fit game pixels tall (r = radius in enemies.json).
See docs/comic-style.md for parts and animations.

Usage: python3 build_monsters.py [id ...]
       python3 build_monsters.py --sheet OUT.png id [id ...]   build + review sheet with walk frames
"""
import importlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw

import ink
from ink import GAME_ART

OUT = os.path.join(GAME_ART, "monsters")
IDS = ["goblin", "warg", "imp", "orc", "bat", "hobgoblin", "shaman", "wagon", "troll", "wraith", "wyvern", "worm", "ogre",
       "beetle", "thornback", "sandwyrm", "pharaoh", "frost_wraith", "ice_golem", "clockwork", "dragon", "void_hound", "lich"]
BOSSES = IDS[13:]


def part(name, svg, pivot, z, parent=None, **anim):
    """One bone. Drawn in place in rest pose; pivot is its joint. One animation, by keyword:

      swing=amp, phase=0, base=0, freq=1   rotate with the walk (radians). Legs: phase 0 and pi. Bodies: freq=2
      knee=amp, phase=0                    lower leg: bends only while that leg swings forward (same phase as its thigh)
      flap=amp, phase=0, base=0            wing beat (speed: motion flap_speed)
      bob=amp, phase=0, freq=2             up and down with the walk
      spin=rate                            wheel, turns with the walk
      drift=amp, speed=2, phase=0, base=0  slow idle sway: tails, cloaks, jaws, tentacles, chains
      orbit=(rx, ry), speed=2, phase=0     circles its pivot
      glow=min_alpha, speed=3              flickering light
      cast=angle                           (extra, with any of the above) angle while using an ability
    """
    a = {}
    extra = dict(anim)
    if "cast" in extra:
        a["cast"] = extra.pop("cast")
    for t in ("swing", "knee", "flap", "bob", "spin", "drift", "orbit", "glow"):
        if t in extra:
            v = extra.pop(t)
            a.update({"type": t, "phase": 0.0, "base": 0.0})
            a["rate" if t == "spin" else "amp"] = v
            if t in ("swing", "bob"):
                a["freq"] = 1.0 if t == "swing" else 2.0
            break
    a.update(extra)
    return {"name": name, "svg": svg, "pivot": list(pivot), "z": z, "parent": parent, "anim": a}


def shadow(width, height=None):
    h = height or width * 0.28
    svg = (f'<ellipse cx="0" cy="0" rx="{width / 2}" ry="{h / 2}" fill="{ink.INK}" opacity="0.62"/>')
    return {"name": "shadow", "svg": svg, "pivot": [0, 0], "z": -100, "parent": None, "anim": {}}


def build(mid):
    m = importlib.import_module(f"monsters.{mid}").monster()
    h = m["height"]
    px = m.get("px_h") or max(110, 3.0 * m["r"] * m["fit"])   # atlas pixel height
    k = px / h
    span = m.get("canvas", (h * 3.0, h * 2.0))
    box = (-span[0] / 2 + m.get("canvas_dx", 0), -span[1] + h * 0.35, span[0], span[1])
    # wobble and line grain are in units, so scale them to stay the same size on screen
    per = h / (m["r"] * m["fit"])
    images = ink.render_many([(p["svg"], box) for p in m["parts"]], k, wobble=0.35 * per, seed=sum(map(ord, mid)))
    crops, metas = [], []
    for p, im in zip(m["parts"], images):
        crop, bb = ink.trim(im)
        if crop is None:
            raise RuntimeError(f"{mid}: part {p['name']} is empty or outside the canvas")
        if bb[0] <= 1 or bb[1] <= 1 or bb[2] >= im.width - 1 or bb[3] >= im.height - 1:
            print(f"WARNING {mid}: part {p['name']} touches the canvas edge; set canvas=(w, h)")
        sil = Image.new("RGBA", crop.size, (255, 255, 255, 0))
        sil.putalpha(crop.getchannel("A"))
        crops += [crop, sil]
        metas.append({"name": p["name"], "parent": p["parent"], "z": p["z"], "anim": p["anim"], "pivot": [round(v, 2) for v in p["pivot"]],
                      "origin": [round(box[0] + bb[0] / k, 2), round(box[1] + bb[1] / k, 2)],
                      "size": [round(crop.width / k, 2), round(crop.height / k, 2)]})
    atlas, pos = ink.pack(crops)
    for i, q in enumerate(metas):
        c, s = crops[2 * i], crops[2 * i + 1]
        q["rect"] = [*pos[2 * i], c.width, c.height]
        q["sil"] = [*pos[2 * i + 1], s.width, s.height]
    metas.sort(key=lambda q: q["z"])
    os.makedirs(OUT, exist_ok=True)
    atlas.save(os.path.join(OUT, mid + ".png"), optimize=True)
    meta = {a: m[a] for a in ("style", "height", "fit", "motion") if a in m}
    meta.update(m.get("extra", {}))
    meta["parts"] = metas
    with open(os.path.join(OUT, mid + ".json"), "w") as f:
        json.dump(meta, f, separators=(",", ":"))
    if mid in BOSSES:
        portrait(m, mid)
    print("built", mid)
    return m


def portrait(m, mid):
    """Big still of a boss for its comic entrance panel."""
    parts = [p for p in sorted(m["parts"], key=lambda q: q["z"]) if p["name"] != "shadow"]
    h = m["height"]
    if m["style"] == "worm":
        sp, n = m["extra"]["spacing"], m["extra"]["segments"]
        svg = ""
        for p in parts:
            if p["name"] == "tail":
                svg += ink.group(p["svg"], dx=-sp * (n + 1))
        seg = "".join(p["svg"] for p in parts if p["name"] == "seg")
        for i in range(n, 0, -1):
            svg += ink.group(seg, dx=-sp * i, dy=-abs(math.sin(i * 0.9)) * m["extra"].get("wave", 6))
        svg += "".join(p["svg"] for p in parts if p["name"] not in ("seg", "tail"))
        box = (-h * 3.2, -h * 1.6, h * 4.6, h * 2.0)
    else:
        svg = "".join(p["svg"] for p in parts)
        box = (-h * 1.1, -h * 1.45, h * 2.2, h * 1.6)
    im = ink.render_many([(svg, box)], 640 / box[2], wobble=0.35 * h / (m["r"] * m["fit"]))[0]
    crop, _ = ink.trim(im)
    d = os.path.join(GAME_ART, "portraits")
    os.makedirs(d, exist_ok=True)
    crop.save(os.path.join(d, mid + ".png"), optimize=True)


# ---------------------------------------------------------------- preview (same maths as scripts/monster_rig.gd)

def _mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def _pose(parts, motion, ph, t):
    out = {}
    todo = list(parts)
    names = {p["name"] for p in parts}
    while todo:
        for p in list(todo):
            if p["parent"] and p["parent"] in names and p["parent"] not in out:
                continue
            a = p["anim"]
            ty, rot, dx, dy, sy = a.get("type", ""), 0.0, 0.0, 0.0, 1.0
            if ty == "swing":
                rot = a["base"] + a["amp"] * math.sin(a["freq"] * ph + a["phase"])
            elif ty == "knee":
                rot = a["base"] + a["amp"] * max(0.0, math.cos(ph + a["phase"]))
            elif ty == "flap":
                f = math.sin(t * motion.get("flap_speed", 12.0) + a["phase"])
                rot, sy = a["base"] + a["amp"] * f, 1 - 0.18 * abs(f)
            elif ty == "bob":
                dy = a["amp"] * math.sin(a["freq"] * ph + a["phase"])
            elif ty == "spin":
                rot = ph * a["rate"]
            elif ty == "drift":
                rot = a["base"] + a["amp"] * math.sin(t * a.get("speed", 2.0) + a["phase"])
            elif ty == "orbit":
                q = t * a.get("speed", 2.0) + a["phase"]
                dx, dy = a["amp"][0] * math.cos(q), a["amp"][1] * math.sin(q)
            c, s = math.cos(rot), math.sin(rot)
            px, py = p["pivot"]
            local = _mul((c, s, -s * sy, c * sy, px + dx, py + dy), (1, 0, 0, 1, -px, -py))
            out[p["name"]] = _mul(out[p["parent"]], local) if p["parent"] in out else local
            todo.remove(p)
    return out


def frame(mid, ph, t, scale, w, h, bg):
    meta = json.load(open(os.path.join(OUT, mid + ".json")))
    atlas = Image.open(os.path.join(OUT, mid + ".png"))
    im = Image.new("RGBA", (w, h), bg)
    motion = meta.get("motion", {})
    parts = meta["parts"]
    pose = _pose(parts, motion, ph, t)
    ox, oy = w * (0.72 if meta["style"] == "worm" else 0.5), h * 0.86
    base = (scale, 0, 0, scale, ox, oy)
    by = -abs(math.sin(ph)) * motion.get("bob", 0) + math.sin(t * motion.get("hover_speed", 2.0)) * motion.get("hover", 0)
    r = math.sin(ph) * motion.get("pitch", 0)
    root = _mul(base, (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, by))

    def draw(p, m):
        x, y, cw, ch = p["rect"]
        s = p["size"][0] / cw
        m = _mul(m, (s, 0, 0, s, *p["origin"]))
        det = m[0] * m[3] - m[1] * m[2]
        ia, ib, ic, id_ = m[3] / det, -m[1] / det, -m[2] / det, m[0] / det
        inv = (ia, ic, -(ia * m[4] + ic * m[5]), ib, id_, -(ib * m[4] + id_ * m[5]))
        piece = atlas.crop((x, y, x + cw, y + ch)).transform((w, h), Image.AFFINE, inv, Image.BICUBIC)
        im.alpha_composite(piece)

    if meta["style"] == "worm":
        n, sp, wave, taper = meta.get("segments", 5), meta.get("spacing", 20), meta.get("wave", 6), meta.get("taper", 0.06)
        d = {p["name"]: p for p in parts}
        pos = lambda i: (-i * sp, -abs(math.sin(ph - i * 0.9)) * wave)
        for i in range(n + 1, 0, -1):
            nm = "tail" if i == n + 1 else "seg"
            q = 1 - taper * i
            if nm in d:
                draw(d[nm], _mul(base, (q, 0, 0, q, *pos(i))))
        for p in parts:
            if p["name"] not in ("shadow", "seg", "tail"):
                draw(p, _mul(_mul(base, (1, 0, 0, 1, *pos(0))), pose[p["name"]]))
    else:
        for p in parts:
            draw(p, base if p["name"] == "shadow" else _mul(root, pose[p["name"]]))
    return im


def sheet(path, ids):
    """Each row: rest pose, 4 walk frames, then real game size (1080p phone) on a road colour."""
    rows = []
    cell = 300
    for mid in ids:
        m = build(mid)
        worm = m["style"] == "worm"
        sc = cell / (m["height"] * (3.6 if worm else m.get("sheet_zoom", 1.75)))
        row = Image.new("RGBA", (cell * 5 + 260, cell), (122, 114, 98, 255))
        for i in range(5):
            ph = 0.0 if i == 0 else 0.4 + i * math.tau / 4
            fr = frame(mid, ph, i * 0.37, sc, cell, cell, (122, 114, 98, 255) if i else (92, 88, 78, 255))
            row.paste(fr, (i * cell, 0))
        real = 1.5 * m["r"] * m["fit"] / m["height"]
        for i in range(2):
            row.alpha_composite(frame(mid, 1.0 + i * 1.6, i * 0.4, real, 240, 140, (0, 0, 0, 0)), (cell * 5 + 10, i * 140 + 10))
        ImageDraw.Draw(row).text((6, 4), f"{mid}  {m['r'] * m['fit']:.0f}px tall in game", fill="white")
        rows.append(row)
    out = Image.new("RGB", (rows[0].width, cell * len(rows)))
    for i, r in enumerate(rows):
        out.paste(r.convert("RGB"), (0, i * cell))
    out.save(path)
    print("sheet", path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--sheet":
        sheet(args[1], args[2:])
    else:
        for x in args or IDS:
            build(x)
