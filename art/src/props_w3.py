"""World 3, Frozen Graves: a winter offensive that nobody came back from.

Everything wears snow on its upper left side and icicles below; the only light is a cold one.
"""
import math
import random

import ink
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, group, limb, line, poly, poly_d, poly_s, rect, rivets,
                 shape, skull, smooth_d, tube)
from props_w2 import clip, taper

SNOW = ("#e4f1f7", "#8ca7ba", "#48647d")                 # duller than the road verge
SNOW_FAR = ("#a9c2d0", "#5f7b91", "#334b61")
ICE = ("#eefaff", "#6da3bb", "#2a5169")
ICE_DEEP = ("#a5d2e3", "#3d6f8b", "#17344a")
PINE = ("#7a9290", "#36494d", "#18242a")
BARK = ("#7d6a5c", "#41342d", "#1b1513")
WOOD = ("#97795f", "#57412f", "#261b14")
IRON = ("#a7b8c4", "#4b5a66", "#1f272e")
STONE = ("#b4c0c8", "#62707b", "#2a333b")
COAT = ("#7a8b8c", "#3d4a4e", "#192023")
BONE = ("#eef0e2", "#a9ab98", "#50564f")
RAG = ("#a8483f", "#6d2224", "#2c0b10")
GHOST = "#7fd4ff"


# ---------------------------------------------------------------- helpers

def snow(x, y, w, h, seed=1, mat=SNOW):
    """Soft heap of snow over a base: bright crest, hatched lee side, lumps instead of an outlined toe."""
    rng = random.Random(seed)
    pk = rng.uniform(-0.35, 0.05)
    top = [(-1.02, 0.16), (-0.86, -0.3), (-0.5 + pk * 0.3, -0.82), (pk, -1), (0.34, -0.8), (0.66, -0.5), (0.92, -0.2), (1.05, 0.18)]
    toe = [(0.78, 0.44), (0.4, 0.36), (0.1, 0.58), (-0.3, 0.42), (-0.7, 0.54)]
    pts = [(x + px * w, y + py * h * rng.uniform(0.9, 1.1)) for px, py in top + toe]
    s = shape(smooth_d(pts), mat, sw=0, sh=max(0.8, h * 0.14), hl=max(1.0, h * 0.2))
    s += brush(pts[1:8], 1.5) + brush([(x + w * 0.1, y - h * 0.12), (x + w * 0.4, y - h * 0.3), (x + w * 0.66, y)], 1.1)
    for k in rng.choice([(-1,), (1,), (0.6,), ()]):               # a clod that rolled off
        px, r = x + k * rng.uniform(0.86, 1.25) * w, rng.uniform(1.0, 1.9)
        s += ell(px, y + rng.uniform(0.2, 0.5) * h, r * 1.7, r * 0.75, mat, sw=0.6, sh=r * 0.3, hl=0.5, hatch=False)
    return s


def cap(p1, p2, h, seed=1, drip=3.0, mat=SNOW):
    """Snow lying on an edge from p1 to p2: bulging top, melted and refrozen scallops below."""
    rng = random.Random(seed)
    (x1, y1), (x2, y2) = p1, p2
    n = max(3, int(math.hypot(x2 - x1, y2 - y1) / 5))
    top = [(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t - h * (math.sin(math.pi * t) ** 0.5) * rng.uniform(0.85, 1.1)) for t in (0.0, 0.14, 0.4, 0.7, 0.9, 1.0)]
    low = []
    for i in range(n, -1, -1):
        t = i / n
        low.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + (drip * rng.uniform(0.6, 1.2) if i % 2 else 0.4)))
    return shape(smooth_d(top + low, True, 0.8), mat, sw=1.2, sh=max(0.7, h * 0.2), hl=max(0.7, h * 0.26), hatch=False)


def icicles(p1, p2, n, l, seed=1):
    rng = random.Random(seed)
    s = ""
    for i in range(n):
        t = (i + rng.uniform(0.2, 0.8)) / n
        x, y, q, w = p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t, l * rng.uniform(0.45, 1.1), rng.uniform(1.3, 2.1)
        s += poly([(x - w, y - 1), (x + w, y - 1), (x + 0.3, y + q)], ICE, sw=1.0, sh=0.7, hl=0.7, hatch=False)
    return s


def spike(x, y, h, w, rot=0.0, mat=ICE_DEEP):
    """Ice crystal: lit facet, dark facet, one hard glint."""
    lo = [(-w * 0.5, 2), (-w * 0.44, -h * 0.7), (w * 0.04, -h), (w * 0.46, -h * 0.6), (w * 0.52, 2)]
    s = poly(lo, mat, sw=1.6, sh=0, hl=0) + poly_s([(w * 0.1, 2), (w * 0.02, -h * 0.66), (w * 0.04, -h), (w * 0.46, -h * 0.6), (w * 0.52, 2)], mat[2])
    s += poly_s([(-w * 0.5, 2), (-w * 0.44, -h * 0.7), (w * 0.04, -h), (-w * 0.12, -h * 0.68), (-w * 0.2, 2)], mat[0])
    s += line(f"M{w * 0.04:.1f},{-h:.1f} L{w * 0.02:.1f},{-h * 0.64:.1f} L{w * 0.1:.1f},2 M{w * 0.02:.1f},{-h * 0.64:.1f} L{-w * 0.44:.1f},{-h * 0.7:.1f}", 0.9)
    return group(s, x, y, rot=rot)


def ghost_fire(x, y, s, lean=0.0):
    """Cold flame that gives no warmth."""
    def tongue(k, dx=0.0):
        p = [(-0.62, -0.1), (-0.8, -0.8), (-0.42, -1.2), (-0.5, -1.75), (0.02 + lean * 0.4, -1.35), (0.2 + lean, -2.4), (0.5, -1.35), (0.74, -1.6), (0.78, -0.7), (0.5, -0.05), (0, 0.1)]
        return smooth_d([(x + (px * k + dx) * s, y + py * k * s) for px, py in p], True, 0.9)
    return (f'<circle cx="{x}" cy="{y - s:.1f}" r="{s * 2.1:.1f}" fill="{GHOST}" opacity="0.14"/>'
            + shape(tongue(1.0), ("#4aa6d8", "#1f6c9c", "#134a70"), sw=1.3, sh=0, hl=0) + flat(tongue(0.74), GHOST) + flat(tongue(0.4, 0.04), "#ffffff"))


# ---------------------------------------------------------------- small props

def pine(seed, h=70, lean=0.0, gaps=(), n=4):
    """Dead fir: black skirts torn by the wind, snow only where it could hold on. gaps = tiers that fell off."""
    rng = random.Random(seed)
    s = taper([(0, 4), (lean * 0.4, -h * 0.5), (lean, -h)], [8, 5, 1.4], BARK, sh=1.6)
    for i in range(n):
        t = i / (n - 1)
        y = -h * 0.24 - (h * 0.58) * t
        cx, w, d = lean * (-y / h) ** 1.6, (24 - 14.5 * t) * rng.uniform(0.92, 1.08), h * (0.27 - 0.05 * t)
        if i in gaps:                                           # bare broken sticks
            for k in (-1, 1):
                s += taper([(cx, y - 2), (cx + k * w * 0.4, y - 3), (cx + k * w * 0.72, y + 3)], [3, 2.4, 0.8], BARK, sw=1.2)
                s += cap((cx + k * w * 0.16, y - 4), (cx + k * w * 0.6, y - 1.4), 2.4, i + 4, 1.2)
            continue
        wr = w * rng.uniform(0.74, 0.98)
        pts = [(cx, y - d), (cx - w * 0.42, y - d * 0.3), (cx - w, y + d * 0.42)]
        for k, (q, drop) in enumerate(((0.16, 1.5), (0.3, 7), (0.42, 0), (0.56, 8), (0.68, 1), (0.82, 6))):
            pts.append((cx - w + (w + wr) * q, y + d * 0.4 + drop * rng.uniform(0.7, 1.1)))
        pts += [(cx + wr, y + d * 0.38), (cx + wr * 0.42, y - d * 0.28)]
        s += poly(pts, PINE, sh=1.8, hl=0.9, hatch=False)
        s += brush([(cx + w * 0.02, y - d * 0.1), (cx - w * 0.06, y + d * 0.2), (cx - w * 0.2, y + d * 0.5)], 1.3) + brush([(cx + wr * 0.3, y - d * 0.05), (cx + wr * 0.4, y + d * 0.2), (cx + wr * 0.36, y + d * 0.5)], 1.3)
        top = [(cx + w * 0.05, y - d * 1.02), (cx - w * 0.36, y - d * 0.42), (cx - w * 0.76, y + d * 0.1), (cx - w * 1.02, y + d * 0.42),
               (cx - w * 0.78, y + d * 0.5), (cx - w * 0.6, y + d * 0.2), (cx - w * 0.42, y + d * 0.4), (cx - w * 0.26, y + d * 0.02), (cx - w * 0.04, y + d * 0.12), (cx + w * 0.12, y - d * 0.46)]
        s += shape(smooth_d(top, True, 0.7), SNOW, sw=1.1, sh=1.0, hl=1.0, hatch=False)
        if i % 2 == 0:
            r = [(cx + wr * 0.36, y - d * 0.36), (cx + wr * 0.66, y + d * 0.02), (cx + wr * 0.98, y + d * 0.36), (cx + wr * 0.7, y + d * 0.42), (cx + wr * 0.42, y + d * 0.08)]
            s += shape(smooth_d(r, True, 0.7), SNOW_FAR, sw=1.0, sh=0.7, hl=0.7, hatch=False)
    return s + snow(0, 5, 15, 6, seed)


