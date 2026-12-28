"""Rockworm (burrower): a blind maggot in rusty tunnel plating. Two rings of teeth turn against each other like a drill."""
import math

from build_monsters import part, shadow
from ink import INK, brush, circ, ell_d, flat, glow, group, line, rivets, shape, smooth_d
from monsters.wraith import cut_d

SKIN = ("#f0d2c4", "#ab7f7c", "#573943")
LIP = ("#ffb09a", "#b9504a", "#5e1c20")
SLIME = "#a6e01e"
MOUTH = (19, -21)


def ring_d(cx, cy, rx, ry, qx, qy):
    """Swollen ring of flesh: lumpy outside, smaller lumpy hole."""
    def pts(a, b, s, lump, k):
        return [(cx + a * q * math.cos(s * t), cy + b * q * math.sin(s * t))
                for t in (math.tau * i / 28 for i in range(28)) for q in (1 + lump * math.sin(k * t + 0.8),)]
    return smooth_d(pts(rx, ry, 1, 0.05, 7)) + " " + smooth_d(pts(qx, qy, -1, 0.07, 5))


def teeth(lengths, r0, w, mat, turn=0.0, hook=0.35):
    """Crooked fangs on a circle around MOUTH. lengths: how far each one reaches in from r0."""
    out = ""
    for i, q in enumerate(lengths):
        a = math.tau * (i + turn) / len(lengths)
        pt = lambda r, b: (MOUTH[0] + r * math.cos(b), MOUTH[1] + r * math.sin(b))
        d = cut_d([(*pt(r0, a - w), 1), pt(r0 - q * 0.55, a - w * 0.5), (*pt(r0 - q, a + hook), 1), pt(r0 - q * 0.45, a + w * 1.1), (*pt(r0, a + w), 1)])
        out += shape(d, mat, sw=1.1, sh=0, hl=0.4, hatch=False)
    return out


def feet(xs, y=0):
    return "".join(shape(cut_d([(x - 2.2, y - 6, 1), (x + 2.4, y - 6, 1), (x + 3.0, y - 2), (x + 1.2, y + 1.5, 1), (x - 0.6, y - 2)]), "leather", sw=1.3, sh=0.6, hatch=False)
                   for x in xs)


def plate(x, y, w, h, spike):
    """Rusted armour plate over the back of a ring, bent up into a spike."""
    d = cut_d([(x - w, y + h, 1), (x - w * 0.95, y + h * 0.25), (x - w * 0.55, y - h * 0.15), (x - w * 0.3, y - spike, 1), (x + w * 0.15, y - h * 0.3),
               (x + w * 0.8, y + h * 0.1), (x + w * 1.05, y + h * 0.9, 1), (x + w * 0.3, y + h * 0.62), (x - w * 0.3, y + h * 0.95, 1), (x - w * 0.6, y + h * 0.7)])
    return shape(d, "rust", sh=2.0, sw=1.6)


