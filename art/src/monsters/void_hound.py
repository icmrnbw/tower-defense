"""Rift Stalker: the thing that comes through first. Bones, blades and something violet looking out of the cracks."""
import math

from build_monsters import part, shadow
from ink import INK, _sample, blob, brush, circ, ell_d, eye, flat, glow, group, limb, line, poly, poly_d, poly_s, shape, smooth_d

DARK = ("#9a82c8", "#43306a", "#1a0f2e")
DARK_B = ("#5d4c80", "#291d42", "#100919")
BONE = ("#f4ecff", "#ab9cc4", "#4c3e66")
BONE_B = ("#8f80a8", "#5a4c70", "#251c36")
VIO = "#c050ff"
HOT = "#f3d0ff"
RIM = "#b65cff"


def tendril(pts, w0, w1, mat, barbs=(), **kw):
    """Tapered tentacle along pts; barbs = [(position 0..1, side, length)] are torn wisps of smoke."""
    fine = _sample(pts, 1.0, 7)
    n = len(fine) - 1
    left, right = [], []
    marks = {round(t * n): (side, ln) for t, side, ln in barbs}
    for i, (x, y) in enumerate(fine):
        a, b = fine[max(0, i - 1)], fine[min(n, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        w = (w0 + (w1 - w0) * (i / n) ** 0.8) / 2
        for side, out in ((1, left), (-1, right)):
            q = w
            px, py = x - ty * side * q, y + tx * side * q
            if i in marks and marks[i][0] == side:
                ln = marks[i][1]
                out.append((px, py))
                out.append((px - ty * side * ln * 0.55 + tx * ln, py + tx * side * ln * 0.55 + ty * ln))
                continue
            out.append((px, py))
    kw.setdefault("sh", min(3.2, w0 * 0.2))
    kw.setdefault("hl", 1.1)
    return shape(poly_d(left + right[::-1]), mat, **kw)


def crack(pts, w=2.6):
    """Light leaking out of a split in the dark."""
    return (brush(pts, w * 2.0, INK, tension=0.2, taper=(0.3, 0.1)) + brush(pts, w * 1.15, VIO, tension=0.2, taper=(0.3, 0.1))
            + brush(pts, w * 0.42, "#ffffff", tension=0.2, taper=(0.3, 0.1)))


def paw(x, y, mat, s=1.0):
    out = blob([(x - 9 * s, y - 1), (x - 8 * s, y - 10 * s), (x + 1 * s, y - 13 * s), (x + 10 * s, y - 8 * s), (x + 12 * s, y - 1)], mat, tension=0.8, sh=2.4)
    for k in (2, 1, 0):
        cx = x + (-2 + k * 6) * s
        out += poly([(cx - 3 * s, y - 6 * s), (cx + 3.4 * s, y - 7.4 * s), (cx + 10 * s, y + 1.5), (cx + 2 * s, y - 0.5)], BONE if mat is DARK else BONE_B, sw=1.5, sh=1, hl=0.9, hatch=False)
    return out


def front_leg(x, near):
    m = DARK if near else DARK_B
    b = BONE if near else BONE_B
    up = blob([(x - 9, -94), (x + 5, -97), (x + 13, -82), (x + 6, -62), (x - 2, -44), (x - 14, -44), (x - 16, -60), (x - 15, -80)], m, tension=0.8, rim=RIM if near else None, sh=3.0)
    lo = limb((x - 9, -49), (x + 1, -22), 11, 8, b, sh=2) + limb((x + 1, -24), (x - 1, -6), 9, 9, m, sh=2) + paw(x, 0, m)
    lo += poly([(x - 13, -54), (x - 29, -62), (x - 12, -43)], b, sw=1.7, sh=1.2, hatch=False)          # elbow blade
    if near:
        up += crack([(x + 3, -90), (x - 3, -78), (x + 1, -70), (x - 8, -56)])
        lo += line(f"M{x - 5},-42 L{x - 1},-30", 1.3, "#ffffff")
    return up, lo, (x - 9, -49)


def hind_leg(x, near):
    m = DARK if near else DARK_B
    b = BONE if near else BONE_B
    k = (x + 13, -46)
    up = blob([(x - 14, -84), (x + 4, -90), (x + 17, -74), (x + 21, -50), (x + 12, -39), (x + 2, -46), (x - 12, -62)], m, tension=0.9, sh=3.6, rim=RIM if near else None)
    lo = limb(k, (x - 13, -25), 12, 7.5, b, sh=2) + limb((x - 13, -26), (x - 5, -6), 9, 8, m, sh=2) + paw(x - 3, 0, m, 0.95)
    lo += poly([(x - 10, -30), (x - 27, -36), (x - 14, -19)], b, sw=1.7, sh=1.2, hatch=False)
    if near:
        up += crack([(x - 6, -80), (x + 4, -70), (x + 2, -60), (x + 13, -50)])
    return up, lo, k


def monster():
    p = [shadow(118, 20)]
    # ---- three tails of smoke
    tails = (([(-46, -76), (-74, -92), (-94, -84), (-112, -98), (-134, -94), (-140, -108)], 17, 0.0, 0.10, -0.6, DARK, ((0.35, 1, 11), (0.6, -1, 10), (0.8, 1, 8))),
             ([(-46, -72), (-72, -72), (-90, -58), (-112, -62), (-126, -48), (-120, -38)], 15, 1.7, 0.12, -0.7, DARK, ((0.4, -1, 10), (0.65, 1, 9))),
             ([(-44, -78), (-62, -104), (-84, -112), (-90, -130), (-108, -136)], 14, 3.3, 0.13, -0.5, DARK_B, ((0.45, -1, 10), (0.7, 1, 8))))
    for i, (pts, w, ph, amp, z, mat, barbs) in enumerate(tails):
        t = tendril(pts, w, 1.5, mat, barbs, rim=RIM)
        if mat is DARK:
            t += brush([(q[0], q[1] - 0.5) for q in pts[1:-1]], 2.2, VIO, taper=(0.2, 0.1))
        p.append(part(f"tail{i}", t, (-44, -76), z, "torso", drift=amp, speed=2.3 + 0.3 * i, phase=ph))

    # ---- far legs
    for name, fn, x, ph, z in (("fb", front_leg, 53, math.pi, 0.2), ("hb", hind_leg, -28, 0.0, 0.0)):
        up, lo, k = fn(x, False)
        p.append(part("thigh_" + name, up, (x, -78), z, "torso", swing=0.46, phase=ph))
        p.append(part("shin_" + name, lo, k, z + 0.1, "thigh_" + name, knee=0.65, phase=ph))

    # ---- body: ribs around a furnace of nothing, a spine and very little else
    blades = "".join(tendril([(x, y), (x - lean * 0.35, y - h * 0.55), (x - lean, y - h)], w, 0.6, BONE, sh=w * 0.22, hl=1.4, hatch=False, sw=1.8)
                     for x, y, h, w, lean in ((-46, -84, 20, 11, 17), (-30, -85, 31, 14, 22), (-11, -90, 41, 16, 27), (12, -97, 46, 17, 28))) + tendril([(35, -99), (34, -118), (24, -130)], 15, 0.6, BONE, sh=3, hl=1.4, hatch=False, sw=1.8)
    p.append(part("blades", blades, (0, -84), 2.8, "torso"))
    hull = [(-60, -76), (-50, -90), (-28, -88), (-6, -95), (22, -104), (46, -101), (60, -86), (56, -66), (38, -50), (12, -47), (-6, -58), (-20, -71), (-38, -66), (-54, -66)]
    body = blob(hull, DARK, tension=0.9, sh=3.8, rim=RIM, rim_w=1.5)
    cage = smooth_d([(-15, -83), (4, -91), (28, -92), (40, -76), (32, -56), (12, -53), (-4, -63)])
    body += flat(cage, INK)
    p.append(part("torso", body, (0, -78), 3, swing=0.03, freq=2, phase=0.6))
    p.append(part("rift", flat(smooth_d([(-9, -80), (6, -87), (24, -87), (32, -74), (25, -61), (12, -58), (0, -66)]), VIO)
                  + flat(smooth_d([(0, -76), (12, -82), (23, -77), (20, -66), (8, -64)]), HOT), (12, -72), 3.05, "torso", glow=0.45, speed=2.8))
    ribs = "".join(brush([(x + 1, -95 + i * 1.6), (x + 6.5, -76), (x - 2, -53 - i * 3)], w, c, taper=(0.7, 0.1)) for w, c in ((8.4, INK), (5, BONE[1])) for i, x in enumerate((26, 14.5, 3, -8.5)))
    ribs += "".join(brush([(x + 0.4, -92 + i * 1.6), (x + 5.2, -77), (x - 0.6, -60 - i * 2)], 1.6, BONE[0], taper=(0.7, 0.1)) for i, x in enumerate((26, 14.5, 3, -8.5)))
    ribs += "".join(circ(x, y, 4.0, BONE, sw=1.5, sh=1.2, hl=0.8) for x, y in ((-38, -80), (-28, -79), (-18, -80.5)))
    p.append(part("ribs", ribs + crack([(40, -98), (46, -90), (43, -82), (51, -74)]), (0, -78), 3.1, "torso"))

    # ---- mane of smoke
    for i, (pts, ph) in enumerate((([(58, -100), (40, -116), (22, -118), (6, -130)], 0.4), ([(62, -104), (48, -128), (30, -136), (22, -150)], 1.6), ([(54, -92), (36, -100), (20, -98), (4, -106)], 2.6))):
        p.append(part(f"mane{i}", tendril(pts, 15 - i, 1.2, DARK if i != 1 else DARK_B, ((0.55, 1, 8),), rim=RIM), pts[0], 3.6 - i * 0.05, "neck", drift=0.14, speed=2.8, phase=ph))
    neck = blob([(30, -100), (48, -106), (72, -104), (84, -88), (74, -74), (54, -66), (40, -70), (32, -84)], DARK, sh=3.6, rim=RIM) + crack([(50, -101), (57, -92), (54, -85), (64, -77)])
    p.append(part("neck", neck, (40, -84), 3.7, "torso", swing=0.05, freq=2, phase=1.0, cast=-0.3))

    # ---- head: a dog skull with three eyes a side
    jaw = blob([(70, -86), (74, -76), (90, -66), (110, -61), (122, -66), (112, -71), (94, -76), (82, -86)], BONE, tension=0.7, sh=2.6, rim=RIM)
    jaw += "".join(poly([(x, y), (x + 5.6, y + 1.2), (x + 3.6, y - h)], BONE, sw=1.4, sh=0.6, hl=0.8, hatch=False) for x, y, h in ((88, -76, 8), (96, -73, 9), (104, -71, 9), (112, -69.5, 13)))
    p.append(part("jaw", jaw, (76, -86), 4.8, "head", drift=0.09, speed=3.0, base=0.06, cast=0.55))
    p.append(part("maw", flat(smooth_d([(78, -94), (100, -92), (120, -84), (112, -73), (92, -76), (78, -82)]), "#16071f") + glow(90, -84, 6, VIO, HOT, halo=1.8), (84, -86), 4.7, "head"))
    ears = tendril([(70, -110), (58, -124), (38, -132)], 13, 0.8, BONE_B, sh=2) + tendril([(76, -112), (68, -132), (52, -148)], 14, 0.8, BONE, sh=2.4)
    head = ears + blob([(58, -98), (62, -112), (76, -119), (90, -115), (102, -106), (118, -101), (129, -93), (126, -84), (114, -85), (100, -88), (88, -86), (78, -82), (66, -86)], BONE, tension=0.8, sh=2.8, rim=RIM)
    head += poly_s([(119, -96.5), (126, -92.5), (119.5, -91.5)], INK) + brush([(66, -92), (74, -95), (80, -90)], 2)
    head += "".join(poly([(x, y), (x + 6, y + 0.8), (x + 2.6, y + h)], BONE, sw=1.4, sh=0.6, hl=0.8, hatch=False) for x, y, h in ((91, -87.5, 9), (99, -87.5, 10), (107, -86.5, 9), (116, -85.5, 15)))
    head += flat(smooth_d([(68, -104), (76, -112), (90, -109), (104, -99), (100, -94), (84, -96), (72, -96)]), INK)
    head += eye(76.6, -103.6, 4.7, VIO, 0.35) + eye(88.8, -101.4, 3.8, VIO, 0.35) + eye(98.6, -97.4, 2.8, VIO, 0.35)
    head += blob([(64, -108), (74, -118), (92, -114), (106, -102), (94, -107), (78, -110)], BONE, tension=0.6, sw=1.6, sh=0, hl=1.2, hatch=False)
    head += "".join(flat(ell_d(x, y, 2.5, 1.5, 32), VIO) + flat(ell_d(x + 0.3, y, 1.1, 0.7, 32), "#ffffff") for x, y in ((82, -114), (92, -110.2), (101, -104.6)))
    p.append(part("head", head, (66, -96), 5, "neck", swing=0.05, freq=2, phase=1.8, cast=-0.25))

    # ---- near legs
    for name, fn, x, ph, z in (("hf", hind_leg, -46, math.pi, 5.2), ("ff", front_leg, 40, 0.0, 5.5)):
        up, lo, k = fn(x, True)
        p.append(part("thigh_" + name, up, (x, -78), z, "torso", swing=0.46, phase=ph))
        p.append(part("shin_" + name, lo, k, z - 0.1, "thigh_" + name, knee=0.65, phase=ph))
    for q in p:                                        # head carried low, on the scent
        if q["name"] in ("head", "jaw", "maw"):
            q["svg"], q["pivot"] = group(q["svg"], 7, 9, 1.06, 5, (66, -96)), [q["pivot"][0] + 7, q["pivot"][1] + 9]
        elif q["name"].startswith("mane"):
            q["svg"], q["pivot"] = group(q["svg"], 6, 4), [q["pivot"][0] + 6, q["pivot"][1] + 4]
    return dict(id="void_hound", style="quad", height=138, r=28, fit=3.43, motion={"bob": 3.0, "pitch": 0.03, "stride": 92},
                canvas=(420, 260), sheet_zoom=2.35, parts=p)
