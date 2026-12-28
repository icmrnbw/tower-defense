"""Clockwork Colossus: a reactor-driven execution machine. Hooded, polite, and never late for an appointment."""
import math

from build_monsters import part, shadow
from ink import (INK, blob, brush, circ, ell_d, eye, flat, glow, group, limb, line, poly, poly_d, poly_s, rect, rivets,
                 shape, skull, smooth_d, tones, trefoil)

MAG = "#ff3fd0"
RIM = "#ff58d8"
PLATE = ("#b4bcc6", "#66707d", "#2b3038")
PLATE_B = ("#77808d", "#3f4752", "#1b1f26")
HOOD = ("#8d7f94", "#443a4c", "#1a151f")
YEL = "#e8ad12"


def inlay(d, mat, inner, **kw):
    """shape() with extra artwork painted on the flat colour, under the light edge and the shadow."""
    s = shape(d, mat, **kw)
    base = f'<path d="{d}" fill="{tones(mat)[1]}"/>'
    return s.replace(base, base + inner, 1)


def stripes(x0, x1, y0, y1, step=9, slant=9):
    """Yellow and black warning paint, to be clipped by inlay()."""
    out = poly_s([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], YEL)
    x = x0 - slant
    while x < x1:
        out += poly_s([(x, y1), (x + step / 2, y1), (x + step / 2 + slant, y0), (x + slant, y0)], INK)
        x += step
    return out


def cog(cx, cy, r, n, depth, slant=0.0, duty=0.5):
    """Outline of a gear (slant 0) or a saw blade (slant > 0)."""
    pts = []
    for i in range(n):
        a = math.tau * i / n
        st = math.tau / n
        if slant:
            pts += [(cx + (r - depth) * math.cos(a), cy + (r - depth) * math.sin(a)), (cx + r * math.cos(a + st * slant), cy + r * math.sin(a + st * slant))]
        else:
            for f, q in ((0, r - depth), (0.12, r), (duty, r), (duty + 0.12, r - depth)):
                pts.append((cx + q * math.cos(a + st * f), cy + q * math.sin(a + st * f)))
    return pts


def piston(p1, p2, w=6.5, ratio=0.55):
    """Hydraulic ram: fat sleeve at p1, polished rod to p2."""
    (x1, y1), (x2, y2) = p1, p2
    mx, my = x1 + (x2 - x1) * ratio, y1 + (y2 - y1) * ratio
    return limb((x1, y1), (x2, y2), w * 0.55, w * 0.55, "steel", sw=1.4) + limb(p1, (mx, my), w, w, "rust", sw=1.5)


def leg(x, near):
    mat = PLATE if near else PLATE_B
    k = (x + 9, -34)                                   # knee pushed forward
    th = piston((x - 12, -52), (x - 2, -28), 6.5) + limb((x, -56), k, 18, 15, mat)
    th += blob([(x - 13, -64), (x + 10, -66), (x + 18, -48), (x + 15, -36), (x - 2, -40), (x - 12, -50)], mat, tension=0.4, sh=3)
    sh = piston((x + 1, -34), (x - 8, -8), 6) + limb(k, (x - 1, -10), 12, 11, mat, sh=2.6)
    sh += blob([(x + 2, -44), (x + 14, -45), (x + 19, -34), (x + 13, -19), (x + 4, -14), (x + 1, -28)], "rust" if near else ("#8a5a38", "#54301c", "#26130a"), tension=0.35, sh=2.6)
    sh += circ(k[0], k[1] - 1, 4.2, "brass" if near else "bronze", sw=1.4)
    foot = [(x - 18, 1), (x - 19, -7), (x - 8, -15), (x + 6, -15), (x + 14, -9), (x + 26, -6), (x + 29, 1)]
    sh += inlay(poly_d(foot), mat, stripes(x + 7, x + 32, -12, 2, 7, 6) if near else "", sh=2.6, rim=RIM if near else None)
    sh += line(f"M{x + 7},-13 V1", 2)
    return th, sh, k


