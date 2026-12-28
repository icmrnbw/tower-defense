"""World 2, Bone Dunes: a rust-brown desert that buried a war, an old empire and the beasts before both.

Ground tones come from maps.WORLDS[2]; every prop sits in a drift() of the same sand so it looks dug in.
"""
import math
import random

import ink
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, limb, line, poly, poly_d, poly_s,
                 rect, rivets, shape, skull, smooth_d, spots, trefoil, tube)

SAND = ("#a56d44", "#6a4228", "#2b1911")                 # drift: a step lighter than the ground
BONE = ("#ecd9a8", "#b0966a", "#5a452b")                 # sun-bleached, duller than the road
BONE_FAR = ("#a68c60", "#6d5638", "#33251a")
STONE = ("#d0b081", "#866848", "#3a2a1c")
STONE_FAR = ("#94764f", "#5a4430", "#291c13")
ROCK = ("#b0754a", "#6a4029", "#2c1810")
DRAB = ("#b09c6c", "#675837", "#2b2314")                 # army paint after ten summers
CACTUS = ("#a3a066", "#575a34", "#252611")
RAG = ("#c2543c", "#7f211b", "#360b0c")
CANVAS = ("#c8ab78", "#7d6343", "#382819")
BAG = ("#cdae76", "#7f643e", "#392917")
CHAR = ("#7a6656", "#33291f", "#17110d")
EMBER = "#ff7a14"


# ---------------------------------------------------------------- helpers

def taper(pts, ws, mat, cap=(False, False), **kw):
    """Curved form along pts, `ws` = widths spread evenly along it: ribs, horns, trunks. cap rounds an end."""
    fine = ink._sample(pts)
    n = len(fine)
    left, right = [], []
    for i, (x, y) in enumerate(fine):
        x0, y0 = fine[max(0, i - 1)]
        x1, y1 = fine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        t = i / (n - 1) * (len(ws) - 1)
        k = min(int(t), len(ws) - 2)
        r = (ws[k] + (ws[k + 1] - ws[k]) * (t - k)) / 2
        left.append((x + nx * r, y + ny * r))
        right.append((x - nx * r, y - ny * r))

    def arc(i, p, q, sign):
        (x, y), r = fine[i], math.hypot(p[0] - q[0], p[1] - q[1]) / 2
        a = math.atan2(p[1] - y, p[0] - x)
        return [(x + r * math.cos(a + sign * math.pi * j / 7), y + r * math.sin(a + sign * math.pi * j / 7)) for j in range(1, 7)]

    pts = left + (arc(n - 1, left[-1], right[-1], -1) if cap[1] else []) + right[::-1]
    pts += arc(0, right[0], left[0], -1) if cap[0] else []
    w = sum(ws) / len(ws)
    kw.setdefault("sh", max(0.6, w * 0.24))
    kw.setdefault("hl", max(0.5, w * 0.13))
    kw.setdefault("hatch", w > 6)
    kw.setdefault("sw", 1.4)
    return shape(poly_d(pts), mat, **kw)


_clips = [0]


def clip(d, svg):
    """Paint svg only inside the path d."""
    _clips[0] += 1
    return f'<clipPath id="pk{_clips[0]}"><path d="{d}"/></clipPath><g clip-path="url(#pk{_clips[0]})">{svg}</g>'


def drift(x, y, w, h, seed=1, mat=SAND, stones=3):
    """Wind-blown sand heaped against a prop: lit crest, hatched lee side, no outline at the toe."""
    rng = random.Random(seed)
    pk = rng.uniform(-0.3, 0.1)
    top = [(-1, 0.1), (-0.78, -0.3), (-0.45 + pk * 0.4, -0.78), (pk, -1), (0.36, -0.7), (0.7, -0.24), (1.06, 0.12)]
    toe = [(0.72, 0.44), (0.3, 0.38), (0.05, 0.62), (-0.35, 0.46), (-0.75, 0.52)]
    pts = [(x + px * w, y + py * h * rng.uniform(0.88, 1.12)) for px, py in top + toe]
    s = shape(smooth_d(pts), mat, sw=0, sh=max(0.8, h * 0.16), hl=max(0.8, h * 0.13))
    s += brush(pts[1:7], 1.5)
    s += brush([(x + w * 0.2, y - h * 0.05), (x + w * 0.45, y - h * 0.2), (x + w * 0.75, y + h * 0.1)], 1.1)
    for _ in range(stones):
        px, r = x + rng.uniform(-0.9, 0.95) * w, rng.uniform(1.2, 2.4)
        s += pebble(px, y + rng.uniform(0.25, 0.6) * h, r)
    return s


def pebble(x, y, r, mat=ROCK):
    return poly([(x - r, y), (x - r * 0.5, y - r), (x + r * 0.6, y - r * 0.8), (x + r * 1.1, y + r * 0.2), (x, y + r * 0.5)], mat,
                sw=0.9, sh=r * 0.35, hl=0.5, hatch=False)


def flame(x, y, s, lean=0.0):
    """Hard-edged comic fire, base at (x, y), about 2.2*s tall."""
    def tongue(k, dx=0.0):
        p = [(-0.62, -0.1), (-0.78, -0.75), (-0.42, -1.15), (-0.5, -1.65), (0.02 + lean * 0.4, -1.3), (0.2 + lean, -2.25), (0.5, -1.35),
             (0.72, -1.55), (0.78, -0.7), (0.5, -0.05), (0, 0.1)]
        return smooth_d([(x + (px * k + dx) * s, y + py * k * s) for px, py in p], True, 0.9)
    return (f'<circle cx="{x}" cy="{y - s:.1f}" r="{s * 2.1:.1f}" fill="{EMBER}" opacity="0.14"/>'
            + shape(tongue(1.0), ("#ff7a14", "#c23c08", "#a02806"), sw=1.3, sh=0, hl=0) + flat(tongue(0.74), "#ff8a1e") + flat(tongue(0.42, 0.04), "#ffe08a"))


def horned_skull(x, y, s, mat=BONE):
    """Long-horned steer skull seen from the front, sunk to the nose."""
    out = taper([(x - s * 0.5, y - s * 0.75), (x - s * 1.5, y - s * 0.85), (x - s * 2.1, y - s * 1.7)], [s * 0.5, s * 0.36, 0.3], mat)
    out += taper([(x + s * 0.5, y - s * 0.75), (x + s * 1.45, y - s * 0.7), (x + s * 2.2, y - s * 1.35)], [s * 0.5, s * 0.36, 0.3], mat)
    out += blob([(x - s * 0.75, y - s * 0.85), (x, y - s * 1.12), (x + s * 0.75, y - s * 0.85), (x + s * 0.72, y - s * 0.3), (x + s * 0.36, y + s * 0.3),
                 (x + s * 0.4, y + s * 1.0), (x - s * 0.4, y + s * 1.0), (x - s * 0.36, y + s * 0.3), (x - s * 0.72, y - s * 0.3)], mat, sh=s * 0.2)
    for k in (-1, 1):
        out += flat(smooth_d([(x + k * s * 0.7, y - s * 0.5), (x + k * s * 0.28, y - s * 0.42), (x + k * s * 0.34, y - s * 0.02), (x + k * s * 0.62, y - s * 0.12)]), INK)
        out += flat(ell_d(x + k * s * 0.16, y + s * 0.62, s * 0.1, s * 0.22), INK)
    return out + brush([(x - s * 0.1, y - s * 0.95), (x + s * 0.12, y - s * 0.6), (x, y - s * 0.3)], 1.2)


# ---------------------------------------------------------------- small props

def ribcage():
    """A beast big enough to camp in: pairs of ribs like a ruined tunnel."""
    s = flat(ell_d(3, 0, 31, 9), INK)
    for i, (x, y, k, h) in enumerate(((21, -5, 0.72, 30), (9, -2, 0.86, 38), (-5, 1, 1.0, 45), (-20, 5, 1.05, 40))):
        far = BONE_FAR if i < 2 else BONE
        right = [(x + 13 * k, y), (x + 19 * k, y - h * 0.45), (x + 11 * k, y - h * 0.86), (x + 1, y - h)]
        if i == 3:      # snapped off
            right = right[:2] + [(x + 18 * k, y - h * 0.55)]
        s += taper(right, [6 * k, 5.4 * k, 4.4 * k, 1.2 if i < 3 else 4.6], BONE_FAR)
        s += taper([(x - 12 * k, y + 2), (x - 20 * k, y - h * 0.42), (x - 13 * k, y - h * 0.84), (x - 1, y - h * 1.02)], [6.6 * k, 6 * k, 4.8 * k, 1.0], far)
    return s + drift(-28, 7, 15, 7, 3) + drift(14, 5, 26, 7, 8, stones=4)