def bare_pine():
    """Trunk with snapped rungs, like a ladder nobody finished climbing."""
    s = ""
    for y, l, k in ((-15, 15, 1), (-22, 17, -1), (-31, 14, 1), (-37, 13, -1), (-46, 11, 1), (-51, 9, -1), (-58, 7, 1)):
        x = 0.06 * y
        s += taper([(x, y), (x + k * l * 0.5, y - 1), (x + k * l, y + 5)], [3.6, 2.8, 1], BARK, sw=1.3)
        s += cap((x + k * 3, y - 2), (x + k * l * 0.8, y + 0.6), 2.4, int(-y), 1.6) + (icicles((x + k * l * 0.4, y + 1), (x + k * l * 0.9, y + 4), 2, 5, int(-y)) if l > 12 else "")
    s += taper([(1, 4), (-1, -20), (-2.4, -48), (-5, -67)], [9, 6.6, 5, 0.8], BARK, sh=1.8)
    s += brush([(-1, -4), (-2, -16), (-1, -26)], 1.3) + flat(smooth_d([(-2, -29), (1, -31), (2, -27), (0, -23), (-2, -25)]), INK)
    return s + snow(0, 5, 14, 6, 7)


def snapped_pine():
    s = taper([(-6, 4), (-6, -10), (-5, -24)], [11, 9, 8.4], BARK, sh=2.2)
    s += poly([(-9.6, -21), (-10, -31), (-7, -26), (-5, -35), (-3, -27), (-0.6, -30), (-0.8, -20)], ("#c9a988", "#7d6048", "#35261b"), sh=1.2, sw=1.4)
    s += taper([(-2, -22), (14, -13), (31, 3)], [7.4, 6, 3], BARK, sh=1.8)
    for x, y, a, l in ((6, -17, -62, 11), (13, -13, -48, 13), (20, -7, -55, 10), (16, -10, 100, 9), (25, -3, -40, 9)):
        r = math.radians(a)
        s += taper([(x, y), (x + l * 0.5 * math.cos(r), y + l * 0.5 * math.sin(r)), (x + l * math.cos(r) + 2, y + l * math.sin(r))], [2.8, 2.2, 0.6], BARK, sw=1.2)
    s += cap((-1, -24), (24, -6), 3.6, 5, 2.4) + cap((-10, -30), (-5, -31), 3, 2, 1.2) + icicles((3, -17), (24, -1), 5, 7, 4)
    return s + snow(-7, 5, 15, 7, 3) + snow(29, 6, 13, 6, 9)


def ice_spikes():
    s = flat(ell_d(1, 2, 23, 7), INK)
    for x, y, h, w, a in ((-3, -3, 46, 13, -6), (10, -2, 35, 12, 14), (-14, 0, 29, 11, -24), (18, 3, 20, 9, 34), (2, 3, 24, 11, 5), (-8, 4, 15, 9, -14)):
        s += spike(x, y, h, w, a, ICE_DEEP if x in (-3, 10, 18) else ICE)
    return s + snow(-10, 7, 15, 5, 2) + snow(12, 8, 13, 4, 6)


def ice_shards():
    s = flat(ell_d(0, 2, 16, 5), INK)
    for x, y, h, w, a in ((3, 0, 24, 9, 8), (-6, 1, 18, 8, -18), (10, 3, 13, 7, 30)):
        s += spike(x, y, h, w, a, ICE if x < 0 else ICE_DEEP)
    return s + snow(-1, 5, 15, 4, 12)


COLD = ("#6fa9c2", "#204459", "#0b1c28")                 # everything inside the ice


def _block(d, inside, gloss):
    """Chunk of clear ice with something in it."""
    s = shape(d, ICE_DEEP, sw=2, sh=0, hl=0)
    g = flat(d, "#4b87a3") + inside + flat(d, "#7fc4e0", 0.2)
    for x, w in gloss:                                          # slanted reflections on the front face
        g += flat(poly_d([(x, 10), (x + w, 10), (x + w + 34, -70), (x + 34, -70)]), "#e8fbff", 0.26)
    g += ink._outside(d, 2.4, 2.4, ICE[0]) + ink._outside(d, -5.4, -5.4, ICE_DEEP[2]) + ink._outside(d, -3, -3, INK) + ink._outside(d, -1.1, -1.1, "#5fb2d6")
    return s + clip(d, g)


def _head(x, y, rot=0):
    """Gas mask and helmet of a soldier in the ice."""
    s = blob([(-6.4, -7), (6.4, -7), (6, 1), (2.6, 6), (-2.6, 6), (-6, 1)], COLD, tension=0.8, sh=1.2, sw=1.4) + circ(0, 5, 3.2, COLD, sw=1.2, hatch=False)
    s += glow(-3.1, -1.6, 2.1, GHOST, "#ffffff", 1.7) + glow(3.3, -1.6, 2.1, GHOST, "#ffffff", 1.7)
    return group(s + helmet(0, -6, 1.0, mat=COLD), x, y, rot=rot)


def frozen_soldier():
    """Still at his post."""
    d = poly_d([(-19, 6), (-22, -15), (-17, -40), (-6, -54), (8, -52), (19, -38), (22, -12), (18, 7)])
    b = blob([(-13, 9), (-13, -8), (-10, -20), (-3, -24), (5, -24), (11, -20), (14, -8), (14, 9)], COLD, tension=0.7, sh=2.4)
    b += line("M-12,-4 H13", 2.2) + line("M0,-22 V8", 1.3) + _head(0, -28, -5)
    b += limb((-13, 1), (-3, -7), 5.4, 4, COLD, sw=1.3) + limb((-3, -7), (22, -25), 2.8, 2.4, COLD, sw=1.3)
    b += limb((-11, -16), (-14, -6), 6, 5.4, COLD, sw=1.3) + limb((-14, -6), (-5, -6), 5, 4.4, COLD, sw=1.3) + limb((13, -15), (10, -14), 6, 5, COLD, sw=1.3)
    s = _block(d, b, ((-25, 4), (-18, 2), (9, 3)))
    s += limb((19, -23), (23, -26), 2.8, 2.6, IRON, sw=1.2) + poly([(21.6, -27.4), (24, -24.6), (35, -36)], "steel", sw=1.2, sh=0.7)                # bayonet has broken out
    s += line("M-21,-12 l6,4 l-2,6 l6,5 M20,-30 l-6,3 l1,4", 1.0, "#e8fbff") + cap((-15, -43), (8, -53), 4.4, 4, 2.6) + icicles((16, -40), (21, -20), 2, 7, 3)
    return s + snow(-10, 8, 16, 6, 5) + snow(13, 9, 14, 5, 8)


