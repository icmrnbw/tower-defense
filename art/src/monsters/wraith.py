"""Wraith (phantom): a screaming hooded ghost, dragging the shackle it died in. Stealth walker.

Also holds the small path helpers (cut_d, clip, chain) shared by the armoured monsters and the bosses.
"""
import math

from build_monsters import part, shadow
from ink import INK, _id, blob, brush, ell, eye, flat, group, limb, line, poly_s, shape, smooth_d

CLOAK = ("#d6cdf0", "#847aa8", "#3a3058")
FAR = ("#8d83b0", "#544a74", "#261d3e")
RIM = "#d08cff"
SOUL = "#b45cff"


def cut_d(pts):
    """Closed path: (x, y) is a smooth point, (x, y, 1) a sharp corner. For tatters, claws and plates."""
    first = next((i for i, p in enumerate(pts) if len(p) > 2), None)
    if first is None:
        return smooth_d(pts)
    d, run = "", []
    for p in pts[first:] + pts[:first + 1]:
        run.append(p[:2])
        if len(p) > 2 and len(run) > 1:
            seg = smooth_d(run, closed=False)
            d += seg if not d else seg[seg.index(" "):]
            run = [p[:2]]
    return d + " Z"


def clip(d, content):
    """Paint `content` only inside the path d (stripes, bandages, patterns on a form)."""
    cid = _id("k")
    return f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{content}</g>'


def chain(p1, p2, n, w=3.0, mat="iron", sag=0.0):
    """n links from p1 to p2: every second link is seen edge-on."""
    out = ""
    a = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
    L = math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / n
    for i in range(n):
        t = (i + 0.5) / n
        x, y = p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t + sag * math.sin(math.pi * t)
        flat_link = i % 2 == 0
        out += ell(x, y, L * 0.72, w * (0.62 if flat_link else 0.3), mat, rot=a, sw=1.0, sh=0.5, hl=0.5, hatch=False)
        if flat_link:
            out += ell(x, y, L * 0.3, w * 0.2, INK, rot=a, sw=0, sh=0, hl=0, hatch=False)
    return out


def talon(x, y, a, size, mat="bone", bend=0.7, w=3.4):
    """One bony finger: two joints and a hooked claw, starting at angle a (degrees, 0 = right)."""
    r = math.radians(a)
    x1, y1 = x + size * 0.5 * math.cos(r), y + size * 0.5 * math.sin(r)
    r += bend * 0.6
    x2, y2 = x1 + size * 0.62 * math.cos(r), y1 + size * 0.62 * math.sin(r)
    nx, ny = -math.sin(r) * w * 0.42, math.cos(r) * w * 0.42
    mx, my = x1 + size * 0.34 * math.cos(r - bend * 0.35), y1 + size * 0.34 * math.sin(r - bend * 0.35)
    claw = cut_d([(x1 - nx, y1 - ny, 1), (mx - nx, my - ny), (x2, y2, 1), (mx + nx * 0.7, my + ny * 0.7), (x1 + nx, y1 + ny, 1)])
    return (limb((x, y), (x1, y1), w * 0.8, w * 0.95, mat, sw=1.3, hatch=False)
            + shape(claw, mat, sw=1.3, sh=0.7, hl=0.6, hatch=False))


