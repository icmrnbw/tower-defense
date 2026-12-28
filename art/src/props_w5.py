"""World 5, Void Rift: a pilgrims' road into the place that looks back.

Violet belongs to the void (rock, runes, crystal), wine red to whatever lives in it, ochre and bone to the people who
came here to pray. Keep it that way: it is what makes the silhouettes read on WORLDS[5]'s black-violet ground.
"""
import math
import random

import numpy as np

import ink
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, limb, line, mix, poly, poly_d, poly_s,
                 rect, rect_d, shape, skull, smooth_d, spots, tones)
from props_w4 import _box, _p, box, chain, clip, flame, puffs, scaled, taper, wobble_ring

ROCK = ("#a493cc", "#5a4882", "#211638")
ROCK_FAR = ("#75629a", "#3c2d5c", "#170f2a")
SLAB = ("#c4bad4", "#776c8a", "#322845")         # worked stone
OBS = ("#ada3c6", "#544b6c", "#1f1a2d")          # obelisks, altars
FLESH = ("#d8809c", "#7d3156", "#2f1027")
FLESH_FAR = ("#94506f", "#4f1e3a", "#200a1b")
BELLY = ("#f2c0c0", "#b8748a", "#5a2843")
BONE = ("#f2e7d2", "#b9aa92", "#5b4e55")
WHITE = ("#f6ece0", "#cdb9b0", "#6d4d66")
IRON = ("#b5adc6", "#605975", "#251f33")
ROBE = ("#b0966c", "#66523a", "#2c221d")
ROBE_FAR = ("#7d6a50", "#43362a", "#1e1716")
WAX = ("#fbf0d4", "#cfbd96", "#72604c")
CRYS = ("#f2ceff", "#9443cf", "#371063")
A, PALE = "#b04ef0", "#f0d0ff"
VFIRE = ("#5a1a96", "#b04ef0", "#f6e2ff")


# ---------------------------------------------------------------- void vocabulary

def spike(x, y, h, w, rot=0.0, mat=ROCK, **kw):
    """Faceted rock splinter standing on (x, y): lit left plane, black right plane."""
    L, F, D = tones(mat)
    o = [(-w * 0.5, 1), (-w * 0.46, -h * 0.5), (-w * 0.04, -h), (w * 0.36, -h * 0.56), (w * 0.5, 1)]
    r = [(w * 0.06, 2), (w * 0.02, -h * 0.5), (-w * 0.04, -h)]
    kw.setdefault("sw", 1.5)
    s = poly(o, mat, sh=0, hl=0, hatch=False, **kw)
    s += clip(poly_d(o), poly_s([(-w, 2), (-w, -h * 0.4), (-w * 0.04, -h), (-w * 0.22, -h * 0.45), (-w * 0.2, 2)], mix(F, L, 0.42)) + poly_s(r[::-1] + [(w, 2), (w, -h)], D)
              + poly_s([(w * 0.28, 2), (w * 0.24, -h * 0.4), (w, -h * 0.9), (w, 2)], INK))
    return group(s + line(f"M{-w * .04:.2f},{-h} L{w * .02:.2f},{-h * .5:.2f} L{w * .06:.2f},1", 0.9), x, y, rot=rot)


def stones(x, y, w, seed, n=5, mats=(ROCK, ROCK, SLAB, ROCK_FAR), size=2.8):
    """Splintered ground heaped at the foot of a prop."""
    rng = random.Random(seed)
    s = flat(smooth_d([(x + w * 1.15 * math.cos(math.tau * i / 9) * rng.uniform(0.85, 1.1), y + 1 + (2 + size * 0.6) * math.sin(math.tau * i / 9)) for i in range(9)]), INK)
    for dy, i in sorted((rng.uniform(-1.4, 1.8), i) for i in range(n)):
        u = -1 + 2 * (i + 0.5) / n + rng.uniform(-0.15, 0.15)
        r = size * rng.uniform(0.7, 1.2) * (1.25 - 0.5 * abs(u))
        k = rng.choice((4, 5, 5))
        a0 = rng.random() * 6
        pts = [(x + u * w + r * math.cos(a0 + math.tau * j / k) * rng.uniform(0.75, 1.15), y + dy + 0.72 * r * math.sin(a0 + math.tau * j / k) * rng.uniform(0.75, 1.15)) for j in range(k)]
        s += poly(pts, rng.choice(mats), sw=1.1, sh=r * 0.32, hl=0.7, hatch=False)
    return s


def burst(x, y, w, h, seed=1, light=True, mat=ROCK):
    """Ground broken open from below. Returns (back, front)."""
    rng = random.Random(seed)
    back = flat(smooth_d([(x + px, y + py) for px, py in wobble_ring(w * 1.18, h * 1.25, seed, 13, 0.9, 1.14)]), INK)
    if light:
        back += flat(ell_d(x, y + h * 0.1, w * 0.86, h * 0.74), "#35105c") + flat(ell_d(x, y + h * 0.3, w * 0.55, h * 0.42), "#7d31b5")
    front = ""
    for i in range(11):
        a = math.tau * (i + rng.uniform(-0.2, 0.2)) / 11
        c, q = math.cos(a), math.sin(a)
        size = h * rng.uniform(1.1, 1.7) * (1.0 if q < 0 else 0.72)
        t = spike(x + w * 1.06 * c, y + h * 1.06 * q + 1, size, h * rng.uniform(0.8, 1.15), c * 34 + rng.uniform(-8, 8), mat if q > -0.3 else ROCK_FAR, sw=1.2)
        if q > 0.1:
            front += t
        else:
            back += t
    return back, front


def crystal(x, y, h, w, rot=0.0, mat=CRYS):
    L, F, D = tones(mat)
    o = [(-w * 0.5, 1), (-w * 0.5, -h * 0.7), (-w * 0.12, -h), (w * 0.5, -h * 0.76), (w * 0.5, 1)]
    s = poly(o, mat, sh=0, hl=0, hatch=False, sw=1.4)
    s += clip(poly_d(o), poly_s([(-w, 2), (-w, -h * 0.7), (-w * 0.12, -h), (-w * 0.16, -h * 0.66), (-w * 0.16, 2)], mix(F, L, 0.55))
              + poly_s([(w * 0.2, 2), (w * 0.2, -h * 0.6), (-w * 0.12, -h), (w, -h * 0.9), (w, 2)], D) + poly_s([(w * 0.38, 2), (w * 0.38, -h * 0.6), (w, -h), (w, 2)], INK))
    s += line(f"M{-w * .12:.2f},{-h} L{-w * .16:.2f},{-h * .66:.2f} V0 M{-w * .12:.2f},{-h} L{w * .2:.2f},{-h * .6:.2f} V0 M{-w * .5:.2f},{-h * .7:.2f} L{-w * .16:.2f},{-h * .66:.2f} L{w * .2:.2f},{-h * .6:.2f} L{w * .5:.2f},{-h * .76:.2f}", 0.8)
    return group(s + line(f"M{-w * .36:.2f},{-h * .62:.2f} V{-h * .25:.2f}", max(0.7, w * 0.1), "#ffffff"), x, y, rot=rot)


def tentacle(pts, ws, side=1, mat=FLESH, belly=BELLY, cap=(False, True), step=0.85, **kw):
    """Tapered arm with a pale belly and suckers on one side (side 1 = left of the direction of travel)."""
    fine = ink._sample(pts, per=12)
    n = len(fine)
    inner, outer, cups, acc = [], [], "", 0.0
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = side * (y1 - y0) / L, -side * (x1 - x0) / L
        t = i / (n - 1) * (len(ws) - 1)
        k = min(int(t), len(ws) - 2)
        r = (ws[k] + (ws[k + 1] - ws[k]) * (t - k)) / 2
        inner.append((x + nx * r * 0.18, y + ny * r * 0.18))
        outer.append((x + nx * r * 1.3, y + ny * r * 1.3))
        acc += math.hypot(x - fine[max(0, i - 1)][0], y - fine[max(0, i - 1)][1])
        if acc > r * 2 * step * 0.62 and r > 1.3:
            acc = 0.0
            a = math.degrees(math.atan2(y1 - y0, x1 - x0))
            cups += ell(x + nx * r * 0.6, y + ny * r * 0.6, r * 0.34, r * 0.27, belly, rot=a, sw=max(0.5, r * 0.12), sh=0, hl=0, hatch=False)
            if r > 2.6:
                cups += flat(ell_d(x + nx * r * 0.6, y + ny * r * 0.6, r * 0.15, r * 0.12, a), INK)
    s = taper(pts, ws, mat, cap=cap, **kw)
    body = taper(pts, ws, mat, cap=cap, sw=0, sh=0, hl=0)     # reuse its outline as the clip
    d = body.split('d="')[1].split('"')[0]
    s += clip(d, f'<path d="{poly_d(inner + outer[::-1])}" fill="{mix(tones(belly)[1], tones(mat)[2], 0.35)}"/>' + line(smooth_d(inner[::3], False), 0.8, INK, opacity=0.7) + cups)
    return s


def roll(pts, r0, r1, turns, n=9):
    """pts plus a spiral that carries on in the same direction. turns > 0 rolls clockwise on screen."""
    (ax, ay), (x, y) = pts[-2], pts[-1]
    L = math.hypot(x - ax, y - ay) or 1
    dx, dy = (x - ax) / L, (y - ay) / L
    k = 1 if turns > 0 else -1
    a0 = math.atan2(-dx * k, dy * k)
    cx, cy = x - r0 * math.cos(a0), y - r0 * math.sin(a0)
    out = []
    for i in range(1, n + 1):
        t = i / n
        a, r = a0 + turns * math.tau * t, r0 + (r1 - r0) * t
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return list(pts) + out


