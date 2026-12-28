"""Ogre warden: jailer of the horde. Keyhole mask, a cage of imps on his back, a ship's anchor for a truncheon."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell_d, eye, flat, group, limb, line, rect, rivets, shape
from monsters.wraith import chain, clip, cut_d

SKIN = ("#e6a892", "#9f5c50", "#4a2326")
SKIN_FAR = ("#96665a", "#623834", "#2d1719")
IRON = ("#aeb4ba", "#5f666d", "#2a2e34")
WARD = "#ffc42e"
RIM = "#ffb43c"


def keyhole(x, y, s, color=WARD, halo=True):
    """The warden's mark: a burning keyhole."""
    d = ell_d(x, y - s * 0.35, s * 0.5, s * 0.5) + " " + cut_d([(x - s * 0.2, y - s * 0.2, 1), (x + s * 0.2, y - s * 0.2, 1), (x + s * 0.48, y + s, 1), (x - s * 0.48, y + s, 1)])
    out = line(d, s * 1.3, color, opacity=0.2) + line(d, s * 0.65, color, opacity=0.3) if halo else ""
    return out + line(d, s * 0.3, INK) + flat(d, color) + flat(ell_d(x, y - s * 0.35, s * 0.24, s * 0.24), "#ffffff")


def key(x, y, L, rot, mat="brass"):
    a = math.radians(rot)
    pt = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
    out = limb(pt(2, 0), pt(L, 0), 2.4, 2.2, mat, sw=1.1, hatch=False)
    for u, h in ((L - 1, 4.2), (L - 4.2, 3.2)):
        out += limb(pt(u, 0), pt(u, h), 2.0, 2.0, mat, sw=1.0, hatch=False)
    return out + circ(*pt(0, 0), 3.4, mat, sw=1.2, sh=0.8, hatch=False) + circ(*pt(0, 0), 1.3, INK, sw=0, sh=0, hl=0)


def boot(x, mat):
    out = shape(cut_d([(x - 10, 0.5, 1), (x - 11, -9), (x - 8, -16, 1), (x + 8, -16, 1), (x + 11, -9), (x + 18, -5), (x + 19, 0.5, 1)]), mat, sh=2.4)
    out += shape(cut_d([(x + 8, 0.5, 1), (x + 8, -8), (x + 13, -9.5), (x + 20, -5), (x + 21, 0.5, 1)]), IRON, sh=1.6, sw=1.5)
    return out + line(f"M{x - 9},-10.5 L{x + 7},-9", 2.6) + line(f"M{x - 9},-11 L{x + 7},-9.5", 1.2, "#a8744a")