def frozen_reach():
    """He nearly got out."""
    d = poly_d([(-21, 7), (-25, -10), (-13, -28), (4, -36), (21, -29), (27, -8), (25, 7)])
    b = blob([(-8, 10), (-9, -6), (-2, -13), (14, -12), (22, -2), (24, 10)], COLD, tension=0.7, sh=2.4)
    b += limb((-2, -7), (-14, -14), 8, 7, COLD, sw=1.4) + limb((-14, -14), (-24, -28), 7, 6, COLD, sw=1.4) + _head(6, -15, -12)
    s = _block(d, b, ((-14, 3), (8, 4)))
    s += taper([(-15, -22), (-23, -29), (-28, -37)], [8, 7, 5.4], COAT, sw=1.4, sh=1.2)
    s += "".join(taper([(-28, -37), (x * 0.5 - 14.6, y * 0.5 - 19.6), (x, y)], [3, 2.8, 1.8], COAT, sw=1.1, sh=0.5, cap=(False, True)) for x, y in ((-38, -38), (-37, -45), (-31, -48), (-24, -45)))
    s += circ(-28.6, -38, 3.8, COAT, sw=1.2, sh=0.8) + icicles((-28, -31), (-18, -21), 3, 8, 6)
    s += line("M-17,-20 l5,5 M-16,-23 l7,-1 M-19,-17 l1,6 l5,3 M24,-20 l-6,3 l1,6", 1.1, "#e8fbff") + cap((-9, -31), (19, -30), 4.2, 9, 2.4)
    return s + snow(-14, 8, 15, 5, 15) + snow(14, 9, 17, 5, 11)


def helmet(x, y, s=1.0, rot=0, mat=IRON):
    h = blob([(-9, 1), (-8, -6), (0, -10), (8, -6), (9, 1), (12, 3), (0, 1.4), (-12, 3)], mat, tension=0.7, sh=1.8, sw=1.5)
    return group(h, x, y, scale=s, rot=rot)


def rifle_grave():
    """Helmet on a rifle: the short version of a funeral."""
    s = taper([(1, 5), (1, -6), (2, -13)], [4, 4.6, 5.6], WOOD, sw=1.3) + limb((2, -11), (3.6, -31), 3, 2.6, IRON, sw=1.3)
    s += rect(-1.4, -17, 7, 4.6, IRON, r=1, sh=1, sw=1.2) + brush([(5, -14), (12, -9), (10, -1), (5, 2)], 1.7, "#3a2c22")
    s += helmet(3.4, -29, 1.3, -9) + cap((-1, -40), (10, -41), 3, 3, 1.4) + icicles((-8, -25), (15, -28), 4, 5, 8)
    s += line("M0,-20 q-6,5 -4,10", 1.4) + circ(-4.2, -8.6, 2.4, "steel", sw=1, sh=0.6, hl=0.5, hatch=False)              # dog tag
    return s + snow(0, 5, 14, 6, 21)


def cross(kind=0):
    s = ""
    if kind == 0:
        s += limb((0, 5), (-1, -32), 6, 5, WOOD) + limb((-12, -19), (11, -23), 5, 4.6, WOOD)
        s += blob([(-7, -14), (-6, -19), (4, -21), (7, -17), (4, -14)], RAG, tension=0.8, sh=1.4, sw=1.3) + blob([(3, -17), (12, -13), (21, -15), (19, -9), (22, -4), (13, -7), (4, -11)], RAG, tension=0.5, sh=1.6, sw=1.3)
        s += helmet(-1, -30, 1.06, 9) + cap((-5, -39.4), (5, -39), 2.8, 1, 1.4) + cap((-13, -22), (-5, -23.4), 3, 6, 1.6) + cap((6, -25), (12, -26), 2.6, 9, 1.4)
        return s + icicles((-12, -16), (-7, -17), 2, 6, 2) + snow(1, 5, 15, 6, 4)
    for x, h, a in ((13, 23, 9), (-9, 27, -7)):                  # two at once: the ground was hard
        c = limb((0, 5), (0, -h), 4.6, 4, WOOD) + limb((-8, -h * 0.64), (8, -h * 0.7), 4, 3.6, WOOD) + line(f"M-3,{-h * 0.8:.1f} L3,{-h * 0.54:.1f} M3,{-h * 0.82:.1f} L-3,{-h * 0.52:.1f}", 1.4)
        c += cap((-9, -h * 0.64 - 2), (-2, -h * 0.66 - 2), 2.6, 5, 1.4) + cap((-2.6, -h - 1.4), (2.8, -h - 1.4), 2.4, 3, 1.2) + cap((3, -h * 0.7 - 1), (9, -h * 0.7 - 1.4), 2.4, 8, 1.2)
        s += group(c, x, 0, rot=a)
    return s + snow(-8, 6, 14, 6, 14) + snow(14, 6, 12, 5, 16)


def sled():
    """The dogs left first."""
    b = tube("M-31,2 Q-38,-1 -35,-9 Q-32,-14 -27,-11", 3, IRON, sw=1.3) + tube("M-31,2 L25,4", 3, IRON, sw=1.3)
    b += "".join(limb((x, 2), (x + 1, -8), 3, 3, WOOD, sw=1.2) for x in (-20, -3, 14)) + poly([(-30, -7), (28, -8), (30, -12), (-28, -11.6)], WOOD, sh=1.2)
    b += rect(-21, -27, 19, 15.6, WOOD, sh=2.4) + line("M-21,-22 h19 M-21,-17 h19 M-16,-27 v15.6 M-7,-27 v15.6", 1.2)
    b += group(rect(0, -24, 14, 12, ("#8f9a7c", "#4c573f", "#20261a"), sh=2) + skull(7, -18, 3.4, BONE), rot=5, about=(7, -12)) + limb((21, -11), (31, -28), 3, 2.4, WOOD, sw=1.2)
    b += tube("M-34,-9 Q-44,-8 -46,2 Q-47,8 -40,8", 1.6, "#8a7a5c", sw=1.1)
    b += cap((-22, -27), (-2, -27.4), 5, 2, 3) + cap((1, -24), (14, -23), 3.6, 7, 2.2) + icicles((-28, -6), (24, -7), 7, 6, 3)
    return flat(ell_d(-2, 4, 34, 7), INK) + group(b, rot=8, about=(0, 0)) + snow(18, 9, 22, 9, 8) + snow(-26, 8, 14, 4, 3)


FANG = ("#f4f6ea", "#c9cbb8", "#6b7066")


def _wolf_head(lit=True):
    b = blob([(23, -9), (17, -20), (6, -27), (-3, -24), (-8, -17), (-21, -13), (-26, -9), (-25, -3), (-14, -1), (-2, -1), (8, 2), (18, -1)], BONE, tension=0.7, sh=2.6)
    b += "".join(poly([(x - w, y), (x - 0.4 - w * 0.3, y + l), (x + w, y)], FANG, sw=1.1, sh=0.6, hatch=False) for x, y, l, w in ((-21, -4, 13, 2.8), (-14.6, -2, 5, 1.9), (-9.6, -2, 6, 2), (-4.4, -2, 5, 1.9)))
    b += flat(smooth_d([(-6, -18), (3, -20), (5, -13), (-1, -9.6), (-6, -13)], True, 0.7), INK) + flat(smooth_d([(9, -19), (16, -15), (16, -8), (8, -8)], True, 0.8), INK) + flat(ell_d(-23.6, -9.4, 2.6, 1.8, -20), INK)
    b += brush([(-9, -19), (-1, -22.6), (6, -21)], 2) + brush([(6, -8), (8, -3), (15, -3)], 1.6) + brush([(-18, -10), (-12, -9), (-8, -6)], 1.3) + brush([(8, -26), (11, -21), (8, -18)], 1.3)
    return b + (glow(-0.8, -14.4, 1.3, GHOST, "#e8fbff", 1.8) if lit else "")


def wolf():
    """Bigger than any wolf should be. The jaw is still down there."""
    return flat(ell_d(0, 2, 22, 6), INK) + group(_wolf_head(), rot=-5) + cap((7, -26), (21, -15), 3, 5, 1.8) + snow(8, 7, 18, 6, 10) + snow(-20, 9, 10, 3.6, 3)