def eyeball(x, y, r, look=(0.0, 0.0), lid=0.34, rot=0.0, iris=A, low=0.2, halo=0.13):
    """It is awake. lid / low = how far the upper and lower lids close (share of r)."""
    s = f'<circle cx="0" cy="0" r="{r * 1.5:.2f}" fill="{iris}" opacity="{halo}"/>' + circ(0, 0, r, WHITE, sw=min(2.6, max(1.2, r * 0.14)), sh=min(3.6, r * 0.24), hl=0)
    v = ""
    for i in range(9 if r > 5 else 0):
        a = math.tau * i / 9 + 0.3
        v += brush([(r * 0.98 * math.cos(a), r * 0.98 * math.sin(a)), (r * 0.8 * math.cos(a + 0.16), r * 0.8 * math.sin(a + 0.16)), (r * 0.58 * math.cos(a), r * 0.58 * math.sin(a))], max(0.5, r * 0.07), "#a8324a", taper=(1, 0))
    ix, iy = look[0] * r, look[1] * r
    v += circ(ix, iy, r * 0.56, (mix(iris, "#ffffff", 0.35), iris, mix(iris, INK, 0.62)), sw=max(0.7, r * 0.09), sh=r * 0.14, hl=0, hatch=False)
    v += flat(ell_d(ix, iy + r * 0.06, r * 0.36, r * 0.34), mix(iris, "#ffffff", 0.45)) if r > 6 else ""
    v += flat(poly_d([(ix, iy - r * 0.54), (ix + r * 0.15, iy), (ix, iy + r * 0.54), (ix - r * 0.15, iy)]), INK) + circ(ix - r * 0.26, iy - r * 0.26, r * 0.11, "#ffffff", sw=0, sh=0, hl=0)
    up, dn = -r + 2 * r * lid, r - 2 * r * low
    v += flat(f"M{-r * 1.2},{-r * 1.3} H{r * 1.2} V{up:.2f} Q0,{up - r * .28:.2f} {-r * 1.2},{up + r * .1:.2f} Z", FLESH[1]) + line(f"M{-r * 1.2},{up + r * .1:.2f} Q0,{up - r * .28:.2f} {r * 1.2},{up:.2f}", max(1.1, r * 0.2))
    v += line(f"M{-r * .9:.2f},{up - r * .24:.2f} Q{-r * .2:.2f},{up - r * .56:.2f} {r * .5:.2f},{up - r * .5:.2f}", max(0.6, r * 0.08), FLESH[0])
    v += flat(f"M{-r * 1.2},{r * 1.3} H{r * 1.2} V{dn:.2f} Q0,{dn + r * .3:.2f} {-r * 1.2},{dn:.2f} Z", FLESH[2]) + line(f"M{-r * 1.2},{dn:.2f} Q0,{dn + r * .3:.2f} {r * 1.2},{dn:.2f}", max(0.8, r * 0.12))
    return group(s + clip(ell_d(0, 0, r, r), v), x, y, rot=rot)


GLYPHS = ("M0,-1 V1 M0,-.5 L.6,-1 M0,.1 L.6,-.4", "M-.6,-1 L.6,0 L-.6,1 M-.6,0 H.1", "M0,-1 L.6,-.2 L0,.6 L-.6,-.2 Z M0,.6 V1", "M-.5,-1 V1 M.5,-1 V1 M-.5,-.4 L.5,.4",
          "M-.6,1 L0,-1 L.6,1 M-.3,.3 H.3", "M-.6,-.8 H.6 M0,-.8 V1 M-.5,.3 L0,-.1 L.5,.3", "M.5,-1 L-.5,-.3 L.5,.3 L-.5,1")


def glyph(x, y, s, k, color=A, w=None, rot=0.0, skew=0.0, core=True):
    g = line(GLYPHS[k % len(GLYPHS)], 2.4 / 3.2 * 0.62, color, opacity=0.28) if core else ""
    g += line(GLYPHS[k % len(GLYPHS)], 0.36, color) + (line(GLYPHS[k % len(GLYPHS)], 0.13, PALE) if core else "")
    return f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot}) skewY({skew}) scale({s})">{g}</g>'


def candle(x, y, h, w=3.6, lit=True, seed=1):
    rng = random.Random(seed + int(h * 7))
    s = blob([(x - w * 0.9, y + 1), (x - w * 0.4, y - 0.6), (x + w * 0.5, y - 0.6), (x + w, y + 1), (x, y + 1.8)], WAX, sw=1.1, sh=0.5, hatch=False)
    s += rect(x - w / 2, y - h, w, h, WAX, r=0.7, sw=1.2, sh=w * 0.26, hatch=False) + line(f"M{x - w * .3:.1f},{y - h + .4:.1f} v{h * rng.uniform(.3, .6):.1f}", w * 0.26, WAX[0])
    s += line(f"M{x},{y - h} v-1.8", 1.0)
    if lit:
        s += f'<circle cx="{x}" cy="{y - h - 4}" r="6.4" fill="{A}" opacity="0.16"/>' + flame(x, y - h - 1.2, 2.3, 0.1, VFIRE)
    return s


# ---------------------------------------------------------------- small props

def float_rock(seed=1):
    """A piece of the old road that never came down."""
    rng = random.Random(seed)
    s = flat(ell_d(1, 3, 17, 5), INK, 0.85) + flat(ell_d(0, 3, 10, 2.6), A, 0.16)
    w, y = (17, -28) if seed == 1 else (13, -23)
    under = [(-w, y), (-w * 0.82, y + 7), (-w * 0.5, y + 8), (-w * 0.36, y + 15), (-w * 0.1, y + 13), (w * 0.06, y + 21), (w * 0.28, y + 11), (w * 0.55, y + 12), (w * 0.72, y + 5), (w, y - 1)]
    top = [(-w, y), (-w * 0.7, y - 4.6), (-w * 0.1, y - 5.8), (w * 0.62, y - 5), (w, y - 1), (w * 0.5, y + 3), (-w * 0.4, y + 3.4)]
    s += poly(under + [(0, y - 3)], ROCK, sh=2.8, hatch=False)
    s += clip(poly_d(under + [(0, y - 3)]), poly_s([(-w * 0.36, y), (-w * 0.5, y + 8), (-w * 0.36, y + 15), (-w * 0.02, y + 4)], mix(ROCK[1], ROCK[0], 0.4)) + "".join(brush(p, 1.5) for p in ([(-w * .4, y + 3), (-w * .3, y + 9), (-w * .36, y + 14)], [(0, y + 3), (w * .1, y + 12), (0, y + 19)], [(w * .5, y + 2), (w * .4, y + 8), (w * .5, y + 12)])))
    s += glow_line(f"M{-w * .12:.1f},{y + 4} l2,4 l-2.4,3 l2,4", A, 1.2, PALE)
    s += poly(top, SLAB, sh=0.9, hl=1.2, hatch=False) + line(f"M{-w * .7:.1f},{y - 1.4} L{w * .7:.1f},{y - 1.8} M{-w * .1:.1f},{y - 5.6} L{-w * .2:.1f},{y - 1.6} M{w * .3:.1f},{y - 1.6} L{w * .24:.1f},{y + 3}", 1.0)
    if seed == 1:       # a grave went up with it
        s += group(blob([(-5, 0), (-5, -9), (-2, -13), (3, -13), (5.4, -9), (5.4, 0)], SLAB, tension=0.7, sh=1.8) + line("M0,-10.6 V-4 M-2.6,-8 H2.6", 1.5), -5, y - 1, rot=-9) + candle(7, y - 1, 5, 3, True, 2)
    else:
        s += spike(-5, y - 1, 10, 6, -14) + spike(2, y - 1, 15, 7, 4) + spike(7, y - 0.4, 8, 5, 20)
    for x, yy, h, a in ((-9, -5, 5, 160), (6, -4.4, 6, 200), (0, -1.4, 4, 172)):
        s += spike(x + rng.uniform(-1, 1), yy - 3, h, 3.6, a, sw=1.1)
    return s


def tentacle_tall():
    """Tasting the air."""
    b, f = burst(0, 2, 13, 5, 3)
    s = b + tentacle(roll([(6, 3), (14, -8), (11, -18), (13, -25)], 4.4, 1.2, 0.95), [7, 6, 5, 4, 3, 2, 1.4], -1, FLESH_FAR)
    s += tentacle(roll([(-1, 4), (-9, -10), (-3, -25), (-6, -39)], 6.8, 1.6, -1.1), [14, 12, 10, 8.6, 7, 5.6, 4.4, 3, 1.6], 1)
    return group(s + f + stones(-14, 6, 7, 5, 4), scale=0.9)


def tentacle_arch():
    """Out here, in there."""
    b, f = burst(-15, 3, 9, 4, 6)
    b2, f2 = burst(17, 1, 7.4, 3.4, 9)
    s = b + b2 + tentacle([(-15, 4), (-20, -14), (-8, -29), (8, -26), (16, -12), (17, 2)], [12, 11.4, 10, 8.4, 7, 6], -1, cap=(False, False))
    s += tentacle(roll([(-19, 5), (-25, -3), (-32, -5)], 4, 1, -0.9, 6), [6, 5.4, 4.4, 3, 1.6, 1], 1)
    return s + f + f2


def tentacle_grab():
    """It found a pilgrim's lantern. It has not found out what a pilgrim is for."""
    b, f = burst(3, 2, 12, 5, 12)
    s = b + tentacle(roll([(9, 3), (19, -5), (21, -15)], 5, 1.2, -0.95, 7), [8, 7, 5.4, 4, 2.4, 1.2], 1, FLESH_FAR)
    s += tentacle(roll([(1, 4), (7, -14), (1, -31), (-12, -33), (-19, -25)], 4.4, 1.6, -0.62, 6), [13, 11.4, 10, 8.4, 6.6, 5, 3.4, 1.6], 1)
    s += line("M-15,-20 V-14", 1.6) + poly([(-20, -10), (-15, -15), (-10, -10)], IRON, sh=0.8, sw=1.3) + rect(-19, -10, 8, 10, IRON, r=1, sh=0.8, sw=1.4, hatch=False)
    s += flat(rect_d(-17.6, -8.6, 5.4, 7.2), "#7d31b5") + glow(-15, -5, 1.9, A, PALE, 3.2) + line("M-15,-9 V0", 0.9) + rect(-20.4, -0.6, 11, 2.2, IRON, sh=0.5, sw=1.2)
    return s + f + stones(-15, 6, 8, 8, 4)


def crack_eyes(seed=1):
    """The ground has been watching the whole time."""
    top = [(-29, 1), (-20, -6), (-13, -5), (-7, -11), (2, -9), (9, -12), (16, -7), (24, -6), (31, 0)]
    bot = [(31, 0), (23, 5), (14, 5), (8, 10), (-2, 8), (-9, 10), (-16, 5), (-23, 6), (-29, 1)]
    ring = top + bot[1:-1]
    d = poly_d(ring)
    s = flat(poly_d(scaled(ring, 1.12, 0, 0.6)), INK, 0.8) + line(d, 5.6) + line(d, 3.2, ROCK[1]) + f'<g transform="translate(-.8,-1.1)">{line(d, 1.0, ROCK[0])}</g>' + flat(d, INK)
    s += flat(poly_d(scaled(ring, 0.84, 0.6, 1.0)), "#35105c")
    eyes = ((-17, 0, 3.6, -8), (-5.4, -1, 7.2, 4), (8.4, 0.4, 5.6, -6), (19, -0.6, 3.4, 10)) if seed == 1 else ((-20, 0.4, 2.8, 0), (-10, -0.4, 5.0, -10), (3.4, -0.6, 7.0, 6), (15.4, -0.6, 4.2, 0), (23, 0, 2.0, 8))
    s += "".join(eyeball(x, y, r, (0.05 * (i - 1), 0.08), 0.2, a, low=0.1) for i, (x, y, r, a) in enumerate(eyes))
    for x0, y0, x1, y1 in ((-29, 1, -39, 3), (31, 0, 40, -3), (-7, -11, -12, -17), (8, 10, 13, 15)):
        s += brush([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 1.6), (x1, y1)], 2.8, taper=(1, 0))
    return s + spike(-25, -4, 9, 6, -16) + spike(-19, -6, 6, 5, 10) + spike(26, -4, 10, 6, 18) + spike(-18, 9, 6, 6, -30) + spike(17, 8, 6, 6, 24)


