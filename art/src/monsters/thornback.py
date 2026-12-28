"""Thornback Behemoth (boss, world 2): a rhino-tortoise wearing every army that tried to stop it. One knight is still holding on."""
import math
import random

from build_monsters import part, shadow
from ink import INK, brush, circ, ell_d, eye, flat, glow_line, group, limb, line, poly, poly_s, shape, skull
from monsters.wraith import clip, cut_d

HIDE = ("#c2b096", "#7d6d5b", "#3b3027")
HIDE_FAR = ("#7d705f", "#4d4338", "#241d18")
SHELL = ("#cfc98c", "#747a43", "#343a1e")
RIM_PLATE = ("#a39f6a", "#555a34", "#262a16")
IRON = ("#b3b8bc", "#6c7378", "#33383d")
HORN = ("#cdbd98", "#8d7c5c", "#41372a")
CURSE = "#c4f03a"
RIM = "#c4e24a"


def scute(x, y, w, h, seed, mat=SHELL, thorn=None):
    """One plate of the shell: a crooked hexagon with a worn ridge and maybe a thorn growing out of it."""
    rnd = random.Random(seed)
    pts = [(x + w * math.cos(a) * rnd.uniform(0.92, 1.08), y + h * math.sin(a) * rnd.uniform(0.92, 1.08), 1) for a in (math.tau * i / 6 + 0.35 for i in range(6))]
    out = shape(cut_d(pts), mat, sh=2.8, hl=1.6, sw=1.4)
    out += brush([(x - w * 0.55, y + h * 0.1), (x - w * 0.3, y - h * 0.5), (x + w * 0.3, y - h * 0.55)], 1.6)
    out += brush([(x - w * 0.3, y + h * 0.3), (x, y - h * 0.15), (x + w * 0.45, y - h * 0.1)], 1.4)
    if thorn:
        tx, ty = thorn
        L = math.hypot(tx, ty)
        nx, ny = -ty / L * 6.5, tx / L * 6.5
        out += shape(cut_d([(x - nx, y - ny, 1), (x + tx * 0.5 - nx * 0.75, y + ty * 0.5 - ny * 0.75), (x + tx, y + ty, 1), (x + tx * 0.55 + nx * 0.4, y + ty * 0.55 + ny * 0.4),
                            (x + nx, y + ny, 1), (x, y + 4)]), "bone", sh=2.2, sw=1.8)
    return out


def wound(x, y, r):
    return flat(ell_d(x, y, r * 1.5, r * 0.8), INK) + flat(ell_d(x, y, r, r * 0.45), CURSE)


def sword(x, y, rot, blade=22, mat=IRON, guard="brass", s=1.0):
    """Sword stuck in up to half its blade; the hilt points away."""
    out = poly([(-3.4, 1), (3.4, 1), (3.0, -blade), (-3.0, -blade)], mat, sw=1.6, sh=1.2) + line(f"M0,-2 V{-blade}", 0.9)
    out += limb((-8.5, -blade - 1), (8.5, -blade - 1), 4.0, 4.0, guard, sw=1.6) + limb((0, -blade - 3), (0, -blade - 11), 3.8, 3.4, "leather", sw=1.5, hatch=False)
    out += circ(0, -blade - 13, 2.9, guard, sw=1.5, sh=0.8)
    return group(out, x, y, s, rot)


def spear(x, y, rot, L, head=False, broken=False):
    out = limb((0, 0), (0, -L), 3.6, 3.2, "wood", sw=1.6, hatch=False)
    if head:
        out += shape(cut_d([(-2.4, -L + 3, 1), (-6.5, -L - 5, 1), (-3, -L - 12), (0, -L - 21, 1), (4, -L - 12), (6.5, -L - 5, 1), (2.4, -L + 3, 1)]), "rust", sh=1.8, sw=1.7)
        out += line(f"M0,{-L} V{-L - 15}", 1.0) + limb((-2.5, -L + 5), (2.5, -L + 5), 3, 3, "leather", sw=1.2, hatch=False)
    if broken:
        out += poly([(-2.4, -L + 2), (-1.6, -L - 6), (0, -L - 2), (2.0, -L - 8), (2.4, -L + 2)], ("#e0b07a", "#b07a48", "#6f4524"), sw=1.5, sh=0, hl=0.5)
    return group(out, x, y, 1, rot)