def rib_claws():
    s = ""
    for x, h, w in ((22, 24, 4.4), (11, 32, 5.2), (-2, 36, 5.8), (-15, 28, 5.2)):
        s += taper([(x, 3), (x + 6, -h * 0.5), (x, -h * 0.9), (x - 9, -h)], [w * 1.2, w, w * 0.7, 0.4], BONE)
    for x in (-19, -9, 2, 13, 22):
        s += blob([(x - 5, 5), (x - 4, 0), (x, -3), (x + 4, 0), (x + 5, 5)], BONE_FAR, sh=1.1, sw=1.2)
    return s + drift(2, 7, 32, 6, 5)


def cactus():
    """Saguaro that has collected a head."""
    s = taper([(-1, -17), (-13, -17), (-15, -24), (-14, -34)], [6, 7, 7, 5.6], CACTUS, cap=(False, True), hatch=False)
    s += taper([(1, -11), (13, -12), (16, -19), (15, -27)], [6, 7, 6.6, 6], CACTUS, cap=(False, True), hatch=False)
    s += taper([(1, 4), (0, -18), (-1, -47)], [9.5, 11.6, 8.6], CACTUS, cap=(False, True), sh=2.4)
    for dx, y0, y1 in ((-2.6, -2, -45), (1.2, 0, -48)):
        s += brush([(dx, y0), (dx - 0.4, (y0 + y1) / 2), (dx - 0.6, y1)], 1.4)
    for x, y, a in ((-6, -7, 200), (-6.4, -11, 160), (-6.4, -27, 195), (-6, -33, 170), (-5.8, -40, 205), (-18.8, -23, 170), (-18.4, -29, 200), (-15, -37.6, 260),
                    (-12, -37, 300), (6.8, -29, -10), (6.4, -36, 15), (5.4, -43, -25), (6, -3, 0), (19.8, -17, 10), (19.4, -23, -20), (-3, -52, 250), (2, -52, 290)):
        r = math.radians(a)
        s += line(f"M{x},{y} l{2.3 * math.cos(r):.1f},{2.3 * math.sin(r):.1f}", 0.9)
    s += group(skull(15.5, -32, 6.4, BONE), rot=9, about=(15, -32)) + brush([(11, -28), (17, -26.5), (20, -28)], 1.5)
    s += flat(smooth_d([(-3, -12), (1, -15), (4, -10), (2, -5), (-2, -6)]), INK)      # rotten hole
    return s + drift(0, 5, 14, 6, 4)


def prickly():
    s = ""
    for x, y, rx, ry, a in ((9, -21, 6, 8, 24), (-10, -18, 6.4, 8.6, -30), (0, -26, 5.6, 7.6, -4), (8, -9, 7.4, 9, 26), (-3, -11, 8.6, 11, -8)):
        s += ell(x, y, rx, ry, CACTUS, rot=a, sw=1.5)
        for k in range(5):
            t = math.radians(-160 + 35 * k + a)
            px, py = x + rx * math.cos(t), y + ry * math.sin(t)
            s += line(f"M{px:.1f},{py:.1f} l{2.6 * math.cos(t):.1f},{2.6 * math.sin(t):.1f}", 0.9)
        s += "".join(circ(x + dx, y + dy, 0.6, CACTUS[0], sw=0, sh=0, hl=0) for dx, dy in ((-2.4, -2), (1, -4), (0.6, 1.4), (-2, 3)))
    s += circ(2, -34, 2.2, "ember", sw=1.1, sh=0.8, hl=0.4) + circ(13, -29, 1.9, "ember", sw=1.1, sh=0.8, hl=0.4)
    return s + drift(0, 3, 17, 6, 9) + group(skull(-13, 1, 4.6, BONE), rot=-16, about=(-13, 1))


def tank():
    b = blob([(-35, -1), (-31, -13), (25, -14), (35, -5), (29, 7), (-28, 8)], "gunmetal", tension=0.6, sh=2.6)
    for x in (-24, -11.5, 1, 13.5, 25):
        b += circ(x, -1, 5.6, DRAB, sh=1.4) + circ(x, -1, 1.7, "gunmetal", sw=0.8, sh=0, hl=0)
    b += "".join(line(f"M{x},-14.5 v3.4", 1.5) for x in range(-28, 28, 6))
    b += poly([(-38, -10), (-29, -20), (21, -21), (37, -13), (34, -8), (-35, -7)], DRAB, sh=2.6)
    b += taper([(12, -29), (30, -27), (51, -20)], [5.6, 4.8, 4.6], "iron") + rect(48, -24, 7, 8, "iron", r=1.5, sh=2)
    b += blob([(-18, -20), (-16, -32), (-6, -37), (9, -36), (18, -29), (17, -20)], DRAB, tension=0.55, sh=4)
    b += flat(ell_d(-3, -36, 7.4, 2.8), INK) + brush([(-8, -35.6), (-3, -34), (2, -35.6)], 1.7, EMBER)
    b += group(ell(-12, -41, 2.6, 6.4, DRAB, sh=1.2), rot=-22, about=(-12, -36))
    b += skull(5, -27, 3.8, ("#fff2cf", "#c7b48c", "#7a6946"))
    b += brush([(-14, -22), (-10, -27), (-12, -31)], 1.4) + spots(25, -15, 6, 5, 1.1) + line("M-28,-15 h9 M-28,-11.5 h9", 1.3)
    b += taper([(-20, -19), (-26, -36), (-24, -50)], [1.6, 1.2, 0.8], "iron", sw=1)                  # antenna with a rag
    b += blob([(-24, -51), (-31, -49), (-38, -52), (-48, -47), (-41, -46), (-45, -40), (-34, -43), (-25, -43)], RAG, tension=0.6, sh=1.4)
    smoke = brush([(-7, -35), (-3, -44), (-9, -53), (-4, -66)], 4.4) + brush([(-3, -36), (4, -46), (1, -56), (6, -62)], 2.6)
    s = flat(ell_d(2, 4, 40, 9), INK) + group(smoke + b, rot=-9, about=(0, 0), dy=1)
    return s + drift(-26, 9, 21, 13, 12, stones=4) + drift(20, 8, 24, 6, 7)


def truck():
    b = rect(-30, -11, 62, 5, "gunmetal", sh=1.4)
    for x in (9, 20, 31):                                       # hoops of the canvas top
        b += line(f"M{x},-20 V-34 Q{x - 3},-43 {x - 10},-44", 4.2) + line(f"M{x},-20 V-34 Q{x - 3},-43 {x - 10},-44", 1.7, "#8a7a5c")
    b += poly([(12, -46), (24, -43), (33, -35), (33, -22), (29, -27), (27, -19), (22, -29), (19, -24), (16, -36), (10, -34)], CANVAS, sh=2.4)
    b += poly([(3, -21), (36, -21), (36, -9), (3, -9)], "wood", sh=2) + line("M4,-15 H35 M14,-21 V-9 M25,-21 V-9", 1.3)
    b += poly([(-15, -8), (-16, -23), (-9, -38), (3, -38), (4, -8)], DRAB, sh=3)
    b += flat(poly_d([(-12.6, -24), (-7.4, -34.6), (0.4, -34.6), (0.4, -24)]), INK) + skull(-4.5, -27, 4.2, BONE)
    b += line("M-12,-24 L-8,-30 L-10,-33 M0,-34 l-3,3", 0.9, "#c9d0c0")
    b += poly([(-37, -8), (-37, -20), (-31, -24), (-15, -23), (-14, -8)], DRAB, sh=2.4) + line("M-33,-21 V-10 M-30,-21.5 V-10 M-27,-21.5 V-10", 1.4)
    b += circ(-37, -16, 3.2, "brass", sh=1) + spots(-8, -13, 6, 6, 1.0, "#8f4a26")
    for x in (-24, 20):
        b += circ(x, -3, 8.4, "gunmetal", sh=2.2) + circ(x, -3, 3.6, "rust", sw=1, sh=1)
    b += blob([(-36, -7), (-31, -14), (-18, -14), (-12, -7), (-17, -8), (-24, -11.5), (-31, -8)], DRAB, tension=0.7, sh=1.2)
    s = flat(ell_d(2, 4, 38, 9), INK) + group(b, rot=-11, about=(0, 0), dy=1)
    return s + drift(-25, 9, 22, 12, 21, stones=4) + drift(23, 7, 18, 6, 6)


