"""World 1, Dead Vale: withered woods, graves, crows, a poisoned village."""
import math
import random

import ink
from ink import (INK, blob, brush, circ, ell, eye, flat, glow, group, hazard, limb, line, poly, poly_s, rect, rivets,
                 skull, spots, trefoil, tube)


def _branch(rng, x, y, a, length, w, depth):
    x1, y1 = x + math.cos(a) * length, y + math.sin(a) * length
    s = limb((x, y), (x1, y1), w, w * 0.62, "wood", sw=1.3)
    if depth:
        for da in (-0.62, 0.5):
            s = _branch(rng, x1, y1, a + da + rng.uniform(-0.25, 0.25), length * rng.uniform(0.6, 0.8), w * 0.6, depth - 1) + s
    return s


def dead_tree(seed, h=22, lean=0.0):
    rng = random.Random(seed)
    s = blob([(-9, 3), (-4, -4), (4, -4), (10, 3), (3, 1), (-3, 2)], "wood", sh=1.2)
    return s + _branch(rng, 0, 1, -math.pi / 2 + lean, h, 7.5, 3)


def grave(kind=0):
    s = blob([(-13, 3), (-9, -3), (10, -3), (14, 3), (0, 6)], ("#4a4334", "#2f2a20", "#16130e"), sh=1.4)
    if kind == 0:
        s += blob([(-8, 0), (-8, -17), (-4, -23), (4, -23), (8, -17), (8, 0)], "stone", tension=0.7)
        s += line("M0,-19 V-8 M-4,-15 H4", 1.8) + brush([(5, -21), (2, -14), (4, -9)], 1)
    elif kind == 1:
        s += rect(-2.5, -25, 5, 26, "wood") + rect(-9, -19, 18, 5, "wood") + skull(0, -26, 4)
    else:
        s += group(rect(-7, -18, 14, 19, "stone", r=2), rot=14) + brush([(-4, -10), (2, -8), (5, -11)], 1.3)
    return s


def rock(seed):
    rng = random.Random(seed)
    n = 7
    pts = [(math.cos(math.tau * i / n) * 12 * rng.uniform(0.75, 1.1), -5 + math.sin(math.tau * i / n) * 8 * rng.uniform(0.8, 1.1)) for i in range(n)]
    return poly(pts, "stone", sh=2.6) + brush([(pts[5][0] * 0.5, pts[5][1]), (0, -5), (3, 1)], 1.3)


def grass(seed):
    rng = random.Random(seed)
    s = ""
    for _ in range(7):
        x = rng.uniform(-7, 7)
        s += brush([(x, 2), (x + rng.uniform(-2, 2), -5), (x + rng.uniform(-6, 6), rng.uniform(-13, -8))], 1.7, rng.choice([INK, INK, "#2f3627", "#6f7a5c"]), taper=(1, 0))
    return s


def barrel():
    s = flat(ink.smooth_d([(-14, 4), (-6, -1), (10, 0), (17, 5), (4, 9), (-9, 8)]), INK) + flat(ink.smooth_d([(-12, 4), (-5, 0.5), (9, 1.5), (14, 5), (4, 7.5), (-8, 6.5)]), "#a6e01e")
    s += rect(-7, -19, 14, 20, "nuke", r=2, sh=2.6) + line("M-7,-13 H7 M-7,-5 H7", 1.5) + ell(0, -19, 7, 2.6, "nuke", sh=0.6, hatch=False)
    return s + trefoil(-0.5, -9, 3.4)


def fence():
    s = tube("M-22,-9 L22,-7", 2.6, "wood", sw=1.1)
    for x, h, a in ((-18, 17, -4), (-6, 19, 3), (7, 15, -7), (18, 18, 6)):
        s += group(poly([(x - 2.4, 2), (x - 2.4, -h), (x, -h - 4), (x + 2.4, -h), (x + 2.4, 2)], "wood", sh=1), rot=a, about=(x, 0))
    return s


def crow_post():
    s = limb((0, 2), (1, -24), 4, 3, "wood")
    s += blob([(-6, -28), (-3, -34), (3, -35), (6, -31), (2, -26), (-9, -22)], "#23222c", sh=1.4) + poly([(5, -33), (11, -31), (5, -30)], "nuke", sh=0, sw=0.8)
    return s + circ(3.4, -32.5, 0.9, "#ff3a1e", sw=0, sh=0, hl=0)


def bones():
    s = ""
    for a in (20, -35):
        s += group(limb((-9, 0), (9, 0), 2.6, 2.6, "bone", sw=1.1) + "".join(circ(x, y, 1.9, "bone", sw=1, sh=0.4, hatch=False) for x in (-10, 10) for y in (-1.3, 1.3)), rot=a)
    return s + skull(1, -5, 6)


def stump():
    s = blob([(-13, 3), (-8, -3), (-8, -11), (8, -11), (8, -3), (13, 3), (3, 2), (-4, 4)], "wood", tension=0.6)
    s += ell(0, -11, 8, 3.4, ("#e8c48a", "#a8814e", "#5a3a1c"), sh=0.7, hatch=False) + line(ink.ell_d(0, -11, 4.5, 1.8), 0.8)
    return s + limb((5, -10), (15, -23), 2.6, 2.2, "wood", sw=1.1) + poly([(10, -24), (17, -31), (21, -22), (15, -19)], "steel", sh=1.2)


# ---------------------------------------------------------------- landmarks

