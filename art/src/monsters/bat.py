"""Cave bat (drone): a bare skull carried by two rags of wing. Yellow lamp eyes, a clacking jaw and long talons."""
import ink
from build_monsters import part
from ink import INK, blob, brush, circ, flat, limb, line, poly, poly_d, poly_s

FUR = ("#b3a3b3", "#6a5a70", "#2b2333")
SKIN = ("#c08c92", "#7a4552", "#331a24")
FAR = ("#8a6068", "#512c38", "#241219")
GLOW = "#ffcf1f"


def wing(mat, bone, flip=1, rim=None):
    """Left-hand wing with its shoulder at (0, 0); flip=-1 mirrors it."""
    f = lambda pts: [(x * flip, y) for x, y in pts]
    web = [(0, -2), (-8, -14), (-15, -23), (-30, -25), (-50, -19), (-42, -13), (-44, -5), (-51, 3), (-41, 2), (-34, 5), (-35, 17), (-27, 10), (-21, 9), (-17, 17),
           (-11, 9), (-1, 9)]
    w = blob(f(web), mat, tension=0.35, sh=2.2, hl=1.2, sw=1.9, rim=rim, rim_w=1)
    w += poly_s(f([(-30, -9), (-35, -4), (-31, 0), (-28, -4)]), INK) + poly_s(f([(-19, 0), (-22, 4), (-17.6, 5)]), INK)   # moth holes
    for q, k in (([(-16, -21), (-32, -21), (-49, -18.6)], 3.6), ([(-15, -20), (-34, -11), (-49, 2)], 3.2), ([(-14, -19), (-28, -3), (-34, 15)], 3.2), ([(-12, -18), (-16, 0), (-17, 15)], 2.8)):
        w += brush(f(q), k + 1.6, taper=(0.9, 0.2)) + brush(f(q), k - 0.7, bone, taper=(0.9, 0.2))
    arm = limb(*f([(0, 0), (-15, -21)]), 5.4, 3.6, FUR, sh=1)
    thumb = poly(f([(-17.5, -22), (-13, -24), (-13, -34)]), "bone", sw=1.2, sh=0.6, hl=0.5)
    return thumb + w + arm


def monster():
    p = []
    far = ink.group(wing(FAR, "#a8987a", -1), 7, -37, 0.92)
    p.append(part("wing_b", far, (7, -37), 0, "body", flap=-0.62, phase=0.25, base=-0.12))
    for nm, x, z, ph in (("b", 5, 1, 1.5), ("f", -3, 1.2, 0.0)):
        leg = limb((x, -22), (x - 2, -12), 4.4, 3.2, FUR) + "".join(brush([(x - 2, -12.6), (x - 2 + a, -7.5), (x - 2 + b, -2.4)], 3.4, INK, taper=(0.9, 0.1)) + brush([(x - 2, -12.4), (x - 2 + a * 0.95, -7.8), (x - 2 + b * 0.95, -4)], 1.5, "#d8c8a0", taper=(0.9, 0.1))
                                                                  for a, b in ((-5, -4), (0.4, 1.4), (5.4, 6)))
        p.append(part("leg_" + nm, leg, (x, -21), z, "body", drift=0.22, speed=6, phase=ph, base=0.2))
    body = blob([(-11, -37), (-6, -45), (6, -44), (12, -34), (9, -24), (5, -26), (3, -18), (-1, -23), (-6, -17), (-7, -25), (-13, -24), (-10, -30)], FUR, tension=0.55, sh=1.8)
    body += "".join(brush([(-8 + i * 0.8, -35 + i * 4), (-2, -33 + i * 4), (4 - i, -34.6 + i * 4)], 2, "#e0d0a8") for i in range(3))
    p.append(part("body", body, (0, -34), 2, drift=0.05, speed=6))
    # head: big bare skull with torn ears
    ears = blob([(0, -44), (-7, -52), (-13, -66), (-8, -63), (-7.6, -59), (-3, -62), (5, -50)], SKIN, tension=0.4, sh=1.6, sw=1.8)
    ears += blob([(12, -48), (14, -60), (21, -68), (21, -61), (25, -60), (23, -46)], SKIN, tension=0.4, sh=1.8, sw=1.8)
    ears += poly_s([(-0.6, -49), (-8, -60), (-4, -49.4)], INK) + poly_s([(15, -50), (18.6, -62), (19, -50)], INK)
    jaw = blob([(2, -30), (4, -22), (13, -17), (25, -17.6), (31, -22), (30, -26), (22, -23.6), (12, -23), (6, -27)], "bone", tension=0.7, sh=1.6, sw=1.7)
    jaw += "".join(poly([(x - 1.5, y), (x + 1.5, y), (x, y - 4.6)], "bone", sw=0.7, sh=0, hl=0) for x, y in ((12, -22.6), (17.4, -22.6), (23.4, -22.8)))
    p.append(part("jaw", jaw, (3, -30), 3.9, "head", drift=0.16, speed=13, base=0.04, cast=0.4))
    skull = blob([(-7, -36), (-7, -46), (0, -52), (11, -53), (20, -49), (25, -42), (33, -38.5), (35, -33), (31, -28.6), (22, -28.4), (12, -28), (3, -28), (0, -32)],
                 "bone", tension=0.8, sh=1.7, hl=1.8, sw=2)
    fang = lambda x, y, w, ln: poly([(x - w, y), (x + w, y - 0.4), (x + w * 0.3, y + ln)], "bone", sw=1, sh=0, hl=0)
    skull += fang(9, -28, 2.1, 6) + fang(15, -28.4, 1.6, 4.4) + fang(20.4, -28.4, 1.6, 4.6) + fang(28.6, -29, 2.4, 11)
    # deep sockets with a burning slit in each
    skull += flat(poly_d([(-3.4, -47), (6, -45), (15.6, -39), (14, -33), (7, -31), (0, -33), (-4, -39)]), INK)
    skull += flat(poly_d([(18, -38.6), (21, -43), (25.6, -43.4), (28, -39.6), (26, -34.4), (20, -34)]), INK)
    for q, c in (([(0.6, -40.6), (11.4, -37), (8.6, -34.4), (3.6, -35)], (6.6, -36.8)), ([(20.4, -37.4), (25.4, -39.8), (25, -36.4), (22, -35.6)], (23.4, -37.4))):
        d = poly_d(q)
        skull += line(d, 2.4, "#8a5200") + line(d, 0.8, GLOW) + flat(d, GLOW) + circ(c[0], c[1], 1.3, "#ffffff", sw=0, sh=0, hl=0)
    skull += poly_s([(29.6, -37), (28.6, -32.8), (30.4, -33.6), (32.6, -33), (32, -36.4)], INK)
    skull += brush([(8, -53), (10.4, -50), (7.4, -48), (9.6, -44)], 2, taper=(0.8, 0.3)) + brush([(7.8, -48), (4, -47.4)], 1.2) + brush([(-4, -33), (2, -31), (6, -29)], 1.4)
    p.append(part("head", ears + skull, (4, -36), 4, "body", drift=0.09, speed=5, phase=1))
    near = ink.group(wing(SKIN, "#e6d6ae", rim=GLOW), -5, -36, 1.04)
    p.append(part("wing_f", near, (-5, -36), 3, "body", flap=0.66, base=0.14))
    return dict(id="bat", style="flyer", height=66, r=10, fit=4.05, motion={"hover": 3.5, "hover_speed": 6, "flap_speed": 15, "stride": 60}, sheet_zoom=2.0, parts=p)
