"""Pharaoh Colossus (boss, world 4): a dead king in a broken gold mask. Khopesh in one fist, a flail of his own ministers in the other."""
import math

from build_monsters import part, shadow
from ink import INK, _outside, brush, circ, ell_d, eye, flat, glow_line, group, limb, limb_d, line, poly_s, shape, skull
from monsters.wraith import chain, clip, cut_d

LINEN = ("#e0d6b2", "#9e936c", "#483f2a")
LINEN_FAR = ("#958d76", "#5f5847", "#2c2820")
GOLD = ("#ffe794", "#cf9a22", "#694308")
LAPIS = "#1d3f4a"
NILE = "#2fe0d0"
RIM = "#38d8c8"
BRONZE = ("#e0b070", "#94622f", "#442a12")


def bands(p1, p2, w, n, seed=0.0):
    """Ink lines of a bandage wound round a limb from p1 to p2."""
    a = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    L = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    out = ""
    for i in range(n):
        t = (i + 0.5) / n * L
        k = 3.4 * math.sin(i * 2.3 + seed)
        pt = lambda u, v: (p1[0] + ux * u + nx * v, p1[1] + uy * u + ny * v)
        out += brush([pt(t - k, -w * 0.62), pt(t + 1.8, 0), pt(t + k, w * 0.62)], 3.2 if i % 3 == 1 else 2.0, INK, taper=(0.5, 0.5))
    return out


def wrapped(p1, p2, w1, w2, mat, n, seed=0.0, **kw):
    return limb(p1, p2, w1, w2, mat, sw=1.9, **kw) + clip(limb_d(p1, p2, w1, w2), bands(p1, p2, max(w1, w2), n, seed))