def stone_eye():
    """One eye, stone lids, no body anyone has found."""
    d = "M-19,1 Q-6,-19 6,-17 Q16,-14 21,0 Q8,11 -4,10 Q-13,8 -19,1 Z"
    s = flat(ell_d(2, 5, 28, 9), INK)
    for x, y, h, w, a in ((-19, -2, 13, 9, -34), (-11, -9, 14, 9, -18), (0, -13, 15, 10, -2), (11, -11, 13, 9, 17), (19, -4, 13, 9, 36)):
        s += spike(x, y + 2, h, w, a)
    s += line(d, 7.4) + line(d, 4.4, ROCK[1]) + f'<g transform="translate(-1,-1.1)">{line(d, 1.2, ROCK[0])}</g>' + flat(d, INK)
    s += clip(d, eyeball(1.4, -2.6, 13.4, (0.0, 0.0), 0.2, 0, low=0.12)) + line(d, 1.6)
    s += brush([(-19, 1), (-28, 3), (-34, 1)], 2.6, taper=(1, 0)) + brush([(21, 0), (29, 4), (36, 4)], 2.6, taper=(1, 0))
    d2 = "M3,8 C2,11 5,12 4,16"      # what it cries
    s += line(d2, 4) + line(d2, 1.9, "#7d31b5")
    return s + stones(-12, 10, 9, 4, 5) + stones(14, 9, 8, 9, 4)


def _obelisk(h, w0, w1, seed=1, n=5, tip=True):
    """Four-sided needle on (0, 0): lit front, black flank."""
    L, F, D = OBS
    f = [(-w0 / 2, 0), (-w1 / 2, -h), (w1 / 2, -h - 0.6), (w0 / 2, 1)]
    sd = [(w0 / 2, 1), (w1 / 2, -h - 0.6), (w1 / 2 + w1 * 0.42, -h + 2), (w0 / 2 + w0 * 0.42, -2.6)]
    s = poly(sd, (F, D, INK), sh=0, hl=0, hatch=False) + poly(f, OBS, sh=1.6, hl=1.3, hatch=False)
    if tip:
        s += poly([(w1 / 2, -h - 0.6), (0.4, -h - w1), (w1 / 2 + w1 * 0.42, -h + 2)], (F, D, INK), sh=0, hl=0, hatch=False) + poly([(-w1 / 2, -h), (0.4, -h - w1), (w1 / 2, -h - 0.6)], (L, mix(F, L, 0.3), D), sh=0.8, hatch=False)
    for i in range(n):
        s += glyph(-0.8, -h * (0.14 + 0.78 * (i + 0.5) / n), w1 * 0.27, seed + i, w=1)
    return s


def obelisk():
    s = flat(ell_d(3, 4, 21, 7), INK) + box(1, 6, 27, 5, 7, OBS, 5, sh=1.3)
    s += brush([(-13, 1), (-9, 3), (-10, 6)], 1.1) + group(_obelisk(38, 14, 9.6, 2, 5), 1, -1, rot=-5)
    s += brush([(6, -34), (2, -29), (5, -24), (1, -19)], 1.6)
    return s + stones(-13, 8, 8, 6, 4) + stones(18, 7, 7, 3, 3) + candle(-9, 6, 5, 3, True, 3)


def obelisk_broken():
    """The top half has not noticed yet."""
    s = flat(ell_d(3, 4, 21, 7), INK) + group(_obelisk(15, 14.4, 12.6, 3, 1, False), 0, 3, rot=3)
    s += poly([(-6, -11), (-3, -14), (1, -11.6), (4, -15.4), (7.4, -12.4), (12, -10), (5, -8.4)], OBS, sh=0.8, sw=1.3, hatch=False)
    s += f'<circle cx="3" cy="-18" r="9" fill="{A}" opacity="0.13"/>' + glow_line("M-1,-12 L2,-17 L-1,-20 L3,-24", A, 1.2, PALE) + glow_line("M5,-13 L7,-18 L5,-22", A, 0.9, PALE)
    s += group(_obelisk(21, 12, 9, 5, 3), 6, -23, rot=14)
    s += "".join(spike(x, y, h, 4, a, OBS, sw=1.1) for x, y, h, a in ((-9, -17, 5, 40), (16, -13, 5, 110), (-6, -27, 4, -20)))
    return s + stones(-10, 7, 10, 7, 5, (OBS, ROCK, SLAB)) + stones(13, 7, 8, 2, 4, (OBS, ROCK))


def crystals(seed=1):
    s = flat(ell_d(2, 3, 19, 6), INK) + flat(ell_d(0, 2, 23, 8), A, 0.13)
    if seed == 1:
        for a in ((9, 1, 15, 6, 34), (-10, 1, 17, 6.4, -30), (4, 0, 27, 8, 13), (-4, 1, 34, 9.4, -7), (-14, 4, 9, 4.6, -48), (12, 4, 9, 5, 52), (3, 5, 12, 6, 20)):
            s += crystal(*a)
        return s + stones(-7, 7, 10, 2, 5, size=2.6) + stones(13, 7, 6, 5, 3, size=2.2)
    for a in ((7, 1, 17, 7, 22), (-3, 1, 23, 8, -12), (-11, 3, 10, 5, -40), (13, 4, 8, 5, 48)):
        s += crystal(*a)
    s += group(skull(0, 0, 5.4, BONE) + crystal(1.6, -3, 9, 3.6, 16), 4, 2, rot=10)       # grew through him
    return s + stones(-6, 8, 9, 8, 4, size=2.4)


def stone_hand():
    """A drowned god asking for change."""
    s = flat(ell_d(3, 4, 23, 7.4), INK)
    f = ((-9.6, -23, -16, -36, -14, -45, 6.8), (-3, -26, -5, -40, -2, -50, 7.4), (4, -25, 7, -33, None, None, 7.2), (10, -22, 15, -31, 13.6, -38, 6))
    for x0, y0, x1, y1, x2, y2, w in f:
        if x2 is not None:
            s += limb((x1, y1), (x2, y2), w * 0.92, w * 0.7, SLAB, sw=1.6, sh=1.5)
        s += limb((x0, y0), (x1, y1), w, w * 0.94, SLAB, sw=1.6, sh=1.7)
    s += poly([(3.6, -33), (5, -37), (7, -34.6), (9.4, -37.4), (10.8, -32.6), (7, -30.6)], SLAB, sh=0.7, sw=1.2, hatch=False)
    s += blob([(-10, 3), (-10, -8), (-14, -17), (-13, -26), (-3, -29), (8, -28), (14, -22), (13, -11), (9, -4), (10, 4)], SLAB, tension=0.6, sh=3.6)
    s += limb((11, -10), (21, -18), 7.6, 6.6, SLAB, sw=1.6, sh=1.6) + limb((21, -18), (23, -27), 6.4, 4.6, SLAB, sw=1.6, sh=1.4)
    a = "M-10,-15 Q-2,-24.6 9,-16 Q0,-8 -10,-15 Z"
    s += line(a, 4.6) + flat(a, INK) + clip(a, eyeball(0, -16, 7, (0.06, 0.02), 0.14, -4, low=0.08)) + line(a, 1.3)
    s += brush([(-9, -5), (-3, -7), (5, -4)], 1.3) + brush([(-12, -25), (-8, -21), (-9, -18)], 1.2) + brush([(9, -26), (7, -21)], 1.1)
    return s + stones(-10, 6, 10, 3, 5) + stones(12, 6, 9, 11, 4) + spike(19, 8, 7, 5, 24)


def stone_face():
    """Half a face. The other half is under your road."""
    s = flat(ell_d(3, 4, 31, 8.6), INK)
    f = blob([(-22, 8), (-24, -8), (-19, -23), (-5, -31), (9, -30), (20, -21), (23, -6), (21, 8)], SLAB, tension=0.8, sh=3, hl=1.8)
    f += poly([(-21, -19), (-19, -27), (-13, -25), (-8, -35), (-2, -29), (4, -37), (8, -29), (14, -32), (17, -24), (21, -19), (8, -24), (-8, -24.6)], ("#b8a06a", "#6b5533", "#2f2319"), sh=1.4, hatch=False)      # what is left of the crown
    f += brush([(-18, -13), (-11, -18.6), (-3.4, -15)], 3.4, taper=(0.4, 0.8)) + brush([(17.6, -14), (10, -18.6), (2.4, -14.6)], 3.4, taper=(0.4, 0.8))
    f += blob([(-16, -11), (-11, -14.6), (-5.4, -11.4), (-10, -8)], (SLAB[0], "#8d82a0", SLAB[2]), sh=0.9, sw=1.3, hatch=False) + brush([(-17, -10.6), (-11, -7.4), (-4.6, -10.6)], 2.6)      # one eye shut for good
    d = smooth_d([(3.4, -10.4), (6.6, -14.4), (13, -15), (16.6, -12), (12, -6.6), (6.6, -6.8)], True, 0.7)
    f += line(d, 2) + flat(d, INK) + eye(9.8, -10.8, 2.8, A, -0.18)
    f += line("M9,-6.6 C8,-2 10,1 8.6,9", 3.6) + line("M9,-6.6 C8,-2 10,1 8.6,9", 2.0, "#8f3bd0")      # and one weeping
    f += poly([(-3, -15), (1.8, -15.4), (5, -3.4), (2, -1), (-4.6, -2.2)], SLAB, sh=1.4, sw=1.2, hatch=False) + flat(ell_d(-2, -2, 1, 0.8), INK) + flat(ell_d(2.4, -2, 1, 0.8), INK)
    f += blob([(-9, 5.4), (-4, 1.6), (0, 2.6), (4, 1.6), (9.6, 5.4), (0, 7.4)], (SLAB[0], "#857a98", SLAB[2]), sh=1, sw=1.4, hatch=False) + brush([(-15, -7), (-17.6, -2), (-14, 4)], 1.4) + brush([(-6, -31), (-4, -24), (-7, -19)], 1.8)
    s += group(f, 0, 0, rot=-11) + crystal(-23, -11, 15, 5.6, -44) + crystal(-20, -16, 12, 5, -22) + crystal(-24, -5, 9, 4, -66)
    return s + stones(-14, 8, 13, 4, 6, (SLAB, ROCK, ROCK)) + stones(16, 8, 12, 14, 5, (SLAB, ROCK))


