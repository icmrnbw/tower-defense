"""Imp (swarmling): a cackling cinder. Nearly all head: swept horns, a furnace mouth, a burning tail and a stolen knife."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, flat, limb, line, poly, poly_s, smooth_d

SKIN = ("#cbb2da", "#7f6490", "#33213f")
FAR = ("#7b6788", "#40304c", "#1b1222")
HORN = ("#fff2d2", "#c4b189", "#6a5836")
GLOW = "#c44dff"
HOT = "#fbeaff"


def wing(mat):
    w = blob([(-2, -19), (-10, -31), (-18, -35), (-34, -38), (-28, -31), (-37, -26), (-28, -23.5), (-28, -15), (-20, -17), (-15, -11), (-10, -15), (-2, -12)],
             mat, tension=0.3, sh=1.3, sw=1.7)
    w += brush([(-2, -16), (-13, -30), (-34, -37.4)], 3, mat[0]) + brush([(-12, -29), (-23, -25.4), (-35, -26)], 1.5) + brush([(-10, -26), (-18, -20.5), (-26, -16)], 1.5)
    return w


def flame(x, y, s):
    out = blob([(x - 5 * s, y + 1 * s), (x - 7 * s, y - 5 * s), (x - 5 * s, y - 9 * s), (x - 8 * s, y - 16 * s), (x - 1 * s, y - 12 * s), (x + 1 * s, y - 19 * s),
                (x + 4 * s, y - 10 * s), (x + 6 * s, y - 4 * s), (x + 3 * s, y + 2 * s)], GLOW, tension=0.8, sh=0, hl=0, sw=1.5)
    return out + flat(smooth_d([(x - 2.6 * s, y), (x - 3 * s, y - 5 * s), (x - 0.4 * s, y - 10 * s), (x + 2.6 * s, y - 4.5 * s), (x + 1.4 * s, y + 0.6 * s)]), HOT)


def monster():
    p = [shadow(27, 8)]
    p.append(part("wing_b", wing(FAR), (-3, -14), 0, "torso", flap=0.5, phase=0.5, base=0.45))
    p.append(part("arm_b", limb((-2, -15), (-10, -11), 5, 4.2, FAR, hl=0.8, sh=0.6) + circ(-10.6, -10.6, 3, FAR), (-2, -15), 0.5, "torso", swing=0.45))
    curl = "M-3,-8 C-11,-1 -22,0 -29,-6"
    p.append(part("tail", line(curl, 5.4) + line(curl, 2.2, SKIN[1]) + flame(-29.5, -6.5, 0.9), (-3, -8), 0.6, "torso", drift=0.16, speed=7, base=0.04))
    for side, x, z, mat, ph in (("b", -2.6, 1, FAR, math.pi), ("f", 3, 4, SKIN, 0.0)):
        p.append(part("thigh_" + side, limb((x, -10), (x + 1.4, -5), 5, 4, mat), (x, -10), z, swing=0.8, phase=ph))
        foot = blob([(x - 3, 0), (x - 1.6, -5), (x + 3, -5), (x + 4.4, -2.6), (x + 9.4, 0)], mat, sh=0.8, hl=0.7)
        p.append(part("shin_" + side, foot, (x + 1.4, -5), z + 0.1, "thigh_" + side, knee=0.8, phase=ph))
    torso = blob([(-6, -8), (-7, -17), (4, -19), (7, -10), (1, -5.5)], SKIN, sh=1.3)
    p.append(part("torso", torso, (0, -8), 3, swing=0.06, freq=2, base=0.05))
    p.append(part("wing_f", wing(("#98809f", "#4d3a58", "#1f1527")), (-3, -14), 3.5, "torso", flap=0.55, base=0.2))
    # jaw chatters on its own: that is the cackle
    jaw = blob([(-6, -22), (1, -17.5), (10, -16.5), (17, -18.5), (23, -21), (21, -13), (13, -8.5), (3, -9.5), (-6, -15)], SKIN, tension=0.7, sh=1.4, rim=GLOW, rim_w=0.9)
    jaw += "".join(poly([(x - 1.7, y), (x + 1.7, y - 0.3), (x + 0.4, y - 5.4)], "bone", sw=0.7, sh=0, hl=0) for x, y in ((6.6, -16), (11.8, -16), (17, -18)))
    p.append(part("jaw", jaw, (-2, -20), 4.8, "head", drift=0.15, speed=15, base=0.02, cast=0.35))
    # throat fire shows between the jaws
    head = flat(smooth_d([(-3, -25), (18, -28), (21, -20), (12, -14), (-1, -17)], True, 0.6), INK)
    head += flat(smooth_d([(0, -24), (17, -26), (18, -20.5), (11, -16), (2, -18)], True, 0.6), GLOW) + flat(smooth_d([(3, -23), (13, -23.5), (12, -19), (5, -19.5)]), HOT)
    head += blob([(8, -39), (12.4, -42), (13.6, -47.6), (16.4, -45.4), (18.4, -46.4), (17.6, -36)], HORN, sh=1.2, sw=1.6, tension=0.3)   # snapped horn
    skull = blob([(-14, -26), (-14, -36), (-5, -42), (7, -42), (16, -38), (20, -34), (28, -31), (31, -25.5), (25, -26.5), (20, -25), (10, -24.5), (1, -22), (-7, -19)],
                 SKIN, tension=0.7, sh=1.7, hl=1.6)
    skull += "".join(poly([(x - 1.9, y), (x + 1.9, y - 0.4), (x + 0.8, y + ln)], "bone", sw=0.7, sh=0, hl=0) for x, y, ln in ((4, -23.6, 5), (9, -25, 4.6), (14, -25.2, 4.6), (19, -25.6, 6.4)))
    skull += brush([(24, -30.5), (26, -28.6), (28.6, -28.4)], 1.4)
    skull += brush([(2, -42), (-1, -37.5), (-6, -36), (-7, -30.5)], 2.2) + brush([(1.6, -41.5), (-1, -37.5), (-6, -36), (-7, -31.5)], 1.2, GLOW)
    # the good horn, swept back
    skull += blob([(-12, -35), (-5, -42), (-14, -47), (-24, -47), (-33, -54), (-29, -42), (-22, -36)], HORN, sh=1.5, sw=1.7)
    skull += "".join(brush([(x, y), (x + 1.2, y + 4), (x - 1, y + 7)], 1.3) for x, y in ((-13, -46), (-19, -46)))
    slit = [(1, -37.4), (10, -33.8), (19, -33), (15.6, -28.2), (7, -27.8)]
    d = smooth_d(slit, True, 0.4)
    skull += f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>' + flat(d, GLOW) + flat(smooth_d([(5.8, -33.6), (10.6, -31.6), (15.6, -31), (13.4, -29.2), (8.6, -29.4)], True, 0.5), HOT)
    skull += brush([(-11, -28), (-6, -24.6), (0, -24)], 1.5) + brush([(-9, -31), (-5, -28)], 1.3)
    skull += brush([(-3, -40.6), (8, -37), (20.6, -35)], 3.2)
    p.append(part("head", head + skull, (0, -16), 5, "torso", swing=0.12, freq=2, phase=1.0, base=-0.08))
    knife = limb((13.5, -9), (17.5, -13), 4.4, 4.4, "wood", sw=1.6) + poly([(15.4, -16.4), (19, -21), (20.4, -20), (24, -26), (25.6, -25), (37, -39), (38, -29), (21.5, -11.4)], "steel", sh=1.1, hl=1.5, sw=1.7)
    knife += poly_s([(31.5, -31.6), (37, -38.4), (37.8, -29.4), (33.6, -24.8)], "#a8161c")
    p.append(part("weapon", knife, (15, -10), 6, "arm_f", drift=0.2, speed=9, base=0.1))
    p.append(part("arm_f", limb((4, -14), (13, -9.5), 4.8, 4.2, SKIN) + circ(14, -9.4, 3.2, SKIN), (4, -14), 7, "torso", swing=0.5, phase=math.pi, base=0.15, cast=-1.3))
    return dict(id="imp", style="biped", height=54, r=6, fit=5.5, motion={"bob": 3.4, "stride": 26, "flap_speed": 22}, parts=p)