def bag(x, y, rot=0.0, w=14, h=7.4, mat=BAG):
    b = blob([(-w * 0.5, 0), (-w * 0.44, -h * 0.4), (0, -h * 0.52), (w * 0.44, -h * 0.42), (w * 0.52, 0), (w * 0.43, h * 0.42), (0, h * 0.5), (-w * 0.43, h * 0.42)],
             mat, tension=0.8, sh=1.7, sw=1.4)
    b += brush([(-w * 0.3, -h * 0.1), (0, h * 0.06), (w * 0.24, -h * 0.05)], 0.9)
    return group(b, x, y, rot=rot)


def sandbags():
    s = flat(ell_d(1, 0, 27, 11), INK)
    for a in (200, 232, 262, 292, 326):                         # back of the ring
        r = math.radians(a)
        s += bag(25 * math.cos(r), -3 + 9 * math.sin(r), rot=8 * math.cos(r), mat=(BAG[1], "#5d482c", "#2a1d11"))
    s += limb((2, -4), (4, -22), 3, 2.6, "iron") + limb((-6, 0), (4, -20), 2.4, 2, "iron") + limb((12, 0), (4, -20), 2.4, 2, "iron")
    gun = rect(-4, -4, 17, 7.4, "gunmetal", r=1, sh=1.6) + limb((-4, -0.6), (-19, -0.6), 5.4, 5, "iron") + limb((-19, -0.6), (-27, -0.6), 2.4, 2.4, "iron")
    gun += line("M-7,-2.6 v4 M-11,-2.6 v4 M-15,-2.6 v4", 1.2) + rect(13, -2.6, 5, 2.4, "wood", sw=1.1)
    s += group(gun, 3, -25, rot=24)
    s += group(skull(16, -15, 5.4, BONE) + blob([(9, -16), (10, -22), (16, -25), (22, -22), (23.4, -16), (16, -18)], DRAB, tension=0.8, sh=1.6), rot=17, about=(16, -12), dx=4, dy=2)
    for x, y, a in ((-26, 1, 14), (-14, 6.5, 6), (0, 8.6, -2), (14, 6.6, -8), (27, 1.6, -14), (-21, -4, 8), (-8, 0.4, 5), (6, 1.4, -4), (-15, -7.6, 2)):
        s += bag(x, y, a)
    return s + drift(-20, 11, 15, 5, 2) + drift(20, 10, 15, 5, 14)


def _column(h, mat=STONE, w=15):
    """Fluted broken shaft standing on y = 0."""
    d = poly_d([(-w / 2, 0), (-w / 2 + 0.8, -h), (-w * 0.2, -h - 5), (w * 0.06, -h + 1), (w * 0.3, -h - 8), (w / 2 - 0.8, -h - 3), (w / 2, 0)])
    s = shape(d, mat, sw=1.8, sh=3.0, hl=1.6, hatch=False)
    for k in (-0.24, 0.04):
        s += brush([(k * w, -1), (k * w + 0.3, -h * 0.5), (k * w, -h + 3)], 1.7, taper=(0.8, 0))
    return s


def pillar():
    s = poly([(-15, 5), (-16, -3), (13, -5), (16, 3), (6, 8)], STONE, sh=2.4) + poly([(-11, -2), (-11, -8), (11, -9), (11, -2)], STONE, sh=1.8)
    s += group(_column(40), 0, -7, rot=-4) + skull(-1.8, -28, 5.4, STONE)
    s += brush([(5, -42), (-1, -37), (3, -33), (-4, -20)], 1.7)
    s += group(ell(0, 0, 6.2, 8.4, STONE, sh=2) + line(ell_d(-0.6, -0.4, 3, 4.4), 1.2), 20, 1, rot=24)
    return s + drift(-9, 7, 15, 6, 11) + drift(16, 8, 13, 5, 3)


def fallen_pillar():
    s = ""
    for x, y, a, l, w in ((19, -7, -12, 17, 17), (-1, -8, 4, 19, 18), (-23, -5, 13, 16, 18)):
        b = poly([(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2 + 1, w / 2), (-l / 2, w / 2)], STONE, sh=3, hatch=False)
        b += "".join(line(f"M{-l / 2 + 3},{k * w} H{l / 2 - 1}", 1.5) for k in (-0.24, 0.06))
        b += ell(-l / 2, 0, 5, w / 2, (STONE[0], "#a5835a", STONE[2]), sh=1.4, hatch=False) + line(ell_d(-l / 2, 0, 2.4, w * 0.25), 1.2)
        s += group(b, x, y, rot=a)
    s += brush([(-2, -16), (3, -9), (0, -4), (5, 0)], 1.6)
    return s + drift(-10, 5, 22, 6, 15) + drift(22, 5, 14, 6, 5)


def _vulture_bird():
    """The bird alone, claws on (-4, -26)."""
    W = ("#8a7a84", "#3a2f3a", "#1a141c")
    pink, beak = ("#d9957c", "#96594a", "#48231f"), ("#e0c27a", "#93733a", "#4a3416")
    s = poly([(3, -29), (12, -16), (9, -12), (6.6, -15), (3, -12), (-1, -26)], W, sh=1.2)                                 # tail
    s += blob([(-8, -27), (-11, -37), (-7, -49), (2, -57), (11, -53), (14, -40), (10, -27), (2, -24)], W, sh=2.6)
    s += brush([(-3, -44), (4, -38), (4, -27)], 1.6) + brush([(3, -49), (9, -40), (8, -28)], 1.5)
    s += line("M-6,-27 v3.4 M-2,-26 v3.4", 2.4, "#a5803a")
    s += taper([(-1, -51), (-9, -60), (-17, -59), (-20, -50)], [6, 5, 4.6, 4.6], pink, sw=1.4)
    s += blob([(-12, -44), (-12, -50), (-7, -55), (1, -59), (7, -54), (3, -49), (-3, -44), (-6, -40)], ("#e6d6b4", "#a5946f", "#574a38"), sh=1.4, hatch=False)
    s += brush([(-9, -47), (-6, -45)], 1.2) + brush([(-5, -51), (-2, -48)], 1.2) + brush([(0, -55), (3, -51)], 1.2)
    s += ell(-21, -49, 5.2, 4.6, pink, sh=1.1, sw=1.4)
    s += blob([(-22, -52), (-29, -51), (-32, -45.4), (-30.6, -41.4), (-27.6, -45.4), (-21, -46)], beak, tension=0.6, sh=0.9, sw=1.3)
    return s + glow(-21.6, -50.2, 1.4, EMBER, "#ffe08a", 2.0)


def vulture():
    """Waiting. It has time."""
    s = limb((2, 4), (0, -27), 6, 5, "wood") + limb((-13, -25), (13, -27.5), 4, 3.4, "wood")
    s += line("M10.6,-26 v9", 1.8) + line("M10.6,-26 v9", 0.7, "#8f979d") + group(skull(11, -13, 3.8, BONE), rot=8, about=(10, -17))
    s += brush([(-2, -4), (0, -12), (-1, -20)], 1.2) + _vulture_bird()
    return group(s, scale=0.8) + drift(0, 5, 11, 5, 6)


