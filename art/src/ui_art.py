"""Interface art in the ink style: icons, comic panels, sound-effect lettering, logo, projectiles.

Output: game/art/ui/*.png, game/art/words/*.png, game/art/shots/*.png + shots.json
Usage: python3 ui_art.py [icons|panels|words|shots|logo ...]
"""
import base64
import json
import math
import os
import random
import sys

from PIL import Image

import ink
from fx_sheets import star
from ink import (GAME_ART, INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, hazard, limb, line, poly, poly_d,
                 poly_s, rect, rect_d, rivets, shape, skull, smooth_d, spots, trefoil, tube)


def font_css():
    data = base64.b64encode(open(os.path.join(GAME_ART, "fonts", "bangers.woff2"), "rb").read()).decode()
    return f'<style>@font-face{{font-family:"Bangers";src:url(data:font/woff2;base64,{data}) format("woff2");}}</style>'


def save(folder, names, items, k, wobble=0.4, trim=False):
    out = os.path.join(GAME_ART, folder)
    os.makedirs(out, exist_ok=True)
    for name, im in zip(names, ink.render_many(items, k, wobble=wobble)):
        if trim:
            im = ink.trim(im)[0]
        im.save(os.path.join(out, name + ".png"), optimize=True)


# ---------------------------------------------------------------- icons, 64 x 64 units

def star_pts(r, r2=None, n=5):
    r2 = r2 or r * 0.46
    return [(math.cos(-math.pi / 2 + math.pi * i / n) * (r if i % 2 == 0 else r2), math.sin(-math.pi / 2 + math.pi * i / n) * (r if i % 2 == 0 else r2)) for i in range(2 * n)]


def bomb_svg(s=1.0):
    """The Bomb, nose down, centred on (0, 0), about 34 x 76."""
    b = "".join(poly([(x * 5, -22), (x * 19, -40), (x * 16, -20), (x * 9, -10)], "crimson", sh=1.8) for x in (-1, 1))
    b += poly([(-4, -12), (-4, -42), (4, -42), (4, -12)], "crimson", sh=1.6)
    b += blob([(-11, -18), (11, -18), (17, 2), (13, 24), (0, 38), (-13, 24), (-17, 2)], "gunmetal", sh=4.6, tension=0.9)
    b += poly([(-16.6, -4), (16.6, -4), (17, 6), (-17, 6)], "nuke", sh=2.6, sw=1.2)
    b += "".join(poly_s([(x, 6), (x + 4, 6), (x + 8, -4), (x + 4, -4)], INK) for x in (-14, -5, 4))
    b += eye(-6, 14, 3, "#ff3a1e", 0.35) + eye(6, 14, 3, "#ff3a1e", -0.35)
    b += poly_s([(-9, 22), (9, 22), (5, 30), (-5, 30)], INK) + "".join(poly_s([(x, 22), (x + 3, 22), (x + 1.5, 26)], "#fff6dc") for x in (-8, -4.6, -1.4, 1.8, 5))
    return group(b, scale=s)