def wolf_stake():
    """Trappers' warning, or somebody else's."""
    s = limb((1, 5), (0, -30), 5, 4, WOOD) + limb((-11, -14), (11, -16.4), 3.2, 3, WOOD, sw=1.2) + line("M-2,-13 l5,-5 M-2,-17.6 l5,4", 1.5, "#8a7a5c")
    s += line("M-9.6,-14 v5 M9.6,-16 v4", 1.4) + poly([(-11.4, -9), (-9.6, 0), (-7.8, -9)], FANG, sw=1, sh=0.5, hatch=False)
    s += blob([(7, -12), (12, -13), (13, -4), (10, 0), (9, -5)], RAG, sw=1.1, sh=0.8) + brush([(-1, -4), (0, -10), (-1, -22)], 1.2)
    return s + group(_wolf_head(False), 0, -29, scale=0.78, rot=-9) + cap((4, -51), (14, -45), 2.6, 8, 1.6) + snow(0, 5, 13, 6, 17)


def mound():
    """Went in head first."""
    BOOT = ("#8b7768", "#40332c", "#1a1412")
    s = ""
    for x, x2, y2, a in ((9, 15, -20, 8), (-1, -5, -24, -10)):
        leg = taper([(x, 2), ((x + x2) / 2 + 1, y2 * 0.45), (x2, y2)], [10, 9, 7.6], COAT, sw=1.5, sh=1.8)
        b = blob([(-5, 3), (-5.4, -6), (-14, -8), (-16, -13), (-12, -15.4), (5, -15), (6, -10), (5, 3)], BOOT, tension=0.5, sh=1.8, sw=1.6) + line("M-15.4,-14.6 L5.4,-15.2", 2.6) + line("M-4.6,-2.6 h9 M-4.4,0.6 h9", 1.2)
        s += leg + group(b, x2, y2, rot=a)
    return s + cap((-17, -40), (-4, -41), 2.6, 4, 1.2) + snow(3, 5, 24, 11, 23) + snow(-15, 8, 12, 4, 6)


def watch_fire():
    """The watch is dead. The fire is still lit, just not with fire."""
    s = limb((-9, 5), (2, -24), 3, 2.6, IRON, sw=1.3) + limb((11, 4), (-2, -24), 3, 2.6, IRON, sw=1.3) + limb((1, 7), (0, -20), 3.2, 2.8, IRON, sw=1.3)
    s += ghost_fire(0, -27, 9, 0.2) + poly([(-12, -28), (12, -28), (8, -16), (-8, -16)], IRON, sh=2.2) + line("M-6,-27 L-4,-17 M0,-27 V-17 M6,-27 L4,-17", 1.7)
    s += "".join(poly([(x - 2, -28), (x, -34), (x + 2, -28)], IRON, sw=1.1, sh=0.6, hatch=False) for x in (-11, 11)) + icicles((-9, -15), (9, -15), 5, 8, 4)
    s += limb((-20, 5), (-6, 1), 4.6, 4, BARK, sw=1.3) + limb((20, 6), (7, 2), 4.6, 4, BARK, sw=1.3)
    return s + snow(-14, 8, 12, 4, 7) + snow(12, 9, 14, 5, 9)


def dead_fire():
    """Ring of stones, burnt logs, one ember that has not given up."""
    s = flat(ell_d(0, 2, 19, 8), INK)
    s += "".join(ell(x, y, 5, 3.8, STONE, sw=1.3) for x, y in ((-14, -3), (-5, -6), (6, -6), (14, -3)))
    s += limb((-11, 3), (8, -9), 5, 4, ("#6a5a52", "#2b2320", "#141010"), sw=1.4) + limb((11, 4), (-6, -10), 5, 4, ("#6a5a52", "#2b2320", "#141010"), sw=1.4)
    s += glow(0.4, -3, 2, "#ff7a14", "#ffe08a", 2.4) + brush([(1, -8), (4, -16), (-1, -23), (4, -32)], 3, "#1c2a38")
    s += "".join(ell(x, y, 5, 4, STONE, sw=1.3) for x, y in ((-17, 4), (-7, 7.4), (6, 8), (17, 4.6)))
    return s + "".join(cap((x - 4, y - 2), (x + 4, y - 2.4), 2.4, int(x + 30), 1.2) for x, y in ((-17, 4), (-7, 7.4), (6, 8), (17, 4.6))) + snow(-20, 9, 10, 4, 5)


def gauntlet():
    """Reaching up through the crust."""
    G = ("#c3d2dc", "#667886", "#2b3640")
    s = taper([(0, 6), (-1, -6), (1, -13)], [13, 12, 11], G, sh=2) + line("M-6.6,-2 h12 M-6,-7 h12", 1.5)
    s += poly([(-9, -8), (-10.4, -15), (9.4, -17), (10.4, -9)], G, sh=1.6)
    for p in (((-6, -21), (-12, -31), (-9, -41)), ((-1.6, -24), (-3.6, -37), (1.4, -47)), ((3.6, -24), (6.4, -36), (11.4, -44)), ((8, -21), (15, -29), (20.4, -34))):
        s += taper(p, [6, 5.4, 2.4], G, sw=1.4, sh=1.2, hatch=False) + brush([(p[1][0] - 3.4, p[1][1]), (p[1][0], p[1][1] - 1.4), (p[1][0] + 3.4, p[1][1])], 1.5, taper=(0.8, 0.8))
    s += taper([(-7, -15), (-15, -18), (-20, -26)], [6, 5.4, 2.6], G, sw=1.4, sh=1.2, hatch=False)
    s += blob([(-8, -13), (-9, -22), (0, -26), (9, -23), (9.4, -14)], G, tension=0.6, sh=1.8) + brush([(-6, -18), (0, -20), (7, -18)], 1.4)
    return s + icicles((-17, -19), (-9, -14), 2, 8, 3) + icicles((12, -25), (17, -29), 1, 8, 3) + cap((-8, -23), (2, -25.4), 2.4, 4, 1.4) + snow(0, 6, 17, 7, 18)


def hedgehog():
    """Tank trap with barbed wire, both doing their job on nobody."""
    s = limb((-18, 5), (15, -25), 6, 6, IRON, sh=2) + limb((19, 5), (-15, -24), 6, 6, IRON, sh=2) + limb((1, 8), (3, -29), 6, 6, IRON, sh=2) + rivets([(-4, -9), (6, -9), (1.4, -14)], 1.2)
    s += tube("M-34,0 Q-26,-15 -14,-8 T6,-6 T26,-9 T38,3", 1.3, "rust", sw=1.0)
    s += "".join(line(f"M{x - 2.4},{y - 2.4} l4.8,4.8 M{x + 2.4},{y - 2.4} l-4.8,4.8", 1.2) for x, y in ((-29, -8), (-20, -10.6), (-9, -5), (6, -6), (17, -10), (28, -8)))
    s += cap((-19, -26), (-11, -20), 3.2, 2, 1.8) + cap((9, -26), (18, -29), 3, 5, 1.8) + cap((-1, -32), (6, -32.4), 3, 7, 1.6)
    return s + icicles((8, -14), (14, -18), 2, 6, 2) + snow(-16, 7, 14, 6, 4) + snow(17, 7, 14, 6, 13)


def field_gun():
    """Aimed at a horizon that moved."""
    G = ("#a3b3ae", "#4f5f5b", "#1f2827")
    s = limb((8, 0), (35, 8), 5.4, 4, G) + poly([(-13, -37), (-1, -41), (8, -5), (-5, 0)], G, sh=2.6, sw=1.8) + brush([(-8, -35), (-4, -25), (-7, -17)], 1.4)
    s += limb((6, -15), (-16, -24.6), 11, 9, IRON, sh=2) + taper([(-14, -24), (-30, -30.6), (-43, -36)], [7.4, 6.4, 6], IRON, sh=1.5) + group(rect(-4, -4.4, 7, 8.8, IRON, r=1, sh=1.6), -43, -36, rot=23)
    s += rivets([(-9, -31), (-1.6, -34)], 1.2) + circ(9, -5, 13, WOOD, sh=2.4) + circ(9, -5, 8.4, INK, sw=0, sh=0, hl=0)
    s += "".join(line(f"M9,-5 l{9 * math.cos(a):.1f},{9 * math.sin(a):.1f}", 2.8, WOOD[1]) for a in (0.3, 1.35, 2.4, 3.45, 4.5, 5.55)) + circ(9, -5, 3.4, IRON, sw=1.2)
    s += cap((-13.4, -37), (-1, -40.6), 3.6, 3, 1.8) + cap((-36, -36), (-22, -30), 2.4, 6, 1) + icicles((-36, -30), (-20, -23), 3, 8, 9) + cap((1, -15), (16, -15.6), 3, 8, 1.6)
    return s + snow(8, 8, 20, 7, 14) + snow(-14, 7, 13, 5, 3) + snow(32, 11, 10, 4, 5)


