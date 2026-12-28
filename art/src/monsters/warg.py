"""Warg (runner): starved undead wolf. Bare skull muzzle, open ribcage, a spiked collar and its snapped chain."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, eye, flat, limb, line, poly, poly_s, smooth_d

FUR = ("#bdbbb2", "#6b6a68", "#2d2c2e")
FAR = ("#777572", "#403f41", "#1b1a1d")
RIM = "#c8261c"
GLOW = "#ff2a1a"


def teeth(pts, sw=0.7):
    """pts: (x, y, half width, length) fangs; negative length points up."""
    return "".join(poly([(x - w, y), (x + w, y), (x + w * 0.2, y + ln)], "bone", sw=sw, sh=0, hl=0) for x, y, w, ln in pts)


def paw(x, y, mat):
    s = blob([(x - 6, y), (x - 5.5, y - 5.5), (x + 1, y - 7.5), (x + 8, y - 4.5), (x + 9.5, y)], mat, sh=1.6)
    return s + "".join(poly([(x + a, y - 2.6), (x + a + 5, y + 0.8), (x + a - 0.6, y + 0.8)], "bone", sw=0.7, sh=0, hl=0) for a in (2.4, 7))


def monster():
    p = [shadow(84, 13)]
    tail = blob([(-27, -47), (-42, -55), (-57, -54), (-70, -46), (-79, -34), (-67, -38), (-65, -31), (-56, -41), (-51, -35),
                 (-43, -43), (-29, -38)], FUR, tension=0.5, sh=2.4)
    tail += brush([(-33, -45), (-46, -49), (-58, -47), (-68, -41)], 1.8)
    p.append(part("tail", tail, (-29, -42), 1.5, "body", drift=0.2, speed=9, base=0.05))
    # legs: a bounding gallop, front pair against hind pair
    for side, dx, z, mat, ph in (("b", 6, 0, FAR, 0.9), ("f", 0, 4, FUR, 0.0)):
        near = side == "f"
        hp = ph + math.pi
        thigh = blob([(-33 + dx, -44), (-24 + dx, -48), (-14 + dx, -38), (-11 + dx, -25), (-18 + dx, -20), (-21 + dx, -25), (-26 + dx, -25.5), (-25.5 + dx, -30),
                      (-32 + dx, -32), (-30 + dx, -37)], mat, tension=0.55, sh=2.4,
                     rim=RIM if near else None)
        if near:
            thigh += brush([(-26, -44), (-18, -37), (-16, -28)], 1.8) + "".join(line(f"M{x - 2},{y + 1.4} L{x + 2.4},{y - 1.2}", 1.1) for x, y in ((-23, -41.6), (-19, -37.8), (-16.8, -33)))
        p.append(part("hthigh_" + side, thigh, (-24 + dx, -40), z, "body" if near else None, swing=0.6, phase=hp, base=0.05))
        shin = limb((-15 + dx, -24), (-28 + dx, -14), 7, 4.5, mat, sh=1.4) + limb((-28 + dx, -14), (-24 + dx, -3), 4.6, 4.4, mat, sh=1.2) + paw(-23 + dx, 0, mat)
        p.append(part("hshin_" + side, shin, (-15 + dx, -24), z - 0.1, "hthigh_" + side, knee=0.75, phase=hp))
        arm = blob([(15 + dx, -48), (25 + dx, -48), (28 + dx, -36), (23 + dx, -20), (16 + dx, -21), (15.5 + dx, -27), (11 + dx, -28), (13 + dx, -33),
                    (10 + dx, -36), (13 + dx, -41)], mat, tension=0.55, sh=2.4)
        p.append(part("fthigh_" + side, arm, (21 + dx, -41), z, "body" if near else None, swing=0.64, phase=ph, base=-0.05))
        if near:   # this foreleg is bare bone from the elbow down
            low = circ(18.5, -22, 3.7, "bone") + limb((18.5, -21), (21, -5), 5, 4, "bone", sh=1.2) + line("M20.6,-17 L22,-8", 0.9)
        else:
            low = limb((18.5 + dx, -23), (21 + dx, -5), 6.5, 4.6, mat)
        p.append(part("fshin_" + side, low + paw(21 + dx, 0, mat), (18.5 + dx, -23), z - 0.1, "fthigh_" + side, knee=0.85, phase=ph))
    # body: high withers, open ribs, sucked-in belly
    mane = poly([(-32, -42), (-38, -51), (-26, -47), (-24, -56), (-14, -48), (-9, -59), (-2, -49), (3, -63), (10, -52), (17, -67),
                 (23, -54), (32, -64), (34, -48), (20, -42)], FAR, sh=1.6)
    body = blob([(-33, -36), (-32, -45), (-18, -47), (-4, -48), (10, -55), (26, -55), (35, -45), (33, -31), (22, -21), (10, -22),
                 (-3, -30), (-15, -35), (-27, -30)], FUR, sh=2.8, rim=RIM)
    body += flat(smooth_d([(-12, -42), (0, -46), (13, -47), (18, -38), (16, -27), (8, -25), (-2, -31), (-12, -36)]), INK)
    body += flat(smooth_d([(-8, -40), (2, -43), (12, -43), (14, -32), (6, -28), (-2, -33)]), "#8a1016")
    for x, top, bot in ((-9.5, -43.5, -34), (-2.6, -46, -30), (4.4, -48, -25.5), (11.4, -49, -24)):
        body += brush([(x, top), (x + 4, (top + bot) / 2), (x - 0.2, bot)], 5.8) + brush([(x, top), (x + 3.4, (top + bot) / 2), (x - 0.4, bot)], 3.7, "#ead9b0")
    body += brush([(-14, -44.5), (0, -49), (15, -50)], 2.4)
    # a broken arrow nobody bothered to pull out
    arrow = line("M-13,-45 L-25,-73", 4.6) + line("M-13,-45 L-25,-73", 1.8, "#b98548")
    for k, mat in ((-1, "blood"), (1, "crimson")):   # split feathers either side of the shaft
        q = [(-18.5, -58), (-19.5 + 4.2 * k, -62.5 - 1.8 * k), (-21 + 4.0 * k, -66 - 1.7 * k), (-21.8 + 2.4 * k, -67.5 - k), (-23 + 4.2 * k, -70.5 - 1.8 * k),
             (-26.5 + 4.4 * k, -78 - 1.9 * k), (-24.5, -72.5)]
        arrow += poly(q, mat, sw=1.2, sh=0.8, hl=0.6)
    fluff = "".join(brush([(x, y), (x - 3.5, y + 1.2), (x - 6.5, y + 4)], 2) for x, y in ((24, -49), (18, -46), (29, -41), (22, -39)))
    body += fluff
    p.append(part("body", mane + arrow + body, (0, -40), 2, swing=0.05, phase=1.2))
    # snapped chain, streaming back
    chain = ""
    for x, y, r in ((31, -25, 80), (30, -18.5, 62), (26.5, -13, 40)):
        chain += (f'<g transform="translate({x},{y}) rotate({r})"><ellipse rx="4" ry="2.5" fill="none" stroke="{INK}" stroke-width="4.4"/>'
                  f'<ellipse rx="4" ry="2.5" fill="none" stroke="#a9b0b4" stroke-width="1.9"/></g>')
    p.append(part("chain", chain, (31, -29), 1.8, "body", drift=0.4, speed=8, base=0.5))
    # head: fur scalp torn off a bare skull muzzle
    up = lambda q: [(x + 4, y - 5) for x, y in q]
    jaw = blob(up([(38, -33), (36, -26), (44, -19), (56, -15), (64, -18), (62, -22), (52, -24), (45, -30)]), "bone", sh=1.6)
    jaw += teeth([(54, -29, 1.5, -4.5), (59, -27.5, 1.5, -4.5), (65, -26.5, 2, -7.5)])
    foam = ("#ffffff", "#e6efda", "#9fb08c")
    jaw += blob([(52, -23), (58, -25.5), (66, -26), (71, -22), (69, -17), (67.6, -10), (65.6, -17), (62, -16), (60.4, -12), (58.6, -17), (54, -18)],
                foam, sw=1.2, sh=1, hl=0, hatch=False)
    p.append(part("jaw", jaw, (44, -37), 5, "head", drift=0.13, speed=10, base=-0.02, cast=0.35))
    collar = limb((26, -56), (36, -29), 7.5, 7.5, "rust", sh=2)
    collar = "".join(poly([(x - 3.4 * uy, y + 3.4 * ux), (x + 3.4 * uy, y - 3.4 * ux), (x + 12 * ux, y + 12 * uy)], "steel", sw=1.2, sh=1, hl=0.6)
                     for x, y, ux, uy in ((25, -57, -0.5, -0.87), (36, -28, 0.25, 0.97))) + collar
    collar += "".join(poly([(x - 2, y - 3.6), (x + 0.4, y + 3.6), (x - 11, y + 3)], "steel", sw=1.2, sh=0.9, hl=0.6) for x, y in ((29, -47), (32, -37)))
    p.append(part("collar", collar, (31, -43), 5.5, "body"))
    skull = blob(up([(32, -46), (40, -55), (50, -53), (58, -47), (69, -42), (71, -36), (64, -32.5), (52, -32), (43, -28), (34, -31)]), "bone", sh=2.4)
    skull += poly_s(up([(66, -42), (72, -39.5), (70, -35.5), (65, -37)]), INK)
    skull += brush(up([(54, -38.5), (59, -38), (64, -36.5)]), 1.8) + brush(up([(57, -47), (56, -43.5), (59, -42)]), 1.3)
    skull += teeth([(51, -37, 1.6, 5), (56, -37.4, 1.6, 4.5), (61, -37.8, 1.5, 4.5), (68.5, -38, 2.2, 9.5)])
    fur = blob(up([(27, -36), (27, -47), (33, -55), (43, -58), (53, -54), (48, -51), (50, -48.5), (43, -48), (44, -43), (40, -41), (43, -36),
                   (38, -35), (40, -29), (34, -30), (34, -25), (28, -28)]), FUR, tension=0.35, sh=2)
    ears = poly(up([(37, -55), (23, -67), (21, -63.5), (25, -61), (30, -49)]), FAR, sh=1) + poly(up([(44, -55), (34, -70), (32.5, -63), (34, -51)]), FUR, sh=1.6)
    head = ears + skull + fur + eye(53, -49.5, 3.6, GLOW, 0.3) + brush(up([(42, -51.5), (50, -48.5), (57, -44.5)]), 2.8)
    p.append(part("head", head, (32, -45), 6, "body", swing=0.09, phase=2.4, base=0.08))
    return dict(id="warg", style="quad", height=66, r=9, fit=4.1, motion={"bob": 4.5, "pitch": 0.06, "stride": 104}, sheet_zoom=2.5, parts=p)