def saint():
    """She was praying when they took the head. The halo stayed."""
    s = flat(ell_d(3, 5, 20, 6.6), INK) + box(0, 7, 25, 8, 7, SLAB, 4, sh=1.6) + glyph(-0.4, 3.2, 2.6, 4, w=1)
    for i, (a, l) in enumerate(((66, 13), (44, 17), (24, 21), (6, 24), (-10, 24))):      # one wing, feather by feather
        r = math.radians(a)
        s += taper([(5, -30), (5 + l * 0.6 * math.cos(r) + 2, -30 + l * 0.55 * math.sin(r) - 5), (5 + l * math.cos(r), -31 + l * math.sin(r) - 4)], [5, 6.6, 3.4], SLAB, cap=(True, True), sh=1.2, sw=1.4, hatch=False)
    s += poly([(-4, -34), (-12, -40), (-14, -36), (-17, -35), (-13, -29), (-6, -27)], SLAB, sh=1.1, sw=1.5, hatch=False)      # and the stump of the other
    s += blob([(-10, -2), (-8, -16), (-9.6, -28), (-6, -36), (5, -36), (8.6, -28), (7, -16), (10, -2), (0, 0)], SLAB, tension=0.7, sh=2.4, hl=1.6)
    s += "".join(brush(p, 1.5, taper=(0, 0.9)) for p in ([(-3, -16), (-5, -9), (-5, -2)], [(1, -14), (1.4, -8), (0.4, -1)], [(4.6, -16), (6, -9), (5.6, -3)]))
    for k in (-1, 1):
        s += limb((k * 7.4, -30), (k * 7.6, -21), 5.2, 4.6, SLAB, sw=1.5, sh=1, hatch=False) + limb((k * 7.4, -20.6), (k * 1.6, -26), 4.6, 3.6, SLAB, sw=1.5, sh=0.9, hatch=False)
    s += limb((-1, -25), (-0.4, -32), 3, 2, SLAB, sw=1.3, sh=0.5, hatch=False) + limb((1.4, -25), (0.8, -32), 3, 2, SLAB, sw=1.3, sh=0.8, hatch=False)
    s += poly([(-3.4, -35), (-3.8, -39.6), (-1.4, -38), (0.6, -41.4), (2.6, -38.4), (3.8, -39), (3.6, -35)], SLAB, sh=0.6, sw=1.4, hatch=False)
    d = ell_d(0.4, -48, 8.4, 3.2, -10)
    s += line(d, 4.4) + glow_line(d, A, 1.8, PALE)
    s += group(skull(0, 0, 5, SLAB), -15, 7, rot=-62) + brush([(-2, -35), (-4, -30), (-1.6, -27)], 1)
    return s + stones(15, 9, 8, 5, 4, (SLAB, ROCK)) + candle(-8, 1.6, 4, 2.8, True, 5)


def chain_up():
    """Bolted to the ground at one end. Ask nobody about the other."""
    s = flat(ell_d(2, 3, 18, 6), INK) + poly([(-14, 5), (-12, -4), (10, -6), (15, 3), (5, 8)], SLAB, sh=2, hatch=False) + brush([(-8, -4), (-5, 1), (-8, 6)], 1.3) + brush([(-5, 1), (4, 2)], 1.1)
    s += line(ell_d(1, -4, 5, 5.6), 5) + line(ell_d(1, -4, 5, 5.6), 2.4, IRON[1]) + line("M-3,-7 Q-1,-10 2,-9.4", 0.9, IRON[0]) + rect(-3, -1, 8, 4, IRON, r=1, sh=1)
    tear = [(9, -66), (10.4, -57), (14.4, -53), (12, -47), (13, -42), (8, -33), (6.4, -41), (2.6, -44), (4.6, -51), (3.6, -56)]
    s += flat(poly_d([(8 + (x - 8) * 2.0, -49 + (y + 49) * 1.18) for x, y in tear]), A, 0.16) + line(poly_d(tear), 5.4) + line(poly_d(tear), 2.8, A) + line(poly_d(tear), 1.0, PALE) + flat(poly_d(tear), "#160526")
    s += "".join(line(d, 3) + line(d, 1.1, A) for d in ("M3,-52 l-4,-2 l-1.4,2.6 l-4,-1.4", "M14,-48 l4,1.6 l1,-3 l3.4,.6"))
    s += chain([(1, -8), (-3, -18), (2, -29), (7, -40), (8, -45)], 6.0, IRON, 1.2) + "".join(circ(x, y, 0.7, PALE, sw=0, sh=0, hl=0) for x, y in ((8, -56), (10.4, -50), (6.4, -48)))
    return s + stones(-11, 7, 7, 9, 4) + stones(13, 6, 5, 2, 3)


def anchor():
    """No ship. No sea. The chain still pulls upwards."""
    s = flat(ell_d(2, 3, 23, 7), INK) + chain([(9, -33), (16, -42), (12, -52), (19, -60)], 5.6, IRON, 1.1)
    b = limb((0, 4), (0, -30), 6.4, 5, IRON, sw=1.7) + limb((-9, -24), (9, -24), 4, 4, IRON, sw=1.6) + circ(-9.6, -24, 2.7, IRON, sw=1.3, sh=0.9) + circ(9.6, -24, 2.7, IRON, sw=1.3, sh=0.9)
    b += line(ell_d(0, -34, 4.4, 4.4), 5) + line(ell_d(0, -34, 4.4, 4.4), 2.4, IRON[1]) + line("M-4,-36 Q-2,-39 1,-38.6", 0.9, IRON[0])
    b += taper([(0, 3), (-12, 2), (-19, -8)], [7, 6.4, 5], IRON, sw=1.7) + taper([(0, 3), (12, 2), (18, -7)], [7, 6.4, 5], IRON, sw=1.7)
    b += poly([(-25, -6), (-20, -17), (-13.6, -8)], IRON, sh=1.4, sw=1.6) + poly([(24, -5), (19, -16), (12.6, -7)], IRON, sh=1.4, sw=1.6)
    b += brush([(-1, -20), (1, -12), (-1, -5)], 1.8, "#6a3550") + spots(-14, -1, 5, 5, 0.8, "#6a3550")
    s += group(b, 0, 0, rot=15) + tentacle([(-12, 6), (-9, -5), (0, -9), (7, -4), (8, 5)], [5.4, 5.4, 5, 4.6, 4], -1, step=1.0, sw=1.4)
    return s + stones(-13, 6, 11, 12, 5) + stones(12, 7, 10, 7, 5)


def candles():
    """Someone keeps them burning. Not someone living."""
    s = flat(ell_d(1, 4, 24, 9.6), INK) + ell(0, 2, 22, 8.6, SLAB, sh=1.8, hl=1.2, hatch=False) + flat(ell_d(0.4, 2.2, 17, 6), "#2a1a40")
    s += line(ell_d(0.4, 2.2, 14.4, 4.8), 1.2, A) + "".join(glyph(0.4 + 14.6 * math.cos(a), 2.2 + 4.9 * math.sin(a), 1.9, i, w=1, core=False) for i, a in enumerate((1.05, 1.6, 2.1)))
    s += candle(-10.6, -1, 15, 4.4, True, 1) + candle(10.8, -1.4, 10, 4.2, True, 2) + candle(-16.4, 3.4, 8, 4, True, 3)
    s += candle(0.6, -12.6, 5, 4.6, True, 6) + skull(0.2, -5, 8.6, BONE) + "".join(glow(0.2 + k * 3.1, -5.4, 1.1, A, PALE, 2.0) for k in (-1, 1))
    s += blob([(-3.6, -13), (-2, -14.8), (3, -14.8), (4.4, -12.6), (3.6, -10), (2.4, -11.6), (0.6, -11), (-1.6, -9.4), (-2.6, -11.4)], WAX, sw=1.0, sh=0.4, hatch=False)
    s += candle(16.4, 4.4, 12, 4.2, True, 7) + candle(-10, 8.6, 4.4, 3.8, False, 8) + candle(9.6, 8.6, 5, 3.8, True, 9)
    return s + stones(-22, 8.6, 5, 3, 3, size=1.9)


def pilgrim_kneel():
    """Arrived. Still waiting to be let in."""
    s = flat(ell_d(2, 4, 20, 6.6), INK)
    s += blob([(-15, 5), (-13, -5), (-9, -20), (-4, -29), (6, -29), (11, -19), (14, -5), (17, 5), (0, 8)], ROBE, tension=0.7, sh=4)
    s += "".join(brush(p, 1.6, taper=(0, 0.9)) for p in ([(-7, -12), (-9, -4), (-8, 5)], [(8, -13), (9, -4), (8, 5)], [(-1, -8), (0, 0), (-1, 7)]))
    s += "".join(poly_s([(x, 8.4), (x + 2.2, 2.6), (x + 4.4, 8.4)], INK) for x in (-13, -5, 3.6, 10))      # rotted hem
    s += blob([(-14, 4), (-13, -1), (-6, -3), (-1, 1), (-2, 6)], ROBE, sh=1.8) + blob([(2, 6), (2, 1), (7, -3), (14, -1), (15, 4)], ROBE, sh=1.8)      # knees
    s += limb((-9, -17), (-9, -8), 6.4, 6, ROBE, sw=1.5) + limb((10, -17), (10, -8), 6.4, 6, ROBE, sw=1.5) + limb((-9, -8), (-2, -13), 5, 4, ROBE, sw=1.4) + limb((10, -8), (3, -13), 5, 4, ROBE, sw=1.4)
    s += chain([(-6, -23), (0.6, -16.4), (8, -23)], 3.4, IRON, 0.9)
    s += limb((-1.2, -12), (0.4, -18.6), 3, 2.2, BONE, sw=1.2, hatch=False) + limb((2.4, -12), (1.2, -18.6), 3, 2.2, BONE, sw=1.2, hatch=False) + line("M-1.6,-14.4 H2.8 M-1,-16.4 H2.4", 0.7)
    h = blob([(-9, 0), (-10, -10), (-5, -18), (3, -20), (9, -14), (10.4, -4), (8, 2), (0, 5)], ROBE, tension=0.9, sh=2.6) + flat(ell_d(0.4, -5.6, 7, 8.4), INK)
    h += skull(0.4, -4.6, 5.8, BONE) + "".join(glow(0.4 + k * 2.1, -4.8, 0.85, A, PALE, 2.2) for k in (-1, 1)) + brush([(-6, -13), (0, -16.4), (6, -12)], 1.5)
    s += group(h, 0.6, -25, rot=-9)
    return s + candle(-15, 8, 5.6, 3.6, True, 2) + candle(17, 8, 8, 3.6, True, 4) + stones(8, 10, 6, 4, 3, size=1.8)