def monster():
    p = [shadow(38, 9)]
    seg = feet((-7, 1, 8))
    seg += shape(cut_d([(-15, -9), (-14, -24), (-5, -32), (7, -31), (14, -22), (15, -9), (8, -2.5), (-8, -2.5)]), SKIN, sh=3.2, rim=SLIME)
    seg += brush([(-11, -11), (-1, -6.5), (12, -11)], 1.8)
    seg += brush([(-2, -18), (0.5, -14), (-1.5, -10)], 3.2) + line("M1.8,-17 q1.8,3 0,6", 0.8, "#f0d2c4")
    seg += plate(0, -29, 13.5, 13, 9) + rivets([(-8, -23), (7, -24)], 1.3) + brush([(1, -30), (3, -25), (1, -21)], 1.3)
    p.append(part("seg", seg, (0, -16), 1))
    tail = shape(cut_d([(14, -27), (2, -26), (-12, -18), (-27, -11), (-38, -14, 1), (-33, -5), (-18, -1), (4, -1), (14, -6)]), SKIN, sh=2.8, rim=SLIME)
    tail += brush([(4, -24), (0, -14), (4, -3)], 2.0) + brush([(-9, -18), (-12, -10), (-8, -2)], 1.7) + brush([(-21, -12), (-23, -7), (-20, -2)], 1.4)
    tail += shape(cut_d([(12, -28, 1), (1, -31), (-8, -34, 1), (-10, -25), (-19, -23, 1), (-14, -16, 1), (0, -20), (11, -17, 1)]), "rust", sh=1.8, sw=1.5)
    tail += rivets([(3, -25)], 1.3)
    p.append(part("tail", tail, (8, -14), 0))
    # head: neck ring, blind face with a cluster of glowing pores, drill mouth
    hook = shape(cut_d([(4, -34, 1), (14, -45), (30, -47), (44, -33, 1), (34, -37), (32, -33, 1), (28, -37.5), (25, -34, 1), (21, -37), (13, -29, 1)]), "gunmetal", sh=1.6, sw=1.6)
    hook += brush([(13, -40), (22, -43), (32, -42)], 1.3) + rivets([(12, -36)], 1.3)
    p.append(part("hook_b", group(hook, 3, 1), (12, -34), 2, "head", drift=0.13, speed=5.0, phase=0.5, base=-0.04))
    head = feet((-6, 2, 10))
    head += shape(cut_d([(-14, -10), (-14, -26), (-5, -36), (8, -39), (20, -38), (27, -30), (29, -18), (25, -7), (14, -1.5), (-6, -2)]), SKIN, sh=3.4, rim=SLIME)
    head += brush([(-7, -9), (3, -4.5), (13, -5)], 1.8)
    head += plate(-3, -36, 14, 17, 9) + rivets([(-11, -27), (6, -33), (-1, -25)], 1.4) + brush([(-5, -36), (-3, -30), (-6, -25)], 1.4)
    head += circ(1, -15, 3.0, INK, sw=0, sh=0, hl=0) + glow(1, -15, 1.7, SLIME, halo=2.0) + glow(-5, -12, 1.1, SLIME, halo=2.0) + glow(-3.5, -18, 1.0, SLIME, halo=2.0)
    head += flat(ell_d(*MOUTH, 14, 16.5), INK)
    p.append(part("head", head, (0, -14), 3, swing=0.07, phase=0.6))
    p.append(part("teeth_o", teeth((10.5, 7.5, 11, 8, 10.5, 7, 11, 8.5), 15.5, 0.3, "paper"), MOUTH, 4, "head", spin=0.8))
    core = circ(*MOUTH, 9, INK, sw=0, sh=0, hl=0) + glow(*MOUTH, 4.6, SLIME, "#f6ffc0", halo=1.8)
    core += teeth((6, 4.5, 6.5, 5, 6), 9.5, 0.34, ("#d9c794", "#a5915f", "#3c311d"), 0.5, -0.5)
    p.append(part("teeth_i", core, MOUTH, 3.9, "head", spin=-1.3))
    lip = shape(ring_d(*MOUTH, 15.4, 18.4, 10.8, 13.4), LIP, sw=1.6, sh=0.9, hl=1.2, hatch=False)
    for a in (0.3, 1.0, 1.9, 2.5, 3.3, 4.2, 4.9, 5.6):
        c, q = math.cos(a), math.sin(a)
        lip += brush([(MOUTH[0] + 10.5 * c, MOUTH[1] + 13 * q), (MOUTH[0] + 14.2 * c + q, MOUTH[1] + 17 * q - c)], 1.4)
    p.append(part("lip", lip, MOUTH, 5, "head"))
    low = f'<g transform="translate(-3,-47) scale(1,-1)">{hook}</g>'
    p.append(part("hook_f", low, (10, -14), 6, "head", drift=0.12, speed=5.0, base=0.02))
    return dict(id="worm", style="worm", height=46, r=13, fit=2.615, canvas=(130, 110),
                motion={"stride": 70}, extra={"segments": 5, "spacing": 19, "wave": 5.0, "taper": 0.06}, parts=p)