def monster():
    p = [shadow(104, 24)]
    # ---- far arm: the collector, a crushing claw on a chain hoist
    up_b = limb((30, -104), (54, -84), 17, 14, PLATE_B) + piston((32, -92), (52, -76), 6)
    p.append(part("arm_b", up_b, (32, -104), 0, "torso", swing=0.14, phase=0, cast=-0.5))
    fore_b = limb((54, -84), (74, -102), 15, 17, PLATE_B) + circ(54, -84, 7, "bronze", sw=1.6)
    p.append(part("fore_b", fore_b, (54, -84), 0.2, "arm_b", drift=0.07, speed=1.6))
    up = blob([(70, -112), (76, -126), (92, -134), (106, -128), (110, -116), (100, -121), (90, -120), (84, -108)], PLATE_B, tension=0.6, sh=2.6, rim=RIM)
    up += "".join(poly(t, "steel", sw=1.3, sh=0.8, hl=0.6, hatch=False) for t in ([(88, -114), (95, -113), (92, -121)], [(97, -117), (104, -114), (102, -121)]))
    lo = blob([(76, -96), (86, -98), (96, -90), (104, -94), (112, -104), (111, -90), (100, -78), (84, -79), (74, -88)], PLATE_B, tension=0.6, sh=2.6, rim=RIM)
    lo += "".join(poly(t, "steel", sw=1.3, sh=0.8, hl=0.6, hatch=False) for t in ([(86, -96), (90, -103), (94, -91)], [(96, -91), (101, -99), (104, -94)]))
    p.append(part("jaw_lo", lo, (78, -100), 0.1, "fore_b", drift=0.2, speed=3.2, base=0.05, cast=-0.45))
    p.append(part("jaw_up", up, (78, -106), 0.15, "fore_b", drift=0.2, speed=3.2, phase=math.pi, base=-0.05, cast=0.45))

    # ---- engine on the back
    for i, (x, y, r) in enumerate(((-38, -146, -14), (-22, -150, -8))):
        st = rect(x - 6, y, 12, 40, "rust", r=1, sh=2.6) + rect(x - 8, y - 3, 16, 7, PLATE_B, r=1.5, sh=1.4)
        p.append(part(f"stack{i}", group(st, rot=r, about=(x, y + 40)), (x, y + 40), 1.4, "torso"))
        a = math.radians(r)
        fx, fy = x + math.sin(a) * 43, y + 40 - math.cos(a) * 43
        fl = blob([(fx - 6, fy + 3), (fx - 10, fy - 6), (fx - 14, fy - 15), (fx - 25, fy - 25), (fx - 12, fy - 24), (fx - 9, fy - 38), (fx - 1, fy - 25), (fx + 6, fy - 15), (fx + 7, fy - 5), (fx + 6, fy + 3)],
                  ("#ffb8f0", MAG, "#8a1470"), tension=0.85, sw=1.6, sh=1.4, hl=1.2, hatch=False)
        fl += flat(smooth_d([(fx - 3.5, fy + 1), (fx - 6, fy - 8), (fx - 10, fy - 17), (fx - 1, fy - 12), (fx + 3, fy - 4), (fx + 3, fy + 1)], tension=0.8), "#ffe8fb")
        p.append(part(f"flame{i}", fl, (fx, fy), 1.3, "torso", drift=0.22, speed=9 + 2 * i, phase=i))
    g = poly(cog(-44, -100, 25, 10, 6), "brass", sw=2, sh=2.4, hl=1.2, hatch=False) + circ(-44, -100, 12, "bronze", sw=1.6, sh=0, hl=0)
    g += "".join(circ(-44 + 15.5 * math.cos(t), -100 + 15.5 * math.sin(t), 2.4, INK, sw=0, sh=0, hl=0) for t in [math.tau * i / 6 for i in range(6)])
    p.append(part("gear", g, (-44, -100), 1.6, "torso", spin=0.5))

    # ---- legs and pelvis
    for side, x, z, ph in (("b", 14, 1, math.pi), ("f", -12, 4, 0.0)):
        th, sh, k = leg(x, side == "f")
        p.append(part("thigh_" + side, th, (x, -56), z, swing=0.36, phase=ph))
        p.append(part("shin_" + side, sh, k, z + 0.1, "thigh_" + side, knee=0.5, phase=ph))
    hip = blob([(-24, -70), (26, -70), (29, -56), (17, -46), (-14, -46), (-27, -56)], PLATE_B, tension=0.3, sh=3)
    p.append(part("hip", hip, (0, -56), 2.5))

    # ---- boiler
    chest = [(-34, -64), (-46, -88), (-43, -114), (-22, -127), (24, -127), (46, -113), (50, -88), (38, -64)]
    paint = poly_s([(-60, -70), (60, -70), (60, -50), (-60, -50)], "#8f4a26") + poly_s([(20, -130), (60, -130), (60, -50), (44, -50)], "#525b67")
    body = inlay(poly_d(chest), PLATE, paint, sh=4.6, hl=1.8, rim=RIM, rim_w=1.5)
    body += line("M-42,-71 L41,-71", 2.2) + brush([(-40, -106), (-20, -111), (2, -113)], 2) + brush([(-22, -126), (-26, -100), (-24, -72)], 2)
    body += rivets([(-36, -100), (-36, -88), (-32, -77), (-19, -121), (41, -76), (43, -100)], 1.7)
    body += brush([(42, -112), (36, -104), (40, -98)], 1.5)
    p.append(part("torso", body, (0, -60), 3, swing=0.035, freq=2))
    # reactor window, with cracks of light where the plates no longer meet
    seams = [[(32, -78), (42, -68), (40, -64)], [(-6, -78), (-18, -70), (-26, -72), (-33, -66)], [(33, -103), (43, -106), (44, -112)], [(-9, -100), (-22, -104), (-28, -114), (-38, -112)]]
    well = "".join(brush(c, 6, INK, tension=0.2, taper=(1, 0)) for c in seams) + "".join(brush(c, 3, MAG, tension=0.2, taper=(1, 0)) + brush(c, 1.1, "#ffe8fb", tension=0.2, taper=(1, 0)) for c in seams)
    well += circ(12, -91, 25, "brass", sw=2.2, sh=3.4, hl=1.8) + circ(12, -91, 20, "#3a0c34", sw=1.8, sh=0, hl=0, hatch=False)
    well += rivets([(12 + 22.5 * math.cos(t), -91 + 22.5 * math.sin(t)) for t in [math.tau * (i + 0.5) / 8 for i in range(8)]], 1.7, PLATE_B)
    p.append(part("well", well, (12, -91), 3.1, "torso"))
    p.append(part("core", glow(12, -91, 17.4, MAG, core="#ffd0f6", halo=1.12), (12, -91), 3.2, "torso", glow=0.6, speed=3.4))
    p.append(part("rotor", trefoil(12, -91, 15.5, INK) + circ(12, -91, 4.4, "brass", sw=1.4, sh=0.8, hl=0.6), (12, -91), 3.3, "torso", spin=0.9))
    # trophies
    tr = line("M20,-62 Q26,-50 40,-62", 4.4) + line("M20,-62 Q26,-50 40,-62", 1.8, PLATE[0]) + line("M27,-56 L27,-50", 3) + skull(27, -42, 8)
    p.append(part("trophy", tr, (28, -62), 3.6, "torso", drift=0.14, speed=2.6))

    # ---- head: an executioner's hood over a furnace door
    mantle = blob([(-24, -124), (-6, -136), (18, -138), (40, -132), (54, -116), (46, -114), (46, -104), (36, -117), (27, -111), (17, -119), (4, -112), (-3, -118), (-15, -106), (-16, -115)],
                  HOOD, tension=0.45, sh=3, rim=RIM)
    p.append(part("mantle", mantle + brush([(2, -132), (0, -122), (4, -112)], 2) + brush([(32, -130), (36, -120), (34, -112)], 2), (16, -124), 4.9, "torso", swing=0.02, freq=2))
    head = blob([(-7, -120), (-10, -138), (-3, -154), (-9, -170), (-24, -183), (2, -181), (24, -168), (39, -152), (45, -136), (44, -122), (30, -114), (6, -113)], HOOD, tension=0.75, sh=3.4, rim=RIM)
    head += brush([(-3, -156), (6, -146), (5, -126)], 2.4) + brush([(4, -172), (18, -162), (26, -150)], 2.2) + brush([(-8, -168), (4, -166), (12, -160)], 1.8)
    head += blob([(10, -141), (24, -145), (45, -140), (49, -128), (45, -112), (34, -105), (18, -107), (10, -121)], PLATE, tension=0.35, sh=2.6, rim=RIM)
    head += poly_s([(12, -139), (47, -137.5), (46, -126.5), (13, -127.5)], INK)
    head += eye(22, -132.6, 4.0, MAG, 0.24) + eye(38.6, -132.2, 3.5, MAG, -0.12)
    head += "".join(line(f"M{x},-121 V-110.5", 2.8) for x in (19, 24.5, 30, 35.5, 41)) + rivets([(14.2, -123.5)], 1.5)
    p.append(part("head", head, (18, -116), 5, "torso", swing=0.05, freq=2, phase=1))

    # ---- near arm: the sentence, a circular saw as wide as a cart wheel
    p.append(part("arm_f", limb((-22, -104), (-26, -62), 20, 17, PLATE) + piston((-10, -98), (-13, -66), 6.5), (-22, -104), 6, "torso", swing=0.16, phase=math.pi, cast=-0.9))
    sx, sy = 66, -44
    at = lambda q, t: (sx + q * math.cos(t), sy + q * math.sin(t))
    teeth = cog(sx, sy, 37, 14, 9, slant=0.2)
    gore = "".join(poly_s([at(44, t - 0.2), at(31, t - 0.2), at(26 - 3 * (i % 2), t), at(29, t + 0.1), at(24, t + 0.25), at(31, t + 0.4), at(44, t + 0.42)], "#a8161c") for i, t in enumerate((0.2, 2.5, 4.3)))
    disc = flat(ell_d(sx, sy, 23, 23), "#5b636b") + "".join(poly_s([at(23, t), at(23, t + 0.5), at(5, t + 0.25)], "#474e56") for t in [math.tau * i / 5 for i in range(5)])
    blade = inlay(poly_d(teeth), "steel", disc + gore, sw=2.2, sh=0, hl=0, hatch=False)
    blade += line(ell_d(sx, sy, 23, 23), 1.6) + "".join(brush([at(10, t), at(16, t + 0.35), at(21, t + 0.5)], 3.2) for t in [math.tau * i / 5 for i in range(5)])
    p.append(part("saw", blade, (sx, sy), 6.2, "fore_f", spin=2.6))
    fore = limb((-26, -62), (18, -50), 20, 17, PLATE, rim=RIM) + circ(-26, -62, 9, "brass", sw=1.8)
    fore += inlay(poly_d([(0, -64), (20, -73), (50, -82), (70, -80), (82, -70), (66, -66), (48, -58), (34, -38), (6, -36)]), PLATE, stripes(-4, 80, -82, -32, 13, 26), sh=3, rim=RIM)
    fore += circ(sx, sy, 7.2, "brass", sw=1.8) + limb((30, -50), (sx - 1, sy), 8, 7, PLATE, sw=1.6) + circ(sx, sy, 3, INK, sw=0, sh=0, hl=0)
    p.append(part("fore_f", fore, (-26, -62), 6.3, "arm_f", drift=0.05, speed=2.2, cast=0.5))
    pad = [(-46, -96), (-44, -116), (-30, -128), (-10, -126), (2, -112), (0, -96), (-12, -90), (-34, -88)]
    sp = inlay(poly_d(pad), PLATE, stripes(-60, 10, -100, -80, 10, 10), sh=3.6, hl=1.8, rim=RIM) + line("M-46,-100.5 L1,-100.5", 2.2) + skull(-23, -112, 7.6)
    sp += poly([(-44, -112), (-60, -128), (-34, -124)], "steel", sh=1.6, hatch=False) + poly([(-30, -125), (-34, -146), (-16, -126)], "steel", sh=1.8, hatch=False)
    p.append(part("pad", sp, (-22, -106), 6.5, "arm_f"))
    up_ = {"thigh_b", "thigh_f", "shin_b", "shin_f", "hip", "shadow"}
    for q in p:                                        # room for the reactor between the hood and the saw
        n = q["name"]
        dx, dy = (0, 0) if n in up_ else (0, -7)
        dx, dy = {"head": (4, -10), "mantle": (0, -7), "arm_f": (-10, -4), "fore_f": (-10, -4), "saw": (-10, -4), "pad": (-10, -5)}.get(n, (dx, dy))
        if n.startswith(("stack", "flame", "gear")):
            dx, dy = -6, -8
        q["svg"], q["pivot"] = group(q["svg"], dx, dy), [q["pivot"][0] + dx, q["pivot"][1] + dy]
    return dict(id="clockwork", style="biped", height=192, r=30, fit=4.07, motion={"bob": 3.2, "stride": 74}, canvas=(460, 330), parts=p)