def pilgrim_walk():
    """Died on the way and did not stop."""
    s = flat(ell_d(2, 4, 17, 5.6), INK)
    s += taper([(17, 7), (16, -20), (18, -44), (13, -51), (7, -48)], [3, 2.8, 2.6, 2.4, 2], ("#a87c5c", "#63422f", "#2a1a17"), sw=1.3)
    s += line("M7,-48 V-43", 1.4) + poly([(3, -43), (7, -46), (11, -43)], IRON, sh=0.6, sw=1.1) + rect(3.6, -43, 6.8, 8.4, IRON, r=0.8, sh=0.6, sw=1.2, hatch=False) + rect(4.8, -41.6, 4.4, 5.8, A, sw=0, sh=0, hl=0) + glow(7, -38.8, 1.7, A, PALE, 3.4) + line("M7,-43 V-35", 0.8)
    s += limb((-4, -8), (-7, 4), 3, 2.6, BONE, sw=1.2) + blob([(-11, 6), (-9, 3), (-4, 3.6), (-3, 6)], BONE, sh=0.7, sw=1.2) + limb((4, -8), (6, 5), 3, 2.6, BONE, sw=1.2) + blob([(3, 7), (5, 4), (10, 4.6), (12, 7)], BONE, sh=0.7, sw=1.2)
    s += blob([(-13, 2), (-12, -14), (-8, -28), (0, -34), (8, -30), (9, -16), (11, -2), (7, 1), (5, -4), (1, 3), (-3, -2), (-7, 4), (-9, -1)], ROBE, tension=0.35, sh=3.6)
    s += "".join(brush(p, 1.5, taper=(0, 0.8)) for p in ([(-4, -20), (-7, -10), (-6, -2)], [(2, -20), (3, -10), (1, -2)]))
    s += limb((6, -25), (11, -19), 6.4, 5.4, ROBE, sw=1.4) + "".join(limb((13, -19), (18.6, -21 + i * 2.2), 1.7, 1.5, BONE, sw=0.9, hatch=False) for i in range(3))
    s += blob([(-15, -22), (-14, -31), (-6, -34), (-3, -26), (-7, -19)], ROBE_FAR, sh=2) + brush([(-13, -28), (-8, -27), (-4, -29)], 1.4)       # pack
    h = blob([(-9, 2), (-11, -8), (-5, -17), (4, -17), (9, -10), (9, -2), (3, 4)], ROBE, tension=0.8, sh=2.4) + flat(ell_d(3, -5.6, 6, 7.6), INK) + skull(3.4, -4.8, 5.2, BONE) + glow(5.4, -5, 0.9, A, PALE, 2.2) + brush([(-6, -11), (0, -14), (5, -12)], 1.4)
    s += group(h, 3, -32, rot=11)
    return s + stones(-10, 8, 6, 6, 3, size=1.9)


def lectern():
    """Open at the only page. The dagger is holding it shut from the other side."""
    s = flat(ell_d(2, 4, 17, 6), INK) + box(0, 6, 21, 4.4, 6, OBS, 4, sh=1.2) + poly([(-6, 1), (-4, -17), (4, -17), (7, 1)], OBS, sh=2) + skull(0, -7, 4, OBS)
    s += poly([(-15, -17), (-11, -27), (12, -28), (15, -18)], OBS, sh=1.4)
    s += poly([(-14, -20), (-11.4, -29.4), (-1, -27.4), (0, -18)], WAX, sh=1, hl=0.8, hatch=False) + poly([(0, -18), (-1, -27.4), (11, -30), (15, -20.6)], WAX, sh=1.4, hl=0, hatch=False)
    s += "".join(line(f"M{-11.6 + i * .7:.1f},{-21.6 - i * 2.2:.1f} l8,1.2", 0.9, "#7a6a5a") for i in range(3)) + glyph(6.4, -23.6, 3.2, 4, rot=-8, w=1)
    s += limb((-4, -23), (-4, -31), 2.4, 2.4, ROBE, sw=1.2, hatch=False) + rect(-8, -26, 8, 2.2, IRON, sw=1.1, sh=0.6) + circ(-4, -33, 1.9, IRON, sw=1.1, sh=0.6, hatch=False)
    s += line("M-14,-19 C-15,-14 -12.6,-13 -13.4,-8", 3) + line("M-14,-19 C-15,-14 -12.6,-13 -13.4,-8", 1.3, "#7d2140") + candle(12, 3, 8, 3.8, True, 4) + candle(-11, 4, 5, 3.4, True, 1)
    return s + stones(4, 9, 8, 7, 4, size=1.9)


def fangs():
    """Do not step between them."""
    s = flat(ell_d(2, 2, 28, 7.4), INK) + blob([(-26, 3), (-20, -5), (-8, -8), (6, -8), (20, -6), (27, 2), (16, 6), (0, 7), (-16, 7)], FLESH, sh=2.4)
    for x, y, h, w, b in ((-15, -4, 17, 7, 5), (-4, -5, 23, 8.4, 4), (8, -5, 15, 7, -4), (18, -3, 20, 7.6, -7)):
        s += taper([(x, y + 3), (x + b * 0.1, y - h * 0.5), (x + b, y - h)], [w, w * 0.78, 0.4], BONE, sw=1.5, sh=1.8)
        s += blob([(x - w * 0.8, y + 5), (x - w * 0.7, y), (x, y - 1.6), (x + w * 0.7, y), (x + w * 0.8, y + 5)], FLESH, sh=1.2, sw=1.2, hatch=False)
    for x, y, h, w, b in ((-21, 2, 10, 5.6, 3), (-9, 4, 12, 6.4, 2), (3, 5, 9, 6, -1), (13, 4, 12, 6, -3)):
        s += taper([(x, y + 2), (x + b * 0.1, y - h * 0.5), (x + b, y - h)], [w, w * 0.76, 0.4], BONE, sw=1.4, sh=1.4)
        s += blob([(x - w * 0.9, y + 4), (x - w * 0.7, y), (x, y - 1.2), (x + w * 0.7, y), (x + w * 0.9, y + 4)], FLESH, sh=1.0, sw=1.2, hatch=False)
    return s + stones(-19, 8, 9, 2, 4, size=2.4) + stones(16, 9, 10, 5, 5, size=2.4)


def pods():
    """Not eggs. Eggs are finished at some point."""
    s = flat(ell_d(2, 4, 23, 7), INK)

    def pod(x, y, h, w, a, lit):
        d = [(-w * 0.4, 1), (-w * 0.5, -h * 0.36), (-w * 0.3, -h * 0.8), (0.06 * w, -h), (w * 0.32, -h * 0.78), (w * 0.5, -h * 0.36), (w * 0.4, 1)]
        o = blob(d, FLESH, sh=w * 0.15, hl=1.4, sw=1.8)
        o += "".join(brush([(k * w * 0.1, -h * 0.94), (k * w * 0.42, -h * 0.5), (k * w * 0.3, 0)], 1.4, FLESH[2]) for k in (-1, 1))
        o += "".join(circ(px * w, py * h, z, BELLY, sw=0.9, sh=0.4, hl=0, hatch=False) for px, py, z in ((-0.3, -0.2, 1.3), (0.3, -0.16, 1.1), (-0.34, -0.36, 0.8)))
        e = f"M{w * .02:.1f},{-h * .84:.1f} Q{w * .34:.1f},{-h * .5:.1f} 0,{-h * .14:.1f} Q{-w * .34:.1f},{-h * .5:.1f} {w * .02:.1f},{-h * .84:.1f} Z"
        if lit:
            o += line(e, 3.4) + flat(e, WHITE[1]) + clip(e, circ(0, -h * 0.48, w * 0.24, (PALE, A, "#4a1480"), sw=1, sh=w * 0.05, hl=0, hatch=False) + flat(ell_d(0, -h * 0.48, w * 0.055, w * 0.22), INK) + circ(-w * 0.09, -h * 0.55, w * 0.045, "#ffffff", sw=0, sh=0, hl=0))
        else:
            o += brush([(w * .02, -h * .84), (w * 0.05, -h * 0.5), (0, -h * .14)], 2.2) + brush([(w * .02 - 1, -h * .8), (w * 0.05 - 1.4, -h * 0.5), (-1, -h * .2)], 0.9, FLESH[0])
        return group(o, x, y, rot=a)
    s += tentacle(roll([(14, 4), (22, 4), (28, 0)], 4, 1, -0.8, 6), [6, 5, 4, 2.6, 1.2], 1) + pod(11, 1, 23, 15, 13, False) + pod(-8, 2, 29, 19, -9, True) + pod(4, 7, 14, 12, 8, False)
    return s + stones(-19, 7, 7, 4, 4) + stones(16, 8, 7, 9, 4)


def weeds(seed):
    """Grass, by habit."""
    rng = random.Random(seed)
    s = ""
    for i in range(6):
        x = -8 + 3.2 * i + rng.uniform(-1, 1)
        k = 1 if x > 0 else -1
        h = rng.uniform(8, 15)
        q = roll([(x, 2), (x + k * 0.6, -h * 0.5), (x + k * 1.6, -h)], 2.4, 0.7, k * 0.8, 6)
        c = rng.choice((INK, "#6f589e", "#8a3d6b"))
        if c != INK:
            s += brush(q, 3.6, INK, taper=(1, 0.3))
        s += brush(q, 2.0, c, taper=(1, 0.3))
    return s + stones(0, 3, 7, seed, 3, size=1.6)


def boulder(seed):
    s = flat(ell_d(2, 3, 17, 5.4), INK)
    if seed % 2:
        s += spike(-6, 3, 17, 13, -14) + spike(6, 3, 22, 14, 9) + spike(-1, 5, 10, 11, -4)
    else:
        s += spike(3, 3, 14, 17, 4) + spike(-7, 4, 10, 12, -20) + spike(11, 5, 8, 9, 24)
    return s + stones(-3, 7, 13, seed + 3, 5, size=2.4)


def rune_ring(seed=1):
    """Cut into the floor and never quite cooled."""
    s = ""
    for r, w in ((21, 1.5), (13.6, 1.1)):
        d = ell_d(0, 0, r, r * 0.46)
        s += line(d, w + 2.2) + f'<g stroke-dasharray="{r * .9:.1f} {r * .22:.1f} {r * .5:.1f} {r * .1:.1f}">{line(d, w, "#7a35b0")}</g>'
    s += "".join(glyph(17.4 * math.cos(a), 17.4 * 0.46 * math.sin(a), 2.3, i + seed, "#9a48d8", w=1, core=False) for i, a in enumerate([math.tau * k / 8 + 0.2 for k in range(8)]))
    tri = [(11.6 * math.cos(a), 5.4 * math.sin(a)) for a in (-1.57, 0.52, 2.62)]
    s += line(poly_d(tri), 3) + line(poly_d(tri), 1.0, "#7a35b0") + brush([(-24, 2), (-14, 4), (-6, 1), (2, 5)], 2) + brush([(-14, 4), (-12, 9)], 1.4)
    return s + stones(17, 8, 6, seed, 3, size=1.9)


def paving(seed):
    """What is left of the old road."""
    rng = random.Random(seed)
    s = flat(smooth_d(wobble_ring(20, 8.4, seed, 9)), INK)
    for (x, y, w, h) in ((-10.4, -3.6, 15, 6.6), (5, -4.4, 14, 6.2), (-5.4, 3.4, 15, 6.8), (10.6, 2.6, 14, 6.8)):
        if rng.random() < 0.14:
            continue
        a = rng.uniform(-9, 9)
        q = [(-w / 2 + rng.uniform(-1, 1), h / 2), (-w / 2 + 1, -h / 2), (w / 2, -h / 2 + rng.uniform(-1, 1)), (w / 2 + rng.uniform(-3, 1), h / 2)]
        s += group(poly(q, ("#9386ae", "#564970", "#251b35"), sh=0.9, sw=1.0, hatch=False) + (brush([(-w * .2, -h / 2), (0, 0), (-1, h / 2)], 1.1) if rng.random() < 0.6 else ""), x, y, rot=a)
    return s + stones(rng.uniform(-14, 14), 8, 6, seed, 3, size=1.8)