def snow_rock(kind):
    if kind == 0:
        s = poly([(-15, 5), (-16, -5), (-9, -15), (2, -18), (12, -12), (16, -2), (14, 6)], STONE, sh=3) + brush([(-4, -10), (0, -4), (-3, 3)], 1.5) + brush([(8, -9), (6, -2)], 1.3)
        return s + cap((-14, -9), (12, -13), 5.4, 3, 3.6) + snow(0, 7, 18, 5, 2)
    s = poly([(1, 5), (-3, -12), (3, -24), (9, -27), (17, -17), (20, -5), (20, 6)], STONE, sh=2.8) + poly([(-17, 5), (-18, -4), (-11, -11), (-1, -9), (4, 5)], STONE, sh=2.6)
    return s + brush([(9, -18), (7, -10), (11, -3)], 1.4) + cap((0, -19), (17, -18), 7, 5, 3) + cap((-17, -7), (0, -9), 4.4, 6, 3) + icicles((14, -14), (19, -9), 2, 6, 2) + snow(2, 7, 19, 5, 9)


def twigs(seed):
    """Dead grass and thorns through the crust."""
    rng = random.Random(seed)
    s = ""
    for i in range(8):
        x, a = rng.uniform(-6, 6), rng.uniform(-10, 10)
        s += brush([(x, 3), (x + a * 0.4, -5), (x + a, rng.uniform(-16, -9))], 2.3, INK if i % 3 else rng.choice(["#8a7c66", "#9db3bf"]), taper=(1, 0))
    return s + snow(0, 4, 10, 3.4, seed)


def wind(seed):
    """Sastrugi: snow combed by the wind."""
    rng = random.Random(seed)
    s = snow(2, 1, 10, 3.4, seed)
    for i, y in enumerate((-7, -4, 5, 8)):
        x, w = rng.uniform(-5, 5), rng.uniform(8, 13)
        s += brush([(x - w, y + 1), (x - w * 0.3, y - 1.4), (x + w * 0.4, y + 0.4), (x + w, y - 0.4)], 1.7, "#9fbccb" if i % 2 == 0 else "#14202c")
    return s


def tracks():
    """Footprints that stop."""
    s = ""
    for i in range(4):
        x, y = -11 + i * 8, 4 - i * 2.4 + (2.6 if i % 2 else -1.4)
        s += flat(ell_d(x, y, 3.8, 2.2, -16), "#0f1822") + brush([(x - 3.4, y + 1.8), (x, y + 3), (x + 3.8, y + 0.8)], 1.3, "#9fbccb")
    return s


# ---------------------------------------------------------------- landmarks

def _floes(spec, mat=ICE_DEEP):
    """Broken pack ice pushed up around something heavy: (x, y, w, h, tilt)."""
    s = ""
    for x, y, w, h, a in spec:
        t = poly([(-w * 0.5, 0), (-w * 0.32, -h), (w * 0.36, -h * 0.86), (w * 0.5, 0), (w * 0.1, h * 0.3)], mat, sh=1.8, hl=1.6, sw=1.7, hatch=False)
        s += group(t + poly_s([(-w * 0.32, -h), (w * 0.36, -h * 0.86), (w * 0.22, -h * 0.55), (-w * 0.3, -h * 0.66)], SNOW[0]), x, y, rot=a)
    return s


def warship():
    """The sea froze faster than she could turn."""
    HULL, PALE = ("#8fa3b1", "#434f5b", "#1a2129"), ("#a9bac6", "#5b6975", "#262f38")
    s = ""
    # superstructure, listing with the hull
    s += limb((58, -78), (64, -122), 4, 2.6, IRON) + line("M52,-106 L72,-109 M54,-98 L70,-100", 2.4) + line("M63,-118 L30,-84 M64,-118 L80,-66", 1.1)
    s += blob([(64, -121), (52, -124), (42, -119), (34, -122), (38, -113), (50, -114), (63, -112)], RAG, tension=0.6, sh=1.6, sw=1.4)
    s += poly([(40, -62), (42, -92), (74, -88), (78, -56)], PALE, sh=3.4) + poly([(45, -90), (47, -103), (68, -100), (70, -88)], PALE, sh=2.6)
    s += "".join(poly_s([(x, y), (x + 5, y + 0.5), (x + 5, y + 5), (x, y + 4.5)], c) for x, y, c in ((49.6, -98, GHOST), (57, -97.4, INK), (63.4, -96.6, INK), (46, -82, INK), (54, -81, GHOST), (62, -80, INK)))
    s += limb((22, -72), (-2, -96), 5.6, 4.6, IRON, sh=1.4) + limb((30, -72), (8, -100), 5.6, 4.6, IRON, sh=1.4) + poly([(12, -64), (15, -80), (24, -85), (38, -80), (42, -60)], PALE, sh=3)
    # hull: near side, bow plate, stem
    side = [(-40, -88), (-8, -73), (40, -62), (82, -56), (80, 8), (-20, 14), (-27, -30)]
    port = [(-40, -88), (-27, -30), (-20, 14), (-44, 8), (-56, -30), (-66, -72)]
    s += poly(port, ("#5d6d7a", "#2c363f", "#12181e"), sh=2.6, sw=2.2) + poly(side, HULL, sh=4.6, sw=2.4)
    s += clip(poly_d(side), flat(poly_d([(-30, -18), (90, -14), (90, 20), (-30, 20)]), "#5a2126") + line("M-28,-18 L90,-14", 2) + flat(poly_d([(-30, -18), (90, -14), (90, -11), (-30, -14)]), "#743034"))
    s += clip(poly_d(port), flat(poly_d([(-70, -14), (-26, -19), (-18, 20), (-70, 20)]), "#33141a"))
    s += line("M-34,-60 L82,-38 M4,-70 L8,12 M36,-63 L38,12 M62,-58 L62,12", 1.2) + "".join(brush([(x, y), (x + 0.6, y + l * 0.5), (x, y + l)], 3, "#7a4326") for x, y, l in ((-13, -51, 26), (20, -44, 18), (50, -52, 22), (72, -36, 18)))
    s += brush([(-41, -87), (-33, -58), (-27, -30), (-21, 12)], 3.4, HULL[0]) + brush([(-43, -86), (-35, -56), (-29, -28), (-23, 12)], 1.6)
    s += flat(ell_d(-13, -53, 5, 4), INK) + "".join(line(ell_d(-13 - 0.4 * i, -46 + 6 * i, 2, 3.4), 3.4) + line(ell_d(-13 - 0.4 * i, -46 + 6 * i, 2, 3.4), 1.4, "#8fa3b1") for i in range(4))
    s += line("M-15,-24 V-4", 5.4) + line("M-15,-24 V-4", 2.6, "#8fa3b1") + line("M-24,-11 Q-15,2 -5,-10", 5.8) + line("M-24,-11 Q-15,2 -5,-10", 2.8, "#8fa3b1")                                         # anchor
    s += group(line("M0,0 V-15 L-4,-11 M8,-15 H16 L11,-9 Q18,-8 15,-2 Q12,1 7,-1", 3.2, "#c3d0d8"), 14, -30, rot=9)                                                                                       # hull number 13
    s += flat(poly_d([(48, -34), (53, -42), (60, -38), (68, -42), (70, -32), (75, -25), (66, -20), (59, -24), (51, -20), (52, -28)]), INK) + line("M57,-39 V-23 M65,-40 V-21 M50,-30 H73", 2, PALE[1])      # shell hole
    s += "".join(circ(x, y, 3, INK, sw=1.4, sh=0, hl=0) + glow(x, y, 1.7, GHOST, "#ffffff", 2.0) for x, y in ((4, -49), (26, -52)))
    s += cap((-40, -87), (-10, -74), 5, 2, 3) + cap((-10, -73.4), (14, -67.6), 4, 6, 3) + cap((44, -62.6), (80, -57), 4.6, 4, 3.4) + cap((15, -82), (37, -82), 4.4, 9, 2.4) + cap((46, -104), (68, -101), 4, 12, 2.4)
    s += icicles((-36, -83), (-10, -71), 5, 13, 4) + icicles((44, -58), (80, -53), 6, 12, 8) + icicles((-64, -68), (-44, -80), 3, 10, 5)
    s = flat(ell_d(4, 4, 76, 18), INK) + spike(66, 4, 88, 20, 9) + spike(78, 8, 60, 16, 16) + group(s, -6, 1, scale=0.9)
    s += spike(66, 12, 72, 21, 3) + spike(55, 14, 42, 16, -9, ICE) + spike(77, 14, 48, 15, 13) + cap((57, -46), (69, -58), 3, 5, 2)
    s += _floes(((-54, 13, 28, 17, -16), (-32, 18, 26, 14, 10), (26, 17, 28, 12, -7))) + spike(-65, 14, 24, 10, -24)
    return s + snow(-12, 19, 34, 8, 41) + snow(48, 20, 32, 8, 42) + snow(-62, 19, 18, 6, 43)