def halberd(x, y, rot, L):
    out = limb((0, 0), (0, -L - 14), 3.8, 3.2, "wood", sw=1.6, hatch=False)
    out += shape(cut_d([(-2, -L + 4, 1), (-8, -L + 2), (-17, -L + 7, 1), (-19, -L - 5), (-15, -L - 17, 1), (-8, -L - 10), (-2, -L - 11, 1)]), "rust", sh=2.0, sw=1.7)
    out += shape(cut_d([(2, -L - 9, 1), (12, -L - 5, 1), (2, -L - 1, 1)]), "rust", sh=1.2, sw=1.6)
    out += shape(cut_d([(-3.4, -L - 12, 1), (0, -L - 30, 1), (3.4, -L - 12, 1)]), IRON, sh=1.2, sw=1.6)
    return group(out, x, y, 1, rot)


def arrow(x, y, rot, L=15, mat="crimson"):
    out = line(f"M0,0 V{-L}", 3.4) + line(f"M0,0 V{-L}", 1.3, "#c08a55")
    out += poly([(-3.4, -L - 3), (0, -L), (3.4, -L - 3), (3.0, -L + 6), (0, -L + 9), (-3.0, -L + 6)], mat, sw=1.1, sh=0.8, hl=0.6)
    return group(out, x, y, 1, rot)


def banner(px, py, w, h, mat, seed):
    """Torn war flag streaming to the left of its pole top (px, py)."""
    r = random.Random(seed)
    j = lambda q: r.uniform(-q, q)
    d = cut_d([(px, py, 1), (px - w * 0.35, py + 3), (px - w * 0.7, py - 2), (px - w, py + 4 + j(2), 1), (px - w * 0.86, py + h * 0.28), (px - w * 1.08, py + h * 0.45, 1),
               (px - w * 0.8, py + h * 0.55), (px - w * 0.92, py + h * 0.92, 1), (px - w * 0.6, py + h * 0.78), (px - w * 0.45, py + h * 1.08, 1), (px - w * 0.25, py + h * 0.85),
               (px + 1, py + h, 1)])
    return shape(d, mat, sh=2.4, sw=1.7), d


def leg(p, name, hx, z, phase, near, dy=0):
    mat = HIDE if near else HIDE_FAR
    p.append(part("thigh_" + name, limb((hx, -44), (hx + 1, -22), 33, 27, mat, sh=4, rim=RIM if near else None), (hx, -44), z, swing=0.26, phase=phase))
    shin = shape(cut_d([(hx - 13, -26), (hx - 13, -12), (hx - 16, -3), (hx - 15, 1, 1), (hx + 18, 1, 1), (hx + 17, -6), (hx + 13, -14), (hx + 14, -26), (hx, -31)]), mat, sh=3.2)
    shin += "".join(shape(cut_d([(x - 4, 0, 1), (x - 3, -7), (x + 0.5, -9.5), (x + 4.5, -5), (x + 7.5, 2.5, 1), (x + 1, 1)]), HORN if near else HIDE_FAR, sw=1.5, sh=1.2, hatch=False)
                    for x in (hx - 7, hx + 4, hx + 14))
    shin += brush([(hx - 13, -22), (hx - 1, -18), (hx + 12, -22)], 2.0) + brush([(hx - 12, -14), (hx - 3, -11), (hx + 6, -13)], 1.7)
    p.append(part("shin_" + name, shin, (hx + 1, -24), z + 0.1, "thigh_" + name, knee=0.3, phase=phase))


