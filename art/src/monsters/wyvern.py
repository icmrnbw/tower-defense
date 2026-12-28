"""Armoured wyvern (gunship): a dead dragonling, riveted into plate and lit from inside like a furnace. Flyer."""
import math

from build_monsters import part, shadow
from ink import INK, brush, circ, eye, flat, glow, group, limb, line, poly, poly_s, rivets, shape
from monsters.wraith import chain, cut_d

HIDE = ("#c07a5c", "#74382d", "#371613")
HIDE_FAR = ("#7c4a3c", "#48231d", "#220e0c")
BONE_FAR = ("#a8997a", "#776a4e", "#3f3725")
PLATE = ("#aab9c6", "#566677", "#25303b")
EMBER = "#ff7a14"
RIM = "#ff9a3c"


def wing_inner(hide, bone, plate, near=True):
    """Upper arm, first finger and the skin between them and the flank. Shoulder at (0, -46), wrist at (-12, -82)."""
    skin = cut_d([(4, -48, 1), (-4, -64), (-12, -84, 1), (-26, -80), (-46, -64, 1), (-39, -60), (-41, -51, 1), (-31, -53), (-29, -43, 1),
                  (-21, -46), (-15, -36, 1), (-4, -40)])
    skin += " " + cut_d([(-25, -61, 1), (-20, -58), (-20, -52, 1), (-25, -55)])           # shot through
    out = shape(skin, hide, sh=2.6, hl=1.0)
    out += brush([(-11, -80), (-20, -64), (-29, -48)], 2.0) + brush([(-6, -66), (-13, -52), (-16, -41)], 1.7)
    out += limb((-13, -83), (-45, -64), 4.4, 2.4, bone, sw=1.5, hatch=False)
    out += limb((1, -47), (-13, -83), 8.5, 5.6, bone, sw=1.7, hatch=False)
    if near:
        out += shape(cut_d([(-9, -50, 1), (-10, -64), (-13, -70, 1), (-4, -72, 1), (3, -61), (7, -46, 1), (-1, -43)]), plate, sh=2.4)
        out += rivets([(-6.5, -66.5), (-4.5, -52), (2.5, -50)], 1.1)
    return out


def wing_outer(hide, bone):
    """Hand of the wing: three long fingers fanned from the wrist."""
    skin = cut_d([(-9, -86, 1), (-22, -98), (-45, -108), (-66, -106, 1), (-59, -99), (-64, -93, 1), (-60, -89), (-72, -79, 1), (-61, -78),
                  (-60, -69, 1), (-52, -70), (-46, -61, 1), (-28, -74)])
    skin += " " + cut_d([(-52, -88, 1), (-45, -87), (-42, -81, 1), (-49, -82)])
    out = shape(skin, hide, sh=2.6, hl=1.2, rim=RIM)
    for tip, w in (((-46, -63), 3.2), ((-71, -80), 3.8)):
        out += limb((-13, -84), tip, 4.6, w * 0.6, bone, sw=1.4, hatch=False)
    out += shape(cut_d([(-10, -79, 1), (-16, -92), (-36, -105), (-67, -108, 1), (-38, -101), (-20, -88), (-14, -79, 1)]), bone, sw=1.6, sh=1.0)
    out += shape(cut_d([(-14, -88, 1), (-11, -97), (-2, -103, 1), (-4, -92), (-7, -83, 1)]), bone, sw=1.5, sh=1.2, hatch=False)
    return out + circ(-12, -83, 4.6, bone, sw=1.5)


def foot(x, y, mat, plate):
    toes = "".join(shape(cut_d([(x + dx - 1.8, y - 3, 1), (x + dx + 3.5, y - 1), (x + dx + 4.5, y + 7, 1), (x + dx + 0.6, y + 2, 1)]), mat, sw=1.3, sh=0.7,
                         hatch=False) for dx in (-6, -1.5, 3.5))
    return limb((x - 4, y - 16), (x + 2, y - 8), 6.5, 5.5, plate, sw=1.5) + limb((x + 2, y - 9), (x - 1, y - 2), 4.6, 4.2, mat, sw=1.5, hatch=False) + toes