def remains():
    """They walked in file."""
    s = flat(ell_d(1, 3, 17, 5), INK) + blob([(-14, 4), (-12, -3), (-3, -7), (6, -5), (14, 0), (16, 5), (5, 7), (-6, 6)], ROBE, tension=0.6, sh=2)
    s += "".join(brush(p, 1.2) for p in ([(-8, -3), (-5, 1), (-7, 5)], [(2, -5), (4, 0), (2, 6)]))
    s += "".join(taper([(x, 0), (x + 3.4, -6), (x - 0.6, -9.6 + i)], [2, 1.9, 0.5], BONE, sw=1.0, hatch=False) for i, x in enumerate((-3, 1, 5)))
    s += group(skull(-13, -3, 5, BONE), rot=-20, about=(-13, -3)) + limb((9, 2), (19, 6), 2.2, 1.9, BONE, sw=1.1, hatch=False) + "".join(line(f"M19,6 l{dx},{dy}", 2) + line(f"M19,6 l{dx},{dy}", 0.9, BONE[0]) for dx, dy in ((4, -1.6), (4.4, 1), (3, 3)))
    return s + candle(-4, 8, 3.6, 3.2, False, 3)


# ---------------------------------------------------------------- landmarks

def maw():
    """The eye that opened when they dug the road."""
    rng = random.Random(5)
    s = flat(ell_d(4, 4, 78, 34), INK)
    s += tentacle(roll([(-50, -14), (-66, -26), (-66, -44)], 7.4, 1.6, 1.0), [13, 11, 9, 6.6, 4.6, 3, 1.4], -1, FLESH_FAR)
    s += tentacle(roll([(50, -16), (64, -26), (60, -42), (66, -54)], 6, 1.4, 1.0), [12, 10, 8.4, 6.6, 4.6, 3, 1.4], -1, FLESH_FAR)
    for i in range(20):                                       # broken ground pushed up around it
        a = math.tau * i / 20 + rng.uniform(-0.1, 0.1)
        if math.sin(a) < 0.15:
            s += spike(66 * math.cos(a), -8 + 29 * math.sin(a), rng.uniform(13, 22), rng.uniform(11, 15), math.cos(a) * 42, ROCK if i % 3 else ROCK_FAR)
    ring = smooth_d([(x, y - 8) for x, y in wobble_ring(62, 28, 8, 16, 0.96, 1.05)])
    s += shape(ring, FLESH, sw=2.4, sh=5, hl=2)
    s += "".join(brush([(61 * math.cos(a), -8 + 27 * math.sin(a)), (54 * math.cos(a + 0.05), -8 + 24 * math.sin(a + 0.05)), (47 * math.cos(a), -7 + 20 * math.sin(a))], 2, FLESH[2]) for a in [math.tau * i / 22 for i in range(22)])
    s += flat(ell_d(0, -6, 48, 20.4), INK) + flat(ell_d(2, -2, 40, 14), "#2b0c26")

    def tooth(a, h, w):
        c, q = math.cos(a), math.sin(a)
        x, y = 51 * c, -7 + 22.4 * q
        up = h * (1.0 if q < 0 else 0.86)
        o = taper([(x, y + 2), (x * 0.95, y - up * 0.55), (x * 0.80, y - up)], [w, w * 0.8, 0.5], BONE, sw=1.7, sh=w * 0.16)
        g = blob([(x - w * 0.85, y + 5), (x - w * 0.75, y - 0.6), (x, y - 3), (x + w * 0.75, y - 0.6), (x + w * 0.85, y + 5), (x, y + 6.4)], FLESH, sh=1.6, sw=1.4, hatch=False)
        return o + g
    for a in (-2.86, -2.5, -2.16, -1.0, -0.64, -0.28):
        s += tooth(a, rng.uniform(19, 27), rng.uniform(9, 11.4))
    s += tentacle([(-30, -4), (-37, -12), (-30, -20)], [8, 7, 6], 1, FLESH_FAR, cap=(True, True)) + group(eyeball(0, 0, 32, (0.02, 0.1), 0.2, -5, low=0.1, halo=0), 1, -20)
    s += tentacle(roll([(36, 6), (48, 20), (62, 19)], 7, 1.6, -0.95), [11, 10, 8, 6, 4, 2.6, 1.4], 1)
    s += brush([(-28, -39), (-10, -50), (12, -51), (29, -39)], 3) + brush([(-22, -46), (-6, -54), (10, -55)], 1.8)
    s += clip(ell_d(1, -20, 33, 33), flat("M-40,16 Q0,5 42,15 V24 H-40 Z", INK, 0.55))
    for a, h, w in ((3.02, 25, 10), (0.1, 24, 10), (2.7, 22, 11), (0.42, 26, 11), (2.36, 19, 10), (0.78, 18, 11), (2.02, 14, 10), (1.14, 20, 11), (1.7, 17, 11), (1.42, 12, 9.6)):
        s += tooth(a, h, w)
    for x, y, h, w, a in ((-62, 8, 15, 13, -40), (-48, 17, 13, 13, -28), (60, 5, 12, 12, 40)):
        s += spike(x, y, h, w, a)
    return s + stones(-34, 22, 16, 7, 7, size=4) + stones(8, 25, 17, 3, 6, size=3.6) + skull(-20, 24, 4.6, BONE) + stones(66, 12, 9, 13, 4, size=3.4)


def portal():
    """Two went in to close it. One of them helped open it."""
    cx, cy, R, r = 0, -54, 48, 34
    s = flat(ell_d(4, 9, 66, 17), INK) + box(0, 14, 112, 7, 9, SLAB, 0, sh=2) + box(0, 5, 88, 7, 8, SLAB, 0, sh=2) + box(1, -4, 66, 6, 7, SLAB, 0, sh=1.6)
    s += f'<circle cx="{cx}" cy="{cy}" r="{R + 9}" fill="{A}" opacity="0.10"/>'
    # the void inside, leaking through the gap
    s += "".join(brush([(cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a)), (cx + (R + 1) * math.cos(a + 0.12), cy + (R + 1) * math.sin(a + 0.12)), (cx + (R + l) * math.cos(a - 0.06), cy + (R + l) * math.sin(a - 0.06))], w, c, taper=(1, 0))
                 for a, l, w, c in ((-0.95, 17, 9, INK), (-0.72, 25, 10, INK), (-0.46, 15, 9, INK), (-0.95, 13, 5.4, "#7d31b5"), (-0.72, 21, 6, A), (-0.46, 11, 5, "#7d31b5")))
    disc = ell_d(cx, cy, r + 3, r + 3)
    s += flat(disc, INK) + clip(disc, flat(disc, "#1a0630"))
    sw = ""
    for k in range(5):
        a0 = math.tau * k / 5
        for off, w, c in ((0.0, 12, "#4a1480"), (0.16, 7, "#7d31b5"), (0.28, 3.2, A if k % 2 else "#d58cff")):
            p = [(cx + q * math.cos(a0 + off + t), cy + q * math.sin(a0 + off + t)) for q, t in ((r + 4, 0), (r * 0.78, 0.5), (r * 0.54, 1.05), (r * 0.33, 1.75), (r * 0.2, 2.6))]
            sw += brush(p, w, c, taper=(1, 0))
    s += clip(disc, sw) + circ(cx, cy, 8.4, INK, sw=0, sh=0, hl=0) + line(ell_d(cx, cy, 8.4, 8.4), 1.5, PALE) + "".join(circ(cx + q * math.cos(a), cy + q * math.sin(a), z, PALE, sw=0, sh=0, hl=0) for q, a, z in ((14, 0.7, 1.1), (22, 2.2, 1.3), (27, 4.0, 1.0), (19, 5.2, 1.2), (25, 1.2, 0.8), (17, 3.3, 0.8)))
    # ring of stones; the wedge at the upper right has let go
    n = 14
    for i in range(n):
        a0, a1 = math.tau * i / n - math.pi / 2 + 0.03, math.tau * (i + 1) / n - math.pi / 2 - 0.03
        mid = (a0 + a1) / 2
        q = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for rr, a in ((r, a0), (R, a0), (R + 1.4, mid), (R, a1), (r, a1))]
        b = poly(q, SLAB, sh=2.6, hl=1.5, sw=1.8, hatch=False) + glyph(cx + (R + r) / 2 * math.cos(mid), cy + (R + r) / 2 * math.sin(mid), 3.5, i, rot=math.degrees(mid) + 90, w=1)
        if i in (1, 2, 3):
            out, rot = {1: (10, 16), 2: (17, -24), 3: (9, 28)}[i]
            b = group(b, out * math.cos(mid), out * math.sin(mid), scale=0.86, rot=rot, about=(cx + (R + r) / 2 * math.cos(mid), cy + (R + r) / 2 * math.sin(mid)))
        s += b
    s += brush([(-42, -70), (-36, -66), (-38, -60)], 1.8) + brush([(-30, -20), (-26, -26), (-20, -24)], 1.6)
    s += "".join(spike(x, y, h, 5, a, SLAB, sw=1.2) for x, y, h, a in ((30, -103, 7, 40), (62, -62, 8, 120), (50, -100, 5, 80), (18, -112, 5, 10)))
    # something put an arm through
    s += tentacle(roll([(3, -53), (13, -42), (19, -28), (14, -14), (22, -3), (36, -1), (45, 6)], 6, 1.6, 0.95, 7), [2, 6, 9.6, 10.6, 10, 8.6, 7, 5, 3.4, 1.6], -1, cap=(True, True))
    s += box(-47, 16, 13, 26, 5, SLAB, 3, sh=2.4) + glyph(-47, 4, 4.4, 2, w=1) + candle(-47, -13, 6, 4, True, 4) + candle(-30, 6, 7, 4, True, 2) + candle(-23, 14, 5, 4, True, 5) + skull(-14, 16, 4.6, BONE)
    return s + stones(42, 18, 17, 6, 7, (SLAB, SLAB, ROCK), 4) + stones(-60, 17, 9, 3, 4, (SLAB, ROCK), 3.4)