def monster():
    p = [shadow(74)]
    # far arm with a shackle and a trailing chain
    arm = limb((8, -80), (26, -58), 17, 14, SKIN_FAR) + limb((26, -58), (36, -42), 14, 15, SKIN_FAR) + rect(27, -52, 15, 8, "rust", 1.5, sw=1.6)
    arm += blob([(30, -44), (42, -45), (47, -37), (43, -29), (33, -30)], SKIN_FAR) + line("M37,-31 v-5 M41.5,-32 v-5", 1.4)
    p.append(part("chain_b", chain((38, -46), (36, -18), 6, 5.0), (38, -46), 0.5, "arm_b", drift=0.2, speed=2.6, phase=1.0))
    p.append(part("arm_b", arm, (8, -80), 0, "torso", swing=0.3))
    for side, x, z, ph, mat, bt in (("b", -10, 1, math.pi, "cloth", "leather"), ("f", 12, 4, 0.0, ("#9a7c62", "#5e4636", "#2a1d18"), "leather")):
        p.append(part("thigh_" + side, limb((x, -34), (x + 2, -19), 21, 18, mat), (x, -34), z, swing=0.42, phase=ph))
        p.append(part("shin_" + side, limb((x + 2, -20), (x, -11), 17, 16, mat) + boot(x, bt), (x + 2, -20), z + 0.1, "thigh_" + side, knee=0.5, phase=ph))
    # cage of imps on the back (what he throws at the towers)
    cage = flat(cut_d([(-58, -74, 1), (-58, -104), (-47, -116), (-30, -117), (-20, -106), (-20, -74, 1)]), INK)
    cage += eye(-52.4, -84, 2.3, "#ff3b4a", 0.35) + eye(-43.4, -84, 2.3, "#ff3b4a", -0.35) + eye(-33.5, -93, 1.8, "#ff3b4a", 0.3)
    for x in (-57, -48, -39, -30, -21):
        top = -104 - 11 * math.cos((x + 39) / 22)
        cage += limb((x, -72), (x + (x + 39) * -0.12, top), 3.6, 3.0, IRON, sw=1.4, hatch=False)
    cage += "".join(limb((-51, -96 + i * 2.7), (-46, -95.6 + i * 2.7), 2.7, 2.3, "bruise", sw=0.9, sh=0, hatch=False) for i in range(3))
    cage += shape(cut_d([(-62, -70, 1), (-61, -78, 1), (-18, -78, 1), (-17, -70, 1)]), "rust", sh=1.8, sw=1.7)
    cage += shape(cut_d([(-61, -98, 1), (-60, -104, 1), (-18, -104, 1), (-17, -98, 1)]), "rust", sh=1.6, sw=1.7) + rivets([(-55, -74), (-39, -74), (-24, -74), (-46, -101), (-30, -101)], 1.3)
    cage += shape(cut_d([(-52, -110, 1), (-39, -119), (-26, -111, 1), (-30, -108), (-47, -107)]), IRON, sh=1.4, sw=1.6)
    p.append(part("cage", group(cage, -5, -5), (-32, -75), 2, "torso", drift=0.05, speed=3.0, phase=0.5))
    # torso
    body_d = cut_d([(-28, -32), (-36, -54), (-31, -80), (-16, -96), (6, -98), (24, -88), (33, -68), (33, -46), (22, -31), (-4, -27)])
    torso = shape(body_d, SKIN, sh=4.2, rim=RIM)
    apron_d = cut_d([(2, -78, 1), (27, -76, 1), (33, -58), (32, -36), (30, -16, 1), (22, -20), (16, -12, 1), (8, -18), (2, -11, 1), (-2, -34), (-4, -60)])
    torso += shape(apron_d, "leather", sh=3.0)
    torso += clip(apron_d, brush([(4, -66), (18, -60), (30, -64)], 5, "#7e1416") + brush([(10, -60), (13, -48), (11, -40)], 3.6, "#7e1416") + brush([(20, -60), (22, -52)], 3, "#7e1416"))
    torso += brush([(-31, -62), (-18, -56), (-8, -58)], 2.6) + brush([(-26, -74), (-20, -68), (-22, -60)], 1.8)
    torso += line("M-20,-49 l8,5 M-13,-51 l-6,9 M-9,-47 l-6,8", 1.3)
    torso += chain((-18, -92), (31, -56), 11, 6.4) + shape(cut_d([(-34, -46, 1), (0, -39), (34, -47, 1), (34, -38, 1), (0, -30), (-31, -37, 1)]), "leather", sh=1.8)
    p.append(part("torso", torso, (0, -34), 3, swing=0.035, freq=2, base=0.05))
    ring = line("M-20,-33 m-6,0 a6,6 0 1 0 12,0 a6,6 0 1 0 -12,0", 4.4) + line("M-20,-33 m-6,0 a6,6 0 1 0 12,0 a6,6 0 1 0 -12,0", 1.8, "#a3abb6")
    keys = key(-25, -28, 14, 108, "rust") + key(-15, -28, 13, 68, IRON) + key(-20, -26, 16, 88)
    p.append(part("keys", ring + keys, (-20, -39), 5.5, "torso", drift=0.2, speed=4.0))
    # head: iron mask bolted on, only the tusks get out
    head = shape(cut_d([(-2, -80), (-4, -98), (6, -110), (20, -110), (28, -98), (24, -78)]), "leather", sh=2.4)
    head += shape(cut_d([(6, -84, 1), (10, -74), (22, -69), (36, -72), (40, -80, 1), (32, -84)]), SKIN, sh=2.2)
    head += shape(cut_d([(4, -106, 1), (14, -114), (28, -114), (39, -107, 1), (43, -92), (39, -79, 1), (30, -76, 1), (27, -82, 1), (22, -75, 1), (8, -80, 1), (2, -92)]), IRON, sh=3.0, rim=RIM)
    head += brush([(30, -113), (33, -98), (30, -80)], 2.0) + line("M4,-97 L40,-99", 1.4)
    head += flat(cut_d([(12, -95, 1), (30, -95, 1), (29, -86), (22, -83, 1), (14, -86)]), INK) + keyhole(21.5, -91.5, 5.2)
    head += flat(cut_d([(35, -95, 1), (41, -95, 1), (40, -88), (36, -86)]), INK) + keyhole(38, -91.5, 3.0)
    head += "".join(line(f"M{x},-80 v3.4", 1.8) for x in (11, 15, 19)) + "".join(line(f"M{x},-83 v3.6", 1.6) for x in (34, 37))
    head += rivets([(8, -104), (17, -109), (27, -109), (36, -104), (7, -85)], 1.6)
    head += shape(cut_d([(26, -73, 1), (25.5, -80), (31, -88, 1), (32.5, -80), (32, -72, 1)]), "bone", sh=1.2, sw=1.5, hatch=False)
    head += shape(cut_d([(36, -75, 1), (36, -81), (40.5, -87, 1), (41.5, -80), (40, -74, 1)]), "bone", sh=1.0, sw=1.4, hatch=False)
    head += shape(cut_d([(6, -106, 1), (0, -114), (-3, -123, 1), (9, -119), (18, -111, 1)]), "bone", sh=1.6, sw=1.5) + brush([(4, -118), (8, -115), (7, -111)], 1.4)
    p.append(part("head", group(head, 3, -2, 1.15, about=(12, -80)), (14, -84), 5, "torso", swing=0.05, freq=2, phase=1))
    # anchor
    wpn = limb((24, -22), (58, -92), 6.5, 6.5, "rust", sw=1.8)
    wpn += limb((34, -66), (60, -56), 6, 6, IRON, sw=1.7) + circ(34, -66, 4, IRON, sw=1.5) + circ(60, -56, 4, IRON, sw=1.5) + limb((44, -63), (47, -69), 9, 9, "rust", sw=1.6)
    wpn += shape(cut_d([(28, -88, 1), (37, -83), (43, -90, 1), (46, -84), (55, -92, 1), (62, -89, 1), (69, -79), (78, -77), (74, -70, 1), (82, -66, 1), (88, -84, 1), (84, -92), (74, -104),
                        (58, -112), (42, -109), (31, -99)]), "rust", sh=3.2, rim=RIM)
    wpn += shape(cut_d([(24, -80, 1), (22, -95), (31, -106, 1), (36, -98), (43, -92, 1), (36, -88)]), IRON, sh=1.8)
    wpn += shape(cut_d([(80, -58, 1), (90, -72), (90, -86, 1), (81, -82), (72, -80, 1), (75, -71)]), IRON, sh=1.8)
    wpn += "".join(shape(cut_d([(x - 4, y + 3, 1), (x + dx, y + dy, 1), (x + 5, y + 5, 1)]), IRON, sh=1.0, sw=1.5, hatch=False) for x, y, dx, dy in ((49, -110, 0, -13), (65, -108, 6, -12)))
    wpn += brush([(48, -102), (62, -101), (74, -90)], 2.0) + rivets([(57, -98), (45, -98), (70, -92)], 1.6)
    p.append(part("weapon", group(wpn, 5, 1, 0.86, 22, about=(31, -40)), (36, -40), 6, "arm_f", drift=0.05, speed=3.0))
    p.append(part("chain_f", chain((25, -26), (20, -4), 5, 5.0), (25, -26), 5.8, "weapon", drift=0.24, speed=3.4))
    # near arm
    arm = limb((-12, -78), (4, -53), 23, 18, SKIN, rim=RIM) + limb((4, -53), (30, -42), 19, 20, SKIN, rim=RIM)
    arm += shape(cut_d([(4, -63, 1), (18, -58, 1), (19, -34, 1), (7, -39, 1), (3, -51)]), IRON, sh=2.2) + rivets([(10, -56), (13, -41)], 1.5)
    arm += shape(cut_d([(8, -39, 1), (11, -27, 1), (16, -36, 1)]), IRON, sh=0.9, sw=1.5, hatch=False)
    arm += blob([(25, -52), (38, -54), (46, -44), (42, -31), (29, -29), (23, -38)], SKIN, rim=RIM)
    arm += "".join(brush([(30 + i * 4.4, -52 + i), (34 + i * 4, -43 + i), (32 + i * 3.6, -35 + i)], 1.8) for i in range(3))
    arm += shape(cut_d([(-34, -72, 1), (-34, -88), (-22, -101), (-4, -100), (7, -87), (7, -71, 1), (-4, -66), (-14, -70), (-24, -65)]), IRON, sh=3.2, rim=RIM)
    arm += "".join(shape(cut_d([(x - 4.5, y + 4, 1), (x + dx, y - 13, 1), (x + 5, y + 4, 1)]), "bone", sh=1.2, sw=1.6, hatch=False) for x, y, dx in ((-26, -96, -6), (-13, -101, -2)))
    arm += rivets([(-29, -77), (-17, -74), (0, -76), (1, -88)], 1.6) + keyhole(-14, -86, 6.0)
    p.append(part("arm_f", arm, (-12, -80), 7, "torso", swing=0.22, phase=math.pi, cast=-0.9))
    return dict(id="ogre", style="biped", height=126, r=19, fit=4.316, canvas=(300, 220), sheet_zoom=1.9,
                motion={"bob": 3.0, "stride": 52}, parts=p)