def cathedral():
    """Grown, not built. The congregation is one."""
    I, F = ("#d2eefa", "#4a7f9b", "#1b3c51"), ("#7fb0c6", "#2f5a74", "#12293a")
    s = flat(ell_d(3, 6, 76, 17), INK)
    for x, y, h, w, a in ((-62, 4, 46, 15, -13), (63, 4, 52, 16, 12), (-50, 2, 64, 14, -5), (51, 2, 40, 14, 4), (0, -30, 88, 16, 0)):
        s += spike(x, y, h, w, a, F)

    def tower(x, h, w, tip):
        t = poly([(x - w, 8), (x - w * 0.86, -h), (x + w * 0.86, -h), (x + w, 8)], I, sh=3.6, sw=2)
        t += line(f"M{x - w * 0.3},8 V{-h} M{x - w},{-h * 0.36} h{2 * w} M{x - w},{-h * 0.7} h{2 * w}", 1.4)
        for k in (0.2, 0.52):
            y = -h * k - 4
            t += flat(smooth_d([(x - 3.4, y), (x - 3.4, y - 10), (x, y - 16), (x + 3.4, y - 10), (x + 3.4, y)], True, 0.4), INK) + flat(smooth_d([(x - 1.7, y - 1), (x - 1.7, y - 9), (x, y - 13), (x + 1.7, y - 9), (x + 1.7, y - 1)], True, 0.4), GHOST)
        if tip:
            t += "".join(spike(x + k * w * 0.86, -h + 2, 17, 6, 5 * k, I) for k in (-1, 1)) + spike(x, -h + 3, tip, w * 1.36, 0, I)
        else:                                                   # sheared off
            t += poly([(x - w * 0.9, -h + 3), (x - w * 1.04, -h - 12), (x - w * 0.4, -h - 5), (x, -h - 17), (x + w * 0.4, -h - 3), (x + w, -h - 8), (x + w * 0.9, -h + 3)], I, sh=2.4)
        return t

    s += tower(-36, 72, 11, 46) + tower(35, 62, 11, 0)
    s += poly([(-25, 8), (-25, -48), (0, -86), (25, -48), (25, 8)], I, sh=4.4, sw=2.2) + line("M-25,-48 H25 M-19,8 V-48 M19,8 V-48", 1.5)
    s += "".join(spike(x, y, 13, 5.4, a, I) for x, y, a in ((-20, -54, -16), (-11, -68, -14), (11, -68, 14), (20, -54, 16))) + spike(0, -83, 24, 8, 0, I)
    s += circ(0, -45, 13.4, INK, sw=1.4, sh=0, hl=0) + f'<circle cx="0" cy="-45" r="19" fill="{GHOST}" opacity="0.16"/>' + circ(0, -45, 11, GHOST, sw=0, sh=0, hl=0) + circ(0, -45, 5, "#e8fbff", sw=0, sh=0, hl=0)     # rose window
    s += "".join(line(f"M0,-45 L{12.6 * math.cos(math.tau * i / 8 + 0.39):.1f},{-45 + 12.6 * math.sin(math.tau * i / 8 + 0.39):.1f}", 1.7) for i in range(8)) + line(ell_d(0, -45, 6.4, 6.4), 1.5) + skull(0, -44.6, 4.6, ("#ffffff", "#bcdcea", "#4a7f9b"))
    s += flat(smooth_d([(-14, 9), (-14, -10), (-8, -21), (0, -28), (8, -21), (14, -10), (14, 9)], True, 0.5), INK) + flat(smooth_d([(-10, 9), (-10, -8), (0, -21), (10, -8), (10, 9)], True, 0.5), "#1f5f80")
    s += flat(smooth_d([(-7, 9), (-7, -5), (0, -14), (7, -5), (7, 9)], True, 0.5), "#8fdcff") + flat(smooth_d([(-5, 10), (-4.4, -1), (-2.4, -8), (0, -10), (2.4, -8), (4.4, -1), (5, 10)], True, 0.7), INK) + line("M5.6,9 V-9", 1.5)     # the congregation
    s += cap((-25, -50), (-3, -82), 4, 3, 3.4) + cap((3, -83), (16, -63), 2.6, 5, 2) + cap((-47, 0), (-26, -1), 4, 8, 2.4) + icicles((-24, -46), (-14, -47), 3, 11, 2) + icicles((14, -47), (25, -46), 3, 13, 5) + icicles((-12, -20), (12, -20), 5, 8, 9)
    s += poly([(-24, 15), (-20, 8), (20, 8), (25, 15)], I, sh=1.8) + poly([(-32, 22), (-28, 14), (28, 14), (33, 22)], I, sh=2)
    return s + spike(-52, 14, 26, 11, -20) + spike(54, 15, 30, 12, 18) + spike(44, 17, 18, 9, -8, ICE) + snow(-50, 18, 28, 8, 51) + snow(54, 20, 26, 8, 52) + snow(4, 25, 26, 4, 53)