def strip(pts, w, mat=LINEN):
    """Loose end of bandage through pts, torn at the tip."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0)
        q = w / 2 * (1 - 0.25 * i / n)
        left.append((x - (y1 - y0) / L * q, y + (x1 - x0) / L * q))
        right.append((x + (y1 - y0) / L * q, y - (x1 - x0) / L * q))
    (lx, ly), (rx, ry) = left[-1], right[-1]
    notch = ((lx + rx + pts[-2][0]) / 3, (ly + ry + pts[-2][1]) / 3, 1)
    return shape(cut_d([(*left[0], 1), *left[1:-1], (*left[-1], 1), notch, (*right[-1], 1), *right[-2:0:-1], (*right[0], 1)]), mat, sw=1.6, sh=w * 0.16, hatch=False)


def striped(d, sh, content, rim=None):
    """Gold form with lapis stripes painted under its shading."""
    deep = GOLD[2]
    shade = f'<g opacity="0.7">{_outside(d, -sh * 2.1, -sh * 2.1, deep)}</g>' + _outside(d, -sh, -sh, INK) + (_outside(d, -1.3, -1.3, rim) if rim else "")
    return shape(d, GOLD, sh=sh, hl=2.0) + clip(d, content + shade)


def foot(x, mat, gold):
    out = shape(cut_d([(x - 12, 1, 1), (x - 13, -8), (x - 9, -16), (x + 8, -17), (x + 16, -9), (x + 24, -5), (x + 25, 1, 1)]), mat, sh=3)
    out += clip(cut_d([(x - 12, 1, 1), (x - 13, -8), (x - 9, -16), (x + 8, -17), (x + 16, -9), (x + 24, -5), (x + 25, 1, 1)]),
                brush([(x + 4, -18), (x + 1, -8), (x + 5, 1)], 2.4) + brush([(x + 13, -12), (x + 11, -5), (x + 14, 1)], 2.0) + brush([(x - 12, -10), (x - 5, -7), (x + 2, -9)], 1.8))
    return out + shape(cut_d([(x - 14, 1, 1), (x - 14, -2.5, 1), (x + 26, -2.5, 1), (x + 27, 1, 1)]), gold, sh=0.8, sw=1.6, hatch=False)


def monster():
    p = [shadow(112, 26)]
    # legs
    for side, x, z, ph, mat, gold in (("b", 13, 0, math.pi, LINEN_FAR, ("#a07a30", "#6e5018", "#33240a")), ("f", -11, 2, 0.0, LINEN, GOLD)):
        p.append(part("thigh_" + side, wrapped((x, -60), (x + 2, -33), 27, 23, mat, 5, z), (x, -60), z, swing=0.34, phase=ph))
        shin = wrapped((x + 2, -34), (x, -10), 22, 19, mat, 6, z + 1.0, rim=RIM if side == "f" else None) + foot(x, mat, gold)
        shin += shape(cut_d([(x - 9, -38, 1), (x + 2, -45, 1), (x + 15, -38, 1), (x + 12, -31), (x + 3, -26, 1), (x - 7, -31)]), gold, sh=1.8, sw=1.8) + brush([(x + 1, -42), (x + 4, -36), (x + 2, -30)], 1.5)
        p.append(part("shin_" + side, shin, (x + 2, -34), z + 0.1, "thigh_" + side, knee=0.42, phase=ph))
    # torso: wrapped, with the chest torn open around the heart scarab
    d = cut_d([(-20, -58), (-27, -80), (-40, -104), (-38, -122), (-14, -132), (16, -132), (40, -122), (42, -104), (28, -80), (22, -58), (0, -54)])
    torso = shape(d, LINEN, sh=5, hl=2.2, rim=RIM)
    torso += clip(d, "".join(brush([(-46, y + a), (-8, y + 6), (46, y + b)], w, INK, taper=(0.6, 0.6)) for y, a, b, w in
                             ((-108, 6, -8, 2.0), (-99, -9, 5, 2.8), (-90, 6, -5, 2.0), (-82, -6, 6, 2.6), (-74, 5, -3, 2.0), (-67, -4, 4, 2.6))))
    torso += flat(cut_d([(-22, -104, 1), (-10, -109), (4, -106, 1), (17, -110, 1), (22, -98), (17, -88, 1), (20, -78, 1), (4, -75), (-12, -78, 1), (-14, -86, 1), (-24, -92)]), INK)
    for y, w in ((-101, 16), (-91, 17), (-82, 13)):
        torso += brush([(-3 - w, y - 3), (-3 - w * 0.5, y + 2), (-6, y - 1)], 4.0, "#cbbd94") + brush([(4, y - 1), (3 + w * 0.5, y + 2), (1 + w, y - 4)], 4.0, "#cbbd94")
    p.append(part("torso", torso, (0, -60), 3, swing=0.02, freq=2))
    hx, hy = -1, -89
    heart = f'<circle cx="{hx}" cy="{hy}" r="17" fill="{NILE}" opacity="0.22"/>'
    heart += line(f"M{hx - 6},{hy - 5} l-6,-5 M{hx - 7},{hy + 1} l-8,0 M{hx - 5},{hy + 6} l-6,5 M{hx + 6},{hy - 5} l6,-5 M{hx + 7},{hy + 1} l8,0 M{hx + 5},{hy + 6} l6,5", 2.4, NILE)
    heart += flat(ell_d(hx, hy, 8.4, 10.4), INK) + flat(ell_d(hx, hy, 7.2, 9.2), NILE) + flat(ell_d(hx - 1.6, hy + 2, 3.6, 5.2), "#e8fffb")
    heart += line(f"M{hx},{hy - 3} V{hy + 9} M{hx - 7},{hy - 2.5} Q{hx},{hy - 5} {hx + 7},{hy - 2.5}", 1.7) + circ(hx, hy - 10, 3.2, NILE, sw=1.4, sh=0, hl=0)
    p.append(part("heart", heart, (-1, -89), 3.2, "torso", glow=0.6, speed=2.6))
    # kilt with a front panel that swings, belt with a jackal-grim buckle
    kd = cut_d([(-23, -68, 1), (25, -68, 1), (31, -50), (32, -42, 1), (22, -46), (13, -40, 1), (0, -45), (-12, -39, 1), (-20, -45), (-30, -40, 1), (-30, -51)])
    kilt = striped(kd, 3.4, "".join(poly_s([(x, -70), (x + 4.5, -70), (x * 1.32 + 6, -28), (x * 1.32 - 1, -28)], LAPIS) for x in (-25, -16, -7, 2, 11, 20)), RIM)
    p.append(part("kilt", kilt, (0, -64), 3.4, "torso", swing=0.05, phase=0.4))
    pd = cut_d([(-7, -66, 1), (12, -66, 1), (14, -44), (15, -27, 1), (10, -31), (6, -20, 1), (0, -29), (-8, -25, 1), (-9, -44)])
    panel = shape(pd, LAPIS, sh=2.8, hl=1.6) + clip(pd, line("M-6,-66 L-5,-16 M12,-66 L12,-16", 2.6, GOLD[1]))
    panel += line("M3,-50 V-30 M-2,-42 H8", 4.0) + line("M3,-50 V-30 M-2,-42 H8", 2.0, GOLD[0]) + f'<ellipse cx="3" cy="-54" rx="2.8" ry="4" fill="none" stroke="{GOLD[0]}" stroke-width="2"/>'
    p.append(part("panel", panel, (3, -66), 3.6, "kilt", drift=0.1, speed=3.0))
    belt = shape(cut_d([(-27, -74, 1), (0, -70), (29, -74, 1), (28, -63, 1), (0, -59), (-26, -63, 1)]), GOLD, sh=2.2) + skull(3, -66, 7, GOLD)
    p.append(part("belt", belt, (0, -66), 3.8, "torso"))
    # loose bandages
    p.append(part("strip_b", strip([(-26, -78), (-42, -72), (-54, -58), (-70, -56), (-84, -42)], 9, LINEN_FAR), (-26, -78), 2.8, "torso", drift=0.15, speed=2.6, phase=1.2))
    p.append(part("strip_a", strip([(-20, -66), (-34, -52), (-40, -34), (-54, -22)], 8), (-20, -66), 3.7, "torso", drift=0.14, speed=2.2))
    # broad collar
    cd = cut_d([(-40, -122, 1), (-18, -118), (4, -113), (24, -118), (42, -124, 1), (40, -112), (24, -102), (4, -96, 1), (-18, -102), (-38, -110)])
    ring = lambda dy: [(-42, -119 + dy), (-18, -112 + dy), (4, -106 + dy), (24, -112 + dy), (44, -120 + dy)]
    collar = striped(cd, 2.6, brush(ring(0.5), 4.4, LAPIS, taper=(1, 1)) + brush(ring(6), 2.0, INK, taper=(1, 1)) + brush(ring(-5), 1.8, INK, taper=(1, 1)), RIM)
    collar += "".join(circ(x, y, 1.9, NILE, sw=1.0, sh=0, hl=0) for x, y in ((-28, -114.5), (-12, -109), (4, -105), (20, -109), (33, -115)))
    p.append(part("collar", collar, (0, -116), 4, "torso"))
    # head: striped cloth, a skull, half a mask
    nd = cut_d([(-26, -102, 1), (-25, -126), (-27, -146), (-14, -166), (8, -174), (32, -168), (46, -152), (46, -130), (50, -106, 1), (36, -104, 1), (34, -124), (0, -124), (-6, -98, 1)])
    head = striped(nd, 4.0, "".join(brush([(x0, -112 + k), (x0 * 0.9 + 1, -138), (4 + x0 * 0.12, -178)], 5.4, LAPIS, taper=(1, 0.4)) for x0, k in ((-30, 0), (-18, 4), (-6, 8), (38, 4), (52, 0)))
                   + "".join(brush([(-30, y), (-14, y + 3), (-2, y)], 3.4, LAPIS, taper=(1, 1)) for y in (-104, -112)), RIM)
    head += flat(cut_d([(-7, -124), (-6, -148), (8, -160), (28, -160), (41, -148), (41, -124), (30, -102, 1), (10, -102, 1)]), INK)
    head += shape(cut_d([(8, -156), (28, -156), (38, -146), (37.5, -134, 1), (40, -127, 1), (33, -122), (32, -108, 1), (12, -107, 1), (8, -130)]), "bone", sh=2.4, sw=1.5)
    head += flat(cut_d([(18, -146, 1), (28, -142), (37, -147, 1), (37.5, -135), (31, -130), (20, -133)]), INK) + flat(cut_d([(17.5, -131, 1), (22.5, -121.5, 1), (14, -122, 1)]), INK)
    head += flat(cut_d([(8, -118.5, 1), (33, -120, 1), (32, -112), (30, -109.5, 1), (8, -109, 1)]), INK)
    head += "".join(poly_s([(x - 1.6, -119.5), (x + 1.7, -119.5), (x + 1.1, -114), (x - 1.0, -114)], "#efe4c0") for x in (14.5, 18.6, 22.7, 26.7, 30.6))
    head += "".join(poly_s([(x - 1.2, -109), (x + 1.5, -109), (x + 1.3, -112.8), (x - 1.0, -112.8)], "#d3c39a") for x in (14, 18, 22, 26, 29.6))
    head += eye(28.5, -138, 5.0, NILE, 0.22)
    md = cut_d([(14, -161, 1), (0, -158), (-9, -146), (-9, -130), (-3, -114), (5, -104, 1), (10, -103, 1), (7, -109, 1), (13, -116, 1), (8, -124, 1), (14, -132, 1), (8, -139, 1), (17, -147, 1), (12, -154, 1), (19, -161, 1)])
    head += shape(md, GOLD, sh=0.9, hl=2.2, sw=2.0)
    head += clip(md, poly_s([(-8, -124), (-1, -118), (2, -108), (4, -100), (-8, -104)], "#96680f") + brush([(12, -154), (4, -151), (0, -157)], 1.6) + brush([(8, -124), (1, -127), (-3, -121)], 1.6))
    head += brush([(-8, -143), (-1, -147.5), (8, -142.5)], 4.0, LAPIS) + flat(cut_d([(-8, -137.5, 1), (0, -141.5), (8, -135, 1), (0, -133)]), INK) + brush([(-2, -135), (-8, -131), (-8, -123)], 2.4, LAPIS)
    head += flat(cut_d([(-5, -137, 1), (0, -139.5), (6, -135.4, 1), (0, -134.6)]), NILE) + brush([(-2, -112.5), (4, -115), (9, -113)], 2.8) + brush([(0, -109), (4, -110), (7, -108.6)], 1.5)
    cobra = shape(cut_d([(12, -156, 1), (12, -165), (5, -174), (6, -184), (13, -192), (23, -194), (32, -188, 1), (23, -186), (25, -179), (22, -171), (20.5, -164), (21, -156, 1)]), GOLD, sh=1.8, sw=1.9)
    cobra += line("M31,-188 l6,1 m0,0 l3,-2 m-3,2 l2,3", 1.5, "#c9281e") + brush([(9, -178), (14, -175), (22, -177)], 1.5) + brush([(11, -171), (15, -168), (21, -170)], 1.5) + circ(21, -190, 1.9, NILE, sw=1.0, sh=0, hl=0)
    head += group(cobra, 0, 0, 0.86, about=(16, -158))
    p.append(part("head", group(head, 0, -5, 1.18, about=(8, -114)), (8, -118), 5, "torso", swing=0.035, freq=2, phase=1.0, cast=-0.1))
    beard = shape(cut_d([(10, -108, 1), (21, -108, 1), (21, -99), (25, -89, 1), (16, -89), (11, -97)]), GOLD, sh=2.0, sw=1.8) + "".join(brush([(10, y), (16, y + 3), (22, y)], 1.8) for y in (-104, -98))
    p.append(part("beard", beard, (15, -108), 4.8, "head", drift=0.07, speed=2.8))
    # flail of skulls, near arm
    for i, (dx, n, ph) in enumerate(((-9, 4, 0.0), (0, 5, 0.9), (9, 4, 1.8))):
        x, y = -52 + dx, -46
        end = y + 5 + n * 5.4
        p.append(part(f"flail{i}", chain((x, y), (x, end), n, 5.0, "brass") + skull(x, end + 6, 7.4), (x, y), 6 + i * 0.01, "arm_f", drift=0.17, speed=2.8, phase=ph))
    bar = limb((-66, -47), (-37, -47), 6, 6, GOLD, sw=1.7) + limb((-52, -47), (-50, -72), 5.5, 5.5, LAPIS, sw=1.7)
    arm = bar + wrapped((-38, -114), (-52, -88), 25, 21, LINEN, 4, 0.5) + wrapped((-52, -88), (-51, -66), 20, 19, LINEN, 4, 1.4, rim=RIM)
    arm += shape(cut_d([(-63, -84, 1), (-41, -84, 1), (-41, -68, 1), (-62, -68, 1)]), GOLD, sh=2.4, sw=1.8) + line("M-62,-76 H-41", 5.0) + line("M-61,-76 H-42", 2.6, NILE)
    arm += shape(cut_d([(-63, -66), (-52, -70), (-41, -65), (-40, -55), (-48, -49), (-60, -51)]), LINEN, sh=2.6, rim=RIM) + "".join(brush([(-59 + i * 5, -62), (-58 + i * 5, -56), (-59 + i * 5, -50)], 1.8) for i in range(4))
    arm += shape(cut_d([(-60, -102, 1), (-63, -118), (-50, -134), (-32, -134), (-22, -122), (-22, -106, 1), (-34, -110), (-46, -104)]), GOLD, sh=3.4, hl=2.2, rim=RIM)
    arm += brush([(-59, -112), (-46, -118), (-25, -112)], 2.2) + brush([(-54, -124), (-42, -128), (-28, -122)], 2.0) + brush([(-46, -133), (-49, -126), (-45, -121)], 1.6) + circ(-42, -121, 4.2, NILE, sw=1.6, sh=1.0, hl=0.8, hatch=False)
    p.append(part("arm_f", arm, (-38, -114), 7, "torso", swing=0.13, phase=0.0, cast=0.55))
    # khopesh arm
    bd = cut_d([(60, -88, 1), (62, -104), (72, -114), (88, -120), (98, -132), (97, -150), (84, -172, 1), (108, -160), (118, -138), (112, -114), (94, -100), (78, -94), (71, -84, 1)])
    blade = shape(bd, BRONZE, sh=0.8, hl=1.8, sw=2.1)
    edge = [(76, -88), (94, -97), (113, -112), (120, -138), (109, -161), (84, -173)]
    blade += clip(bd, brush([(x - 1.5, y - 1.5) for x, y in edge], 15, INK, taper=(0.7, 0.3)) + brush(edge, 13, "#dfe5e6", taper=(0.7, 0.3)) + brush([(x + 1.5, y + 1.5) for x, y in edge], 7, "#8f979d", taper=(0.7, 0.3)))
    blade += "".join(poly_s([(x - 3, y - 3), (x + 4, y), (x - 1, y + 4)], INK) for x, y in ((117, -146), (103, -106)))
    blade += glow_line("M68,-102 L72,-106 L77,-104 M84,-110 L90,-112 L92,-118 M100,-124 L103,-131 L100,-137 M102,-146 L100,-152", NILE, 2.2)
    hilt = limb((47, -46), (64, -88), 7.5, 7.5, LAPIS, sw=1.8) + limb((56, -88), (75, -84), 7, 7, GOLD, sw=1.8) + circ(46, -44, 5, GOLD, sw=1.8)
    p.append(part("weapon", group(blade + hilt, 0, 0, 1.2, -12, about=(54, -64)), (54, -64), 7.5, "arm_k", drift=0.04, speed=2.4))
    p.append(part("strip_k", strip([(46, -84), (36, -72), (40, -56), (30, -40)], 7, LINEN), (46, -84), 7.4, "arm_k", drift=0.18, speed=3.0, phase=2.0))
    arm = wrapped((38, -114), (46, -88), 24, 20, LINEN, 4, 2.0) + wrapped((46, -88), (54, -68), 20, 18, LINEN, 3, 0.8, rim=RIM)
    arm += shape(cut_d([(37, -84, 1), (57, -91, 1), (62, -75, 1), (43, -68, 1)]), GOLD, sh=2.4, sw=1.8) + line("M41,-76 L59,-83", 5.0) + line("M42,-76.4 L58,-82.6", 2.6, NILE)
    arm += shape(cut_d([(44, -69), (56, -73), (65, -66), (64, -56), (54, -52), (45, -57)]), LINEN, sh=2.6, rim=RIM) + "".join(brush([(50 + i * 5, -70 + i), (52 + i * 5, -62 + i), (50 + i * 5, -55 + i)], 1.8) for i in range(3))
    arm += shape(cut_d([(22, -106, 1), (22, -122), (34, -134), (50, -132), (60, -118), (58, -102, 1), (46, -106), (34, -110)]), GOLD, sh=3.4, hl=2.2, rim=RIM)
    arm += brush([(25, -112), (42, -118), (57, -110)], 2.2) + brush([(29, -124), (42, -128), (54, -121)], 2.0) + circ(41, -121, 4.2, NILE, sw=1.6, sh=1.0, hl=0.8, hatch=False)
    p.append(part("arm_k", arm, (38, -114), 8, "torso", swing=0.1, phase=math.pi, cast=-0.45))
    dx = -18
    for q in p[1:]:
        if q["name"] in ("arm_k", "weapon", "strip_k"):
            q["svg"], q["pivot"] = group(q["svg"], 9, 4), [q["pivot"][0] + 9, q["pivot"][1] + 4]
        q["svg"], q["pivot"][0] = group(q["svg"], dx), q["pivot"][0] + dx
    return dict(id="pharaoh", style="biped", height=200, r=32, fit=4.0625, canvas=(380, 300), sheet_zoom=1.75,
                motion={"bob": 3.0, "stride": 78}, parts=p)