def tent():
    """Nobody sleeps here. Something looks out."""
    s = line("M-10,-39 L-37,7 M-10,-39 L24,-34", 1.4) + limb((-37, 8), (-34, 1), 2.6, 2, "wood", sw=1.1)
    s += limb((21, -8), (22, -38), 2.8, 2.4, "wood", sw=1.2)
    side = smooth_d([(-10, -36), (6, -30), (22, -33), (28, -14), (36, 2), (27, 4), (22, 1), (14, 6), (8, 9), (0, -14)], True, 0.35)
    s += shape(side, CANVAS, sh=3.6, sw=1.8)
    s += brush([(6, -29), (12, -12), (16, 4)], 1.5) + brush([(18, -31), (24, -14), (29, 1)], 1.3)
    s += flat(poly_d([(13, -23), (19, -25), (21, -15), (17, -17), (15, -12)]), INK)
    s += poly([(20, -10), (28, -11), (30, -3), (22, -2)], ("#a06a4a", "#6b3f2c", "#33190f"), sh=1, sw=1.1) + line("M19,-8 l3,1 M20,-4.6 l3,.6 M27,-12 l.6,3 M29,-7 l2.6,-.4", 0.9)
    s += flat(poly_d([(-10, -36), (-28, 7), (8, 9)]), INK)
    s += eye(-13.8, -7, 1.6, EMBER, 0.24) + eye(-7.4, -7, 1.6, EMBER, -0.24)
    s += blob([(-10, -37), (-32, 7), (-24, 8), (-21, 2), (-17, -8), (-13, -20)], CANVAS, tension=0.3, sh=1.8)
    s += blob([(-10, -37), (10, 9), (3, 8), (1, 0), (-5, -6), (-4, -14), (-9, -20)], CANVAS, tension=0.3, sh=1.8)
    s += limb((-10, -30), (-9, -47), 3, 2.4, "wood", sw=1.2) + skull(-9, -49, 4.2, BONE)
    return s + drift(20, 7, 22, 7, 19) + drift(-26, 9, 13, 5, 2)


def _drum(mat, h=20, w=14, sh=2.8):
    s = rect(-w / 2, -h, w, h, mat, r=1.6, sh=sh) + line(f"M{-w / 2},{-h * 0.68} h{w} M{-w / 2},{-h * 0.34} h{w}", 1.5)
    return s + ell(0, -h, w / 2, 2.7, mat, sh=0.7, hatch=False)


def oil_drums():
    s = flat(smooth_d([(-33, 7), (-20, 0), (0, 2), (18, 1), (33, 6), (24, 12), (4, 10), (-12, 14), (-26, 12)]), INK)
    s += flat(smooth_d([(-28, 8), (-19, 5), (-9, 7), (-14, 10), (-24, 10.6)]), "#3d2f45") + line("M-25,8 q5,-2 9,-1", 1.1, "#a07ab0")
    s += group(_drum("rust", 21), -3, -2) + flat(ell_d(-3, -23, 5.4, 1.9), INK) + flame(-3, -22, 6, 0.12)
    s += group(_drum(("#8a8f7a", "#4d5342", "#22261c"), 20), 13, 3, rot=5) + trefoil(12.6, -7, 3.2, "#c98f1c")
    s += group(_drum("rust", 20, 14), -13, 8, rot=-78) + flat(ell_d(-31.5, 4.6, 1.8, 3), INK)
    return s + drift(16, 9, 18, 5, 4)