def knight():
    """Kneeled to pray for the winter to end. Winter won."""
    A, D = ("#bccdd8", "#54687a", "#1f2a35"), ("#7f95a6", "#38485a", "#151d27")
    CAPE = ("#5c6f92", "#28344f", "#10151f")
    s = flat(ell_d(2, 6, 66, 17), INK)
    s += blob([(-54, 12), (-52, -34), (-40, -74), (-8, -92), (34, -80), (52, -40), (62, 12), (40, 6), (20, 12), (-20, 8)], CAPE, tension=0.7, sh=4.6, sw=2)
    s += brush([(-44, -58), (-48, -28), (-46, 6)], 2.4) + brush([(44, -50), (50, -22), (50, 6)], 2.4)
    s += limb((-10, -24), (-34, -4), 25, 23, D, sh=4) + limb((-34, -2), (-10, 8), 20, 16, D, sh=3) + circ(-36, -4, 12, A, sh=3) + poly([(-41, -10), (-36, -21), (-31, -10)], A, sh=1.2)                        # kneeling leg
    s += limb((12, -24), (36, -38), 25, 23, D, sh=4) + limb((37, -34), (35, 6), 21, 17, D, sh=3.6) + circ(37, -38, 12.4, A, sh=3) + poly([(32, -45), (38, -59), (43, -45)], A, sh=1.4)                            # raised knee
    s += blob([(24, 13), (25, 2), (38, -3), (49, 3), (54, 12)], A, tension=0.7, sh=2.6)
    s += blob([(-26, -22), (-31, -58), (-18, -82), (18, -82), (31, -58), (26, -22), (0, -14)], A, tension=0.7, sh=5, sw=2) + line("M-26,-40 Q0,-32 26,-41 M-23,-29 Q0,-21 24,-30", 1.8)
    s += limb((-37, -68), (-34, -46), 17, 15, D, sh=3) + limb((37, -68), (33, -46), 17, 15, D, sh=3)
    # the sword the whole pose hangs on
    s += poly([(-7, -52), (7, -52), (6, 12), (-6, 12)], ("#e4f3fa", "#8fb0c2", "#3d5a6e"), sh=2.8, sw=1.9) + line("M0,-50 V12", 1.6) + poly([(-24, -58), (24, -58), (28, -51), (6, -49), (0, -46), (-6, -49), (-28, -51)], D, sh=1.8) + skull(0, -53, 5.4, BONE)
    s += limb((0, -58), (0, -78), 6, 5.4, WOOD) + circ(0, -82, 5, D, sh=1.4) + glow(0, -82, 2, GHOST, "#ffffff", 2.0)
    s += limb((-34, -46), (-7, -63), 15, 12, A, sh=2.6) + limb((33, -46), (7, -67), 15, 12, A, sh=2.6) + blob([(-12, -57), (-13, -66), (-3, -71), (7, -69), (8, -60), (-2, -56)], D, tension=0.7, sh=2) + "".join(line(f"M{x},-68.6 l1,9", 1.3) for x in (-6, -1.4, 3))
    for k, x in ((-1, -36), (1, 37)):                             # pauldrons
        s += ell(x, -74, 18, 14.6, A, rot=14 * k, sh=3.6, sw=2) + brush([(x - 13, -70), (x, -66), (x + 13, -70)], 1.8) + poly([(x + k * 3 - 4, -85), (x + k * 9, -101), (x + k * 9 + 4 * k, -82)], D, sh=1.4)
    h = blob([(-14, 6), (-16, -10), (-10, -25), (0, -29), (10, -25), (16, -10), (14, 6), (6, 13), (0, 15), (-6, 13)], A, tension=0.6, sh=3.8, sw=2)
    h += taper([(-12, -17), (-27, -20), (-33, -33), (-28, -45)], [9.4, 8, 5.4, 0.6], BONE, sh=1.8) + taper([(12, -17), (27, -20), (32, -29)], [9.4, 8, 6.4], BONE, sh=1.8)
    h += poly([(-15, -11), (0, -6), (15, -11), (14, -1), (0, 5), (-14, -1)], INK, sw=0.6, sh=0, hl=0) + eye(-7, -4, 2.5, GHOST, 0.32) + eye(7, -4, 2.5, GHOST, -0.32) + poly([(-2.6, -28), (2.6, -28), (2, 12), (-2, 12)], D, sh=0.8, sw=1.2)
    h += "".join(line(f"M{x},6 v4.4", 1.6) for x in (-9.6, -6, 6, 9.6))
    s += group(h, 0, -96, rot=-7)
    s += cap((-51, -80), (-24, -87), 6, 4, 4) + cap((24, -87), (52, -79), 5.4, 7, 4) + cap((-10, -122), (7, -124), 4.6, 2, 2.4) + cap((28, -48), (45, -46), 3.6, 6, 2.4)
    s += icicles((-50, -66), (-28, -62), 4, 14, 3) + icicles((26, -62), (52, -66), 4, 13, 6) + icicles((-26, -50), (-10, -48), 3, 10, 2) + icicles((10, -48), (26, -50), 3, 12, 8)
    for x, y, hh, w, a in ((-54, 10, 40, 14, -16), (-42, 13, 26, 11, 6), (58, 12, 34, 13, 17), (12, 15, 22, 10, 10), (-14, 15, 18, 9, -12)):
        s += spike(x, y, hh, w, a, ICE if w == 11 else ICE_DEEP)
    s = group(s, scale=0.9, about=(0, 14))
    return s + snow(-32, 17, 32, 8, 61) + snow(32, 18, 32, 8, 62) + snow(0, 21, 20, 5, 63)


def bridge():
    """One tower still stands. Everything it held up is under the ice."""
    s = flat(ell_d(2, 8, 72, 16), INK)
    W, DK = STONE, ("#7e8b95", "#424e58", "#1b2229")
    # far cables, then the deck behind the tower
    s += line("M-6,-110 Q-44,-84 -76,-50 M8,-110 Q44,-86 66,-58", 4.4) + line("M-6,-110 Q-44,-84 -76,-50 M8,-110 Q44,-86 66,-58", 1.8, "#6d7f8c")
    s += "".join(line(f"M{x},{y} V-40", 2.6) + line(f"M{x},{y} V-40", 1, "#6d7f8c") for x, y in ((-36, -88), (-52, -74), (-66, -60), (38, -90)))
    s += line("M52,-73 Q50,-52 56,-30 M66,-58 Q71,-40 64,-22", 2.8) + line("M52,-73 Q50,-52 56,-30 M66,-58 Q71,-40 64,-22", 1.1, "#6d7f8c")                     # snapped hangers
    s += poly([(-84, -42), (-78, -46), (62, -46), (58, -40), (66, -36), (56, -33), (-74, -31), (-80, -35)], WOOD, sh=2.4, sw=2) + line("M-72,-45 V-32 M-60,-46 V-32 M-48,-46 V-32 M-36,-46 V-32 M36,-46 V-33 M46,-46 V-33", 1.4)
    s += line("M58,-36 L72,-22 L70,-12", 3.4) + line("M58,-36 L72,-22 L70,-12", 1.4, WOOD[0]) + group(rect(-7, -2, 14, 4, WOOD, sw=1.3, sh=0.8), 70, -9, rot=64) + group(rect(-6, -2, 12, 4, WOOD, sw=1.3, sh=0.8), 63, 0, rot=20)
    # tower
    body = [(-31, 8), (-27, -56), (-25, -112), (-12, -118), (2, -108), (12, -116), (20, -100), (25, -98), (28, -56), (32, 8)]
    s += poly(body, W, sh=5, sw=2.3) + clip(poly_d(body), "".join(line(f"M-34,{y} H34", 1.2) for y in range(-100, 8, 13)) + "".join(line(f"M{x},{y} v13", 1.2) for x, y in ((-17, -100), (15, -100), (-23, -87), (22, -87), (-18, -61), (18, -61), (-22, -22), (22, -22), (-24, -9), (0, -61), (24, 4), (0, -87))))
    for x in (-10.6, 10.6):                                     # twin pointed arches, sky showing above the deck
        s += flat(smooth_d([(x - 7, -47), (x - 7, -70), (x - 3, -80), (x, -85), (x + 3, -80), (x + 7, -70), (x + 7, -47)], True, 0.4), INK) + brush([(x - 9, -56), (x - 9, -72), (x, -88)], 1.8) + flat(smooth_d([(x - 7, -28), (x + 7, -28), (x + 7, 9), (x - 7, 9)], True, 0.1), INK)
    s += poly([(-34, -46), (33, -46), (36, -34), (-36, -34)], WOOD, sh=2.4, sw=2) + line("M-22,-46 V-34 M-10,-46 V-34 M2,-46 V-34 M14,-46 V-34 M26,-46 V-34", 1.4)
    s += "".join(poly([(x - 3, -46), (x - 2.4, -56), (x + 2.4, -56), (x + 3, -46)], IRON, sh=0.8, sw=1.3) + glow(x, -60, 3, GHOST, "#ffffff", 3.0) for x in (-29, 27))                               # lamps nobody lit
    s += skull(0, -96, 6.4, STONE) + brush([(18, -100), (12, -90), (18, -80), (22, -64), (17, -54)], 2.6) + brush([(-24, -30), (-19, -18), (-25, -6)], 2)
    # wagon that braked in time
    w = poly([(-13, -4), (-14, -13), (12, -13), (11, -4)], WOOD, sh=1.8, sw=1.6) + "".join(circ(x, 0, 5.4, DK, sh=1.4) + circ(x, 0, 1.6, WOOD, sw=0.8, sh=0, hl=0) for x in (-8, 8)) + rect(-9, -20, 9, 8, "wood", sh=1.4, sw=1.4)
    s += group(w, 51, -52, rot=15) + cap((40, -70), (60, -65), 2.6, 5, 1.4)
    s += cap((-82, -45), (-36, -47), 3.6, 3, 2.4) + cap((-34, -47), (-20, -47.4), 2.6, 6, 1.6) + cap((-25, -111), (-6, -114), 5.4, 8, 3.4) + cap((8, -112), (24, -98), 4, 2, 3)
    s += icicles((-80, -32), (-38, -33), 8, 17, 3) + icicles((-34, -33), (34, -33), 9, 11, 5) + icicles((38, -33), (58, -34), 4, 13, 8)
    s += poly([(-42, 17), (-36, 2), (37, 2), (44, 17)], W, sh=3.2, sw=2) + _floes(((-52, 16, 32, 14, -10), (54, 17, 34, 14, 9), (-20, 21, 28, 11, 6), (22, 22, 30, 11, -5))) + spike(-66, 16, 22, 10, -20)
    return s + snow(-34, 23, 30, 6, 71) + snow(42, 24, 30, 6, 72) + snow(2, 25, 18, 4, 73)