def colossus():
    """Kept his oath, lost his head."""
    s = flat(ell_d(4, 9, 68, 18), INK)
    # crown and head fragments still orbiting the neck
    s += puffs([(12, -128, 5), (4, -121, 7), (10, -113, 6), (-2, -109, 7), (3, -103, 8)], ("#c98af0", "#5a2390", "#26093f"), 1.7)
    s += "".join(brush(p, w, c, taper=(1, 0)) for p, w, c in (([(0, -98), (-3, -109), (3, -118), (0, -130)], 5, A), ([(2, -98), (3, -108), (8, -116), (7, -126)], 3.4, "#d58cff"), ([(0, -98), (0, -106), (3, -114)], 2.4, "#ffffff")))
    s += group(poly([(-13, 3), (-14, -8), (-8, -3), (-5, -12), (0, -4), (3, -10), (5, 2)], ("#c9b172", "#785f34", "#33251a"), sh=1.4, sw=1.6), -9, -132, rot=-15) + group(poly([(-4, 4), (-3, -5), (2, -9), (5, 3)], ("#c9b172", "#785f34", "#33251a"), sh=1.2, sw=1.5), 21, -126, rot=28)
    s += spike(-24, -110, 8, 7, -50, SLAB) + spike(26, -108, 7, 6, 70, SLAB)
    # spears in the back
    for x0, y0, x1, y1 in ((-22, -84, -44, -124), (26, -82, 40, -118)):
        s += limb((x0, y0), (x1, y1), 2.4, 2.2, ("#a87c5c", "#63422f", "#2a1a17"), sw=1.3) + blob([(x1, y1 + 4), (x1 + 6, y1 + 9), (x1 + 3, y1 + 16), (x1 + 9, y1 + 21), (x1 + 1, y1 + 19), (x1 - 1, y1 + 10)], ("#b8485a", "#6d1c30", "#2a0a16"), tension=0.4, sh=1, sw=1.2)
    # shin folded behind, then the raised knee
    s += blob([(-50, 11), (-48, -2), (-34, -10), (-14, -6), (-10, 11)], SLAB, tension=0.7, sh=3.4)
    s += limb((-13, -36), (-28, -4), 27, 23, SLAB, sw=2.2, sh=5) + ell(-29, -4, 14, 12, SLAB, sh=3) + line(ell_d(-30, -5, 8, 7), 1.5)
    s += limb((12, -34), (35, -38), 25, 22, SLAB, sw=2.2, sh=4) + limb((37, -34), (37, 4), 22, 17, SLAB, sw=2.2, sh=5)
    s += blob([(24, 13), (25, 3), (33, -1), (45, 0), (54, 8), (55, 14)], SLAB, tension=0.7, sh=2.6) + ell(37, -37, 13, 12, SLAB, sh=3) + line("M28,-13 Q36,-8 47,-13 M28,-6 Q36,-1 46,-6", 1.6)
    # skirt
    s += poly([(-17, -44), (17, -44), (21, -16), (12, -8), (8, -14), (1, -4), (-6, -13), (-13, -6), (-20, -18)], ("#9a8eb2", "#584c70", "#251b35"), sh=3)
    s += "".join(brush(p, 1.8, taper=(0.6, 0.6)) for p in ([(-10, -42), (-12, -28), (-13, -10)], [(9, -42), (11, -28), (10, -14)]))
    # torso
    torso = [(-17, -40), (-22, -58), (-37, -72), (-38, -88), (-20, -97), (0, -95), (20, -97), (38, -88), (37, -72), (22, -58), (17, -40), (0, -37)]
    s += blob(torso, SLAB, tension=0.7, sh=6, hl=2.2, sw=2.4)
    s += brush([(0, -92), (1, -76), (0, -60), (1, -44)], 2) + brush([(-31, -78), (-18, -70), (-2, -75)], 2.4) + brush([(31, -78), (18, -70), (3, -75)], 2.4) + "".join(brush([(k * 14, y), (k * 8, y + 3), (k * 2, y + 1)], 1.6) for k in (-1, 1) for y in (-63, -54))
    s += flat(poly_d([(-27, -90), (-20, -84), (-24, -78), (-16, -72), (-20, -64), (-25, -72), (-30, -78), (-26, -84)]), INK) + glow_line("M-25,-88 L-22,-83 L-25,-78 L-19,-72 L-20,-67", A, 1.7, PALE)
    s += rect(-19, -46, 38, 6.4, OBS, r=1.4, sh=1.6) + circ(0, -43, 5, OBS, sh=1.4) + glow(0, -43, 1.7, A, PALE, 2.2)
    # the neck
    s += poly([(-10, -92), (-11, -102), (-6, -99), (-3, -105), (2, -100), (6, -104), (10, -99), (10, -92)], SLAB, sh=1.8, sw=2) + flat(poly_d([(-7, -96), (-5, -99), (-2, -101), (2, -98), (6, -100), (7, -96), (0, -94)]), "#7d31b5") + flat(ell_d(0, -96.4, 4, 1.5), PALE)
    # sword
    blade = [(-6.4, -36), (-5.8, 4), (-1, 11), (3.4, 5), (6.4, -36)]
    s += poly(blade, IRON, sh=2, sw=2, hatch=False) + "".join(glyph(-0.4, y, 3.4, i, w=1) for i, y in enumerate((-25, -15, -5)))
    s += poly([(-23, -34), (-20, -42), (-5, -40), (5, -40), (20, -42), (23, -34), (6, -33), (-6, -33)], IRON, sh=1.7, sw=1.9) + skull(0, -36, 5, BONE)
    s += limb((0, -42), (0, -60), 5, 4.6, ("#a87c5c", "#63422f", "#2a1a17"), sw=1.7) + circ(0, -63, 4.4, IRON, sh=1.3)
    # arms down to the hilt, shackled at the wrists
    for k in (-1, 1):
        s += limb((k * 40, -84), (k * 47, -65), 17, 15, SLAB, sw=2.2, sh=3) + limb((k * 47, -64), (k * 11, -50), 15, 10.4, SLAB, sw=2.2, sh=2.6)
        s += brush([(k * 44, -72), (k * 39, -67), (k * 40, -61)], 1.6)
        s += group(rect(-4.4, -8, 8.8, 16, IRON, r=1.4, sh=1.6, sw=1.7, hatch=False) + circ(0, 5.6, 2, INK, sw=0, sh=0, hl=0), k * 25, -55.6, rot=-k * 21)
    s += blob([(-13, -46), (-14, -54), (-6, -59), (3, -57), (4, -48), (-3, -44)], SLAB, sh=1.8) + blob([(-3, -47), (-2, -56), (7, -58), (14, -54), (13, -46), (4, -43)], SLAB, sh=1.8)
    s += "".join(line(f"M{x},{-56 + abs(x) * .1:.1f} L{x - 1},-47", 1.3) for x in (-9, -5, 2, 6, 10))
    # pauldrons: right one whole, left one split
    s += blob([(24, -88), (31, -99), (45, -99), (55, -87), (54, -74), (40, -77)], OBS, tension=0.8, sh=3.6, sw=2.2) + poly([(38, -98), (46, -113), (50, -95)], BONE, sh=1.6, sw=1.7) + glyph(41, -87, 4.0, 2, w=1)
    s += blob([(-25, -89), (-32, -98), (-42, -97), (-47, -89), (-43, -86), (-48, -80), (-42, -75), (-34, -80)], OBS, tension=0.4, sh=3, sw=2.2) + spike(-56, -88, 8, 7, -60, OBS)
    # bound to the floor
    s += chain([(-27, -49), (-44, -28), (-58, -16), (-64, 10)], 6.4, IRON, 1.2) + chain([(27, -49), (52, -34), (62, -16), (67, 11)], 6.4, IRON, 1.2)
    s += stones(0, 12, 14, 5, 6, (SLAB, ROCK), 3.6) + stones(-58, 13, 12, 7, 5, (SLAB, ROCK), 3.6) + stones(60, 15, 11, 2, 5, (SLAB, ROCK), 3.4)
    return s + candle(-22, 17, 6, 4, True, 1) + candle(-15, 19, 9, 4, True, 3) + candle(21, 18, 5, 4, True, 6)


def black_sun():
    """High mass is at noon. It is always noon."""
    sx, sy, R = 0, -92, 25
    s = flat(ell_d(4, 10, 74, 18), INK)
    for k in (-1, 1):      # horned uprights
        s += taper([(k * 50, 6), (k * 58, -28), (k * 52, -62), (k * 34, -86)], [17, 13, 9, 1], OBS if k < 0 else ("#7d7496", "#3b344f", "#17131f"), sh=2.6, sw=2)
        s += "".join(glyph(k * x, y, 3.4, i + k, w=1) for i, (x, y) in enumerate(((52.6, -10), (55.4, -23), (55.6, -37))))
        s += "".join(brush([(k * 47, y), (k * 54, y + 1.6), (k * 61, y - 1)], 1.6) for y in (-1, -46))
    # corona
    s += f'<circle cx="{sx}" cy="{sy}" r="{R * 2.05}" fill="{A}" opacity="0.10"/><circle cx="{sx}" cy="{sy}" r="{R * 1.6}" fill="{A}" opacity="0.13"/>'

    def corona(k, c, off=0.0):
        pts, n = [], 18
        rng = random.Random(4)
        for i in range(n):
            a = math.tau * i / n
            L = (1.72 if i % 3 == 0 else 1.42 if i % 3 == 1 else 1.3) * rng.uniform(0.93, 1.08)
            q = 1 + (L - 1) * k
            pts += [(sx + R * 1.0 * math.cos(a - 0.17), sy + R * 1.0 * math.sin(a - 0.17)), (sx + R * (1 + (q - 1) * 0.55) * math.cos(a - 0.05), sy + R * (1 + (q - 1) * 0.55) * math.sin(a - 0.05)),
                    (sx + R * q * math.cos(a + 0.13), sy + R * q * math.sin(a + 0.13)), (sx + R * (1 + (q - 1) * 0.35) * math.cos(a + 0.1), sy + R * (1 + (q - 1) * 0.35) * math.sin(a + 0.1))]
        return poly_d(pts), c
    d, _ = corona(1, 0)
    s += line(d, 4) + flat(d, "#5a1a96") + flat(corona(0.72, 0)[0], A) + flat(corona(0.38, 0)[0], PALE)
    s += circ(sx, sy, R, INK, sw=0, sh=0, hl=0) + line(ell_d(sx, sy, R - 0.4, R - 0.4), 1.5, "#ffffff") + flat(ell_d(sx + 1.4, sy + 1.4, R - 1.4, R - 1.4), INK)
    s += line(f"M{sx - 13},{sy - 5} Q{sx - 6},{sy - 15} {sx + 5},{sy - 16}", 1.0, "#4a2a70") + eye(sx, sy + 1, 4.4, A, 0.0)
    # chained to the altar
    for k in (-1, 1):
        s += chain([(sx + k * 20, sy + 17), (k * 30, -56), (k * 32, -34)], 6, IRON, 1.2)
    # steps
    s += box(0, 17, 124, 9, 10, OBS, 0, sh=2.2) + box(0, 6, 96, 9, 9, OBS, 0, sh=2.2) + box(0, -5, 68, 8, 8, OBS, 0, sh=2)
    s += "".join(brush(p, 1.5) for p in ([(-50, 8), (-47, 12), (-49, 17)], [(28, -3), (31, 1), (28, 6)], [(44, 9), (41, 13), (43, 17)]))
    # altar block with a carved face
    s += box(0, -13, 50, 24, 9, SLAB, 0, sh=3.4)
    s += blob([(-9.4, -27), (-7, -34), (0, -36), (7, -34), (9.4, -27), (6.4, -22), (5, -16), (-5, -16), (-6.4, -22)], ("#e2dbea", "#a89dba", "#5a4d70"), sh=1.6, hl=1.3, sw=1.6, hatch=False) + "".join(flat(ell_d(k * 3.8, -26, 3, 3.4), INK) for k in (-1, 1)) + poly_s([(0, -23), (-1.6, -20.4), (1.6, -20.4)], INK) + "".join(line(f"M{x},-18.8 V-15.6", 1.0) for x in (-2.4, 0, 2.4)) + "".join(glow(k * 3.8, -25.8, 1.5, A, PALE, 2.0) for k in (-1, 1)) + "".join(glyph(k * 17, -25, 4.6, 3 + k, w=1) for k in (-1, 1))
    s += "".join(circ(k * 32, -33, 3, IRON, sw=1.3, sh=0.9, hatch=False) for k in (-1, 1))
    # offering: runs down the steps
    r = "M-5,-43 C-8,-38 -13,-40 -14,-34 V-21 C-14,-14 -10,-12 -11,-6 V2 L-13,8 V16"
    s += line(r, 5.6) + line(r, 3.4, "#7d2140") + line("M-15,-33 V-22", 0.9, "#d06a86") + flat(smooth_d([(-14, -42), (-4, -46), (12, -45), (16, -41), (2, -39)]), "#7d2140") + group(limb((-8, 0), (8, 0), 2.6, 2, BONE, sw=1.2, hatch=False), 9, -46, rot=-12) + group(skull(0, 0, 5.4, BONE), -4, -48, rot=14)
    for x, y, h, k in ((-26, -13, 8, 1), (27, -13, 6, 2), (-42, -4, 11, 3), (-36, -2, 6, 4), (40, -3, 9, 5), (46, 0, 5, 6), (-56, 8, 7, 7), (54, 9, 10, 8), (30, 8, 6, 9)):
        s += candle(x, y, h, 4.2, True, k)
    s += skull(-32, 6, 5, BONE) + skull(-23, 8, 4.4, BONE) + skull(20, 17, 4.8, BONE)
    return s + stones(-62, 19, 12, 6, 5, (OBS, ROCK), 3.6) + stones(58, 20, 14, 3, 6, (OBS, ROCK), 3.6)