def bomb():
    """A dud nuclear bomb nose-down in a crater."""
    s = flat(ink.ell_d(3, 6, 52, 22), INK) + ell(0, 3, 47, 18, ("#6d6552", "#3a3529", "#1a1812"), sh=4) + flat(ink.ell_d(2, 5, 30, 10), INK)
    b = blob([(-15, 14), (-17, -20), (-13, -42), (13, -42), (17, -20), (15, 14)], "gunmetal", sh=5, tension=0.7)
    b += rect(-17, -18, 34, 9, "nuke", r=1, sh=2) + line("M-16,-30 H16", 1.6) + rivets([(-10, -35), (0, -35), (10, -35)], 1.3)
    b += poly([(-13, -42), (-26, -66), (-8, -62), (-6, -42)], "crimson") + poly([(13, -42), (26, -66), (8, -62), (6, -42)], "crimson")
    b += poly([(-5, -40), (-5, -70), (5, -70), (5, -40)], "crimson") + trefoil(0, -4, 9, INK, "#f2b90f")
    s += group(b, rot=17, about=(0, 4))
    s += blob([(-34, 8), (-22, 3), (-8, 9), (8, 5), (24, 11), (34, 6), (30, 17), (0, 22), (-26, 17)], ("#6d6552", "#3a3529", "#1a1812"), sh=2.4)
    return s + brush([(-44, -4), (-60, -12), (-72, -10)], 2.4) + brush([(44, 8), (58, 14), (74, 13)], 2.4)


def chapel():
    s = poly([(-34, 6), (-34, -34), (34, -30), (34, 6)], "stone", sh=5) + poly([(-40, -32), (-20, -62), (4, -58), (38, -28)], "wood", sh=4)
    s += poly([(-10, -40), (-10, -84), (12, -84), (12, -38)], "stone", sh=4) + poly([(-14, -82), (1, -114), (16, -82)], "cloth", sh=4)
    s += line("M1,-114 V-128 M-5,-122 H7", 3) + flat(ink.smooth_d([(-3, -62), (-3, -72), (1, -77), (5, -72), (5, -62)], True, 0.6), "#a6e01e")
    s += flat(ink.smooth_d([(-9, 7), (-9, -14), (0, -22), (9, -14), (9, 7)], True, 0.6), INK) + flat(ink.poly_d([(-28, -6), (-20, -6), (-20, -20), (-28, -18)]), "#a6e01e")
    s += line("M-24,-20 V-6 M-28,-12 H-20", 1.2) + brush([(14, -28), (22, -16), (18, -6), (28, 4)], 2) + brush([(-32, -44), (-22, -40), (-12, -50)], 2)
    return s + poly_s([(20, -44), (28, -40), (25, -36), (18, -38)], INK) + group(rock(3), 38, 8) + group(grave(2), -46, 10)


def giant_skull():
    s = flat(ink.ell_d(4, 8, 54, 16), INK) + skull(0, -22, 34)
    s += eye(-12, -24, 4, "#a6e01e", 0.2) + eye(13, -24, 4, "#a6e01e", -0.2) + brush([(-20, -52), (-12, -42), (-15, -34)], 2.4) + brush([(8, -56), (12, -48)], 2)
    s += poly([(-30, -44), (-50, -70), (-44, -36)], "bone") + poly([(28, -46), (52, -66), (42, -34)], "bone")
    return s + group(grass(4), -34, 10, 1.4) + group(grass(6), 32, 11, 1.4)


def wreck():
    s = flat(ink.ell_d(3, 6, 50, 13), INK) + blob([(-46, 2), (-44, -14), (-24, -18), (-14, -32), (16, -32), (26, -17), (44, -13), (47, 2)], "rust", tension=0.5, sh=4)
    s += poly([(-19, -18), (-11, -28), (-1, -28), (-1, -18)], "#23222c", sh=0) + poly([(3, -18), (3, -28), (14, -28), (21, -18)], "#23222c", sh=0)
    s += circ(-28, 3, 9, "gunmetal") + circ(28, 3, 9, "gunmetal") + circ(-28, 3, 3.4, "rust", sw=0.8) + circ(28, 3, 3.4, "rust", sw=0.8)
    return s + brush([(-40, -8), (-24, -6), (-12, -9)], 1.6) + spots(20, -8, 12, 14, 1.4) + group(grass(9), 44, 6, 1.3) + skull(-6, -21, 4.4)


BOX = (-34, -62, 68, 74)
PROPS = [  # (draw function, view box, footprint radius, weight)
    (lambda: dead_tree(1), (-44, -78, 88, 88), 15, 5), (lambda: dead_tree(5, 26, 0.15), (-48, -86, 96, 96), 16, 4),
    (lambda: dead_tree(9, 19, -0.2), (-44, -74, 88, 84), 14, 4), (lambda: grave(0), BOX, 13, 4), (lambda: grave(1), BOX, 12, 3),
    (lambda: grave(2), BOX, 12, 2), (lambda: rock(2), BOX, 13, 5), (lambda: rock(7), BOX, 13, 4), (lambda: grass(1), BOX, 7, 5),
    (lambda: grass(2), BOX, 7, 5), (lambda: grass(3), BOX, 7, 4), (barrel, BOX, 14, 2), (fence, BOX, 20, 2), (crow_post, BOX, 9, 2),
    (bones, BOX, 11, 3), (stump, BOX, 13, 3),
]
MBOX = (-84, -134, 168, 168)
LANDMARKS = [(bomb, MBOX, 46), (chapel, MBOX, 48), (giant_skull, MBOX, 46), (wreck, MBOX, 46)]
COUNT = 88
SCALE = 1.22