def monster():
    p = [shadow(165, 34)]
    leg(p, "bb", -30, 0, math.pi, False)
    leg(p, "bf", 38, 0, 0.0, False)
    tail = shape(cut_d([(-62, -58, 1), (-78, -52), (-94, -38), (-104, -30, 1), (-90, -28), (-76, -34), (-60, -38, 1)]), HIDE, sh=2.8)
    tail += circ(-102, -29, 9.5, SHELL, sw=1.8)
    tail += "".join(shape(cut_d([(-102 + 7 * math.cos(a - 0.5), -29 + 7 * math.sin(a - 0.5), 1), (-102 + 19 * math.cos(a), -29 + 19 * math.sin(a), 1), (-102 + 7 * math.cos(a + 0.5), -29 + 7 * math.sin(a + 0.5), 1)]),
                          "bone", sh=1.0, sw=1.6, hatch=False) for a in (1.7, 2.7, 3.7, 4.8))
    p.append(part("tail", tail, (-62, -48), 0.6, "body", drift=0.14, speed=2.2))
    # weapons behind the crest of the shell
    back = spear(-60, -72, -44, 40, head=True) + sword(-40, -86, -26, 22, IRON, "rust", 1.15) + spear(-24, -90, -8, 44) + spear(-6, -90, -2, 26, broken=True)
    back += halberd(24, -82, 22, 30) + spear(12, -88, 9, 40, head=True) + sword(38, -68, 44, 18, "rust", "brass", 1.05)
    cloth, cd = banner(-30.5, -136, 42, 27, "blood", 3)
    rook = poly_s([(-51, -117), (-50, -126), (-53, -128), (-53, -133), (-50, -133), (-50, -130.5), (-47.5, -130.5), (-47.5, -133), (-44.5, -133), (-44.5, -130.5), (-42, -130.5),
                   (-42, -133), (-39, -133), (-39, -128), (-42, -126), (-41, -117)], "#d3c39a")
    p.append(part("flag", cloth + clip(cd, rook + brush([(-44, -131), (-47, -124), (-43, -116)], 1.8)), (-29, -128), 1.4, "body", drift=0.12, speed=3.4))
    p.append(part("back", back, (0, -80), 1.5, "body"))
    leg(p, "fb", -46, 2, 0.0, True)
    leg(p, "ff", 22, 2.2, math.pi, True)
    # shell: black mortar, cursed light in the joints, plates, then the rim
    d = cut_d([(-80, -42, 1), (-80, -62), (-62, -86), (-30, -99), (4, -97), (32, -80), (46, -54), (46, -42, 1), (10, -36), (-42, -36)])
    body = shape(d, ("#4d5230", "#23271a", "#111308"), sh=3, rim=RIM)
    body += glow_line("M-61,-66 L-44,-60 L-36,-72 M-18,-62 L-8,-70 L-2,-90 M-8,-70 L10,-62 L17,-72", CURSE, 2.4)
    for x, y, w, h, seed, th in ((-62, -58, 15, 13, 4, (-19, -11)), (-36, -56, 15, 12, 5, None), (-9, -55, 15, 12, 6, None), (18, -54, 15, 12, 7, None), (37, -54, 9, 11, 8, None),
                                 (-49, -78, 14, 12, 1, (-15, -21)), (-20, -80, 17, 14, 2, None), (11, -78, 16, 13, 3, None), (31, -68, 10, 11, 9, (15, -16))):
        body += scute(x, y, w, h, seed, thorn=th)
    # the deepest wound, with a greatsword in it, bleeds light
    body += glow_line("M4,-70 L-6,-64 L-16,-67 L-24,-60 M4,-70 L8,-60 L4,-52 L9,-45 M4,-70 L16,-74 L25,-68 M-6,-64 L-8,-55", CURSE, 2.2)
    body += wound(-40, -58, 4) + spear(-40, -58, -38, 24, broken=True) + wound(-60, -48, 3) + arrow(-60, -48, -66, 17, "bone") + wound(28, -56, 3.4) + arrow(28, -56, 40, 17)
    body += wound(18, -50, 3) + arrow(18, -50, 14, 14, "bone") + wound(-22, -50, 3) + arrow(-22, -50, -20, 13)
    body += wound(3, -69, 6) + sword(3, -69, 6, 34, ("#d8dde0", "#8f979d", "#474d54"), "gold", 1.3)
    rim = cut_d([(-84, -38, 1), (-83, -49, 1), (-44, -43), (8, -43), (48, -49, 1), (50, -38, 1), (30, -33), (24, -27, 1), (14, -32), (-8, -31), (-16, -25, 1), (-24, -31), (-46, -31), (-54, -26, 1), (-62, -33)])
    body += shape(rim, RIM_PLATE, sh=2.8, sw=1.8) + "".join(brush([(x, -45), (x + 2, -38), (x, -32)], 2.0) for x in (-66, -44, -22, 0, 22, 38))
    p.append(part("body", body, (0, -50), 3, swing=0.02, freq=2))
    # the knight who never let go: hangs by one hand from his greatsword
    gx, gy = 7, -119
    kn = limb((-17, 21), (-27, 31), 4.2, 3.6, "bone", sw=1.5, hatch=False) + limb((-27, 31), (-25, 42), 3.6, 4.0, "bone", sw=1.5, hatch=False)
    kn += limb((-15, 42), (-21, 53), 4.8, 4.2, "bone", sw=1.5, hatch=False) + limb((-21, 53), (-18, 62), 4.2, 3.8, "bone", sw=1.5, hatch=False)
    kn += shape(cut_d([(-23, 62, 1), (-22, 56, 1), (-14, 57, 1), (-9, 62, 1)]), IRON, sh=1.0, sw=1.5)
    kn += shape(cut_d([(-23, 20, 1), (-15, 16), (-6, 19, 1), (-5, 31), (-8, 43, 1), (-15, 45), (-21, 42, 1), (-24, 31)]), IRON, sh=2.4, sw=1.7) + brush([(-14, 19), (-15, 30), (-14, 42)], 1.5) + brush([(-22, 33), (-14, 36), (-7, 33)], 1.5)
    kn += limb((-9, 20), (-7, 9), 4.4, 3.8, "bone", sw=1.5, hatch=False) + limb((-7, 9), (0, 0), 3.8, 3.8, "bone", sw=1.5, hatch=False) + circ(0, 0, 3.4, "bone", sw=1.5, hatch=False)
    kn += group(skull(-18, 11, 9.4) + shape(cut_d([(-29, 6, 1), (-27, -4), (-18, -8), (-9, -4), (-7, 5, 1), (-17, 2)]), IRON, sh=1.8, sw=1.6)
                + poly([(-20, -7), (-19, -15), (-14, -7)], "crimson", sw=1.4, sh=0.8), rot=-16, about=(-16, 16))
    p.append(part("knight", group(kn, gx, gy), (gx, gy), 3.3, "body", drift=0.09, speed=2.6, phase=1.0))
    # head
    neck = shape(cut_d([(30, -40), (34, -66), (48, -76), (62, -70), (64, -36), (48, -26)]), HIDE, sh=3.4) + brush([(42, -70), (46, -54), (42, -36)], 2.6) + brush([(51, -72), (55, -56), (51, -38)], 2.2)
    p.append(part("neck", neck, (34, -52), 2.6, "body", swing=0.02, freq=2, phase=0.6))
    tusk = shape(cut_d([(74, -40, 1), (86, -30), (100, -31), (114, -50, 1), (113, -34), (104, -21), (86, -19), (72, -29, 1)]), "bone", sh=2.2, sw=1.8)
    p.append(part("tusk_b", group(tusk, 4, -7, 0.92), (78, -36), 3.4, "head"))
    jaw = shape(cut_d([(52, -38, 1), (66, -32), (86, -33, 1), (91, -27), (80, -19), (62, -20), (50, -28)]), HIDE, sh=2.6, rim=RIM)
    jaw += "".join(poly([(x - 2.4, -31.5), (x + 2.4, -32), (x + 0.6, -38)], "bone", sw=1.1, sh=0, hl=0) for x in (74, 81, 87))
    p.append(part("jaw", jaw, (56, -34), 3.6, "head", drift=0.07, speed=2.6, base=0.05, cast=0.35))
    head = shape(cut_d([(46, -36), (46, -58), (58, -74), (74, -72), (86, -62), (98, -58), (106, -48), (104, -35, 1), (97, -38), (84, -35), (68, -35)]), HIDE, sh=3.6, rim=RIM)
    head += flat(cut_d([(99, -51, 1), (104, -49), (100, -46)]), INK) + brush([(66, -40), (74, -44), (88, -42), (94, -45)], 1.8) + brush([(60, -48), (63, -42), (60, -37)], 1.8)
    head += eye(73, -55, 4.4, CURSE, 0.32)
    head += shape(cut_d([(44, -58, 1), (50, -76), (62, -84), (78, -76), (86, -64, 1), (82, -58, 1), (72, -64), (62, -62), (55, -50, 1)]), SHELL, sh=2.6, rim=RIM)
    head += brush([(56, -78), (60, -70), (57, -62)], 1.8) + brush([(70, -78), (71, -72), (69, -67)], 1.6)
    head += shape(cut_d([(82, -60, 1), (90, -76), (91, -94), (86, -112, 1), (101, -98), (107, -80), (105, -60), (103, -52, 1), (92, -54)]), "bone", sh=3.0, rim=RIM)
    head += brush([(86, -63), (94, -60), (104, -62)], 2.2) + brush([(90, -72), (97, -69), (105, -72)], 1.9) + brush([(93, -83), (98, -86), (97, -92)], 1.7)
    head += shape(cut_d([(66, -76, 1), (70, -86), (68, -97, 1), (78, -88), (81, -73, 1)]), "bone", sh=1.8, sw=1.8)
    p.append(part("head", head, (50, -50), 4, "neck", swing=0.05, freq=2, phase=1.0, cast=0.2))
    p.append(part("tusk_f", tusk, (74, -36), 5, "head"))
    dx = -8
    for q in p[1:]:
        q["svg"], q["pivot"][0] = group(q["svg"], dx), q["pivot"][0] + dx
    return dict(id="thornback", style="quad", height=140, r=30, fit=3.467, canvas=(320, 230), sheet_zoom=2.0,
                motion={"bob": 2.2, "stride": 58}, parts=p)