def icons():
    ic = {}
    ic["gold"] = circ(0, 1, 23, "gold", sh=5, sw=3) + line(ell_d(0, 1, 17, 17), 2) + skull(0, 0, 11, "gold")
    heart = [(0, 25), (-24, 0), (-23, -16), (-11, -22), (0, -12), (11, -22), (23, -16), (24, 0)]
    ic["lives"] = blob(heart, "blood", sh=5.5, sw=3, tension=0.8) + brush([(3, -12), (-4, -2), (5, 4), (-2, 18)], 3.6)
    ic["nuke"] = circ(0, 0, 27, "nuke", sh=4, sw=3) + trefoil(0, 0, 20)
    ic["star"] = poly(star_pts(28), "gold", sh=5, sw=3) + skull(0, 1.5, 7.5)
    ic["star_empty"] = poly(star_pts(28), ("#4a4652", "#2b2831", "#17151b"), sh=4, sw=3)
    ic["lock"] = tube("M-12,-4 V-14 Q-12,-26 0,-26 Q12,-26 12,-14 V-4", 6, "iron", sw=2.4) + rect(-20, -6, 40, 32, "rust", r=3, sh=5, sw=3) + skull(0, 9, 9)
    ic["sell"] = circ(-3, 4, 19, "gold", sh=4, sw=2.6) + line(ell_d(-3, 4, 13.5, 13.5), 1.6) + poly([(8, -26), (26, -8), (17, -8), (17, 6), (6, 6), (6, -8), (-2, -8)], "crimson", sh=2.4, sw=2.4)
    ic["target"] = line(ell_d(0, 0, 20, 20), 10, INK) + line(ell_d(0, 0, 20, 20), 4.6, "#ff2f2f") + "".join(line(f"M{x * 12},{y * 12} L{x * 29},{y * 29}", 9) + line(f"M{x * 13},{y * 13} L{x * 28},{y * 28}", 4, "#ff2f2f") for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))) + circ(0, 0, 3.6, "#ffffff", sw=2, sh=0, hl=0)
    ic["upgrade"] = poly([(0, -28), (26, -2), (13, -2), (13, 12), (-13, 12), (-13, -2), (-26, -2)], "toxic", sh=4.4, sw=3) + poly([(-13, 18), (13, 18), (13, 26), (-13, 26)], "toxic", sh=2, sw=3)
    ic["pause"] = rect(-18, -22, 13, 44, "paper", sh=3, sw=3) + rect(5, -22, 13, 44, "paper", sh=3, sw=3)
    ic["play"] = poly([(-15, -24), (24, 0), (-15, 24)], "paper", sh=4, sw=3)
    ic["fast"] = poly([(-26, -20), (0, 0), (-26, 20)], "paper", sh=3, sw=3) + poly([(0, -20), (26, 0), (0, 20)], "paper", sh=3, sw=3)
    ic["map"] = poly([(-26, -16), (-9, -23), (9, -16), (26, -23), (26, 17), (9, 24), (-9, 17), (-26, 24)], "paper", sh=3, sw=3) + line("M-9,-23 V17 M9,-16 V24", 1.8) + line("M-20,12 L-10,2 L2,8 L12,-6", 3, "#a8161c") + line("M14,-12 L22,-4 M22,-12 L14,-4", 3.4, "#a8161c")
    ic["wave"] = skull(0, -3, 21) + eye(-7.5, -4, 3.4, "#ff3a1e", 0.2) + eye(7.5, -4, 3.4, "#ff3a1e", -0.2)
    ic["damage"] = poly([(0, -31), (11, -18), (10, 7), (-10, 7), (-11, -18)], "steel", sh=3, sw=3.2) + limb((-19, 9), (19, 9), 9, 9, "gold", sw=2.6) + limb((0, 13), (0, 26), 10, 10, "leather", sw=2.6)
    ic["rate"] = circ(0, 2, 23, "bone", sh=4, sw=3) + line("M0,2 V-13 M0,2 L11,8", 4) + rect(-5, -28, 10, 7, "iron", sh=1.4, sw=2.4) + circ(0, 2, 2.6, "blood", sw=1, sh=0, hl=0)
    ic["range"] = line(ell_d(0, 0, 24, 24), 7, INK) + f'<path d="{ell_d(0, 0, 24, 24)}" fill="none" stroke="#e8dcc0" stroke-width="3" stroke-dasharray="9 6"/>' + poly([(-22, -3), (10, -3), (10, -11), (24, 0), (10, 11), (10, 3), (-22, 3)], "ember", sh=2, sw=2.4)
    ic["splash"] = star(0, 0, 13, 29, 9, 3, "#ff7a14", 2.4) + star(0, 0, 7, 16, 8, 4, "#fff3a0", 1)
    ic["acid"] = blob([(0, -27), (12, -6), (17, 9), (9, 23), (-9, 23), (-17, 9), (-12, -6)], "toxic", sh=5, sw=3) + skull(0, 9, 8)
    ic["rad"] = trefoil(0, 0, 26, "#f2b90f")
    ic["slow"] = "".join(group(line("M0,-26 V26 M-7,-21 L0,-14 L7,-21 M-7,21 L0,14 L7,21", 8), rot=a) for a in (0, 60, 120)) + "".join(group(line("M0,-26 V26 M-7,-21 L0,-14 L7,-21 M-7,21 L0,14 L7,21", 3.4, "#bfefff"), rot=a) for a in (0, 60, 120))
    ic["chain"] = poly([(6, -28), (-16, 4), (-3, 4), (-8, 28), (16, -8), (3, -8)], "volt", sh=3, sw=3)
    ic["burn"] = blob([(0, -28), (10, -12), (18, 4), (12, 22), (-12, 22), (-18, 6), (-10, 0), (-9, -12)], "ember", sh=4, sw=3, tension=0.8) + flat(smooth_d([(0, -8), (7, 6), (6, 18), (-6, 18), (-8, 8)]), "#fff3a0")
    ic["air"] = blob([(0, -4), (-14, -20), (-30, -14), (-22, -6), (-24, 4), (-12, 2), (0, 12), (12, 2), (24, 4), (22, -6), (30, -14), (14, -20)], "iron", sh=2.6, sw=3, tension=0.5) + eye(-3.4, 0, 2, "#ff3a1e") + eye(3.4, 0, 2, "#ff3a1e")
    ic["buff"] = poly([(0, -28), (17, -6), (17, 6), (0, -14), (-17, 6), (-17, -6)], "gold", sh=2.4, sw=3) + poly([(0, -6), (17, 16), (17, 27), (0, 8), (-17, 27), (-17, 16)], "gold", sh=2.4, sw=3)
    save("ui", ["ic_" + n for n in ic], [(s, (-34, -34, 68, 68)) for s in ic.values()], 1.42)
    save("ui", ["bomb"], [(bomb_svg(), (-24, -46, 48, 90))], 2.6, trim=True)


