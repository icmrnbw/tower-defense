"""Orc brute: a wall of dead meat and rust with a riveted bucket for a helmet and a spiked mace."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell, flat, limb, line, poly, poly_d, rivets, skull, smooth_d

SKIN = ("#c4c69a", "#7b8058", "#33371f")
FAR = ("#858868", "#4b4f37", "#212417")
RIM = "#ff7a14"


def boot(x, mat):
    s = blob([(x - 10, 1), (x - 9.5, -13), (x + 8, -13), (x + 10, -8), (x + 18, -5), (x + 19, 1)], mat, tension=0.5, sh=2.8)
    return s + brush([(x - 9, -8.5), (x + 1, -7), (x + 9, -8.5)], 2) + poly([(x + 13, -4.6), (x + 24, -1.6), (x + 14, 1)], "steel", sw=1.4, sh=0.8, hl=0.6)


def spike(x, y, a, ln, w=4.2, mat="steel"):
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
    return poly([(x - uy * w, y + ux * w), (x + uy * w, y - ux * w), (x + ux * ln, y + uy * ln)], mat, sw=1.5, sh=1, hl=1)


def monster():
    p = [shadow(80, 19)]
    # far arm: shackled fist
    p.append(part("arm_b", limb((26, -64), (36, -46), 15, 12, FAR), (26, -64), 0, "torso", swing=0.32, base=-0.1))
    fist = limb((36, -46), (39, -34), 12, 11, FAR) + limb((34.5, -39), (43, -37), 8, 8, "rust", sh=1.4) + blob([(32, -33), (34, -38), (45, -37), (48, -29), (42, -22), (33, -25)], FAR, sh=2.2)
    fist += brush([(40, -28), (45, -28.6)], 1.4) + brush([(39.6, -25), (44, -25)], 1.4)
    p.append(part("fist_b", fist, (36, -46), 0.1, "arm_b", swing=0.12, phase=1.0))
    for side, x, z, mat, ph in (("b", 13, 1, FAR, math.pi), ("f", -9, 4, SKIN, 0.0)):
        p.append(part("thigh_" + side, limb((x, -32), (x + 2, -17), 19, 15, mat), (x, -31), z, swing=0.42, phase=ph))
        p.append(part("shin_" + side, limb((x + 2, -17), (x + 1, -8), 14, 13, mat) + boot(x + 1, "rust" if side == "f" else ("#8a5a38", "#54301c", "#2a150c")),
                      (x + 2, -17), z + 0.1, "thigh_" + side, knee=0.5, phase=ph))
    torso = blob([(-25, -28), (-33, -46), (-33, -66), (-20, -80), (4, -83), (26, -76), (36, -60), (34, -42), (25, -28), (0, -23)], SKIN, sh=4.6, rim=RIM)
    # patched breastplate
    plate = blob([(4, -76), (24, -74), (34, -60), (33, -46), (24, -38), (8, -40), (0, -54)], "iron", tension=0.5, sh=3.4)
    torso += plate + brush([(6, -57), (18, -54), (33, -58)], 2.2) + brush([(20, -73), (17, -66), (21, -60)], 1.8)
    torso += rivets([(8, -70), (27, -68), (8, -46), (24, -43)], 1.6)
    torso += brush([(-24, -40), (-14, -34), (-2, -34)], 2.2) + brush([(-22, -60), (-20, -50), (-24, -44)], 1.8)
    belt = blob([(-28, -36), (-4, -30), (28, -35), (27, -26), (-2, -20), (-26, -26)], "leather", tension=0.6, sh=2.2)
    p.append(part("torso", torso + belt, (0, -30), 2, swing=0.045, freq=2, base=0.06))
    rag = poly([(-2, -26), (18, -28), (20, -13), (15, -16), (12, -7), (7, -14), (2, -8), (-1, -15)], "blood", sh=2.2)
    p.append(part("rag", rag, (8, -27), 4.5, "torso", drift=0.14, speed=4))
    p.append(part("buckle", skull(9, -27, 6.4), (9, -28), 4.6, "torso"))
    # head: bucket jammed down over a tusked underbite
    bail = "M2,-94 C-20,-108 -18,-80 2,-78"
    bucket = line(bail, 5.2) + line(bail, 2.2, "#aab1b6")
    bucket += blob([(8, -103), (31, -105), (34, -100), (39, -74), (22, -69), (1, -72), (4, -99)], "iron", tension=0.25, sh=3, hl=2.2, rim=RIM)
    bucket += ell(20, -103, 12.4, 3.4, ("#8f98a4", "#3a4049", "#20242b"), rot=-4, sh=1, hl=1)
    bucket += blob([(-1, -77), (20, -73.6), (40, -78), (41, -71), (21, -66), (-2, -69.6)], "rust", tension=0.7, sh=1.4)
    bucket += brush([(4, -97), (10, -99), (15, -97)], 1.6) + rivets([(4.6, -72.8), (15, -70.6), (27, -70.8), (36, -73.4)], 1.4)
    bucket += poly([(9, -92.6), (37, -95.6), (38.6, -83.6), (28, -84.6), (9, -81.6)], INK, sw=1, sh=0, hl=0)
    for q in ([(12, -90.4), (22.4, -86.4), (20, -83.6), (13.6, -84.6)], [(28, -86.6), (36.8, -92), (36.6, -86), (30.4, -84.8)]):
        bucket += line(poly_d(q), 2.4, "#7a2c04") + flat(poly_d(q), "#ff8a1e") + flat(poly_d([(x * 0.6 + c * 0.4, y * 0.6 + e * 0.4) for (x, y), (c, e) in zip(q, [(17, -86.2) if q[0][0] < 20 else (33, -87)] * 4)]), "#fff0b0")
    bucket += brush([(24.6, -83), (25.6, -76), (24.4, -72)], 1.8)
    p.append(part("head", bucket, (14, -72), 5.4, "torso", swing=0.06, freq=2, phase=1.1))
    jaw = blob([(6, -69), (6, -60), (15, -55), (32, -56), (41, -63), (40, -70), (22, -67)], SKIN, sh=2, rim=RIM)
    jaw += "".join(poly([(x - 1.9, -66), (x + 1.9, -66), (x, -61)], "bone", sw=0.8, sh=0, hl=0) for x in (19.5, 25))
    jaw += blob([(8.6, -61), (15.6, -61), (16.4, -70), (12, -81), (10, -70)], "bone", sh=1.2, sw=1.5) + blob([(29, -61), (36, -63), (40.6, -73), (41, -87), (34.4, -75), (29.6, -68)], "bone", sh=1.4, sw=1.5)
    p.append(part("jaw", jaw, (8, -68), 5.5, "head", drift=0.05, speed=2.4, cast=0.16))
    # mace
    mace = limb((20, -28), (50, -57), 5.4, 6, "wood", sh=1.4) + brush([(25, -35), (29, -33)], 1.6) + brush([(30, -40), (34, -38)], 1.6)
    mace += "".join(spike(56, -63, a, 25) for a in (-50, -98, -148, 45, 0, 165)) + circ(56, -63, 13.6, "iron", sh=2.9, hl=2.2)
    mace += "".join(spike(x, y, a, 10, 3.6) for x, y, a in ((51, -68, -140), (59, -59, 50), (61, -70, -40), (50, -57, 130)))
    mace += brush([(62, -74), (68.4, -66), (66, -55)], 4.6, "#b3161c") + limb((46.6, -54.4), (52.4, -50), 6, 6, "rust", sh=1.2)
    p.append(part("weapon", mace, (24, -34), 6, "forearm", drift=0.05, speed=3))
    fore = limb((-9, -46), (18, -34), 16, 14, SKIN, rim=RIM) + limb((3, -42.4), (10, -39), 17.4, 17, "leather", sh=2.6)
    fore += "".join(spike(x, y, -115, 8, 2.6) for x, y in ((3, -50), (10.6, -47)))
    fore += blob([(14, -42), (24, -42), (31, -36), (29, -26), (19, -23), (12, -30)], SKIN, sh=2.6) + "".join(brush([(x, y), (x + 4.4, y + 0.8), (x + 7, y + 3)], 1.5) for x, y in ((21, -37.6), (20.4, -33), (18.8, -28.6)))
    p.append(part("forearm", fore, (-9, -46), 7, "arm_f", swing=0.12, phase=math.pi + 0.7, cast=-0.35))
    arm = limb((-14, -66), (-9, -46), 20, 17, SKIN)
    p.append(part("arm_f", arm, (-14, -66), 6.5, "torso", swing=0.16, phase=math.pi, cast=-1.2))
    paul = "".join(spike(x, y, a, ln, 5.2) for x, y, a, ln in ((-28, -76, -140, 20), (-17, -84, -108, 21), (-3, -84, -74, 17)))
    paul += blob([(-35, -58), (-36, -72), (-24, -85), (-6, -87), (6, -77), (6, -64), (-4, -57), (-20, -54)], "rust", sh=4.2, hl=2.2, rim=RIM)
    paul += brush([(-34, -66), (-18, -70), (5, -72)], 2.4) + brush([(-24, -84), (-22, -76), (-27, -70)], 1.8)
    paul += flat(smooth_d([(-12, -84), (-4, -85), (-2, -80), (-8, -78)]), "#d98a4e", 0.55) + rivets([(-29, -61.5), (-15, -59.6), (0, -62.6)], 1.7)
    p.append(part("pauldron", paul, (-12, -70), 7.5, "torso", swing=0.06, freq=2, phase=0.5))
    return dict(id="orc", style="biped", height=104, r=15, fit=4.15, motion={"bob": 3, "stride": 62}, parts=p)
