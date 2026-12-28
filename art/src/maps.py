"""Bakes every level's battlefield into one dark-comic background image.

Ground, road, props, build pads, spawn tunnels and the bastion gate are painted from the level
JSON (game/data/levels). The game only draws moving things on top.

Usage: python3 maps.py [level numbers ...]      -> game/art/maps/level_XX.webp + thumbs/level_XX.webp
Run it again after gen_levels.py changes paths or pads.
"""
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import ink
from ink import GAME_ART, INK, fbm, noise

HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = os.path.join(HERE, "..", "..", "game", "data", "levels")
OUT = os.path.join(GAME_ART, "maps")

# visible area in game units; wider than 1280x720 so 21:9 phones never see an edge
VIEW = (-200, -60, 1680, 840)
K = 1.5  # baked pixels per game unit
ROAD_HALF = 25.0

# ground: 4 tones dark to light. road: deep, flat, light. accent: signature glow of the world
WORLDS = {
    1: dict(ground=("#242a20", "#384031", "#4b543f", "#5f694e"), road=("#4d4636", "#857a61", "#a89c7e"),
            pad=("#8f8c80", "#5e5c54", "#2c2b28"), accent="#a6e01e", style="dirt"),
    2: dict(ground=("#2b1911", "#47291a", "#5f3822", "#77492c"), road=("#6a4a2c", "#b08a58", "#d3b07a"),
            pad=("#b79c78", "#7a6040", "#3a2a1a"), accent="#ff7a14", style="sand"),
    3: dict(ground=("#17212e", "#26374a", "#385066", "#50708a"), road=("#50677a", "#93a9b5", "#c3d3da"),
            pad=("#a9b8c2", "#637685", "#2b3742"), accent="#7fd4ff", style="snow"),
    4: dict(ground=("#15171d", "#262a33", "#383d49", "#4a505e"), road=("#3b3a38", "#6e6b64", "#928e84"),
            pad=("#8d929c", "#4d535d", "#24272e"), accent="#f2b90f", style="metal"),
    5: dict(ground=("#130c1f", "#25173d", "#382458", "#4d3375"), road=("#3f3054", "#75618f", "#a08bbd"),
            pad=("#a896c8", "#6b578a", "#2b203c"), accent="#b04ef0", style="rune"),
}


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0


INK_RGB = rgb(INK)