# ---------------------------------------------------------------- panels: nine-patch frames, 64 x 64 units at 2 px per unit

def rough_rect(x, y, w, h, j, seed, n=9):
    rng = random.Random(seed)
    pts = []
    for i in range(n):
        pts.append((x + w * i / n, y + rng.uniform(-j, j)))
    for i in range(n):
        pts.append((x + w + rng.uniform(-j, j), y + h * i / n))
    for i in range(n):
        pts.append((x + w - w * i / n, y + h + rng.uniform(-j, j)))
    for i in range(n):
        pts.append((x + rng.uniform(-j, j), y + h - h * i / n))
    return poly_d(pts)


def frame_svg(fill, lip, border=INK, shadow=True, seed=1, dots=None):
    s = flat(rough_rect(7, 7, 55, 55, 0.7, seed + 5), INK) if shadow else ""
    s += flat(rough_rect(3, 3, 55, 55, 0.7, seed), border) + flat(rough_rect(5.6, 5.6, 49.8, 49.8, 0.35, seed + 1), fill)
    if dots:
        cid = ink._id("d")
        s += f'<clipPath id="{cid}"><rect x="6" y="6" width="49" height="49"/></clipPath><g clip-path="url(#{cid})">{dots}</g>'
    return s + line(f"M7.4,52 V8.4 Q7.4,7.4 8.4,7.4 H52", 1.2, lip)


def panels():
    p = {
        "panel": frame_svg("#1a181f", "#57515f", border="#0b0a0e", seed=1),
        "panel_light": frame_svg("#2a2731", "#77707f", seed=3),
        "paper": frame_svg("#e8dcc0", "#fffaf0", seed=5),
        "btn": frame_svg("#4b3f35", "#a08a70", seed=7),
        "btn_hot": frame_svg("#8f1a1a", "#ff7a5a", seed=9),
        "btn_gold": frame_svg("#b98410", "#ffeaa0", seed=11),
        "btn_toxic": frame_svg("#5c8a0c", "#d8ff5a", seed=13),
        "btn_down": group(frame_svg("#2c2520", "#5f5244", shadow=False, seed=7), 3, 3),
        "btn_off": frame_svg("#232128", "#3b3843", seed=15),
    }
    save("ui", list(p), [(s, (0, 0, 66, 66)) for s in p.values()], 2.0, wobble=0.25)


# ---------------------------------------------------------------- sound-effect lettering

WORDS = {"boom": ("BOOM!", "#ffc21f", "#ff5a14", 13), "kaboom": ("KA-BOOM!", "#fff3a0", "#e2280e", 17), "krak": ("KRAK!", "#ffffff", "#c9281e", 11),
         "zap": ("ZAP!", "#e0f0ff", "#4b5fe0", 11), "splat": ("SPLAT!", "#f0ff9a", "#4d7a08", 12), "fssh": ("FSSSH!", "#f0ff9a", "#5c8a0c", 12),
         "crunch": ("CRUNCH!", "#ffe08a", "#8f1a1a", 13), "thud": ("THUD!", "#e8dcc0", "#6f4524", 11), "crack": ("CRACK!", "#ffffff", "#3f7f9c", 12),
         "doom": ("DOOM!", "#ff5a4a", "#2b0a0c", 13)}