def mammoth():
    """The ice keeps it fresh. It keeps it angry too."""
    F, FF = ("#8fc3d8", "#1f4052", "#0a1a25"), ("#5b8ba2", "#142c3b", "#081520")
    d = poly_d([(-46, 10), (-56, -22), (-46, -66), (-26, -92), (8, -102), (40, -90), (62, -58), (70, -20), (66, 10)])
    b = flat(d, "#5f9fbb") + poly_s([(-26, -92), (8, -102), (0, -60), (-40, -30), (-56, -22), (-46, -66)], "#79b6cf")
    for x, y, w in ((8, -16, 17), (46, -18, 17)):
        b += limb((x, y), (x + 1, 12), w, w - 2, FF, sh=2)
    b += blob([(-20, -44), (-10, -70), (10, -80), (28, -72), (50, -58), (60, -34), (58, -12), (40, -16), (24, -10), (4, -12), (-12, -22)], F, tension=0.8, sh=4, sw=2)
    b += "".join(poly([(x - 4, -20), (x - 1.4, -4 + (i % 2) * 5), (x + 2, -12), (x + 4.4, -20)], F, sw=1.3, sh=1) for i, x in enumerate((0, 9, 18, 27, 36, 45, 54)))              # belly fur
    b += limb((-8, -16), (-10, 12), 18, 16, F, sh=2.4) + limb((32, -14), (32, 12), 18, 16, F, sh=2.4) + "".join(brush([(x, y), (x + 3, y + 9), (x + 1, y + 17)], 2) for x, y in ((14, -66), (26, -58), (38, -50), (8, -46), (24, -38), (42, -34)))
    b += blob([(-40, -46), (-34, -68), (-18, -80), (-4, -72), (-2, -50), (-12, -34), (-28, -30)], F, tension=0.8, sh=3.4, sw=2) + poly([(-31, -72), (-24, -92), (-19, -82), (-12, -91), (-8, -72)], F, sw=1.6, sh=1.6)
    b += blob([(-8, -62), (4, -58), (6, -42), (-4, -36), (-10, -46)], FF, tension=0.8, sh=1.6) + eye(-23, -52, 3.4, GHOST, 0.35) + brush([(-35, -60), (-26, -63), (-15, -57)], 3)
    b += taper([(-32, -44), (-43, -30), (-42, -14), (-33, 0)], [17, 14, 11, 8], F, sh=2) + line("M-49,-33 l11,6 M-49,-24 l11,3 M-48,-15 l10,0", 1.7)
    g = b + flat(d, "#7fc4e0", 0.1) + "".join(flat(poly_d([(x, 14), (x + w, 14), (x + w + 60, -110), (x + 60, -110)]), "#e8fbff", 0.2) for x, w in ((-34, 5), (-24, 2.4), (14, 6)))
    g += ink._outside(d, 3, 3, ICE[0]) + ink._outside(d, -9, -9, ICE_DEEP[2]) + ink._outside(d, -5, -5, INK) + ink._outside(d, -1.4, -1.4, "#5fb2d6")
    s = flat(ell_d(4, 6, 76, 17), INK) + spike(56, 2, 62, 18, 12) + spike(-44, 4, 40, 14, -16) + shape(d, ICE_DEEP, sw=2.4, sh=0, hl=0) + clip(d, g)
    s += line("M44,-88 l-8,16 l9,8 l-7,13 M-50,-44 l12,3 l3,9 M62,-40 l-12,6 l4,10", 1.6, "#e8fbff") + brush([(10, -101), (6, -88), (13, -80), (8, -70)], 2.2, "#e8fbff")
    # tusks have broken through
    s += taper([(-24, -32), (-38, -12), (-62, -4), (-82, -20), (-80, -42)], [10, 11, 9, 6.4, 0.8], ("#cfc7a6", "#857c62", "#3d382b"), sh=2)
    s += taper([(-14, -30), (-24, -4), (-50, 8), (-74, 0), (-84, -22)], [11, 12, 10.4, 7.6, 0.8], ("#fbf4da", "#b9ac86", "#5c5239"), sh=2.8, sw=1.8) + "".join(brush([(x - 1, y - 5), (x + 2, y), (x, y + 5)], 1.4) for x, y in ((-34, 3), (-46, 7), (-58, 7)))
    s += poly([(-31, -8), (-22, -14), (-14, -8), (-17, 2), (-27, 2)], ICE, sw=1.4, sh=1.6) + icicles((-60, 10), (-34, 6), 4, 10, 4)
    # spears of the people who found it first
    for x, y, x2, y2 in ((34, -72, 58, -112), (52, -52, 84, -84)):
        s += limb((x, y), (x2, y2), 3.4, 3, WOOD, sw=1.4) + blob([(x2 - 8, y2 + 10), (x2 - 1, y2 + 8), (x2 + 3, y2 + 18), (x2 - 1, y2 + 22), (x2 - 4, y2 + 17), (x2 - 8, y2 + 19)], RAG, tension=0.5, sh=1, sw=1.2)
    s += cap((-42, -72), (-4, -99), 6, 3, 4) + cap((2, -101), (32, -95), 5.4, 8, 3.6) + icicles((48, -74), (66, -40), 3, 10, 6)
    return s + spike(72, 14, 26, 11, 20, ICE) + spike(18, 16, 16, 9, -8, ICE) + snow(-30, 18, 34, 7, 81) + snow(44, 18, 38, 9, 82)


PROPS = [
    (lambda: pine(3, 70), (-34, -84, 68, 102), 16, 7), (lambda: pine(8, 58, 5, (1,)), (-34, -72, 68, 90), 16, 6), (lambda: pine(14, 48, -4, (0, 3)), (-34, -62, 68, 80), 15, 6),
    (bare_pine, (-28, -78, 56, 96), 13, 4), (snapped_pine, (-28, -44, 76, 62), 20, 3), (ice_spikes, (-36, -56, 76, 74), 20, 3), (ice_shards, (-24, -32, 48, 46), 13, 5),
    (frozen_soldier, (-32, -66, 72, 86), 19, 2.4), (frozen_reach, (-46, -58, 84, 78), 22, 2), (rifle_grave, (-22, -50, 44, 68), 12, 2.6), (lambda: cross(0), (-24, -50, 52, 68), 13, 2.4),
    (lambda: cross(1), (-28, -38, 60, 56), 16, 3), (sled, (-56, -44, 104, 66), 30, 2), (wolf, (-36, -40, 70, 60), 18, 2), (wolf_stake, (-28, -62, 56, 80), 13, 1.2),
    (mound, (-32, -48, 64, 66), 18, 2), (watch_fire, (-32, -64, 64, 84), 17, 2.6), (dead_fire, (-36, -42, 68, 60), 20, 2), (gauntlet, (-28, -56, 56, 74), 14, 2),
    (hedgehog, (-42, -44, 88, 62), 24, 3), (field_gun, (-54, -52, 102, 76), 28, 2), (lambda: snow_rock(0), (-26, -30, 52, 48), 15, 5), (lambda: snow_rock(1), (-26, -36, 52, 54), 15, 4),
    (lambda: twigs(1), (-20, -24, 40, 36), 8, 8), (lambda: twigs(4), (-20, -24, 40, 36), 8, 8), (lambda: wind(1), (-24, -16, 48, 30), 6, 8), (lambda: wind(5), (-24, -16, 48, 30), 6, 8), (tracks, (-24, -14, 48, 28), 6, 3),
]
MBOX = (-88, -134, 176, 172)
LANDMARKS = [(warship, MBOX, 58), (cathedral, MBOX, 58), (knight, MBOX, 52), (bridge, MBOX, 58), (mammoth, MBOX, 60)]
COUNT = 95