def monster():
    p = [shadow(52, 11)]
    p.append(part("wing_bo", group(wing_outer(HIDE_FAR, BONE_FAR), 7, 1), (-5, -82), 0, "wing_b", flap=0.24, phase=-0.7))
    p.append(part("wing_b", group(wing_inner(HIDE_FAR, BONE_FAR, PLATE, False), 7, 1), (7, -45), 0.2, "body", flap=0.42, phase=0.35, base=0.55))
    # tail: loose vertebrae, then a riveted blade
    tail = ""
    for i in range(6):
        t = i / 5
        x, y, r = -20 - 27 * t, -32 + 9 * math.sin(t * 2.0), 6.2 - 2.4 * t
        tail += shape(cut_d([(x + r * 0.7, y - r * 0.8, 1), (x - r * 0.3, y - r * 1.75, 1), (x - r * 0.8, y - r * 0.6), (x - r * 0.7, y + r * 0.8),
                             (x + r * 0.6, y + r * 0.8)]), "bone", sw=1.5, sh=r * 0.35, hatch=False)
    p.append(part("tail", tail, (-18, -34), 1, "body", drift=0.16, speed=3.0))
    blade = shape(cut_d([(-43, -27, 1), (-49, -31), (-45, -44, 1), (-55, -38), (-66, -35), (-88, -36, 1), (-72, -26), (-60, -19), (-56, -7, 1), (-50, -14),
                         (-49, -20), (-43, -20, 1)]), PLATE, sh=2.4, rim=RIM)
    blade += rivets([(-49, -25)], 1.4) + brush([(-56, -27), (-66, -30), (-78, -33)], 1.6) + poly_s([(-63, -37), (-60, -30), (-68, -36)], INK)
    p.append(part("blade", blade, (-45, -24), 1.2, "tail", drift=0.26, speed=3.0, phase=-1.2))
    p.append(part("leg_b", foot(6, -14, BONE_FAR, "gunmetal"), (3, -28), 1.5, "body", drift=0.12, speed=2.6, phase=1.0, base=0.12))
    # ribcage furnace
    body = flat(cut_d([(-24, -34), (-20, -46), (0, -50), (18, -46), (22, -36), (14, -24), (-4, -20), (-18, -24)]), INK)
    body += flat(cut_d([(-14, -33), (0, -40), (15, -37), (13, -27), (-2, -23.5)]), "#a02806")
    body += flat(cut_d([(-7, -32), (2, -37), (13, -34), (10, -28), (0, -26)]), EMBER) + flat(cut_d([(0, -31), (6, -34), (10, -31), (5, -28.5)]), "#ffe9a8")
    for x, w, bot in ((-15, 4.0, -23), (-6, 4.4, -20), (4, 4.6, -20), (13.5, 4.4, -23)):
        body += shape(cut_d([(x - w * 0.5, -45, 1), (x - w * 1.25, -34), (x + 0.8, bot, 1), (x - w * 0.1, -33), (x + w * 0.7, -45, 1)]), "bone", sw=1.4, sh=0.9, hatch=False)
    for i, (x, y, r) in enumerate(((-19, -43, 0.9), (-9, -47, 1.0), (2, -49, 1.05), (13, -48, 1.0))):
        d = cut_d([(x - 10 * r, y + 5, 1), (x - 8 * r, y - 4), (x - 5 * r, y - 14 * r, 1), (x + 2 * r, y - 5), (x + 7 * r, y - 1), (x + 7 * r, y + 7, 1), (x, y + 4)])
        body += shape(d, PLATE, sh=2.0, sw=1.6)
        body += rivets([(x - 5.5 * r, y + 1), (x + 3.2 * r, y + 2.6)], 1.15)
    p.append(part("body", body, (0, -38), 2, drift=0.04, speed=3.0))
    p.append(part("leg_f", foot(-6, -12, "bone", PLATE), (-9, -26), 3, "body", drift=0.14, speed=2.6, base=0.1))
    # neck
    neck = ""
    for x, y, r in ((17, -44, 7.2), (23, -51, 6.6), (27, -58, 6.2)):
        neck += shape(cut_d([(x - r * 0.9, y + r * 0.5), (x - r * 1.5, y - r * 0.9, 1), (x - r * 0.1, y - r * 0.9), (x + r * 0.9, y), (x + r * 0.3, y + r * 0.9)]), "bone",
                      sw=1.6, sh=1.8)
    neck += line("M22,-41 Q30,-44 32,-53", 3.0) + line("M22,-41 Q30,-44 32,-53", 1.2, EMBER)
    p.append(part("neck", neck, (14, -42), 3.5, "body", drift=0.07, speed=2.4))
    # skull, horned plate helm, furnace throat
    jaw = flat(cut_d([(30, -65, 1), (56, -60), (52, -48), (36, -46), (29, -54)]), INK)
    jaw += glow(39, -55.5, 4.2, EMBER, "#fff0b0", halo=2.1)
    fire = flat(cut_d([(38, -57), (46, -59), (53, -57), (66, -61, 1), (61, -56.5), (74, -52, 1), (60, -51), (54, -49.5), (44, -50)]), EMBER)
    fire += flat(cut_d([(38, -56), (46, -57), (62, -55, 1), (47, -51.5), (40, -52)]), "#fff0b0")
    p.append(part("fire", fire, (39, -55), 4.05, "jaw", drift=0.09, speed=11.0))
    chin = "".join(poly([(x - 1.9, -47.5), (x + 2.1, -48), (x + 1.4, -54.5)], "bone", sw=0.9, sh=0, hl=0) for x in (47, 52, 57.5))
    chin += shape(cut_d([(28, -58, 1), (36, -52), (46, -48.5), (60, -53, 1), (65, -47, 1), (55, -43.5), (49, -37.5, 1), (42, -43), (31, -43, 1), (25, -51)]), "bone", sh=1.6, sw=1.6)
    p.append(part("chin", chin, (31, -57), 4.1, "jaw"))
    p.append(part("jaw", jaw, (31, -57), 4, "head", drift=0.12, speed=4.0, base=0.1, cast=0.4))
    head = shape(cut_d([(25, -60), (26, -70), (35, -76), (47, -74), (56, -70), (64, -72), (67, -81, 1), (72, -70), (73, -59, 1), (69, -53, 1), (65, -59, 1),
                        (54, -61), (45, -60, 1), (35, -56, 1)]), "bone", sh=1.8, rim=RIM)
    head += flat(cut_d([(64, -67, 1), (70, -65), (66, -62.5)]), INK) + brush([(50, -68), (56, -65.5), (61, -66.5)], 1.4)
    head += "".join(poly([(x - 1.9, -61.5), (x + 1.9, -61.5), (x + 0.5, -55 + d)], "bone", sw=0.9, sh=0, hl=0) for x, d in ((46.5, 1.5), (52, -0.5), (57.5, 1), (62.5, -0.5)))
    head += line("M43,-61.4 L65,-61.4", 1.3)
    head += shape(cut_d([(36, -76, 1), (24, -80), (9, -92, 1), (13, -78), (26, -68, 1)]), "bone", sh=2.2)
    head += brush([(18, -84), (17, -79), (19, -76)], 1.4) + brush([(25, -79.5), (23, -75), (25, -71.5)], 1.6)
    head += shape(cut_d([(24, -62, 1), (24, -72), (34, -79), (48, -77, 1), (52, -70.5, 1), (42, -70), (36, -65), (33, -57, 1)]), PLATE, sh=2.0, sw=1.6)
    head += rivets([(28, -66), (32, -73), (44, -74)], 1.2)
    head += eye(45, -66.6, 3.0, "#ffb02a", 0.3)
    p.append(part("head", head, (27, -58), 5, "neck", drift=0.08, speed=2.4, phase=0.8))
    p.append(part("chain", chain((20, -40), (16, -16), 6, 4.0), (20, -40), 5.2, "neck", drift=0.25, speed=3.2, phase=0.4))
    p.append(part("wing_f", wing_inner(HIDE, "bone", PLATE), (0, -46), 7, "body", flap=0.42, phase=0.0, base=0.1))
    p.append(part("wing_fo", wing_outer(HIDE, "bone"), (-12, -83), 6.9, "wing_f", flap=0.26, phase=-1.0))
    return dict(id="wyvern", style="flyer", height=100, r=15, fit=4.267, canvas=(230, 200), canvas_dx=-6, sheet_zoom=2.0,
                motion={"hover": 4.0, "hover_speed": 3.0, "flap_speed": 7, "stride": 100}, parts=p)