def words():
    names, items = [], []
    for i, (name, (txt, c1, c2, n)) in enumerate(WORDS.items()):
        w = 19 * len(txt) + 24
        rng = random.Random(i)
        pts = []
        for k in range(n * 2):
            a = math.tau * k / (n * 2) + rng.uniform(-0.06, 0.06)
            r = rng.uniform(0.98, 1.18) if k % 2 == 0 else rng.uniform(0.70, 0.78)
            pts.append((math.cos(a) * w * 0.62 * r, math.sin(a) * 40 * r))
        d = poly_d(pts)
        s = font_css() + f'<path d="{d}" fill="{INK}" transform="translate(3,4)"/><path d="{d}" fill="{c2}" stroke="{INK}" stroke-width="5" stroke-linejoin="miter"/>'
        cid = ink._id("w")
        s += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><rect x="{-w}" y="0" width="{2 * w}" height="60" fill="url(#dots)" opacity="0.35" clip-path="url(#{cid})"/>'
        t = f'font-family="Bangers" font-size="50" text-anchor="middle" letter-spacing="1"'
        g = f'<text x="3" y="21" {t} fill="{INK}" stroke="{INK}" stroke-width="11" stroke-linejoin="round">{txt}</text>'
        g += f'<text x="0" y="17" {t} fill="{c1}" stroke="{INK}" stroke-width="7" stroke-linejoin="round" paint-order="stroke">{txt}</text>'
        s += f'<g transform="rotate(-6) skewX(-6)">{g}</g>'
        names.append(name)
        items.append((s, (-w * 0.80, -56, w * 1.6, 112)))
    save("words", names, items, 1.8, wobble=0.5, trim=True)


def logo():
    t = 'font-family="Bangers" text-anchor="middle"'
    s = font_css()
    splash = [(math.cos(math.tau * k / 40) * 235 * (1 + 0.12 * random.Random(k).uniform(-1, 1.6)), math.sin(math.tau * k / 40) * 78 * (1 + 0.2 * random.Random(k + 90).uniform(-1, 1.2))) for k in range(40)]
    s += flat(smooth_d(splash, True, 0.6), INK) + spots(0, 0, 255, 40, 5, INK, 4)
    s += f'<g transform="rotate(-3)"><text x="4" y="8" {t} font-size="112" fill="{INK}" stroke="{INK}" stroke-width="20" stroke-linejoin="round">BASTION</text>'
    s += f'<text x="0" y="2" {t} font-size="112" fill="#e8dcc0" stroke="{INK}" stroke-width="10" stroke-linejoin="round" paint-order="stroke">BASTION</text>'
    cid = ink._id("l")
    s += f'<clipPath id="{cid}"><rect x="-240" y="-40" width="480" height="46"/></clipPath><g clip-path="url(#{cid})"><text x="0" y="2" {t} font-size="112" fill="#a8161c">BASTION</text><text x="0" y="2" {t} font-size="112" fill="url(#hatch45)" opacity="0.8">BASTION</text></g>'
    s += f'<text x="62" y="62" {t} font-size="62" fill="#a6e01e" stroke="{INK}" stroke-width="12" stroke-linejoin="round" paint-order="stroke" letter-spacing="6">LANES</text></g>'
    s += group(circ(-120, 46, 27, "nuke", sh=4, sw=3) + trefoil(-120, 46, 20), rot=-10, about=(-120, 46))
    save("ui", ["logo"], [(s, (-280, -110, 560, 220))], 1.7, wobble=0.6, trim=True)


