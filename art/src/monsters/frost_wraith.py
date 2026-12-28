"""Frost Wraith: a widow queen who froze at her own coronation. Icicle crown, mourning veil, ice claws."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell_d, eye, flat, glow, group, limb, limb_d, line, poly, poly_s, shape, skull, smooth_d

ICE = ("#ffffff", "#a5d3e2", "#3f7290")
SKIN = ("#eef8f8", "#9dbcc4", "#40606c")
SKIN_B = ("#8fb0ba", "#55747f", "#22363f")
GOWN = ("#86b3c4", "#38607a", "#142735")
VEIL = ("#c3e2ea", "#6b93a3", "#263f4c")
VEIL_B = ("#7fa3b0", "#3a5866", "#16262f")
CYAN = "#6ff0ff"
RIM = "#5fd8f0"


def talon(x, y, ang, length, w, curve=0.5, mat=ICE, **kw):
    """Long curved claw from (x, y); ang in degrees (0 = right, 90 = down), curve bends it over its length."""
    a = math.radians(ang)
    mid, n = [], 9
    px, py = x, y
    for i in range(n + 1):
        mid.append((px, py, a))
        px += math.cos(a) * length / n
        py += math.sin(a) * length / n
        a += curve / n
    left = [(q[0] - math.sin(q[2]) * w / 2 * (1 - i / n) ** 0.75, q[1] + math.cos(q[2]) * w / 2 * (1 - i / n) ** 0.75) for i, q in enumerate(mid)]
    right = [(q[0] + math.sin(q[2]) * w / 2 * (1 - i / n) ** 0.75, q[1] - math.cos(q[2]) * w / 2 * (1 - i / n) ** 0.75) for i, q in enumerate(mid)]
    kw.setdefault("sw", 1.5)
    kw.setdefault("sh", w * 0.22)
    kw.setdefault("hl", w * 0.16)
    return poly(left + right[::-1], mat, hatch=False, **kw)


def spike(x0, x1, y, tx, ty, mat=ICE):
    """Icicle standing on the line (x0..x1, y) with its tip at (tx, ty), split by one white facet."""
    w = x1 - x0
    kx, ky = x0 + (tx - x0) * 0.45 - w * 0.08, y + (ty - y) * 0.42
    qx, qy = x1 + (tx - x1) * 0.5 + w * 0.06, y + (ty - y) * 0.5
    mx, my = (kx + qx) / 2, (ky + qy) / 2
    out = poly([(x0, y), (kx, ky), (tx, ty), (qx, qy), (x1, y)], mat, sw=1.6, sh=w * 0.2, hl=0, hatch=False)
    return out + poly_s([(x0 + w * 0.1, y - 1), (kx + 0.5, ky), (tx, ty + 3), (mx, my), (x0 + w * 0.5, y - 1)], "#ffffff")


def fuse(ds, mat, sw=1.6, **kw):
    """Several overlapping outlines inked as one form."""
    kw.setdefault("hatch", False)
    ink = "".join(f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{2 * sw}" stroke-linejoin="round"/>' for d in ds)
    return ink + "".join(shape(d, mat, sw=0, **kw) for d in ds)


def hand(x, y, aim, spread, length, w, mat, curve):
    """Starved hand: wrist at (x, y), palm along aim (degrees), every finger ends in a talon of ice."""
    a = math.radians(aim)
    c, s = math.cos(a), math.sin(a)
    talons, fingers = "", []
    n = len(spread)
    for i, off in enumerate(spread):
        q = i - (n - 1) / 2
        bx, by = x + c * 9 - s * q * 3.1, y + s * 9 + c * q * 3.1
        r = math.radians(aim + off)
        ln = 9 - abs(q) * 1.2
        kx, ky = bx + math.cos(r) * ln, by + math.sin(r) * ln
        fingers.append(limb_d((bx, by), (kx, ky), 4.6, 4.8))
        talons += talon(kx, ky, aim + off + 10, length * (1 - 0.09 * abs(q - 0.3)), w, curve)
    palm = ell_d(x + c * 6, y + s * 6, 8, 5.8, aim)
    return talons + fuse(fingers + [palm], mat, sh=1.3, hl=0.8)


def monster():
    p = [shadow(66, 15)]
    # ---- mourning veil, two torn layers blowing behind her
    back = blob([(-2, -124), (-22, -122), (-44, -101), (-60, -70), (-78, -46), (-64, -48), (-70, -22), (-54, -37), (-52, -10),
                 (-39, -31), (-30, -14), (-24, -40), (-8, -60), (6, -90)], VEIL_B, tension=0.45, sh=4, rim=RIM)
    back += brush([(-18, -112), (-42, -80), (-60, -44)], 2.6) + brush([(-10, -104), (-28, -70), (-46, -30)], 2.6)
    p.append(part("veil_b", back, (0, -118), -2, "head", drift=0.075, speed=1.5, phase=0.6))
    front = blob([(4, -126), (-14, -121), (-29, -103), (-36, -80), (-48, -58), (-40, -60), (-43, -38), (-33, -53), (-30, -30),
                  (-22, -50), (-13, -44), (-9, -66), (-3, -88), (6, -104)], VEIL, tension=0.45, sh=3.6)
    front += brush([(-9, -112), (-24, -84), (-37, -52)], 2.4) + brush([(-2, -104), (-14, -80), (-24, -48)], 2.4)
    p.append(part("veil_f", front, (0, -118), 2.6, "head", drift=0.1, speed=2.1, phase=0.0))

    # ---- gown: long torn train, no feet
    p.append(part("train_c", blob([(-8, -50), (-26, -34), (-46, -18), (-72, -7), (-50, -8), (-56, 1), (-34, -5), (-26, 0), (-16, -14), (4, -34)],
                                  VEIL_B, tension=0.5, sh=3.2), (-4, -44), 0.4, "torso", drift=0.09, speed=1.7, phase=1.2))
    p.append(part("train_b", blob([(4, -50), (14, -30), (22, -15), (36, -3), (22, -6), (18, 2), (10, -10), (0, -6), (-6, -30)],
                                  VEIL_B, tension=0.5, sh=3), (6, -44), 0.5, "torso", drift=0.1, speed=2.0, phase=2.4))
    skirt = blob([(-9, -62), (-15, -46), (-24, -30), (-41, -13), (-60, -2), (-38, -6), (-34, 2), (-22, -8), (-13, 1), (-5, -11), (5, 0), (9, -13),
                  (19, -7), (14, -26), (14, -44), (10, -62)], GOWN, tension=0.5, sh=4.4, rim=RIM)
    skirt += brush([(-6, -56), (-12, -34), (-34, -8)], 2.8) + brush([(0, -54), (-3, -30), (-14, -5)], 2.8) + brush([(5, -52), (6, -30), (4, -8)], 2.6)
    p.append(part("skirt", skirt, (0, -56), 2, "torso", drift=0.05, speed=1.7, phase=0.4))

    # ---- far arm, raised to strike
    fore_b = hand(50, -103, -38, (-34, -10, 14, 44), 27, 6.2, SKIN_B, 0.8) + limb((31, -78), (51, -104), 7.5, 5.4, SKIN_B)
    p.append(part("fore_b", fore_b, (31, -78), -0.1, "arm_b", drift=0.1, speed=2.2, phase=1.0, cast=0.3))
    slv = blob([(8, -95), (22, -90), (36, -84), (38, -73), (31, -66), (34, -46), (25, -58), (22, -42), (15, -58), (6, -72)], VEIL_B, tension=0.5, sh=3, rim=RIM)
    slv += brush([(14, -88), (24, -74), (25, -58)], 2)
    p.append(part("arm_b", slv, (12, -86), 0, "torso", drift=0.06, speed=2.2, cast=-0.45))

    # ---- corset of bare frozen ribs over the last warm thing she owns
    body = blob([(-13, -91), (-12, -78), (-8, -66), (-11, -56), (0, -53), (13, -56), (12, -66), (20, -77), (22, -90), (10, -99), (-4, -98)],
                GOWN, tension=0.7, sh=3.6, rim=RIM)
    body += flat(smooth_d([(-5, -92), (-5, -78), (0, -66), (10, -65), (17, -76), (18.5, -90), (8, -96)]), INK)
    p.append(part("torso", body, (0, -58), 3, swing=0.035, freq=1))
    p.append(part("heart", glow(8, -80, 5.2, CYAN), (8, -80), 3.1, "torso", glow=0.55, speed=2.6))
    ribs = "".join(brush([(-6 + i * 0.6, -90 + i * 6.6), (1.5, -85.5 + i * 6.8), (6.4, -87.5 + i * 6.6)], w, c)
                   + brush([(20 - i * 1.5, -90 + i * 6.6), (14, -85.5 + i * 6.8), (9.6, -87.5 + i * 6.6)], w, c)
                   for w, c in ((5.6, INK), (3.2, SKIN[0])) for i in (0, 1, 2, 3))
    ribs += brush([(-10, -60), (0, -56), (14, -60)], 5.4) + line("M-9,-59 Q1,-54.5 12,-59", 1.4, VEIL[0])
    p.append(part("ribs", ribs, (0, -58), 3.2, "torso"))
    # her husband came to the wedding, too
    charm = line("M12,-57 L11,-44", 3.2) + line("M12,-57 L11,-44", 1.2, VEIL[0]) + skull(10.5, -33, 7.6, ("#ffffff", "#c9dfe4", "#5f7d88"))
    charm += poly([(3.4, -38), (2.4, -46.5), (6.4, -42), (10.4, -48), (14.4, -42), (18.6, -46.5), (17.6, -38)], "gold", sw=1.3, sh=0.8, hl=0.6, hatch=False)
    p.append(part("charm", charm, (12, -57), 5.95, "torso", drift=0.16, speed=2.7))

    # ---- head: a skull with the skin still on, icicle crown
    head = blob([(-9, -108), (-8, -118), (3, -125), (17, -124), (25, -115), (26, -107), (22, -103), (21, -95), (15, -89), (8, -91), (3, -99), (-6, -101)],
                SKIN, tension=0.8, sh=2.0, rim=RIM)
    head += poly_s([(3, -100), (12, -101.5), (9, -94)], INK) + brush([(0, -103), (7, -98), (10, -92)], 2)
    head += poly_s([(11.5, -98), (22, -99.2), (20.6, -94.4), (13.4, -92.8)], INK)
    head += "".join(poly_s([(x, -98.4), (x + 1.9, -98.6), (x + 1.2, -95.6)], "#ffffff") for x in (12.6, 15.0, 17.4, 19.6))
    head += poly_s([(20.4, -106), (23.6, -102.4), (19.4, -102.6)], INK)
    head += eye(9.6, -108.6, 4.0, CYAN, 0.28) + eye(20.2, -108.8, 2.3, CYAN, 0.1)
    head += brush([(7, -104.5), (6.6, -100), (7.6, -95)], 1.3, CYAN)      # frozen tears
    head += blob([(-13, -92), (-12, -112), (-4, -124), (10, -125), (25, -119), (27, -113), (16, -115.5), (4, -114), (-1, -106), (-4, -94), (-9, -84)],
                 VEIL, tension=0.7, sh=2.8)
    head += brush([(-7, -92), (-6, -108), (4, -119)], 1.8)
    # crown
    crown = spike(-20, -8, -118, -36, -139) + spike(20, 33, -117, 48, -139) + spike(-12, -2, -121, -17, -149) + spike(18, 27, -121, 29, -150)
    crown += spike(-4, 7, -122, -1, -158) + spike(11, 20, -122, 16, -160) + spike(3, 14, -121, 8, -172)
    crown += blob([(-19, -121), (-2, -127), (14, -127.5), (31, -121.5), (30, -114.5), (14, -119.5), (-2, -118.5), (-17, -113)], "gunmetal", tension=0.7, sh=1.8)
    crown += circ(8, -122.6, 3.3, "crimson", sw=1.2) + "".join(circ(x, y, 1.6, ICE, sw=0.9, sh=0.4, hl=0.4) for x, y in ((-9, -119.5), (0, -122.4), (17, -122.8), (24.5, -120)))
    p.append(part("head", head + crown, (4, -94), 5, "torso", swing=0.06, freq=1, phase=1))

    # ---- near arm: long, starved, claws first
    fore = hand(29, -60, 8, (-40, -12, 14, 44), 33, 7.4, SKIN, 0.75)
    fore += limb((-12, -60), (30, -60), 8.6, 6.2, SKIN, rim=RIM) + brush([(4, -60.5), (14, -59), (24, -60)], 1.3)
    p.append(part("fore_f", fore, (-8, -60), 5.9, "arm_f", drift=0.1, speed=2.4, cast=-0.35))
    arm = blob([(-20, -91), (-9, -96), (-2, -86), (-4, -72), (-2, -60), (6, -52), (3, -45), (5, -27), (-3, -37), (-6, -22), (-12, -38), (-20, -30), (-21, -46), (-29, -52), (-24, -68)],
               VEIL, tension=0.5, sh=3.8)
    arm += brush([(-9, -88), (-12, -66), (-8, -38)], 2.2) + brush([(-16, -86), (-19, -64), (-17, -46)], 2.0)
    arm += spike(-28, -17, -84, -42, -104) + spike(-21, -10, -88, -25, -115) + blob([(-29, -80), (-24, -92), (-12, -97), (-1, -92), (0, -84), (-9, -78), (-19, -75)], "gunmetal", sh=2.2)
    arm += brush([(-24, -84), (-14, -89), (-4, -87)], 1.4, "#8694a3")
    p.append(part("arm_f", arm, (-8, -87), 6, "torso", drift=0.06, speed=2.4, phase=0.8, cast=-0.42))

    # ---- hail that circles the queen
    for i, (x, y, k, rx, ry, ph, z) in enumerate(((-58, -104, 1.0, 14, 9, 0.0, 7), (80, -22, 0.8, 12, 8, 2.1, 7), (56, -146, 0.75, 9, 7, 4.2, -3))):
        d = [(x + a * k, y + b * k) for a, b in ((-5, 3), (-3, -8), (3, -13), (6, -1), (1, 9))]
        p.append(part(f"shard{i}", poly(d, ICE, sw=1.5, sh=1.4, hl=1.2, hatch=False), (x, y), z, orbit=(rx, ry), speed=1.3, phase=ph))
    for q in p[1:]:                                    # she never touches the ground
        q["svg"] = group(q["svg"], 0, -9)
        q["pivot"][1] -= 9
    return dict(id="frost_wraith", style="float", height=177, r=26, fit=4.23, motion={"hover": 4.5, "hover_speed": 2.0, "stride": 70},
                canvas=(420, 330), parts=p)
