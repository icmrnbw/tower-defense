"""Troll (regenerator): a lanky swamp corpse that keeps growing shut. Sewn-on parts, wounds glowing green, a sword nobody got back."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, flat, limb, line, poly, poly_d, poly_s, smooth_d

SKIN = ("#b4d0b4", "#648a72", "#26392f")
FAR = ("#7c9a84", "#3f5a4b", "#1a2820")
GRAFT = ("#dcc4b4", "#9a7a70", "#46302e")     # somebody else's skin
MOSS = ("#a8b048", "#5c6a24", "#262e10")
GLOW = "#86ff3c"
HOT = "#f2ffd8"


def wound(pts, w):
    """Open cut that glows from the inside."""
    return brush(pts, w + 3.4) + brush(pts, w, GLOW) + brush(pts, w * 0.42, HOT)


def stitches(pts, ln=2.6, w=1.3):
    """Seam along pts with cross stitches."""
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    out = line(d, w)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L * ln, (x1 - x0) / L * ln
        for t in (0.25, 0.75):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            out += line(f"M{x - nx:.2f},{y - ny:.2f} L{x + nx:.2f},{y + ny:.2f}", w)
    return out


def claw(x, y, a, ln, w=2):
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
    return poly([(x - uy * w, y + ux * w), (x + uy * w, y - ux * w), (x + ux * ln, y + uy * ln)], "bone", sw=1.2, sh=0.6, hl=0.4)


def hand(x, y, mat):
    """Big slack hand hanging from the wrist (x, y)."""
    h = ""
    for dx, a in ((-5, 112), (0.5, 96), (6, 78)):
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        h += claw(x + dx + ux * 14, y + 5 + uy * 14, a, 7.5, 2) + limb((x + dx, y + 6), (x + dx + ux * 13, y + 5 + uy * 13), 5.6, 4.6, mat, sh=1.1)
    h += blob([(x - 7, y - 2), (x + 6, y - 3), (x + 9, y + 6), (x + 5, y + 11), (x - 6, y + 11), (x - 9, y + 5)], mat, sh=2.2)
    return h + limb((x + 7, y + 2), (x + 13, y + 9), 5, 4, mat, sh=1) + claw(x + 13, y + 10, 70, 6, 1.7)


def foot(x, mat):
    f = "".join(claw(x + dx, -1.8, 8, 7, 1.9) for dx in (13, 9))
    return f + blob([(x - 7, 0.6), (x - 6, -6), (x + 1, -10), (x + 8, -7), (x + 15, -4), (x + 15, 0.6)], mat, tension=0.7, sh=1.8)


def monster():
    p = [shadow(68, 17)]
    # far arm
    p.append(part("arm_b", limb((16, -78), (31, -53), 12, 9, FAR), (16, -78), 0, "torso", swing=0.34, base=-0.05))
    p.append(part("fore_b", limb((31, -53), (36, -28), 9, 8, FAR) + hand(36, -27, FAR), (31, -53), 0.1, "arm_b", swing=0.12, phase=-0.8, base=0.06))
    for side, x, z, mat, ph in (("b", 1, 1, FAR, math.pi), ("f", -9, 4, SKIN, 0.0)):
        near = side == "f"
        thigh = limb((x, -41), (x + 8, -23), 16, 11, mat)
        if near:
            thigh += stitches([(x - 4, -33), (x + 3, -29.6), (x + 9, -31)])
        p.append(part("thigh_" + side, thigh, (x, -40), z, swing=0.5, phase=ph))
        shin = limb((x + 8, -23), (x + 1, -6), 9.6, 7.6, mat) + foot(x + 1, mat) + circ(x + 8.4, -23.4, 5.6, mat, sh=1.6)
        p.append(part("shin_" + side, shin, (x + 8, -23), z + 0.1, "thigh_" + side, knee=0.55, phase=ph))
    # sword left in the hump
    sword = line("M-7,-84 L-19,-104", 8.6) + line("M-7,-84 L-19,-104", 5, "#a3abb6") + line("M-8.6,-84 L-20,-103", 1.3, "#e4e9ec")
    sword += limb((-26, -102), (-12, -110), 4.4, 4.4, "rust", sh=0.9, sw=1.6) + limb((-19.6, -106), (-24, -114), 4.4, 4, "leather", sh=0.9, sw=1.6) + circ(-25, -116, 3, "brass", sw=1.5, sh=0.8, hl=0.5)
    torso = blob([(-17, -38), (-21, -54), (-22, -72), (-13, -88), (4, -94), (20, -88), (27, -74), (20, -60), (10, -50), (9, -37), (-4, -32)], SKIN, sh=4, hl=2, rim=GLOW)
    torso += blob([(-20, -76), (-12, -89), (2, -94), (14, -92), (10, -86), (4, -88), (1, -81), (-4, -85), (-8, -76), (-12, -81), (-15, -70)], MOSS, tension=0.5, sh=1.8, hl=1.2, sw=1.6)
    torso += "".join(brush([(-16 + i, -72 + i * 6), (-6, -69 + i * 5.6), (6, -73 + i * 5.6)], 1.9) for i in range(3))
    torso += wound([(-17.6, -52), (-10, -47.4), (0, -49), (6, -53.6)], 4.4) + wound([(-19, -66), (-14, -61.6), (-9, -62)], 3)
    rag = poly([(-19, -44), (0, -39), (11, -43), (13, -30), (8, -33), (5, -22), (0, -31), (-6, -20), (-10, -31), (-17, -25)], "leather", sh=2.2) + brush([(-19, -43), (-2, -38), (11, -42)], 4)
    rag += brush([(-18.4, -43.4), (-2, -38.6), (10.4, -42.4)], 1.7, "#b39a6a")
    p.append(part("torso", sword + torso + rag, (-4, -40), 2, swing=0.045, freq=2, base=0.05))
    # head hangs low in front of the hump
    ear = blob([(17, -86), (6, -96), (-7, -99), (0, -89), (2, -84), (14, -76)], SKIN, tension=0.6, sh=1.5, sw=1.8) + brush([(13, -84), (5, -90), (-1, -94)], 1.8)
    jaw = blob([(17, -72), (18, -60), (25, -53), (42, -51.6), (49, -55), (49, -64), (46, -66), (34, -65)], SKIN, tension=0.6, sh=2.4)
    jaw += brush([(24, -58), (32, -55.4), (41, -56)], 1.5)
    jaw += blob([(41, -62), (47, -63), (48, -72), (45.4, -80), (42, -71)], "bone", sh=1, sw=1.4) + blob([(28, -60), (34, -60.4), (34, -68), (30.6, -74), (28.4, -67)], "bone", sh=1, sw=1.4)
    jaw += "".join(poly([(x - 1.6, y), (x + 1.6, y), (x + 0.2, y - 4.6)], "bone", sw=0.7, sh=0, hl=0) for x, y in ((23, -66), (38, -65)))
    p.append(part("jaw", jaw, (20, -70), 5.1, "head", drift=0.09, speed=2.6, base=0.13))
    head = blob([(12, -74), (12, -88), (20, -98), (33, -99), (42, -92), (45, -84), (47, -73), (38, -67), (24, -66)], SKIN, tension=0.9, sh=2.8, hl=1.9, rim=GLOW)
    maw = [(20, -72), (34, -73), (48, -73), (48, -64), (34, -60), (22, -63)]
    head = flat(smooth_d(maw), INK) + head
    head += blob([(38, -88), (46, -88), (54, -80), (60, -69), (59, -61), (54, -63), (51, -70), (44, -74), (38, -78)], SKIN, tension=0.8, sh=2, hl=1.5, sw=1.8)
    head += circ(56.4, -66, 1.3, INK, sw=0, sh=0, hl=0) + brush([(48, -83), (52, -77.6)], 1.4)
    socket = [(24, -88), (33, -85), (41, -84), (38, -78), (28, -78.6)]
    head += line(poly_d(socket), 3) + flat(poly_d(socket), INK) + poly_s([(26.4, -85.4), (38.4, -82.6), (35.6, -79.4), (29.4, -80)], GLOW) + poly_s([(30, -83), (36, -81.8), (34, -80.4), (31, -80.8)], HOT)
    head += brush([(20, -91), (31, -87.4), (43, -86.6)], 3.4) + stitches([(16, -92), (20, -85), (17, -77)], 2.4)
    hair = "".join(brush([(x, y), (x + a, y - 6), (x + b, y + c)], 4.4) + brush([(x, y), (x + a, y - 5.4), (x + b * 0.9, y + c * 0.85)], 1.9, "#7f8c34") for x, y, a, b, c in
                   ((30, -97, -6, -14, 6), (25, -97, -7, -17, 10), (20, -95, -7, -15, 13)))
    p.append(part("head", ear + head + hair, (16, -78), 5, "torso", swing=0.06, freq=2, phase=1.0, base=0.03))
    # near arm: the forearm is a graft, sewn on at the elbow
    arm = blob([(-9, -80), (0, -87), (9, -82), (12, -68), (15, -50), (10, -42), (3, -45), (-1, -58), (-8, -70)], SKIN, sh=2.6, hl=1.8, rim=GLOW)
    arm += wound([(-3, -78), (3, -73), (4.6, -63)], 4)
    p.append(part("arm_f", arm, (0, -78), 7, "torso", swing=0.3, phase=math.pi, cast=-0.9))
    fore = limb((9, -49), (15, -23), 11.4, 10, GRAFT, rim=GLOW) + hand(15, -21, GRAFT) + stitches([(3.4, -43.6), (9.8, -41.4), (15.6, -44.4)], 3, 1.6)
    fore += line("M9.4,-32 L17,-34", 2.2, "#5a8fa0") + line("M10,-28.6 L18,-30.6", 2.2, "#5a8fa0")     # its old owner's tattoo
    p.append(part("fore_f", fore, (9, -48), 6.9, "arm_f", swing=0.14, phase=math.pi - 0.8, base=-0.06, cast=-0.5))
    return dict(id="troll", style="biped", height=104, r=13, fit=5.0, motion={"bob": 3.2, "stride": 58}, parts=p)