def frond(x, y, a, l, droop, mat, seed=0):
    """Burnt palm leaf: a bent rib with ragged leaflets, longer on the side that hangs."""
    rng = random.Random(seed)
    n = 11
    rib = [(x + math.cos(a) * l * i / n, y + math.sin(a) * l * i / n + droop * (i / n) ** 2) for i in range(n + 1)]
    up, down = [], []
    for i, (px, py) in enumerate(rib):
        (ax, ay), (bx, by) = rib[max(0, i - 1)], rib[min(n, i + 1)]
        L = math.hypot(bx - ax, by - ay) or 1
        tx, ty = (bx - ax) / L, (by - ay) / L
        k = math.sin(math.pi * min(1, 0.2 + 0.8 * i / n)) * (1 if i % 2 else 0.16)
        for side, out in ((1, up), (-1, down)):
            nx, ny = -ty * side, tx * side
            r = max(1.3, k * (6.4 + 3.6 * ny) * rng.uniform(0.75, 1.25))
            out.append((px + nx * r + tx * r * 0.7, py + ny * r + ty * r * 0.7))
    s = shape(poly_d(up + [(rib[-1][0] + 1, rib[-1][1] + 2)] + down[::-1]), mat, sw=1.4, sh=1.0, hl=0.9, hatch=False)
    return s + brush([rib[0], rib[n // 2], rib[-1]], 1.2, taper=(1, 0))


LEAF = ("#9a7440", "#553a20", "#24170d")


def _palm_trunk(pts, ws):
    s = taper(pts, ws, CHAR, sh=2.2)
    fine = ink._sample(pts)
    for i in range(2, len(fine) - 1, 3):
        (x, y), t = fine[i], i / len(fine)
        w = ws[0] + (ws[-1] - ws[0]) * t
        s += brush([(x - w * 0.5, y - 1), (x, y + 1), (x + w * 0.5, y - 1)], 1.3, taper=(0.6, 0.6))
    return s


def palm():
    pts = [(-3, 4), (-6, -18), (2, -40), (10, -55)]
    s = _palm_trunk(pts, [10, 7.6, 6.4, 6])
    s += glow_line("M-6,-8 l2,-5 l-2.4,-4 l2.6,-5", EMBER, 1.3, "#ffe08a") + glow_line("M-1,-33 l2,-4 l-.6,-3", EMBER, 1.1, "#ffe08a")
    for i, (a, l, dr) in enumerate(((-2.2, 24, 8), (-0.95, 25, 9), (-1.55, 17, 2), (-3.0, 17, 30), (0.05, 16, 30), (-2.7, 33, 25), (-0.4, 34, 24))):
        s += frond(10, -56, a, l, dr, LEAF, i + 3)
    s += circ(7, -53, 2.6, CHAR, sh=0.8, sw=1.2) + circ(12, -52, 2.8, CHAR, sh=0.8, sw=1.2)
    return s + drift(-3, 5, 15, 6, 13)


def palm_snapped():
    s = _palm_trunk([(4, 4), (6, -14), (3, -32)], [10, 8, 7.4])
    s += poly([(-1, -30), (-2, -38), (1.4, -34), (3, -42), (5, -35), (8, -39), (7, -30)], CHAR, sh=1.2, sw=1.4)
    s += glow_line("M5,-26 l-2,5 l3,4 l-2,5", EMBER, 1.2, "#ffe08a")
    s += _palm_trunk([(3, -31), (-13, -21), (-26, 1)], [6, 6.4, 6])
    for i, (a, l, dr) in enumerate(((-2.5, 19, 15), (2.8, 20, 6), (-1.3, 15, 6), (-0.5, 17, 14))):
        s += frond(-25, 0, a, l, dr, LEAF, i + 21)
    return s + drift(4, 5, 15, 6, 17) + drift(-26, 9, 14, 4, 5)


def steer():
    return group(horned_skull(0, -5, 9.5), rot=-11, about=(0, 0)) + drift(1, 7, 17, 7, 6)


STRATA = ("#c08658", "#74482e", "#2f1a11")


def _layers(d, ys, w, rng):
    """Bent strata lines clipped to the rock."""
    s = ""
    for y, lw in ys:
        s += line(f"M{-w},{y} l{w * 0.7:.1f},{rng.uniform(-1, 2):.1f} l{w * 0.5:.1f},{rng.uniform(-2.4, 0.4):.1f} l{w:.1f},{rng.uniform(0, 2):.1f}", lw)
    return clip(d, s)


def hoodoo():
    """Wind-carved pillar with a cap stone that should have fallen long ago."""
    rng = random.Random(4)
    pts = [(-12, 5), (-9, -6), (-5, -13), (-6, -20), (-15, -25), (-14, -33), (-5, -38), (6, -36), (15, -31), (16, -25), (7, -20), (5, -13), (9, -5), (14, 5)]
    s = poly(pts, STRATA, sh=3) + _layers(poly_d(pts), ((-29, 1.4), (-22, 1.8), (-10, 1.4), (-3, 1.2)), 18, rng)
    s += poly_s([(-14, -24.4), (-6, -21), (6, -20.6), (15, -24.6), (7, -18), (5, -13), (1, -17), (-5.4, -15)], INK)
    return s + brush([(-3, -37), (0, -32), (-2, -27)], 1.3) + drift(-1, 6, 17, 6, 12) + pebble(15, 6, 3.4) + pebble(-14, 9, 2.4)


def boulders():
    rng = random.Random(9)
    a = [(3, 3), (1, -10), (7, -19), (15, -17), (21, -8), (22, 4)]
    b = [(-20, 5), (-21, -4), (-13, -13), (-3, -14), (6, -7), (9, 5), (-6, 8)]
    s = poly(a, STRATA, sh=2.8) + _layers(poly_d(a), ((-12, 1.4), (-5, 1.2)), 24, rng) + poly(b, STRATA, sh=2.8)
    s += _layers(poly_d(b), ((-8, 1.4), (-1, 1.6)), 24, rng) + brush([(-11, -13), (-7, -6), (-10, 0), (-6, 5)], 1.5)
    return s + drift(8, 6, 17, 5, 5) + pebble(-22, 7, 3) + pebble(-16, 10, 1.8)


def scrub(seed):
    """Thorn bush, more thorn than bush."""
    rng = random.Random(seed)
    s = ""
    for i in range(11):
        a = math.radians(-168 + 15.6 * i + rng.uniform(-7, 7))
        l = rng.uniform(9, 16)
        x1, y1 = math.cos(a) * l, 2 + math.sin(a) * l * 0.85
        col = INK if i % 2 else rng.choice(["#a5793f", "#7f5a30", "#8a4a26"])
        s += brush([(0, 2), (x1 * 0.5 + rng.uniform(-1, 1), y1 * 0.6 - 1), (x1, y1)], 2.5, col, taper=(0.9, 0))
        s += brush([(x1 * 0.55, y1 * 0.62), (x1 * 0.6 + 3 * rng.choice((-1, 1)), y1 * 0.9 - 2)], 1.6, col, taper=(0.8, 0))
    return s + brush([(-8, 3), (0, 4.4), (9, 3)], 1.8)


def ripples(seed):
    """Wind marks: tie the bigger things to the ground."""
    rng = random.Random(seed)
    s = ""
    for i in range(4):
        y, x, w = (-7, -4, 5, 8)[i], rng.uniform(-5, 5), rng.uniform(8, 13)
        col = "#8f5c37" if i % 2 else "#1d110b"
        s += brush([(x - w, y + 1), (x - w * 0.35, y - 1), (x + w * 0.3, y + 0.6), (x + w, y - 0.6)], 1.5, col)
    return s + drift(2, 0, 8, 2.6, seed, stones=1) + pebble(rng.uniform(-12, -8), 6, 1.8)


def scatter():
    """What the vultures left."""
    s = group(limb((-9, 0), (7, 0), 2.6, 2.4, BONE, sw=1.1) + "".join(circ(x, y, 1.8, BONE, sw=1, sh=0.4, hatch=False) for x in (-9.6, 7.6) for y in (-1.3, 1.3)), 4, 2, rot=14)
    for i, x in enumerate((-11, -7, -3)):
        s += taper([(x, 1), (x + 2.4, -5), (x - 1, -9 + i)], [2.4, 2.2, 0.4], BONE, sw=1.1)
    return s + group(skull(8, -5, 4.4, BONE), rot=22, about=(8, -5)) + drift(-6, 3, 10, 3, 2, stones=2)


def sign():
    s = limb((-1, 4), (2, -29), 3.6, 3.2, "iron") + rivets([(1.6, -36)], 1)
    b = poly([(-14, -22), (0, -46), (14, -22)], ("#ffd766", "#b58418", "#5a3b08"), sh=2.4, sw=1.8) + trefoil(0, -29.4, 5)
    b += circ(6.8, -26, 1.3, INK, sw=0, sh=0, hl=0) + circ(-7.4, -25, 1.1, INK, sw=0, sh=0, hl=0) + brush([(2, -44), (-1, -39), (1, -36)], 1.1)
    s += group(b, rot=13, about=(1, -28)) + flat(poly_d([(-6, -20), (-4, -14), (-3, -20)]), "#8f4a26")
    return s + drift(0, 5, 11, 5, 3) + group(skull(-9, 4, 3.8, BONE), rot=-12, about=(-9, 4))


def totem():
    """Skulls threaded on a stake with a rag that used to be a flag."""
    s = limb((0, 4), (1, -47), 4, 2.6, "wood") + poly([(-0.8, -46), (1, -55), (2.8, -46)], "wood", sh=0.6, sw=1.2)
    s += blob([(2, -43), (12, -45), (21, -40), (17, -36), (21, -30), (12, -33), (9, -27), (3, -34)], RAG, tension=0.4, sh=1.8)
    s += limb((-9, -24), (10, -26), 2.6, 2.4, BONE, sw=1.2)
    s += group(skull(-0.4, -10, 5.8, BONE_FAR), rot=8, about=(0, -10)) + group(skull(0.8, -20.6, 5.8, BONE), rot=-10, about=(0, -20)) + group(skull(0.4, -32.6, 6.6, BONE), rot=5, about=(0, -32))
    s += line("M-8,-24 q-2,5 -1,9 M9,-25 q3,4 1,10", 1.3) + group(limb((0, 0), (0, 5), 2, 1.6, BONE, sw=1), -9, -15) + group(limb((0, 0), (0, 6), 2, 1.6, BONE, sw=1), 10, -15)
    return s + drift(0, 5, 13, 6, 8)


# ---------------------------------------------------------------- landmarks

def leviathan():
    """Whatever this was, the desert needed a thousand years to swallow it, and is not done."""
    s = flat(ell_d(6, 4, 76, 17), INK)
    spine = [(-24, -30), (-10, -52), (14, -69), (42, -62), (62, -36), (75, 2)]
    fine = ink._sample(spine)
    at = [fine[int(t * (len(fine) - 1))] for t in (0.24, 0.35, 0.46, 0.57, 0.68, 0.79)]
    for i, (x, y) in enumerate(at):                             # far side
        s += taper([(x + 6, y + 4), (x + 15, y * 0.55), (x + 12, y * 0.2), (x + 5, 2)], [4.4, 4.4, 3.8, 1.6], BONE_FAR, sh=1.4)
    for i, (x, y) in enumerate(at):
        w = 7.4 - 0.5 * i
        pts = [(x, y + 2), (x + 7, y * 0.62), (x + 4, y * 0.26), (x - 7, 8)]
        if i == 3:                                             # snapped short
            pts = [(x, y + 2), (x + 6, y * 0.7), (x + 6.5, y * 0.5)]
        s += taper(pts, [w, w, w * 0.86, w * (0.5 if i != 3 else 0.9)], BONE, sh=1.9)
    for i in range(12):                                        # vertebrae with their thorns
        t = i / 11
        j = int((0.02 + 0.93 * t) * (len(fine) - 2))
        (x, y), (x2, y2) = fine[j], fine[j + 1]
        a, r = math.degrees(math.atan2(y2 - y, x2 - x)), 7.2 - 3.6 * abs(t - 0.4) - 1.6 * t
        v = poly([(-r * 0.45, -r * 0.5), (r * 0.5 - r * 0.9, -r * 2.1), (r * 0.6, -r * 0.5)], BONE, sh=r * 0.16) + blob([(-r * 0.8, -r * 0.7), (r * 0.75, -r * 0.8), (r * 0.6, r * 0.7), (-r * 0.7, r * 0.8)], BONE, sh=r * 0.26, sw=1.5)
        s += group(v, x, y, rot=round(a, 1))
    x, y = at[3][0] + 3.4, at[3][1] * 0.44                      # a lantern on the snapped rib: somebody camps in here
    s += line(f"M{x},{y - 5} V{y + 5}", 1.6) + glow(x, y + 10, 3.2, EMBER, "#ffe08a", 2.8)
    s += line(f"M{x - 3.6},{y + 5} h7.2 M{x - 3.6},{y + 15} h7.2 M{x - 3.3},{y + 5} v10 M{x + 3.3},{y + 5} v10", 1.4) + poly([(x - 4, y + 5), (x, y + 1), (x + 4, y + 5)], "iron", sw=1, sh=0.6)
    s += taper([(-24, -44), (-14, -62), (-18, -82), (-30, -94)], [11, 9, 6, 0.6], BONE_FAR, sh=2)
    jaw = [(-74, 3), (-70, -4), (-54, 1), (-38, -2), (-27, -16), (-19, -14), (-22, 4), (-36, 13), (-62, 12)]
    s += blob(jaw, BONE_FAR, tension=0.7, sh=2.4)
    s += "".join(poly([(x - 2.6, y), (x + 0.4, y - 8), (x + 2.8, y)], BONE, sw=1.1, sh=0.8) for x, y in ((-69, -2), (-61, 0), (-52, 1), (-44, 0)))
    head = [(-20, -40), (-27, -52), (-40, -57), (-52, -50), (-60, -38), (-74, -32), (-81, -23), (-78, -14), (-66, -12), (-50, -9), (-36, -12), (-24, -18), (-17, -28)]
    s += blob(head, BONE, tension=0.8, sh=4)
    s += "".join(poly([(x - w, y), (x - 0.6, y + l), (x + w, y)], BONE, sw=1.2, sh=0.9) for x, y, l, w in ((-75, -15, 13, 3.4), (-66, -13, 8, 2.8), (-58, -11, 9, 2.8), (-50, -10, 7, 2.6), (-42, -11, 6, 2.4)))
    s += flat(smooth_d([(-55, -42), (-44, -44), (-36, -37), (-38, -28), (-48, -25), (-54, -31)], True, 0.7), INK)
    s += flat(smooth_d([(-32, -38), (-26, -34), (-25, -24), (-31, -21), (-34, -28)]), INK) + flat(smooth_d([(-76, -25), (-70, -28), (-68, -24), (-74, -21)]), INK)
    s += eye(-46, -34, 3.6, EMBER, 0.3)
    s += brush([(-60, -40), (-50, -48), (-38, -49), (-30, -42)], 2.6) + brush([(-66, -30), (-58, -26), (-54, -20), (-46, -18)], 1.8) + brush([(-40, -57), (-37, -51), (-41, -47)], 1.8)
    s += taper([(-35, -52), (-32, -72), (-44, -90), (-62, -96)], [13, 10.6, 7, 0.6], BONE, sh=2.8)
    s += "".join(brush([(x - 5, y + 1), (x, y + 2.4), (x + 5, y - 0.4)], 1.4) for x, y in ((-33.4, -61), (-33.6, -68), (-37, -77)))
    s += drift(-52, 12, 32, 13, 31, stones=6) + drift(20, 13, 42, 9, 32, stones=6) + drift(68, 8, 17, 8, 33)
    return s + group(skull(-6, 15, 5, BONE), rot=-20, about=(-6, 15)) + group(limb((0, 0), (11, -2), 2.4, 2.2, BONE, sw=1.1), 2, 17)


def bomber():
    """Nose first, engines still warm."""
    P, PF = DRAB, ("#7d7450", "#453d27", "#1f1a10")
    s = flat(ell_d(2, 4, 74, 17), INK)
    s += brush([(20, -12), (30, -44), (16, -68), (32, -92), (26, -118)], 13, "#1d1512") + brush([(24, -30), (42, -56), (34, -76), (50, -98)], 8, "#1d1512")
    s += poly([(-20, -38), (6, -52), (-4, -84), (-9, -92), (-14, -88), (-20, -99), (-25, -91), (-33, -94)], PF, sh=3)                           # far wing, torn
    s += line("M-29,-84 L-8,-78 M-24,-66 L-1,-66", 1.4)
    e = limb((-10, 0), (9, 0), 12, 9, PF, sh=2.4) + ell(-12, 0, 3.4, 6.2, "gunmetal", sh=1) + taper([(-14, 0), (-17, -9), (-14, -17)], [3.4, 4.2, 1.6], "iron", sh=0.8)
    s += group(e + taper([(-14, 1), (-15, 9), (-19, 14)], [3.4, 4.2, 1.6], "iron", sh=0.8) + circ(-14.6, 0, 2.4, "rust", sh=0.6), -22, -65, rot=-20)
    s += poly([(44, -62), (48, -101), (60, -107), (71, -98), (72, -74), (60, -60)], P, sh=3.4)                                                    # fin
    s += clip(poly_d([(44, -65), (48, -101), (57, -105.6), (67.4, -98), (68.4, -77), (56, -63)]), flat(poly_d([(40, -96), (80, -98), (80, -88), (40, -86)]), RAG[1]) + spots(60, -92, 8, 6, 1.3, P[1], 5))
    s += line("M62,-104 L61,-66", 1.6)
    body = [(-60, 0), (-34, -18), (-2, -36), (32, -54), (64, -72)]
    s += taper(body, [23, 28, 27, 20, 9], P, sh=3.6, sw=2)
    s += line("M-37,-31 L-24,-7 M-15,-43 L-3,-19 M9,-54 L19,-32 M33,-63 L40,-46", 1.4)
    s += blob([(-45, -22), (-41, -34), (-28, -40), (-20, -36), (-25, -29)], (("#8f9a94", "#2b3230", "#141716")), tension=0.6, sh=1.4) + line("M-38,-35 L-34,-25 M-30,-39 L-27,-30", 1.5)   # cockpit
    s += flat(poly_d([(16, -50), (24, -58), (30, -52), (38, -55), (35, -46), (27, -43), (24, -37), (17, -40)]), INK) + line("M24,-56 L27,-42 M31,-53 L32,-45", 1.6, P[1])                    # torn skin
    s += skull(-22, -20, 5.8, ("#fff2cf", "#c7b48c", "#7a6946")) + "".join(line(f"M{-12 + 3.6 * i:.1f},{-24.5 - 2 * i:.1f} l1.6,4", 1.4, "#c7b48c") for i in range(4))
    s += poly([(48, -61), (62, -66), (84, -46), (82, -39), (72, -42)], P, sh=2.2)                                                                       # near stabiliser
    wing = [(-14, -20), (16, -36), (62, -6), (66, 0), (58, 1), (60, 9), (48, 5), (42, 12), (30, 10)]
    s += poly(wing, P, sh=3.6, sw=2) + line("M10,-31 L40,8 M30,-27 L54,3", 1.4) + spots(38, -10, 8, 5, 1.2)
    s += flat(smooth_d([(22, -22), (36, -27), (48, -14), (40, -6), (26, -8)]), INK)                                                                       # scorched skin
    n = taper([(-17, 0), (-6, 0), (10, 0), (20, 0)], [17, 18, 14, 5], P, sh=2.6) + brush([(-6, -8), (-4, 0), (-6, 8)], 1.5)
    n += ell(-17, 0, 5, 9, "gunmetal", sh=1.4) + flat(ell_d(-18, 0, 3.2, 6.6), INK)
    n += taper([(-19, 0), (-21, -13), (-13, -24)], [4.4, 6, 2.4], "iron", sh=1.2) + taper([(-19, 0), (-31, 3), (-37, 11)], [4.4, 5.6, 2.4], "iron", sh=1.2)
    n += taper([(-19, 0), (-15, 11), (-19, 20)], [4.4, 6, 3], "iron", sh=1.2) + circ(-20, 0, 3.6, "rust", sh=1)
    s += flame(36, -16, 8.4, 0.25) + group(n, 17, -9, rot=-24) + flame(29, -13.4, 4.4, 0.1)
    b = blob([(-13, 0), (-7, -5), (6, -5), (12, -1.4), (12, 1.4), (6, 5), (-7, 5)], "gunmetal", sh=1.8) + poly([(7, -3), (14, -8), (16, -8), (14, 0), (16, 8), (14, 8), (7, 3)], RAG, sh=1) + rect(-6, -5, 4, 10, "#b58418", sw=0.8, sh=1)
    s += drift(-54, 12, 27, 20, 41, stones=6) + drift(-10, 11, 26, 9, 42, stones=4) + drift(54, 13, 22, 9, 43)
    return s + group(b, 14, 17, rot=-14) + drift(20, 21, 11, 4, 44, stones=2)


def colossus():
    """He ordered a face that would outlast the sand. The sand took it personally."""
    s = flat(ell_d(2, 6, 64, 18), INK)
    h = ""
    for x, y, t, w in ((-30, -57, 17, 7), (-15, -62, 24, 8), (3, -64, 11, 8), (19, -62, 22, 8), (32, -56, 8, 7)):              # crown, some of it left
        broken = t < 15
        h += poly([(x - w, y + 4), (x - w * 0.5, y - t), (x + w * 0.2, y - t * 0.55), (x + w * 0.5, y - t * 0.9), (x + w, y + 4)] if broken else [(x - w, y + 4), (x + 1, y - t), (x + w, y + 4)], STONE_FAR, sh=2.4)
    face = [(-36, 14), (-39, -20), (-37, -44), (-26, -56), (0, -61), (26, -57), (37, -45), (39, -20), (35, 14)]
    h += blob(face, STONE, tension=0.45, sh=6, sw=2.2)
    h += poly([(-41, -46), (-36, -61), (0, -68), (36, -62), (41, -46), (22, -52), (0, -54), (-22, -51)], STONE, sh=2.6)          # crown band
    h += "".join(circ(x, y, 2.6, "gold" if x == 14 else INK, sw=1, sh=0.6 if x == 14 else 0, hl=0) for x, y in ((-28, -56), (-14, -59.6), (14, -60), (28, -56))) + skull(0, -60, 6.4, STONE)
    h += flat(smooth_d([(-31, -30), (-9, -25), (-9, -14), (-20, -10), (-31, -17)], True, 0.5), INK) + flat(smooth_d([(9, -25), (31, -31), (31, -17), (20, -10), (9, -14)], True, 0.5), INK)
    h += poly([(-37, -41), (-14, -36), (0, -29), (14, -36), (37, -42), (36, -32), (12, -23), (0, -20), (-12, -23), (-36, -31)], STONE, sh=2.4)       # brow
    h += poly([(-5, -24), (5, -24), (11, -4), (6, 0), (1, -3), (-9, 0), (-10, -5)], STONE, sh=2.2)                                                # nose
    h += eye(20, -18.6, 4.4, EMBER, -0.28)
    h += brush([(-17, 13), (-10, 6), (0, 4.4), (10, 6), (17, 14)], 3.4) + brush([(-14, -2), (-20, 5), (-21, 13)], 2.2) + brush([(15, -2), (22, 5), (23, 13)], 2.2)
    h += flat(poly_d([(-38, -20), (-29, -9), (-31, 0), (-24, 10), (-37, 14)]), INK)                                                              # broken cheek
    h += poly([(-35, -3), (-31, 1), (-30, 9), (-36, 10)], STONE_FAR, sw=0, sh=1)
    h += brush([(-12, -53), (-17, -42), (-9, -33), (-20, -24), (-17, -8), (-27, 2)], 2.6) + brush([(28, -48), (22, -40), (27, -34)], 2) + brush([(34, -14), (27, -6), (30, 3)], 1.8)
    s += group(h, -14, -2, rot=-11) + group(_vulture_bird(), 0, -56, scale=0.52)
    hand = ""
    for x, l, a in ((-12, 27, -14), (-4, 35, -3), (4.6, 17, 5), (12.6, 25, 15)):
        if l == 17:                                            # broken off at the knuckle
            f = poly([(-4.4, 4), (-4.4, -l + 3), (-1, -l - 2), (1, -l + 3), (4.4, -l - 1), (4.4, 4)], STONE, sh=2)
        else:
            f = poly([(-4.4, 4), (-4.2, -l + 3), (-2.4, -l), (2.4, -l), (4.2, -l + 3), (4.4, 4)], STONE, sh=2.2) + poly_s([(-2.4, -l + 1.6), (2, -l + 1.6), (1.6, -l + 6.4), (-2, -l + 6.4)], STONE[0])
            f += line(f"M-4,{-l * 0.62} l4,-1.4 l4,1.4", 1.7)
        hand += group(f + line(f"M-4,{-l * 0.3} l4,-1.4 l4,1.4", 1.7), x, -8, rot=a)
    hand += poly([(-18, 10), (-18, -6), (-12, -12), (11, -13), (17, -8), (16, 10)], STONE, sh=3) + brush([(-4, -11), (-1, -5), (-6, 0), (-3, 6)], 1.8)
    hand += group(poly([(-4.6, 4), (-4.6, -13), (-2, -17), (3, -16), (4.8, 4)], STONE, sh=2) + line("M-4.4,-6 l4,-1.4 l4,1.4", 1.7), -17, 1, rot=-48)
    s += group(hand, 56, 6, rot=9)
    return s + drift(-22, 17, 42, 13, 51, stones=7) + drift(17, 17, 20, 7, 52) + drift(57, 18, 26, 11, 53, stones=5) + pebble(35, 22, 4) + pebble(-66, 17, 4.4)


def _brazier(x, y, s):
    b = limb((-5, 0), (-8, 17), 2.6, 2.2, "iron") + limb((5, 0), (8, 17), 2.6, 2.2, "iron") + limb((0, 1), (0, 19), 2.6, 2.2, "iron")
    b += flame(0, -5, 8.6, 0.16) + poly([(-11, -6), (11, -6), (7, 3), (-7, 3)], "gunmetal", sh=1.8) + "".join(poly([(q - 2, -6), (q, -11), (q + 2, -6)], "iron", sw=1.1, sh=0.6) for q in (-9, 0, 9))
    return group(b, x, y, scale=s)


def temple():
    """The door is a mouth. The fires are fed by nobody you would like to meet."""
    s = flat(ell_d(3, 8, 78, 18), INK)
    wall = [(-46, 8), (-44, -58), (-36, -72), (-24, -68), (-14, -82), (6, -78), (18, -84), (27, -70), (36, -73), (44, -50), (47, 8)]
    s += poly(wall, STONE_FAR, sh=5, sw=2.2)
    s += clip(poly_d(wall), "".join(line(f"M-50,{y} H50", 1.3) for y in (-60, -44, -28, -12)) + "".join(line(f"M{x},{y} v16", 1.3) for x, y in ((-34, -60), (38, -60), (-38, -44), (32, -44), (-32, -28), (37, -28), (-37, -12), (31, -12))))
    s += blob([(-29, -48), (-25, -67), (-9, -77), (11, -77), (26, -66), (30, -47), (29, -36), (22, -29), (25, 8), (-24, 8), (-21, -29), (-28, -37)], STONE, tension=0.5, sh=3.8)      # skull face
    for k in (-1, 1):
        s += flat(smooth_d([(k * 22, -55), (k * 6, -50), (k * 6, -40), (k * 13, -36), (k * 22, -42)], True, 0.6), INK) + eye(k * 13, -45, 3.6, EMBER, -0.3 * k)
    s += poly_s([(0, -40), (-4.6, -31), (0, -33), (4.6, -31)], INK) + brush([(-6, -75), (-1, -66), (-6, -58), (-2, -53)], 2)
    s += brush([(-27, -37), (-20, -33), (-17, -26)], 2) + brush([(27, -37), (20, -33), (17, -26)], 2)
    s += brush([(-24, -58), (-12, -57), (-3, -52)], 2.6) + brush([(24, -58), (12, -57), (3, -52)], 2.6)
    s += flat(smooth_d([(-18, 9), (-20, -14), (-11, -27), (11, -27), (20, -14), (18, 9)], True, 0.6), INK)                                                         # throat
    s += flat(smooth_d([(-12, 9), (-13, -7), (0, -17), (13, -7), (12, 9)], True, 0.7), "#5a1c08") + flat(smooth_d([(-8, 9), (-8.4, -2), (0, -10), (8.4, -2), (8, 9)], True, 0.7), "#b8420c")
    s += flat(smooth_d([(-4, 9), (-4, 2), (0, -3), (4, 2), (4, 9)], True, 0.7), "#ffb04a")
    s += "".join(poly([(x - 3.6, y), (x, y + l), (x + 3.6, y)], BONE, sw=1.3, sh=1.0) for x, y, l in ((-13.6, -23, 9), (-5, -27, 13), (4.6, -27, 9), (13.6, -23, 13)))
    s += "".join(poly([(x - 3.2, 9), (x, 9 - l), (x + 3.2, 9)], BONE, sw=1.3, sh=1.0) for x, l in ((-13, 9), (13, 7)))
    for x, h, seed in ((-60, 76, 1), (60, 36, 2)):
        s += group(poly([(-13, 6), (-13, -3), (13, -4), (14, 5)], STONE, sh=2) + _column(h, STONE, 18), x, 7, rot=-2 if x < 0 else 5)
        s += "".join(group(line(f"M-9,{-h * q} q9,3 18,0", 1.8), x, 7, rot=-2 if x < 0 else 5) for q in ((0.25, 0.5, 0.75) if h > 50 else (0.5,)))
    s += poly([(-79, -72), (-77, -83), (-32, -88), (-27, -80), (-33, -78), (-30, -71), (-42, -72)], STONE, sh=3) + skull(-57, -78, 4.6, STONE)                         # what is left of the lintel
    s += poly([(-55, 19), (-49, 8), (49, 8), (56, 19)], STONE, sh=2.6) + poly([(-66, 28), (-60, 18), (60, 18), (67, 28)], STONE, sh=2.8) + brush([(18, 9), (13, 16), (20, 22), (15, 28)], 1.8) + brush([(-30, 19), (-34, 27)], 1.6)
    s += _brazier(-38, 7, 1.05) + _brazier(40, 8, 1.05)
    s += group(ell(0, 0, 8, 10, STONE, sh=2.4) + line(ell_d(-0.6, -0.4, 4, 5.4), 1.3), 74, 14, rot=28)
    return s + drift(-64, 27, 20, 9, 61, stones=4) + drift(62, 28, 22, 8, 62, stones=5) + drift(-8, 31, 24, 4, 63, stones=2)


def _gibbet(x, y):
    """Iron cage with a tenant, hanging from (x, y)."""
    s = line("M0,0 V15", 3.6) + line("M0,0 V15", 1.4, "#8f979d") + line("M-1.6,3 h3.2 M-1.6,7 h3.2 M-1.6,11 h3.2", 1.1)
    s += flat(smooth_d([(0, 14), (9, 22), (10, 40), (6, 52), (-6, 52), (-10, 40), (-9, 22)]), "#3a2418")
    s += line("M0,34 V46", 2.4, BONE[1]) + "".join(line(f"M{-5 + q * 0.6},{36 + q * 3.4} q5,3 {10 - q * 1.2},0", 1.7, BONE[1]) for q in range(3)) + limb((-5, 35), (-9, 47), 2.2, 2, BONE, sw=0.9) + group(skull(0.6, 27, 6.4, BONE), rot=14, about=(0, 30))
    s += "".join(line(f"M0,14 Q{q * 1.9},22 {q},38 Q{q * 0.9},48 {q * 0.55},53", 2.6) + line(f"M0,14 Q{q * 1.9},22 {q},38 Q{q * 0.9},48 {q * 0.55},53", 1.1, "#8f6a4a") for q in (-10, 10))
    s += "".join(line(f"M0,14 Q{q},17 {q},21 M{q * 0.8},41 L{q * 0.6},53", 2.4) + line(f"M0,14 Q{q},17 {q},21 M{q * 0.8},41 L{q * 0.6},53", 1, "#8f6a4a") for q in (-4, 4))
    s += "".join(line(f"M{-w},{q} q{w},3.4 {2 * w},0", 3.4) + line(f"M{-w},{q} q{w},3.4 {2 * w},0", 1.6, "#a06a42") for q, w in ((20, 7), (41, 9.6), (53, 6)))
    return group(s, x, y, rot=-4)


def gallows():
    s = flat(ell_d(2, 6, 62, 17), INK)
    W, WF = ("#b98a58", "#6b472a", "#2f1b0e"), ("#8a6540", "#4a301c", "#22140b")
    s += limb((34, -20), (37, -100), 7, 6, WF)                                                                          # back post
    s += poly([(-46, -19), (30, -27), (52, -15), (-28, -5)], W, sh=2.4, sw=2)
    s += line("M-40,-16 L37,-24 M-35,-12 L43,-20 M-30,-8 L48,-17", 1.4) + flat(poly_d([(-8, -20.6), (8, -22.4), (14, -17.6), (-3, -15.6)]), INK)      # open trapdoor
    s += poly_s([(-28, -4), (52, -14), (52, 8), (-28, 14)], INK)
    for x, d in ((-28, 0), (-14, 1.8), (0, 0), (14, 3), (28, 0.6), (41, 1.4)):
        y = -4 - (x + 28) * 0.125
        s += poly([(x + 1, y), (x + 10.6, y - 1.2), (x + 10.4, y + 17 - d), (x + 1.4, y + 18 - d * 2)], WF if x in (0, 28) else W, sh=1.8, sw=1.4)
    s += "".join(poly([(-46 - 6 * i, -15 + 9 * i), (-29 - 6 * i, -5 + 9 * i), (-29 - 6 * i, 4 + 9 * i), (-46 - 6 * i, -6 + 9 * i)], W, sh=1.8, sw=1.5) for i in (0, 1, 2))
    s += limb((-24, -12), (-29, -108), 8.4, 7, W, sh=2.4) + brush([(-26, -20), (-24, -44), (-28, -66)], 1.5) + brush([(-29, -80), (-27, -92)], 1.4)
    s += limb((-28, -80), (-11, -99), 4.6, 4.4, W) + limb((37, -80), (22, -99), 4.6, 4.4, WF)
    s += limb((-44, -99), (54, -104), 7.4, 6.4, W, sh=2.2) + line("M-33,-105 v11 M-29,-105 v11 M35,-108 v11 M39,-108 v11", 1.9, "#a08a5c")
    loop = "M1,-66 C10,-60 11,-46 1,-43 C-9,-46 -8,-60 1,-66 Z"
    s += tube("M1,-101 Q2,-90 1,-80", 2.2, "#a08a5c", sw=1.3) + line(loop, 5.4) + line(loop, 2.6, "#a08a5c")
    s += rect(-2, -81, 6, 15, "#a08a5c", r=1.5, sh=1.2, sw=1.4) + "".join(line(f"M-1.6,{-77 + 3.4 * i} l5.2,-1.4", 1.2) for i in range(4))
    s += _gibbet(24, -101)
    s += line("M-42,-98 V-84", 1.6) + glow(-42, -77, 3.6, EMBER, "#ffe08a", 3.0) + line("M-46,-82 H-38 M-46,-71.6 H-38 M-45.6,-82 V-72 M-38.4,-82 V-72", 1.5) + poly([(-46.6, -82), (-42, -87), (-37.4, -82)], "iron", sw=1.1, sh=0.7)
    s += group(_vulture_bird(), 53, -87.4, scale=0.72)
    s += drift(20, 16, 40, 9, 71, stones=5) + drift(-46, 18, 17, 6, 72)
    for x, y, r, a in ((50, 9, 5.4, 12), (39, 13, 5.8, -14), (59, 15, 5.2, 24), (48, 18, 6, 4)):
        s += group(skull(x, y, r, BONE), rot=a, about=(x, y))
    return s + drift(54, 23, 17, 4, 73, stones=2)


# (draw function, view box, footprint radius, weight)
PROPS = [
    (ribcage, (-52, -52, 100, 72), 27, 3), (rib_claws, (-36, -44, 76, 62), 24, 3), (cactus, (-30, -62, 62, 78), 15, 5),
    (prickly, (-30, -46, 62, 62), 14, 4), (tank, (-62, -76, 126, 96), 34, 2), (truck, (-58, -62, 112, 84), 33, 2),
    (sandbags, (-46, -46, 94, 70), 27, 2), (pillar, (-32, -68, 70, 90), 17, 3), (fallen_pillar, (-44, -28, 90, 46), 27, 2),
    (vulture, (-32, -56, 56, 72), 13, 1.6), (tent, (-46, -62, 96, 82), 29, 2), (oil_drums, (-44, -46, 88, 68), 23, 2),
    (palm, (-46, -86, 108, 102), 17, 4), (palm_snapped, (-56, -52, 92, 74), 20, 3), (steer, (-30, -30, 60, 50), 14, 4),
    (hoodoo, (-24, -46, 48, 64), 14, 4), (boulders, (-32, -28, 64, 46), 18, 6), (lambda: scrub(1), (-22, -20, 44, 32), 8, 9),
    (lambda: scrub(4), (-22, -20, 44, 32), 8, 9), (lambda: ripples(1), (-26, -14, 52, 28), 6, 7), (lambda: ripples(6), (-26, -14, 52, 28), 6, 7),
    (lambda: scrub(9), (-22, -20, 44, 32), 8, 7), (scatter, (-20, -18, 40, 30), 10, 5),
    (sign, (-24, -58, 48, 76), 10, 2), (totem, (-24, -64, 54, 82), 10, 2),
]


def mark(draw, radius, k=0.86):
    """LANDMARKS entry: drawn large for detail, set down on the map at about 150 px wide."""
    return (lambda: group(draw(), scale=k), tuple(v * k for v in (-94, -142, 190, 182)), round(radius * k))


LANDMARKS = [mark(leviathan, 60), mark(bomber, 60), mark(colossus, 56), mark(temple, 58), mark(gallows, 50)]
COUNT = 95