def knot():
    """There used to be a monastery here."""
    b, f = burst(2, 4, 48, 15, 14)
    s = flat(ell_d(4, 9, 70, 20), INK) + b
    # behind the tower
    s += tentacle(roll([(30, 2), (54, -18), (50, -44), (56, -66)], 9, 2, -1.0), [20, 17, 14, 11, 8, 5.4, 3, 1.4], 1, FLESH_FAR)
    s += tentacle([(-28, 2), (-50, -16), (-52, -44), (-40, -62), (-14, -66), (16, -60), (34, -66)], [20, 18, 16, 15, 14, 12, 10], 1, FLESH_FAR)
    s += tentacle(roll([(8, -4), (32, -40), (24, -74), (34, -98)], 8, 1.8, 1.0), [17, 15, 12, 9, 6.6, 4.6, 2.8, 1.4], -1, FLESH_FAR)
    # bell tower, going down
    t = poly([(-17, 6), (-15, -66), (15, -66), (17, 6)], SLAB, sh=5, sw=2.2) + poly([(-20, -64), (-20, -71), (20, -71), (20, -64)], SLAB, sh=1.6, sw=1.9)
    t += poly([(-15, -71), (-15, -94), (-8, -94), (-8, -84), (8, -84), (8, -94), (15, -94), (15, -71)], SLAB, sh=2, sw=2) + flat(rect_d(-8, -90, 16, 18), INK)
    t += poly([(-19, -93), (-3, -122), (2, -113), (6, -116), (20, -93)], ("#9a8eb2", "#584c70", "#251b35"), sh=4, sw=2.1) + line("M-3,-122 V-133 M-7.4,-129 H1.4", 3.4) + line("M-3,-122 V-133 M-7.4,-129 H1.4", 1.4, IRON[0])
    t += "".join(line(f"M{-15 - .03 * y},{y} H{15 + .03 * y}", 1.0, INK, opacity=0.7) for y in (-56, -46, -36, -26, -16)) + "".join(line(f"M{x},{y} v10", 1.0, INK, opacity=0.7) for x, y in ((-7, -56), (5, -56), (-1, -46), (9, -46), (-8, -36), (6, -36)))
    t += blob([(-5.4, -76), (-4, -85), (0, -88), (4, -85), (5.4, -76)], ("#c9b172", "#785f34", "#33251a"), sh=1.4, sw=1.4) + circ(0, -74.6, 1.6, IRON, sw=1, sh=0.4, hatch=False)
    t += flat(smooth_d([(-5, -44), (-5, -53), (0, -58), (5, -53), (5, -44)], True, 0.5), INK) + flat(smooth_d([(-3.4, -45), (-3.4, -52), (0, -55.6), (3.4, -52), (3.4, -45)], True, 0.5), "#ffc21e") + line("M0,-56 V-45 M-4,-50 H4", 1.2)
    t += brush([(12, -66), (5, -58), (10, -48), (3, -40), (8, -30)], 2.4) + brush([(-15, -34), (-8, -30), (-10, -22)], 1.8)
    s += group(t, -2, 0, rot=11, about=(0, 0))
    s += "".join(spike(x, y, h, 6, a, SLAB, sw=1.2) for x, y, h, a in ((40, -92, 8, 50), (-30, -88, 7, -30), (44, -78, 5, 100)))
    # in front: the squeeze
    s += tentacle(roll([(38, 8), (42, -14), (30, -30), (6, -30), (-16, -22), (-32, -34), (-30, -52)], 8, 2, 1.0), [24, 21, 18, 16.6, 15, 12.6, 10, 7, 4.6, 2], -1, sh=3.4)
    s += tentacle(roll([(-34, 9), (-40, -10), (-26, -18), (0, -6), (22, -12), (38, -32), (30, -52)], 8, 1.8, -1.0), [25, 22, 19, 17.6, 16, 13.6, 11, 8.4, 6, 3.6, 1.6], 1, sh=3.6)
    s += tentacle(roll([(-44, 10), (-62, 4), (-70, -14)], 8, 1.8, 1.0), [15, 13, 10, 7.4, 5, 3, 1.4], -1)
    s += tentacle(roll([(44, 10), (60, 14), (72, 4)], 7, 1.6, -1.0), [14, 12, 9, 6, 4, 1.8], 1)
    s += blob([(-24, 14), (-26, 0), (-12, -8), (8, -7), (22, 0), (22, 13), (0, 18)], FLESH, sh=4.4, sw=2.2) + eyeball(-1, 4, 9.6, (0.04, 0.04), 0.24, 6)
    s += "".join(circ(x, y, z, BELLY, sw=1, sh=0.6, hatch=False) for x, y, z in ((-17, 2, 2), (-19, 8, 1.5), (16, 4, 1.8), (15, 10, 1.3)))
    return s + f + stones(-50, 17, 13, 5, 6, (SLAB, ROCK), 4) + stones(44, 18, 14, 9, 6, (SLAB, ROCK, SLAB), 4) + stones(6, 22, 12, 4, 5, (SLAB, ROCK), 3)


def paint_floor(c, wd, seed, dist):
    """Optional ground pass, called by maps.bake between paint_ground and paint_road: shattered ground, violet deep in the cracks."""
    k, S = c.w / 1680.0, 104.0
    bend = (ink.noise(c.w, c.h, 17 * k, seed + 63) - 0.5) * 7
    x, y = (c.x + bend + 400) / S, (c.y - bend + 400) * 1.35 / S        # squashed: the ground is seen at an angle
    gx, gy = np.floor(x), np.floor(y)

    def rnd(i, j, q):
        return np.mod(np.sin(i * 127.1 + j * 311.7 + q * 74.7 + seed) * 43758.55, 1.0)
    d1, d2, cell = np.full_like(x, 9.0), np.full_like(x, 9.0), np.zeros_like(x)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cx, cy = gx + i, gy + j
            d = np.hypot(cx + 0.12 + 0.76 * rnd(cx, cy, 1) - x, cy + 0.12 + 0.76 * rnd(cx, cy, 2) - y)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            cell = np.where(near, rnd(cx, cy, 3), cell)
            d1 = np.where(near, d, d1)
    m = ink.noise(c.w, c.h, 105 * k, seed + 62)
    gap = (d2 - d1) * S * 0.5                                          # distance to the crack, in units
    w = np.clip((m - 0.38) * 8, 0, 2.1)                                # cracks open and close along the way
    up = np.clip((w + 1.3 - gap) / 0.7 + 0.5, 0, 1) * (w > 0.25)
    c.put((cell > 0.80).astype(np.float32) * (m > 0.3), wd["ground"][0], 0.30)
    c.put((cell < 0.13).astype(np.float32) * (m > 0.3), wd["ground"][3], 0.28)
    c.put(up, wd["ground"][3], 0.5)
    c.put(np.clip((w - gap) / 0.7 + 0.5, 0, 1) * (w > 0.25), INK, 0.95)
    c.put(np.clip((w - 1.25 - gap) / 0.7 + 0.5, 0, 1) * np.clip((m - 0.68) * 14, 0, 1), "#8a3cc4", 0.85)


PROPS = [  # (draw function, view box from its height, footprint radius, weight)
    (_p(float_rock, 1), _box(45), 19, 4), (_p(float_rock, 2), _box(41), 16, 4), (tentacle_tall, _box(45), 23, 4), (tentacle_arch, _box(37), 25, 4), (tentacle_grab, _box(41), 21, 3),
    (_p(crack_eyes, 1), _box(19), 25, 4), (_p(crack_eyes, 2), _box(18), 25, 3), (stone_eye, _box(28), 24, 2), (obelisk, _box(51), 21, 3), (obelisk_broken, _box(54), 21, 3),
    (_p(crystals, 1), _box(35), 19, 4), (_p(crystals, 2), _box(23), 17, 4), (stone_hand, _box(55), 22, 2), (stone_face, _box(40), 26, 2), (saint, _box(54), 20, 2),
    (chain_up, _box(69), 18, 2), (anchor, _box(64), 24, 2), (candles, _box(29), 22, 4), (pilgrim_kneel, _box(48), 19, 4), (pilgrim_walk, _box(54), 19, 3), (lectern, _box(37), 17, 2),
    (fangs, _box(30), 25, 3), (pods, _box(29), 21, 2), (_p(boulder, 1), _box(21), 16, 5), (_p(boulder, 2), _box(13), 17, 5), (_p(weeds, 1), _box(17), 10, 8), (_p(weeds, 4), _box(19), 10, 8),
    (_p(rune_ring, 1), _box(12), 21, 3), (_p(paving, 2), _box(10), 20, 5), (_p(paving, 7), _box(10), 20, 5), (remains, _box(11), 17, 4),
]
MBOX = (-94, -152, 190, 192)


def _small(f, k):
    g = lambda: group(f(), scale=k)
    g.__name__ = f.__name__
    return g


LANDMARKS = [(maw, MBOX, 56), (portal, MBOX, 54), (_small(colossus, 0.9), MBOX, 52), (_small(black_sun, 0.92), MBOX, 54), (_small(knot, 0.94), MBOX, 55)]
COUNT = 95