def app_icon():
    """Launcher icons and the start-up picture. The bomb keeps inside the adaptive icon's safe circle."""
    rays = ""
    for k in range(18):
        a = math.tau * k / 18
        rays += flat(poly_d([(0, 0), (math.cos(a) * 90, math.sin(a) * 90), (math.cos(a + 0.17) * 90, math.sin(a + 0.17) * 90)]), "#7c0f14")
    back = flat(rect_d(-60, -60, 120, 120), "#c81f24") + rays
    back += flat(rect_d(-60, -60, 120, 120), "url(#hatch45)", 0.25)
    face = group(bomb_svg(1.0), scale=0.92)
    box = (-58, -58, 116, 116)  # 4 units of bleed, cut off below
    for name, svg in (("icon_back", back), ("icon_front", face), ("icon", back + group(face, scale=1.25))):
        im = ink.render_many([(svg, box)], 512 / 108, wobble=0.4)[0]
        im = im.crop((19, 19, 19 + 512, 19 + 512))
        out = os.path.join(GAME_ART, "ui")
        if name != "icon_front":
            im = im.convert("RGB")
        im.resize((512, 512) if name == "icon" else (432, 432), Image.LANCZOS).save(os.path.join(out, name + ".png"))
    im.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon_192.png"))
    logo_im = Image.open(os.path.join(out, "logo.png")).convert("RGBA")
    splash = Image.new("RGB", (1280, 720), INK)
    splash.paste(logo_im, ((1280 - logo_im.width) // 2, (720 - logo_im.height) // 2), logo_im)
    splash.save(os.path.join(out, "splash.png"))


# ---------------------------------------------------------------- projectiles: drawn pointing right, centred on (0, 0)

def shots():
    s = {}
    s["bolt"] = line("M-17,0 H8", 4.4) + line("M-17,0 H8", 2, "#d3c39a") + poly([(6, -4), (17, 0), (6, 4), (9, 0)], "steel", sw=1.4, sh=1) + poly([(-20, -4.6), (-9, -1), (-9, 1), (-20, 4.6), (-16, 0)], "crimson", sw=1.2, sh=0.8)
    s["bullet"] = poly_s([(-26, 0), (0, -3), (0, 3)], "#ffb01f") + limb((-3, 0), (5, 0), 5.4, 4, "brass", sw=1.5) + flat(ell_d(4, -0.6, 2, 1), "#ffffff")
    s["spear"] = poly_s([(-58, 0), (-6, -6), (-6, 6)], "#ffd21f") + poly_s([(-40, 0), (-4, -3), (-4, 3)], "#ffffff") + line("M-24,0 H12", 5.6) + line("M-24,0 H12", 2.8, "#d9a521") + poly([(8, -7), (30, 0), (8, 7), (13, 0)], "steel", sw=1.6, sh=1.6)
    s["shell"] = circ(0, 0, 8, "gunmetal", sh=3, sw=2) + skull(0, 0.4, 4.4)
    s["bomblet"] = circ(0, 0, 5, "rust", sh=1.8, sw=1.6) + glow(-1, -1, 1.5, "#ff7a14")
    s["howitzer"] = limb((-12, 0), (6, 0), 13, 11, "gunmetal", sw=2, sh=3) + poly([(5, -6), (18, 0), (5, 6)], "ember", sw=1.8, sh=1.8) + rect(-10, -7, 4, 14, "gold", sh=1.6, sw=1)
    s["rail"] = poly_s([(-110, 0), (-8, -5), (10, 0), (-8, 5)], "#ff2f2f") + poly_s([(-84, 0), (-6, -2.6), (8, 0), (-6, 2.6)], "#ffffff")
    s["missile"] = poly([(-13, 0), (-19, -8), (-6, -4.4), (-6, 4.4), (-19, 8)], "crimson", sw=1.5, sh=1.4) + limb((-10, 0), (7, 0), 8, 7, "bone", sw=1.7, sh=2) + poly([(6, -4), (17, 0), (6, 4)], "crimson", sw=1.5, sh=1.2) + line("M-3,-4 V4", 1.6)
    s["heavy"] = poly([(-20, 0), (-30, -14), (-9, -7), (-9, 7), (-30, 14)], "crimson", sw=2, sh=2) + limb((-16, 0), (12, 0), 15, 13, "bone", sw=2.2, sh=3.4) + poly([(10, -7.4), (28, 0), (10, 7.4)], "crimson", sw=2, sh=2.2) + eye(8, -1.6, 2.4, "#ff3a1e", 0.2) + poly_s([(2, 3), (15, 2), (13, 5.4), (3, 6.4)], INK)
    s["glob"] = blob([(10, 0), (4, -7.4), (-6, -5.4), (-20, -2), (-13, 1), (-18, 5), (-5, 6.6), (5, 7)], "toxic", sw=2, sh=2.6) + flat(ell_d(2, -3, 2.6, 1.7), "#ffffff")
    s["spore"] = circ(0, 0, 7, "toxic", sw=1.8, sh=2.2) + skull(0, 0, 4) + "".join(circ(math.cos(a) * 10, math.sin(a) * 10, 1.8, "toxic", sw=1.1, sh=0, hl=0, hatch=False) for a in (0.4, 2.2, 4.0, 5.4))
    # warhead flies nose first; the game turns it nose up at launch and nose down on the way in
    s["warhead"] = group(bomb_svg(0.62), rot=-90)
    s["warhead_big"] = group(bomb_svg(1.0), rot=-90)
    box = (-116, -26, 162, 52)
    out = os.path.join(GAME_ART, "shots")
    os.makedirs(out, exist_ok=True)
    k = 2.4
    meta = {}
    for name, im in zip(s, ink.render_many([(v, box) for v in s.values()], k, wobble=0.2, grain=0.05)):
        crop, bb = ink.trim(im)
        crop.save(os.path.join(out, name + ".png"), optimize=True)
        meta[name] = [round(box[0] + bb[0] / k, 2), round(box[1] + bb[1] / k, 2), round(crop.width / k, 2), round(crop.height / k, 2)]
    with open(os.path.join(out, "shots.json"), "w") as f:
        json.dump(meta, f, indent=1)


if __name__ == "__main__":
    jobs = {"icons": icons, "panels": panels, "words": words, "logo": logo, "app_icon": app_icon, "shots": shots}
    for name in sys.argv[1:] or jobs:
        jobs[name]()
        print("built", name)
