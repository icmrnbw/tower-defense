"""Shaman (mender): goblin plague doctor. Beaked mask, dripping hood, a crook with a green lantern and a rack of bad medicine."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell, flat, limb, line, poly, poly_s, rect, smooth_d

ROBE = ("#7fa395", "#3e5c53", "#182722")
FAR = ("#55736a", "#293d37", "#111b18")
SKIN = ("#d3dc8a", "#87984a", "#3c4620")
GLOW = "#54f58c"


def bottle(x, y, s, fluid, rot=0):
    b = blob([(x - 4 * s, y), (x - 4.6 * s, y - 6 * s), (x - 1.8 * s, y - 9 * s), (x - 1.8 * s, y - 12 * s), (x + 1.8 * s, y - 12 * s), (x + 1.8 * s, y - 9 * s),
              (x + 4.6 * s, y - 6 * s), (x + 4 * s, y)], fluid, tension=0.55, sh=0.9 * s, hl=1.1 * s, hatch=False, sw=1.5)
    b += rect(x - 2 * s, y - 14.4 * s, 4 * s, 3 * s, "wood", sw=1.2, sh=0.5, hl=0.4)
    return f'<g transform="rotate({rot} {x} {y})">{b}</g>'


def boot(x, mat):
    return blob([(x - 6, 0.6), (x - 5.4, -8), (x + 3, -8), (x + 6, -5), (x + 15, -4.6), (x + 13, 0.6)], mat, tension=0.6, sh=1.7)


def monster():
    p = [shadow(52, 14)]
    for side, x, z, mat, ph in (("b", 4, 1, ("#7a5538", "#452b1a", "#211209"), math.pi), ("f", -5, 1.5, "leather", 0.0)):
        p.append(part("thigh_" + side, limb((x, -20), (x + 1, -11), 9, 8, FAR), (x, -20), z, swing=0.5, phase=ph))
        p.append(part("shin_" + side, limb((x + 1, -11), (x, -5), 7, 7, FAR) + boot(x, mat), (x + 1, -11), z + 0.1, "thigh_" + side, knee=0.6, phase=ph))
    # apothecary's rack on the back
    pack = blob([(-34, -26), (-37, -52), (-20, -60), (-8, -56), (-8, -28), (-20, -22)], "leather", tension=0.45, sh=3)
    pack = bottle(-30, -53, 0.95, ("#d8ffb0", "#7fe04a", "#2c6a18"), -14) + bottle(-19, -57, 1.0, ("#ffb0a0", "#b8222a", "#4a070c"), 4) + pack
    pack += brush([(-36, -44), (-24, -47), (-9, -46)], 2.6) + brush([(-35.6, -43.6), (-24, -46.6), (-9, -45.6)], 1.1, "#a8744a")
    saw = line("M-37,-30 L-42,-62", 7.6) + line("M-37,-30 L-42,-62", 4, "#a3abb6") + "".join(poly_s([(-43.2 + i * 0.72, -58 + i * 5), (-47 + i * 0.72, -56 + i * 5), (-42.6 + i * 0.72, -54 + i * 5)], INK) for i in range(5))
    p.append(part("pack", saw + pack, (-16, -36), 2, "torso", drift=0.04, speed=5))
    # rag tail of the coat
    tail = blob([(-4, -32), (-17, -30), (-22, -14), (-34, -3), (-24, -6), (-22, 0), (-14, -6), (-8, -1), (-2, -8)], FAR, tension=0.5, sh=2)
    p.append(part("tail", tail, (-10, -30), 2.2, "torso", drift=0.12, speed=4))
    robe = blob([(-15, -30), (-17, -46), (-10, -60), (4, -62), (14, -52), (15, -34), (19, -20), (23, -11), (16, -14), (11, -7), (5, -14), (-1, -8), (-6, -14), (-13, -8), (-14, -16),
                 (-20, -13)], ROBE, tension=0.6, sh=3)
    robe += brush([(-9, -30), (-11, -18), (-10, -8)], 2) + brush([(12, -32), (14, -20), (13, -10)], 2)
    apron = blob([(-4, -48), (12, -48), (13, -31), (13, -19), (5, -16), (-4, -20), (-5, -32)], ("#b49a78", "#6e573c", "#30230f"), tension=0.5, sh=2.4)
    apron += flat(smooth_d([(8, -28), (12, -25), (11, -20), (7, -21)]), "#7a1a18", 0.8)
    robe += apron + brush([(-16, -34), (0, -29.6), (16, -34)], 5.4) + brush([(-15.6, -34.2), (0, -30), (15.6, -34.2)], 2.6, "#8a5c3a")
    robe += bottle(-7.4, -22.6, 0.82, ("#e8ffd0", "#8bea4c", "#2c6a18"), 6) + bottle(3, -21.6, 0.9, ("#f0d8ff", "#8a4ab8", "#321050"), -4) + circ(11.4, -30, 3, "bone", sw=1.2, sh=0.7, hl=0.4)
    p.append(part("torso", robe, (0, -20), 3, swing=0.04, freq=2, base=0.07))
    # hooded beak
    hood_in = blob([(-6, -58), (-8, -72), (2, -82), (14, -80), (18, -70), (14, -58)], INK, sh=0, hl=0)
    beak = blob([(0, -79), (9, -83), (20, -80), (31, -73), (42, -64), (50, -53), (54, -41), (43, -50), (32, -56), (19, -58), (6, -58), (0, -65)], "bone", tension=0.8, sh=2.2, hl=1.9, sw=2)
    beak += brush([(18, -64), (32, -62), (48, -49.6)], 2) + "".join(line(f"M{x},{y} l1.6,5", 1.3) for x, y in ((23, -66), (28.6, -65), (34, -62.4)))
    beak += ell(35, -68.4, 2, 1.1, INK, rot=36, sw=0, sh=0, hl=0) + brush([(24, -78), (27, -72.4), (25, -68.6)], 1.5) + brush([(2, -62), (8, -61)], 1.4)
    beak += f'<circle cx="14" cy="-71" r="10" fill="{GLOW}" opacity="0.2"/>' + circ(14, -71, 7.6, "brass", sw=1.8, sh=1.5, hl=1.4) + circ(14, -71, 5, INK, sw=0, sh=0, hl=0)
    beak += poly_s([(9.4, -73.4), (19, -70.6), (16.8, -66.8), (11.6, -67.4)], GLOW) + poly_s([(12, -71), (16.6, -69.8), (15.2, -68), (12.8, -68.4)], "#ffffff")
    beak += "".join(circ(14 + 6.3 * math.cos(q), -71 + 6.3 * math.sin(q), 0.8, INK, sw=0, sh=0, hl=0) for q in (0.3, 1.4, 2.6, 3.8, 5.2))
    hood = blob([(-12, -56), (-16, -70), (-20, -84), (-33, -90), (-44, -84), (-38, -98), (-20, -103), (-2, -98), (12, -91), (22, -82), (11, -84.6), (2, -81), (-2, -72), (0, -60), (-3, -52)],
                ROBE, tension=0.75, sh=2.8, hl=1.9, rim=GLOW)
    hood += brush([(-20, -84), (-13, -88), (-4, -86)], 2) + brush([(-13, -66), (-8, -74), (-1, -78)], 2) + brush([(-34, -90), (-24, -95), (-14, -95)], 1.8)
    hood += "".join(line(f"M{x - 2.4},{y + 1.6} l4.6,-3.4", 1.3) for x, y in ((-24, -89), (-19.6, -92), (-15, -90)))
    p.append(part("head", hood_in + beak + hood, (0, -58), 5, "torso", swing=0.06, freq=2, phase=1.0))
    # crook with a hanging lantern
    staff = line("M25,-2 L27,-50 C26,-70 27,-84 30,-94 C33,-106 48,-108 52,-96", 7.4) + line("M25,-2 L27,-50 C26,-70 27,-84 30,-94 C33,-106 48,-108 52,-96", 3.6, "#7d5230")
    staff += line("M24.2,-4 L26.2,-50 C25.4,-70 26.2,-84 29,-94", 1.1, "#c08a55") + brush([(23.6, -56), (30, -54.4)], 2.6) + brush([(24, -60), (30.4, -58.4)], 2.6)
    staff += "".join(circ(x, y, 1.9, "bone", sw=1.1, sh=0.5, hl=0.3) for x, y in ((31, -51), (32.4, -47.4), (31, -44)))
    p.append(part("weapon", staff, (26, -40), 4.5, "arm_f", swing=0.05, phase=1.5, cast=0.4))
    lamp = line("M52,-97 V-90", 3.4) + line("M52,-97 V-90", 1.3, "#a3abb6")
    lamp += f'<circle cx="52" cy="-77" r="21" fill="{GLOW}" opacity="0.13"/><circle cx="52" cy="-77" r="15.5" fill="{GLOW}" opacity="0.22"/>'
    lamp += poly([(43, -86), (52, -92), (61, -86)], "iron", sw=1.7, sh=1.2) + blob([(44.4, -85), (59.6, -85), (61.4, -76), (58, -68), (46, -68), (42.6, -76)], (GLOW, GLOW, "#1f9a50"), tension=0.4, sh=0, hl=0, sw=1.8)
    lamp += flat(smooth_d([(48, -70), (46.6, -76), (50.6, -80), (52, -84), (55, -78), (57, -74), (55, -70)]), "#eaffef")
    lamp += line("M48.4,-85 L47.6,-68", 1.7) + line("M55.6,-85 L56.4,-68", 1.7) + rect(43.6, -69, 16.8, 4.4, "iron", sw=1.6, sh=1.2)
    p.append(part("lantern", lamp, (52, -96), 4.6, "weapon", drift=0.16, speed=3.4, cast=0.1))
    arm = blob([(-9, -50), (-4, -57), (5, -52), (15, -46), (24, -45), (26, -38), (24, -27), (18, -31), (13, -26), (9, -33), (-2, -38)], ROBE, tension=0.6, sh=2.6, rim=GLOW)
    arm += blob([(20, -46), (27, -46.4), (31, -42), (30, -36.6), (24, -34.6), (20, -38)], SKIN, sh=1.6, sw=1.7) + brush([(26, -43), (30.4, -42)], 1.3) + brush([(26, -39.6), (30.2, -39)], 1.3)
    p.append(part("arm_f", arm, (-3, -50), 7, "torso", swing=0.09, phase=math.pi, cast=-0.5))
    return dict(id="shaman", style="biped", height=102, r=12, fit=4.6, motion={"bob": 2.2, "stride": 40}, parts=p)