def monster():
    p = [shadow(34, 8)]
    # torn hem: three separate rags that stream behind it
    p.append(part("rag_c", shape(cut_d([(2, -40, 1), (-14, -30), (-26, -12), (-44, -10, 1), (-34, -20), (-45, -26, 1), (-30, -34),
                                        (-34, -42, 1), (-12, -48, 1)]), FAR, sh=2.4), (-4, -42), 0, "body",
                  drift=0.16, speed=2.6, phase=0.8))
    p.append(part("rag_b", shape(cut_d([(10, -38, 1), (4, -20), (-10, -3, 1), (-8, -13), (-21, -2, 1), (-17, -16), (-32, -8, 1), (-24, -24),
                                        (-12, -44, 1)]), CLOAK, sh=3, rim=RIM), (0, -38), 1, "body", drift=0.13, speed=2.2, phase=2.2))
    # far arm: raised, ready to rake
    far = "".join(talon(39, -47, a, 13, FAR_BONE, 0.8, 3.2) for a in (-58, -34, -10))
    far += shape(cut_d([(4, -52, 1), (20, -54), (38, -55, 1), (40, -46), (34, -39, 1), (31, -43), (27, -34, 1), (23, -42), (6, -42, 1)]), FAR, sh=1.6)
    p.append(part("arm_b", far, (6, -48), 2, "body", drift=0.14, speed=2.4, phase=1.4, cast=-0.5))
    # body: open cloak over a black hollow with ribs and a trapped soul
    body = shape(cut_d([(-13, -56), (-17, -42), (-14, -26), (-19, -14, 1), (-9, -21), (-5, -10, 1), (0, -22), (8, -15, 1), (9, -27),
                        (15, -40), (14, -54), (2, -60)]), CLOAK, sh=3.6, rim=RIM)
    body += flat(cut_d([(2, -54, 1), (13, -52), (14, -40), (7, -24, 1), (1, -36)]), INK)
    body += brush([(-9, -54), (-11, -40), (-8, -26)], 2.2) + brush([(-4, -50), (-5, -38), (-2, -26)], 1.8)
    p.append(part("body", body, (0, -50), 3, drift=0.05, speed=2.0))
    # head: black hood hollow, screaming skull, then the cowl edge over it
    head = flat(cut_d([(0, -48), (-6, -64), (4, -84), (24, -90, 1), (28, -78), (24, -54), (22, -44, 1)]), INK)
    head += shape(cut_d([(6, -62), (5, -76), (15, -85), (27, -83), (33, -75), (32, -71, 1), (35.5, -62.5, 1), (34, -57.5, 1), (17, -56, 1), (13, -62)]),
                  "bone", sh=2.0, sw=1.5, hatch=False)
    head += flat(cut_d([(11, -76, 1), (19, -73.5), (25.5, -69.5, 1), (25, -64), (18, -61.5), (12, -66)]), INK)
    head += flat(cut_d([(28.5, -70, 1), (33.5, -73, 1), (33.5, -66), (29.5, -64.5)]), INK)
    head += flat(cut_d([(30, -64, 1), (34, -60.5, 1), (29.5, -60.5, 1)]), INK)
    head += flat(cut_d([(10, -62, 1), (19, -58.5), (17, -55, 1), (13, -57)]), INK)
    head += brush([(20, -84), (23, -79), (20.5, -76)], 1.3)
    head += eye(31, -68.3, 1.8, SOUL, 0.1)
    head += "".join(poly_s([(x - 1.5, -58), (x + 1.5, -58), (x + 0.2, -52.5 + abs(x - 25) * 0.12)], "#efe4c0") for x in (18.5, 22, 25.5, 29, 32.2))
    head += line("M17,-58.2 L34,-58.8", 1.2)
    head += shape(cut_d([(27, -94, 1), (9, -94), (-6, -88), (-25, -91, 1), (-16, -77), (-13, -60), (-19, -45, 1), (-6, -48), (1, -41, 1),
                         (8, -47), (17, -45, 1), (10, -55), (6, -67), (9, -78), (18, -86), (33, -84, 1)]), CLOAK, sh=3.0, hl=1.6, rim=RIM)
    head += brush([(-11, -84), (-4, -73), (-5, -58)], 2.6) + brush([(4, -89), (0, -79), (0, -64)], 1.8)
    jaw = flat(cut_d([(11, -59, 1), (33, -58, 1), (32, -46, 1), (17, -44, 1)]), INK)
    jaw += shape(cut_d([(9, -57, 1), (14, -54), (19, -48), (31, -49, 1), (32, -43), (24, -39.5), (14, -43)]), "bone", sh=1.6, sw=1.5, hatch=False)
    jaw += "".join(poly_s([(x - 1.4, -47.5), (x + 1.4, -47.5), (x, -52)], "#efe4c0") for x in (21, 24.5, 28.5)) + line("M19,-47.6 L31,-48.2", 1.1)
    p.append(part("jaw", jaw, (12, -56), 4, "head", drift=0.1, speed=3.4, base=0.05, cast=0.35))
    p.append(part("head", head, (2, -50), 5, "body", drift=0.06, speed=2.4, phase=0.6))
    # the soul burns out of the eye socket and streams back
    flame = flat(cut_d([(20, -66), (13, -65), (7, -69), (-1, -71), (-13, -79, 1), (-3, -79), (0, -80), (-4, -86, 1), (7, -80), (15, -74), (20, -70)]), SOUL)
    flame += flat(cut_d([(19, -67), (13, -67.5), (7, -71), (-2, -76, 1), (6, -76), (14, -72), (19, -69)]), "#f3dcff")
    p.append(part("flame", flame, (18, -68), 5.5, "head", drift=0.12, speed=7.0))
    p.append(part("eye", eye(18.8, -67.2, 3.5, SOUL, 0.3), (18.8, -67.2), 5.6, "head", glow=0.6, speed=5))
    # near arm with the broken shackle
    p.append(part("chain", group(chain((25, -33), (22, -12), 5, 4.6), -2, 5), (23, -28), 6.5, "arm_f", drift=0.22, speed=3.0))
    hand = "".join(talon(33, -31, a, 16, "bone", 0.75, 3.6) for a in (-34, -8, 18, 46))
    hand += blob([(27, -36), (34, -36), (37, -31), (34, -26), (28, -28)], "bone", sw=1.4, sh=1.4, hatch=False)
    arm = shape(cut_d([(-8, -52), (4, -54), (18, -45), (29, -40, 1), (28, -32), (23, -23, 1), (20, -30), (14, -20, 1), (11, -31), (2, -28, 1), (-6, -40)]),
                CLOAK, sh=3.0, rim=RIM)
    arm += brush([(-2, -46), (8, -40), (22, -36)], 2.2)
    cuff = shape(cut_d([(24, -41, 1), (30, -38, 1), (27.5, -26, 1), (21.5, -28, 1)]), "rust", sh=1.6, sw=1.4, hatch=False)
    p.append(part("arm_f", group(hand + arm + cuff, -2, 5), (-3, -41), 7, "body", drift=0.12, speed=2.0, phase=0.3, cast=-0.7))
    return dict(id="wraith", style="float", height=94, r=11, fit=4.91, canvas=(150, 140),
                motion={"hover": 4.0, "hover_speed": 2.5, "stride": 60}, parts=p)


FAR_BONE = ("#c9bfae", "#8f8576", "#4d463e")