class Canvas:
    """Float RGB image addressed in game units."""

    def __init__(self):
        self.w, self.h = int(VIEW[2] * K), int(VIEW[3] * K)
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.x = xx / K + VIEW[0]
        self.y = yy / K + VIEW[1]
        self.a = np.zeros((self.h, self.w, 3), np.float32)

    def put(self, mask, color, alpha=1.0):
        c = rgb(color) if isinstance(color, str) else color
        m = (np.clip(mask, 0, 1) * alpha)[..., None]
        self.a = self.a * (1 - m) + c * m

    def paste(self, im, x, y, shadow=0.0):
        """Alpha-composite an RGBA sprite whose top left corner is at game position (x, y)."""
        px, py = int(round((x - VIEW[0]) * K)), int(round((y - VIEW[1]) * K))
        x0, y0 = max(px, 0), max(py, 0)
        x1, y1 = min(px + im.width, self.w), min(py + im.height, self.h)
        if x0 >= x1 or y0 >= y1:
            return
        s = np.asarray(im).astype(np.float32)[y0 - py:y1 - py, x0 - px:x1 - px] / 255.0
        al = s[..., 3:]
        self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al

    def image(self):
        return Image.fromarray((np.clip(self.a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def edge(v, width=0.7):
    """Antialiased step: 1 where v > 0, soft over `width` units."""
    return np.clip(v / width + 0.5, 0, 1)


def path_distance(c, paths, extend=600):
    """Distance from every pixel to the nearest road centre line (roads run off the picture)."""
    d = np.full((c.h, c.w), 1e6, np.float32)
    for pts in paths:
        pts = [tuple(map(float, p)) for p in pts]
        pts = [_extend(pts[1], pts[0], extend)] + pts[1:-1] + [_extend(pts[-2], pts[-1], extend)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy or 1.0
            t = np.clip(((c.x - ax) * dx + (c.y - ay) * dy) / L, 0, 1)
            d = np.minimum(d, np.hypot(c.x - ax - t * dx, c.y - ay - t * dy))
    return d


def _extend(a, b, by):
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return (b[0] + (b[0] - a[0]) / L * by, b[1] + (b[1] - a[1]) / L * by)


def shift(m, dx, dy):
    """Mask moved by (dx, dy) game units."""
    return np.roll(m, (int(round(dy * K)), int(round(dx * K))), (0, 1))


def hatch_lines(c, spacing=4.2, width=1.3, slope=1.0, wob=None):
    u = (c.x + c.y * slope) / math.sqrt(1 + slope * slope)
    if wob is not None:
        u = u + wob
    v = np.abs(np.mod(u, spacing) - spacing / 2)
    return edge(width / 2 - v, 0.6)


# ---------------------------------------------------------------- painting

def paint_ground(c, wd, seed, dist):
    g = [rgb(x) for x in wd["ground"]]
    h = fbm(c.w, c.h, 210 * K, seed, 5)
    # the lit part of the page is around the road, far corners sink into black
    far = np.clip((dist - 60) / 260, 0, 1)
    vign = np.clip(np.hypot((c.x - 640) / 900, (c.y - 360) / 520) - 0.55, 0, 1)
    v = h - 0.16 * far - 0.45 * vign + 0.05
    wob = (noise(c.w, c.h, 26 * K, seed + 3) - 0.5) * 5
    lines = hatch_lines(c, wob=wob)
    c.a[:] = g[1]
    c.put(edge((v - 0.50) * 260), wd["ground"][2])
    c.put(edge((v - 0.66) * 260), wd["ground"][3])
    band = edge((v - 0.455) * 260) * (1 - edge((v - 0.50) * 260))
    c.put(band * lines, wd["ground"][2])
    c.put(1 - edge((v - 0.36) * 260), wd["ground"][0])
    band = edge((v - 0.36) * 260) * (1 - edge((v - 0.405) * 260))
    c.put(band * lines, wd["ground"][0])
    c.put(1 - edge((v - 0.22) * 260), INK)
    band = edge((v - 0.22) * 260) * (1 - edge((v - 0.275) * 260))
    c.put(band * lines, INK)
    # speckles
    n = noise(c.w, c.h, 2.2 * K, seed + 5)
    c.put(edge((n - 0.93) * 30), wd["ground"][3], 0.55)
    c.put(edge((0.055 - n) * 30), INK, 0.6)


def paint_road(c, wd, seed, dist):
    deep, flat, light = wd["road"]
    n1 = fbm(c.w, c.h, 34 * K, seed + 21, 3)
    n2 = noise(c.w, c.h, 7 * K, seed + 22)
    half = ROAD_HALF + (n1 - 0.5) * 9 + (n2 - 0.5) * 3.2
    s = half - dist                       # > 0 inside the road
    inside = edge(s)
    c.put(edge(s + 7 + (n2 - 0.5) * 5), INK, 0.55)          # scorched verge
    c.put(edge(s + 3.0 + (n1 - 0.5) * 3), INK)               # ink outline
    c.put(inside, flat)
    m = fbm(c.w, c.h, 46 * K, seed + 25, 4)
    wob = (n1 - 0.5) * 6
    c.put(inside * edge((m - 0.575) * 200), light, 0.75)
    c.put(inside * edge((0.44 - m) * 200) * hatch_lines(c, 4.0, 1.1, -0.35, wob), deep, 0.8)
    # inner shadow under the upper-left bank, light lip on the lower-right one
    c.put(inside * (1 - shift(edge(s - 1.0), 6.5, 6.5)) * hatch_lines(c, 3.4, 1.5, 1.0, wob), deep)
    c.put(inside * (1 - shift(inside, 3.4, 3.4)), INK)
    # wheel ruts and footprints down the middle
    for off in (-9.0, 9.0):
        rut = 1.5 - np.abs(np.abs(dist) - 9.0 + (n1 - 0.5) * 5)
        c.put(inside * edge(rut) * edge((n2 - 0.46) * 40), deep, 0.55)
        break
    pn = noise(c.w, c.h, 2.6 * K, seed + 27)
    c.put(inside * edge((pn - 0.9) * 30), light)
    c.put(inside * edge((0.085 - pn) * 30), INK, 0.8)
    ROAD_STYLES[wd["style"]](c, wd, seed, dist, s, inside)


def _cracks(c, seed, cell, thr):
    n = fbm(c.w, c.h, cell * K, seed, 3)
    gy, gx = np.gradient(n)
    slope = np.hypot(gx, gy) * K + 1e-6                          # even line width, no smears where the noise is flat
    return edge(thr * 150 - np.abs(n - 0.5) / slope) * edge((slope - 0.0012) * 4000)


def road_dirt(c, wd, seed, dist, s, inside):
    c.put(inside * _cracks(c, seed + 31, 60, 0.0055), INK, 0.7)


def road_sand(c, wd, seed, dist, s, inside):
    n = noise(c.w, c.h, 40 * K, seed + 31)
    ripples = np.abs(np.mod(c.y + c.x * 0.25 + (n - 0.5) * 20, 7.0) - 3.5)
    patchy = edge((noise(c.w, c.h, 34 * K, seed + 32) - 0.66) * 40) * edge((noise(c.w, c.h, 9 * K, seed + 33) - 0.4) * 20)
    c.put(inside * edge(0.7 - ripples) * patchy, wd["road"][0], 0.7)


def road_snow(c, wd, seed, dist, s, inside):
    c.put(inside * _cracks(c, seed + 31, 90, 0.005), "#e8fbff", 0.9)
    c.put(inside * shift(_cracks(c, seed + 31, 90, 0.004), 1.4, 1.4), INK, 0.7)
    c.put(edge(4.2 + 3 * (noise(c.w, c.h, 11 * K, seed + 33) - 0.5) - np.abs(s + 6.5)), "#dcecf2")


def road_metal(c, wd, seed, dist, s, inside):
    gx, gy = np.abs(np.mod(c.x, 32) - 16), np.abs(np.mod(c.y, 32) - 16)
    seam = np.maximum(edge(0.8 - (16 - gx)), edge(0.8 - (16 - gy)))
    c.put(inside * seam, INK, 0.85)
    bolt = np.hypot(16 - gx - 4, 16 - gy - 4)
    c.put(inside * edge(1.3 - bolt), wd["road"][2])
    band = inside * edge(3.4 - np.abs(s - 5.5))
    stripes = np.mod(c.x + c.y, 14) < 7
    worn = edge((noise(c.w, c.h, 14 * K, seed + 34) - 0.36) * 40)
    c.put(band * stripes * worn, "#d9a10c")
    c.put(band * (~stripes) * worn, INK)


def road_rune(c, wd, seed, dist, s, inside):
    n = noise(c.w, c.h, 30 * K, seed + 31)
    row = np.floor(c.y / 21)
    ox = np.mod(row, 2) * 17
    gx = np.abs(np.mod(c.x + ox + (n - 0.5) * 6, 34) - 17)
    gy = np.abs(np.mod(c.y + (n - 0.5) * 6, 21) - 10.5)
    c.put(inside * np.maximum(edge(1.0 - (17 - gx)), edge(1.0 - (10.5 - gy))), INK, 0.9)
    c.put(inside * _cracks(c, seed + 35, 120, 0.004), wd["accent"], 0.9)


ROAD_STYLES = {"dirt": road_dirt, "sand": road_sand, "snow": road_snow, "metal": road_metal, "rune": road_rune}


# ---------------------------------------------------------------- props

def pad_svg(wd, power=False):
    mat = wd["pad"]
    s = ink.ell(2.5, 6, 34, 27, INK, sh=0, hl=0, sw=1)
    s += ink.ell(0, 3, 32, 25, (mat[1], mat[2], INK), sh=3)
    s += ink.ell(0, -2, 32, 25, mat, sh=2.4, hl=1.6)
    s += ink.line(ink.ell_d(0, -2, 25, 19), 1.4, INK, opacity=0.75)
    for k in range(6):
        a = math.tau * k / 6 + 0.5
        s += ink.circ(28.5 * math.cos(a), -2 + 22 * math.sin(a), 1.7, "iron", sw=0.8, sh=0.6, hl=0.4)
    if power:
        s += ink.line(ink.ell_d(0, -2, 21, 15.5), 2.6, "#35e0e0") + ink.line(ink.ell_d(0, -2, 21, 15.5), 0.9, "#ffffff")
        s += ink.poly([(3, -15), (-8, 1), (-1, 1), (-4, 12), (9, -5), (1, -5)], ("#e8ffff", "#35e0e0", "#0c5a66"), sh=1, hl=0.6)
    else:
        s += ink.brush([(-9, -2), (9, -2)], 2.6) + ink.brush([(0, -9), (0, 5)], 2.6)
    return s


def tunnel_svg(accent):
    """Black cave mouth the enemies come out of. Opening faces +x."""
    s = ink.blob([(-46, -46), (-10, -50), (12, -40), (20, -20), (22, 4), (18, 26), (4, 38), (-24, 42), (-60, 36), (-66, -20)],
                 "stone", sh=4, hatch=True)
    s += ink.flat(ink.smooth_d([(-30, -30), (-4, -36), (10, -22), (13, 2), (8, 24), (-10, 31), (-34, 28), (-44, -4)]), INK)
    s += ink.brush([(-44, -34), (-28, -40), (-18, -46)], 2) + ink.brush([(-52, 22), (-34, 34), (-14, 36)], 2.4)
    for x, y, r in ((-14, -10, 2.6), (-3, -13, 2.6), (-22, 8, 1.8), (-14, 6, 1.8), (-30, -14, 1.5), (-24, -16, 1.5)):
        s += ink.glow(x, y, r, "#ff3a1e", "#ffd0a0", 2.6)
    s += ink.skull(16, -38, 7) + ink.skull(-2, 40, 6)
    for x, y in ((-20, -44), (22, -8), (18, 18)):
        s += ink.poly([(x - 4, y + 4), (x + 5, y - 13), (x + 6, y + 5)], "bone", sh=1.2)
    return s


def gate_svg(accent):
    """The bastion the player defends, seen at the end of a road. Opening faces -x."""
    s = ink.poly([(-6, -58), (52, -66), (70, 40), (10, 48)], "concrete", sh=5)
    s += ink.poly([(-20, -46), (8, -62), (14, 40), (-14, 36)], "iron", sh=3)
    for y in (-44, -20, 4):
        s += ink.poly([(-16, y), (6, y - 7), (7, y + 11), (-15, y + 16)], "gunmetal", sh=1.8)
    s += ink.hazard(-17, 24, 28, 7, 4)
    s += "".join(ink.poly([(x, y), (x + 12, y - 1), (x + 12, y + 9), (x, y + 10)], "concrete", sh=1.6)
                 for x, y in ((-4, -70), (16, -73), (36, -76)))
    s += ink.limb((40, -74), (40, -112), 4, 3, "iron")
    s += ink.blob([(42, -112), (62, -108), (78, -112), (74, -100), (80, -90), (60, -92), (42, -90)], "crimson", tension=0.6)
    s += ink.skull(59, -101, 6)
    s += ink.glow(-4, -53, 3.2, "#ffd23a", "#ffffff", 3.0) + ink.glow(-2, 18, 2.4, "#ffd23a", "#ffffff", 3.0)
    return s


def load_props(world):
    """props_wN.py gives PROPS (small, weight) and LANDMARKS (one big set piece per map)."""
    import importlib
    try:
        return importlib.import_module(f"props_w{world}")
    except ModuleNotFoundError:
        return importlib.import_module("props_w1")


_sprites = {}


def scaled(entry, k):
    """A prop entry (drawing, box, radius, ...) drawn k times larger."""
    f, box, r, *rest = entry
    return (lambda: f'<g transform="scale({k})">{f()}</g>', tuple(v * k for v in box), r * k, *rest)


def sprites(key, items):
    """Render a list of (svg, view box) once per process at bake scale."""
    if key not in _sprites:
        _sprites[key] = ink.render_many(items, K, supersample=3, wobble=0.35)
    return _sprites[key]


def place_props(c, level, world, seed, paths_d, pads):
    mod = load_props(world)
    rng = random.Random(seed)
    items = []  # (y, sprite, x, y)

    ice = level["modifiers"].get("ice", [])

    def free(x, y, r, tall=0):
        ix, iy = int((x - VIEW[0]) * K), int((y - VIEW[1]) * K)
        if not (0 <= ix < c.w and 0 <= iy < c.h) or paths_d[iy, ix] < ROAD_HALF + 5 + r:
            return False
        for up in range(16, int(tall * 0.8), 16):                # a tall sprite must not hang over the road or a pad behind it
            if paths_d[max(0, int((y - up - VIEW[1]) * K)), ix] < ROAD_HALF + r * 0.5:
                return False
            if any(math.hypot(x - px, y - up - py) < 26 + r * 0.6 for px, py in pads):
                return False
        if any(math.hypot(x - z[0], y - z[1]) < z[2] + r for z in ice):
            return False
        if any(math.hypot(x - px, (y - py)) < 34 + r for px, py in pads):
            return False
        return all(math.hypot(x - ox, y - oy) > (r + orad) * 0.92 for ox, oy, orad in placed + blocked)

    k = getattr(mod, "SCALE", 1.0)
    props, landmarks = [scaled(e, k) for e in mod.PROPS], [scaled(e, k * 1.1) for e in mod.LANDMARKS]
    placed, blocked = [], []
    # one landmark in the roomiest free spot
    marks = sprites(f"marks{world}", [(f(), box) for f, box, _ in landmarks])
    pick = (level["number"] - 1) % len(landmarks)
    _, box, rad = landmarks[pick]
    best, best_d = None, 0
    for step in range(2600):
        if step >= 1500 and best:
            break
        x, y = rng.uniform(95, 1185), rng.uniform(190 if step < 1500 else 150, 700)
        if free(x, y, rad, 100):
            ix, iy = int((x - VIEW[0]) * K), int((y - VIEW[1]) * K)
            room = min([paths_d[iy, ix]] + [math.hypot(x - px, y - py) for px, py in pads])
            if room > best_d:
                best, best_d = (x, y), room
    if best:
        placed.append((*best, rad))
        blocked = [(best[0], best[1] - 55, 0.8 * rad), (best[0], best[1] - 105, 0.6 * rad)]  # nothing may peek over it
        items.append((best[1], marks[pick], best[0] + box[0], best[1] + box[1]))
    spr = sprites(f"props{world}", [(f(), box) for f, box, _, _ in props])
    weights = [w for _, _, _, w in props]
    count = getattr(mod, "COUNT", 90)
    for _ in range(count * 14):
        if len(placed) >= count:
            break
        i = rng.choices(range(len(spr)), weights)[0]
        _, box, r, _ = props[i]
        x, y = rng.uniform(VIEW[0] + 10, VIEW[0] + VIEW[2] - 10), rng.uniform(60, VIEW[1] + VIEW[3] - 10)
        if free(x, y, r, -box[1] - 8):
            placed.append((x, y, r))
            im = spr[i]
            if rng.random() < 0.5 and getattr(mod, "FLIP", True):
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
                items.append((y, im, x - box[0] - box[2], y + box[1]))
            else:
                items.append((y, im, x + box[0], y + box[1]))
    # ground shadows first, then sprites back to front
    for x, y, r in placed:
        sx, sy = x + r * 0.35, y + r * 0.12
        x0, x1 = int((sx - r * 1.5 - VIEW[0]) * K), int((sx + r * 1.5 - VIEW[0]) * K)
        y0, y1 = int((sy - r - VIEW[1]) * K), int((sy + r - VIEW[1]) * K)
        x0, y0 = max(x0, 0), max(y0, 0)
        gx, gy = c.x[y0:y1, x0:x1], c.y[y0:y1, x0:x1]
        m = edge((1 - np.hypot((gx - sx) / (r * 1.15), (gy - sy) / (r * 0.5))) * r)[..., None] * 0.72
        c.a[y0:y1, x0:x1] = c.a[y0:y1, x0:x1] * (1 - m) + INK_RGB * m
    for _, im, x, y in sorted(items, key=lambda q: q[0]):
        c.paste(im, x, y)


def bake(n):
    level = json.load(open(os.path.join(LEVELS, "level_%02d.json" % n)))
    world = level["world"]
    wd = WORLDS[world]
    seed = 100 + n * 17
    c = Canvas()
    d = path_distance(c, level["paths"])
    paint_ground(c, wd, seed, d)
    getattr(load_props(world), "paint_floor", lambda *_: None)(c, wd, seed, d)
    paint_road(c, wd, seed, d)
    for z in level["modifiers"].get("ice", []):
        paint_ice(c, z, seed)
    pads = [(p[0], p[1]) for p in level["pads"]]
    ends = [level["paths"][i][j] for i in range(len(level["paths"])) for j in (0, -1)]
    place_props(c, level, world, seed, d, pads + [(min(max(x, 0), 1280), min(max(y, 40), 720)) for x, y in ends])
    pad_im, power_im = sprites(f"pads{world}", [(pad_svg(wd), (-40, -36, 80, 76)), (pad_svg(wd, True), (-40, -36, 80, 76))])
    for p in level["pads"]:
        c.paste(power_im if len(p) > 2 and p[2] == 1 else pad_im, p[0] - 40, p[1] - 36)
    paint_ends(c, level, wd)
    im = c.image()
    os.makedirs(os.path.join(OUT, "thumbs"), exist_ok=True)
    im.save(os.path.join(OUT, "level_%02d.webp" % n), quality=84, method=5)
    x0, y0 = int((0 - VIEW[0]) * K), int((64 - VIEW[1]) * K)
    crop = im.crop((x0, y0, x0 + int(1280 * K), y0 + int(656 * K)))
    crop.resize((400, 205), Image.LANCZOS).save(os.path.join(OUT, "thumbs", "level_%02d.webp" % n), quality=84, method=6)
    for sub in ("", "thumbs"):
        import_lossy(os.path.join(OUT, sub, "level_%02d.webp" % n))
    return n


def import_lossy(path):
    """Godot keeps textures lossless unless told otherwise; 50 maps would add 170 MB to the app."""
    path += ".import"
    if not os.path.exists(path):
        text = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=1\ncompress/lossy_quality=0.78\nmipmaps/generate=true\n'
    else:
        text = open(path).read().replace("compress/mode=0", "compress/mode=1").replace("compress/lossy_quality=0.7\n", "compress/lossy_quality=0.78\n")
    open(path, "w").write(text)


def paint_ice(c, z, seed):
    n = noise(c.w, c.h, 26 * K, seed + 71)
    s = z[2] * (0.94 + 0.16 * (n - 0.5)) - np.hypot(c.x - z[0], c.y - z[1])
    c.put(edge(s + 2.4), INK, 0.9)
    c.put(edge(s), "#8fd0ea", 0.9)
    c.put(edge(s) * (1 - shift(edge(s), 4, 4)), "#ffffff", 0.9)
    c.put(edge(s) * (1 - shift(edge(s), -7, -7)) * hatch_lines(c, 4, 1.4), "#2f6f90")
    c.put(edge(s) * _cracks(c, seed + 72, 44, 0.008), "#ffffff")
    gl = np.abs(np.mod(c.x + c.y, 46) - 23)
    c.put(edge(s - 8) * edge(1.6 - gl) * edge((n - 0.5) * 30), "#e8fbff", 0.9)


def paint_ends(c, level, wd):
    seen = []
    for pts in level["paths"]:
        for i, (a, b) in enumerate(((pts[0], pts[1]), (pts[-1], pts[-2]))):
            p = (min(max(a[0], 14), 1266), min(max(a[1], 34), 730))  # half inside a 16:9 screen, whole on wide phones
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 40 and i == q[2] for q in seen):
                continue
            seen.append((*p, i))
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if i == 0:
                svg = ink.group(tunnel_svg(wd["accent"]), rot=ang if abs(ang) < 100 else 0)
                key = f"tunnel{wd['accent']}{ang:.0f}"
            else:
                flip = abs(ang) < 90
                svg = f'<g transform="scale(-1,1)">{gate_svg(wd["accent"])}</g>' if flip else gate_svg(wd["accent"])
                key = f"gate{wd['accent']}{flip}"
            im = sprites(key, [(svg, (-90, -120, 180, 180))])[0]
            c.paste(im, p[0] - 90, p[1] - 120)


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or list(range(1, 51))
    if len(nums) == 1:
        print("baked", bake(nums[0]))
    else:
        with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
            for n in ex.map(bake, nums):
                print("baked", n, flush=True)
