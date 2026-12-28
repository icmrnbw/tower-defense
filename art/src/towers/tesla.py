"""Tesla Coil: an electric chair whose condemned is a copper coil with a charged sphere for a head.

1 scaffold chair, 2 riveted iron chair, 3 black throne, 4a/5a Storm Conductor (coil-wound arms that direct
the storm, spheres in orbit), 4b/5b Overload (armoured capacitor reactor that is about to burst).
The orbiting spheres are drawn on their pivot, where they sit together as the core lamp in the rest pose.
"""
import math
import random

from build_towers import layer
from ink import (INK, blob, circ, ell, ell_d, flat, glow, group, hazard, limb, line, poly, poly_s, rect,
                 rivets, shape, skull, tones, tube)

VOLT = "#7a9cff"
HOT = "#e6eeff"
ORB = ("#eef4ff", VOLT, "#3a2fa8")
GLASS = ("#dcfff2", "#5b9c8f", "#1d4744")
CABLE = ("#7d7788", "#35313d", "#17141c")


# ------------------------------------------------------------------ pieces

def turn(x, y, r, h, mat="copper", sag=0.30, **kw):
    """One copper winding seen from the front: a sagging bar with round ends."""
    c, q = 2 * r * sag, h / 2
    d = (f"M{x - r},{y - q} Q{x},{y - q + c} {x + r},{y - q} A{q},{q} 0 0 1 {x + r},{y + q} "
         f"Q{x},{y + q + c} {x - r},{y + q} A{q},{q} 0 0 1 {x - r},{y - q} Z")
    kw.setdefault("sw", 1.2)
    kw.setdefault("sh", h * 0.22)
    kw.setdefault("hl", h * 0.24)
    light = tones(mat)[0]
    return shape(d, mat, hatch=False, **kw) + line(f"M{x - r * 0.62},{y - q * 0.2 + c * 0.32} L{x - r * 0.3},{y - q * 0.2 + c * 0.45}", h * 0.24, light)


def coil(x, y0, y1, r0, r1, n, mat="copper", h=None):
    """Stack of windings from the bottom (y0) to the top (y1)."""
    h = h or (y0 - y1) / n * 0.86
    out = poly_s([(x - r0 * 0.8, y0 + r0 * 0.25), (x + r0 * 0.8, y0 + r0 * 0.25), (x + r1 * 0.8, y1), (x - r1 * 0.8, y1)], INK)
    for i in range(n):
        t = i / max(1, n - 1)
        r = r0 + (r1 - r0) * t
        out += turn(x, y0 + (y1 - y0) * t, r, h, mat)
        out += poly_s([(x + r * 0.45, y0 + (y1 - y0) * t - h * 0.1 + r * 0.24), (x + r + h * 0.3, y0 + (y1 - y0) * t - h * 0.3),
                       (x + r + h * 0.3, y0 + (y1 - y0) * t + h * 0.6), (x + r * 0.55, y0 + (y1 - y0) * t + h * 0.55 + r * 0.24)], INK) if h > 2.4 else ""
    return out


def bolt_d(x0, y0, x1, y1, amp, n=5, seed=1):
    rnd = random.Random(seed)
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts = [(x0, y0)]
    for i in range(1, n):
        t, k = i / n, amp * (1 if i % 2 else -1) * rnd.uniform(0.55, 1.1)
        pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
    pts.append((x1, y1))
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def arc(x0, y0, x1, y1, amp=2.6, n=5, seed=1, w=1.3):
    d = bolt_d(x0, y0, x1, y1, amp, n, seed)
    return line(d, w * 3.4, VOLT, opacity=0.25) + line(d, w * 1.5, VOLT) + line(d, w * 0.6, "#ffffff")


def orb(x, y, r, halo=1.5, seed=3):
    """The charged sphere: inked ball, hard halo steps, white heart and a crackle inside."""
    s = f'<circle cx="{x}" cy="{y}" r="{r * halo:.2f}" fill="{VOLT}" opacity="0.18"/>'
    s += f'<circle cx="{x}" cy="{y}" r="{r * (1 + halo) / 2:.2f}" fill="{VOLT}" opacity="0.30"/>'
    s += circ(x, y, r, ORB, sw=max(1.0, r * 0.15), sh=r * 0.17, hl=r * 0.12, hatch=False)
    s += flat(ell_d(x - r * 0.18, y - r * 0.2, r * 0.55, r * 0.5), "#b9caff") + flat(ell_d(x - r * 0.24, y - r * 0.27, r * 0.34, r * 0.3), "#ffffff")
    if r > 5:
        s += line(bolt_d(x + r * 0.05, y - r * 0.1, x + r * 0.55, y + r * 0.62, r * 0.13, 4, seed), r * 0.1, HOT)
        s += line(bolt_d(x - r * 0.3, y + r * 0.1, x - r * 0.45, y + r * 0.72, r * 0.12, 3, seed + 1), r * 0.09, HOT)
    return s


def insulator(x, y, s=1.0, n=3, lamp=True, mat=GLASS):
    """Glass discs on a pin, standing on (x, y)."""
    out = line(f"M{x},{y} V{y - (n * 3.2 + 2) * s}", 3.4 * s)
    for i in range(n):
        out += ell(x, y - (1.6 + i * 3.2) * s, (5.0 - i * 0.7) * s, 2.2 * s, mat, sw=1.1 * s, sh=0.7 * s, hl=0.7 * s, hatch=False)
    return out + (glow(x, y - (n * 3.2 + 2.2) * s, 1.7 * s, VOLT, "#ffffff", 2.2) if lamp else "")


def hand(x, y, s=1.0, flip=1):
    """Skeleton hand still strapped to the arm rest, fingers hanging over the front."""
    out = limb((x - 1.0 * flip, y - 7 * s), (x, y - 1.5 * s), 2.6 * s, 2.4 * s, "bone", sw=0.9, hatch=False)
    for i, (dx, L) in enumerate(((-2.6, 3.8), (-0.9, 5.4), (0.9, 5.0), (2.6, 3.4))):
        out += limb((x + dx * 0.6 * s, y), (x + dx * 1.15 * s, y + L * s), 1.7 * s, 1.1 * s, "bone", sw=0.8, sh=0.35, hl=0.3, hatch=False)
    return out + ell(x, y - 0.4 * s, 2.8 * s, 2.1 * s, "bone", sw=0.8, sh=0.6, hatch=False)


def strap(x, y, w, h, mat="leather"):
    return (rect(x - w / 2, y - h / 2, w, h, mat, r=0.8, sw=1.0, sh=0.8, hl=0.5, hatch=False)
            + rect(x - w * 0.18, y - h / 2 - 0.5, w * 0.36, h + 1, "brass", r=0.5, sw=0.7, sh=0.5, hl=0.5, hatch=False)
            + rect(x - w * 0.07, y - h * 0.22, w * 0.14, h * 0.44, INK, sw=0, sh=0, hl=0, hatch=False))


def cap(x, y, r, mat, trim="brass", spikes=0):
    """Death-row skull cap: sits on the sphere like a helmet, with an electrode on top."""
    s = ""
    for i in range(spikes):
        a = math.radians(-90 + (i - (spikes - 1) / 2) * (120 / max(1, spikes - 1)))
        if abs(math.cos(a)) < 0.05:
            continue
        bx, by = x + r * 0.85 * math.cos(a), y + r * 0.85 * math.sin(a)
        s += poly([(bx - 2 * math.sin(a), by + 2 * math.cos(a)), (x + r * 1.75 * math.cos(a), y + r * 1.75 * math.sin(a)),
                   (bx + 2 * math.sin(a), by - 2 * math.cos(a))], trim, sw=1.1, sh=0.7, hl=0.6, hatch=False)
    d = (f"M{x - r},{y} A{r},{r} 0 0 1 {x + r},{y} Q{x},{y + r * 0.42} {x - r},{y} Z")
    s += shape(d, mat, sw=1.4, sh=r * 0.2, hl=r * 0.14, hatch=r > 7)
    s += line(f"M{x - r * 0.98},{y + 0.1} Q{x},{y + r * 0.46} {x + r * 0.98},{y + 0.1}", 3.4) + line(
        f"M{x - r * 0.96},{y - 0.2} Q{x},{y + r * 0.40} {x + r * 0.94},{y - 0.2}", 1.6, tones(trim)[1])
    s += rect(x - r * 0.26, y - r * 1.42, r * 0.52, r * 0.52, trim, r=0.8, sw=1.1, sh=0.8, hl=0.6, hatch=False)
    return s


# ------------------------------------------------------------------ levels 1 to 3: the chair

def dais(level):
    """The scaffold the chair is bolted to."""
    if level == 1:
        s = poly([(-25, 0), (25, 0), (29, 10), (-29, 10)], "wood", sh=1.0, hatch=False)
        s += line("M-15,0.5 L-17.5,10 M-5,0.5 L-6,10 M6,0.5 L7,10 M16,0.5 L18.5,10", 1.0)
        for x, w, dy in ((-29.5, 13, 0), (-15.5, 10, 1.4), (-4.5, 11, 0.2), (7.5, 9.5, 1.8), (18, 11.5, 0.3)):
            s += rect(x, 9.6, w - 1, 7 + dy, "wood", sw=1.3, sh=1.0, hl=0.9, hatch=False)
        return s + rivets([(-26, 13), (-22.5, 13), (12, 13.6), (25, 13)], 0.9, "iron")
    if level == 2:
        s = blob([(-31, 9), (-26, -1), (26, -1), (31, 9), (24, 16.5), (0, 20), (-24, 16.5)], "gunmetal", tension=0.3, sh=1.6)
        s += blob([(-28, 4.5), (-23, -4), (23, -4), (28, 4.5), (20, 10), (0, 12.5), (-20, 10)], "iron", tension=0.3, sh=1.0, hatch=False)
        for x in (-20, 0, 20):
            s += rect(x - 5, 13 - abs(x) * 0.17, 10, 6.4, "rust", sw=1.2, sh=1.0, hl=0.9, hatch=False)
            s += rivets([(x - 2.8, 16 - abs(x) * 0.17), (x + 2.8, 16 - abs(x) * 0.17)], 0.9)
        return s
    s = blob([(-35, 9), (-29, -3), (29, -3), (35, 9), (27, 18), (0, 22.5), (-27, 18)], "obsidian", tension=0.3, sh=1.6)
    s += blob([(-32, 3.5), (-26, -6), (26, -6), (32, 3.5), (23, 10.5), (0, 13.5), (-23, 10.5)], "gunmetal", tension=0.3, sh=1.1, hatch=False)
    s += line("M-32,8.6 L-24,15 L0,18.8 L24,15 L32,8.6", 3.6) + line("M-32,8.3 L-24,14.7 L0,18.5 L24,14.7 L32,8.3", 1.8, tones("gold")[1])
    return s + line("M-32,7.9 L-24,14.2 L0,18.0", 0.6, tones("gold")[0])


def chair(level):
    """Static chair, drawn from the front and a little from above. The coil sits on the seat."""
    s = dais(level)
    if level == 1:
        s += limb((-14, 2), (-16.5, -36), 5.0, 4.2, "wood", sh=0.9) + limb((14, 2), (15, -31), 5.0, 4.2, "wood", sh=0.9)
        s += poly([(-19, -31), (18, -28.5), (17.5, -21), (-18.5, -23)], "wood", sh=1.0) + line("M-14,-28.2 L-9,-27.6 M10,-23.6 L15,-23.4", 0.8)
        s += poly([(-16, -17.5), (16, -18.5), (16, -11), (-16, -10)], "wood", sh=1.0, hatch=False)
        s += rivets([(-15.8, -27), (15, -25)], 1.0, "iron")
        s += poly_s([(-14, 3), (14, 3), (15, 9), (-15, 9)], INK)
        s += limb((-15, 3), (-16, 8), 5.6, 5.4, "wood", sh=0.8, hatch=False) + limb((15, 3), (16, 8), 5.6, 5.4, "wood", sh=0.8, hatch=False)
        s += poly([(-14, -7), (14, -7), (17.5, -0.5), (-17.5, -0.5)], "wood", sh=0.6, hatch=False) + rect(-18, -0.8, 36, 5.4, "wood", sh=1.0, hatch=False)
        s += line("M-12,1.6 H-3 M5,2 H12", 0.8)
        for f in (-1, 1):
            s += limb((17.5 * f, -1), (18.5 * f, -9), 4, 3.8, "wood", sh=0.8, hatch=False)
            s += limb((15 * f, -14.5), (20.5 * f, -10), 5.6, 6.6, "wood", hatch=False, sh=0.9)
        s += hand(-21.5, -8, 1.15) + strap(-17.6, -12.6, 7.4, 3.0) + strap(17.8, -12.4, 7.4, 3.0)
        return s + line("M21.4,-11.4 Q26,-6 23.4,-1", 2.8) + line("M21.4,-11.4 Q26,-6 23.4,-1", 1.3, tones("leather")[1])
    if level == 2:
        s += limb((-16, 0), (-18.5, -39), 5.6, 4.8, "iron", sh=1.0) + limb((16, 0), (18.5, -39), 5.6, 4.8, "iron", sh=1.0)
        s += blob([(-18, -36), (-10, -43), (10, -43), (18, -36), (16, -12), (-16, -12)], "rust", tension=0.25, sh=1.5)
        s += rivets([(-15, -33), (-14.6, -25), (15, -33), (14.6, -25), (-8, -40.4), (8, -40.4)], 1.0)
        s += circ(-18.6, -41, 3.4, "brass", sh=0.8, sw=1.3, hatch=False) + circ(18.6, -41, 3.4, "brass", sh=0.8, sw=1.3, hatch=False)
        s += poly_s([(-16, 3), (16, 3), (17, 9), (-17, 9)], INK)
        for f in (-1, 1):
            s += limb((17 * f, 3), (18 * f, 8.6), 6.2, 7, "iron", sh=0.9, hatch=False)
        s += poly([(-15, -8), (15, -8), (19, -0.5), (-19, -0.5)], "iron", sh=0.6, hatch=False) + rect(-20, -0.8, 40, 7, "rust", r=1, sh=1.1, hatch=False)
        s += rivets([(-16.5, 2.8), (-10.5, 2.8), (10.5, 2.8), (16.5, 2.8)], 1.1) + skull(0, 3.4, 5.6)
        for f in (-1, 1):
            s += limb((20 * f, 0), (21.5 * f, -10), 4.6, 4.6, "iron", sh=0.9, hatch=False)
            s += limb((17 * f, -16), (23.5 * f, -10), 6.2, 7.6, "rust", hatch=False, sh=1.1)
        return s + insulator(-25, -12.5, 1.05) + insulator(25, -12.5, 1.05) + strap(-18.4, -14.4, 8, 3.4) + strap(18.4, -14.4, 8, 3.4)
    # 3: black throne with gold horns
    for f in (-1, 1):
        s += poly([(15 * f, -44), (27 * f, -62), (24.5 * f, -40)], "gold", sw=1.5, sh=1.0)
        s += limb((18 * f, -2), (21.5 * f, -42), 6.6, 6.0, "gunmetal", sh=1.1)
        s += rect(21.5 * f - 4.2, -46, 8.4, 4.4, "gold", r=1, sw=1.3, sh=0.9, hatch=False)
    s += blob([(-19, -40), (-12, -50), (0, -55), (12, -50), (19, -40), (17, -12), (-17, -12)], "crimson", tension=0.2, sh=1.8)
    s += line("M-17.4,-14 L-19.2,-39.6 L-12,-49.4 L0,-54.4 L12,-49.4 L19.2,-39.6 L17.4,-14", 3.8) + line("M-17.4,-14 L-19.2,-39.6 L-12,-49.4 L0,-54.4 L12,-49.4 L19.2,-39.6 L17.4,-14", 1.9, tones("gold")[1])
    s += line("M-17.6,-14 L-19.6,-39.8 L-12.4,-49.8 L0,-54.9", 0.7, tones("gold")[0])
    s += rivets([(-15.4, -36), (-14.8, -28), (-14.2, -20), (15.4, -36), (14.8, -28), (14.2, -20)], 1.0, "gold")
    s += poly_s([(-18, 3), (18, 3), (19, 10), (-19, 10)], INK)
    for f in (-1, 1):
        s += limb((19 * f, 3), (20 * f, 9), 7.2, 8.4, "gunmetal", sh=1.0, hatch=False)
        s += "".join(poly([(20 * f + k * 2.8 - 1.4, 9), (20 * f + k * 3.6, 15), (20 * f + k * 2.8 + 1.4, 9)], "bone", sw=0.9, sh=0.4, hl=0.4, hatch=False) for k in (-1, 0, 1))
    s += poly([(-16, -9), (16, -9), (21, -0.5), (-21, -0.5)], "gunmetal", sh=0.6, hatch=False)
    s += rect(-22, -0.8, 44, 8, "gunmetal", r=1, sh=1.2, hatch=False) + line("M-20.5,1.2 H20.5", 1.3, tones("gold")[1])
    s += poly([(-9.5, -2), (9.5, -2), (8, 9), (0, 14), (-8, 9)], "gold", sh=1.2, hatch=False) + skull(0, 4, 6.4)
    s += glow(-2.3, 3.7, 1.3, VOLT, "#ffffff", 1.8) + glow(2.3, 3.7, 1.3, VOLT, "#ffffff", 1.8)
    for f in (-1, 1):
        s += limb((22 * f, 0), (24 * f, -11), 5.2, 5.4, "gunmetal", sh=1.0, hatch=False)
        s += limb((19 * f, -18), (26.5 * f, -11), 7.0, 9.0, "gunmetal", hatch=False, sh=1.2)
    s += insulator(-28.5, -13.5, 1.2, 4) + insulator(28.5, -13.5, 1.2, 4)
    return s + strap(-20.6, -16.2, 9, 3.8, "blood") + strap(20.6, -16.2, 9, 3.8, "blood")


def cables(level):
    if level == 1:
        return tube("M14,-29 Q31,-34 28,-12 Q26,2 31,9", 2.2, CABLE, sw=1.1)
    if level == 2:
        return tube("M16,-37 Q35,-41 32,-15 Q29,3 34,10", 2.8, CABLE, sw=1.2)
    return tube("M20,-41 Q40,-44 37,-17 Q33,2 38,11", 3.2, CABLE, sw=1.3)


def torus(x, y, rx, ry, mat, w=3.0, front=True):
    """Metal ring round the coil. front=False gives the far half, which goes behind the coil."""
    a, b = (1, 0) if front else (0, 1)
    d = f"M{x - rx},{y} A{rx},{ry} 0 0 {b} {x + rx},{y}"
    light, mid, deep = tones(mat)
    if not front:
        return line(d, w + 2.4) + line(d, w, deep)
    return (line(d, w + 2.6) + line(d, w, mid) + f'<g transform="translate(-0.4,-{w * 0.24:.2f})">' + line(d, w * 0.3, light) + "</g>"
            + line(f"M{x + rx * 0.35},{y + ry * 0.95} A{rx},{ry} 0 0 0 {x + rx},{y}", w * 0.5, deep))


def seat(level):
    cfg = {1: dict(y0=-4.5, y1=-21, r0=8.6, r1=6.4, n=5, sy=-30, r=7.4, cap="rust", trim="iron", spikes=0),
           2: dict(y0=-4.5, y1=-27, r0=10.4, r1=7.0, n=6, sy=-38, r=9.0, cap="iron", trim="brass", spikes=0),
           3: dict(y0=-5, y1=-35, r0=11.6, r1=7.4, n=8, sy=-48, r=11.0, cap="gunmetal", trim="gold", spikes=5)}[level]
    sy, r = cfg["sy"], cfg["r"]
    c = coil(0, cfg["y0"], cfg["y1"], cfg["r0"], cfg["r1"], cfg["n"])
    c += rect(-3.4, sy + r - 1, 6.8, cfg["y1"] - sy - r + 3, "brass", sw=1.2, sh=1, hatch=False)
    layers = [layer("cable", cables(level), -1, (14 + level * 2, -26 - level * 4), sway=0.035, sway_speed=1.7),
              layer("base", chair(level), 0),
              layer("coil", c, 2, (0, cfg["y0"]), fire_scale=1.06),
              layer("sphere", orb(0, sy, r), 4, (0, sy), pulse=0.05, pulse_speed=4, fire_scale=1.3),
              layer("cap", cap(0, sy - r * 0.55, r * 0.84, cfg["cap"], cfg["trim"], cfg["spikes"]), 6, (0, sy), bob=0.5, bob_speed=4, fire_move=(0, -4))]
    if level == 1:
        a = arc(6.5, -28, 15, -20, 1.8, 4, 2, 1.0)
        b = arc(-6, -26, -11.5, -13, 1.8, 5, 5, 1.0)
    elif level == 2:
        a = arc(8, -36, 23, -23.5, 2.2, 6, 2, 1.1)
        b = arc(-8, -36, -23, -23.5, 2.2, 6, 9, 1.1)
    else:
        a = arc(10, -46, 27, -29, 2.6, 6, 2, 1.3)
        b = arc(-10, -46, -27, -29, 2.6, 6, 9, 1.3)
    layers += [layer("arc_a", a, 5, (0, sy), glow=0.0, glow_speed=9), layer("arc_b", b, 5.1, (0, sy), glow=0.05, glow_speed=6.3)]
    if level >= 2:
        y = -16 if level == 2 else -21
        rx, ry = (14, 5) if level == 2 else (16, 5.6)
        layers += [layer("ring_far", torus(0, y, rx, ry, "brass" if level == 2 else "gold", 2.6, False), 1, (0, y), bob=2.6, bob_speed=2.2),
                   layer("ring", torus(0, y, rx, ry, "brass" if level == 2 else "gold", 2.6), 3, (0, y), bob=2.6, bob_speed=2.2)]
    return {"layers": layers, "muzzles": [[0, sy]]}


# ------------------------------------------------------------------ 4a / 5a: Storm Conductor

def throne(prime):
    """The chair after the condemned broke loose: torn straps, no insulators, taller back."""
    s = dais(3)
    k = 1.12 if prime else 1.0
    for f in (-1, 1):
        s += limb((18 * f, -2), (20 * f, -36), 6.6, 6.0, "gunmetal", sh=1.1)
    top = -58 * k
    out = [(-17.4, -14), (-20.5, -38 * k), (-14, -50 * k), (-7, -48.5 * k), (0, top), (7, -48.5 * k), (14, -50 * k), (20.5, -38 * k), (17.4, -14)]
    s += poly(out, "crimson", sh=1.8)
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in out)
    s += line(d, 4.2) + line(d, 2.1, tones("gold")[1]) + f'<g transform="translate(-0.4,-0.5)">{line(d, 0.6, tones("gold")[0])}</g>'
    s += rivets([(-15.6, -34), (-15, -25), (15.6, -34), (15, -25)], 1.0, "gold")
    s += poly_s([(-18, 3), (18, 3), (19, 10), (-19, 10)], INK)
    for f in (-1, 1):
        s += limb((19 * f, 3), (20 * f, 9), 7.2, 8.4, "gunmetal", sh=1.0, hatch=False)
        s += "".join(poly([(20 * f + q * 2.8 - 1.4, 9), (20 * f + q * 3.6, 15), (20 * f + q * 2.8 + 1.4, 9)], "bone", sw=0.9, sh=0.4, hl=0.4, hatch=False) for q in (-1, 0, 1))
    s += poly([(-16, -9), (16, -9), (21, -0.5), (-21, -0.5)], "gunmetal", sh=0.6, hatch=False)
    s += rect(-22, -0.8, 44, 8, "gunmetal", r=1, sh=1.2, hatch=False) + line("M-20.5,1.2 H20.5", 1.3, tones("gold")[1])
    s += poly([(-9.5, -2), (9.5, -2), (8, 9), (0, 14), (-8, 9)], "gold", sh=1.2, hatch=False) + skull(0, 4, 6.4)
    s += glow(-2.3, 3.7, 1.3, VOLT, "#ffffff", 1.8) + glow(2.3, 3.7, 1.3, VOLT, "#ffffff", 1.8)
    for f in (-1, 1):
        s += limb((22 * f, 0), (24 * f, -10), 5.2, 5.4, "gunmetal", sh=1.0, hatch=False)
        s += limb((19 * f, -15), (27 * f, -9.5), 6.4, 8.6, "gunmetal", hatch=False, sh=1.2)
        s += circ(27.6 * f, -9, 3.0, "gold", sw=1.1, sh=0.8, hatch=False)
    # torn straps
    s += blob([(-22, -14), (-24, -7), (-30, -1), (-28.5, 3), (-24, 1), (-20, -6)], "blood", tension=0.5, sw=1.1, sh=0.8, hatch=False)
    return s + blob([(20, -14), (23, -4), (21.5, 3), (25, 5), (27.5, -3), (25, -13)], "blood", tension=0.5, sw=1.1, sh=0.8, hatch=False)


def fingers(x, y, s, rots, L, front=False):
    """Bone fingers fanned out from (x, y); rots in degrees, 0 = up."""
    out = ""
    for r, curl in rots:
        a = math.radians(r - 90)
        b = a + math.radians(curl)
        m = (x + math.cos(a) * L * 0.55 * s, y + math.sin(a) * L * 0.55 * s)
        e = (m[0] + math.cos(b) * L * 0.6 * s, m[1] + math.sin(b) * L * 0.6 * s)
        out += limb((x, y), m, 3.0 * s, 2.7 * s, "bone", sw=1.0, sh=0.7, hl=0.5, hatch=False)
        out += limb(m, e, 2.8 * s, 1.0 * s, "bone", sw=1.0, sh=0.6, hl=0.5, hatch=False)
    return out


def arm(sh, el, wr, s, f):
    """Shoulder guard, steel upper arm and a forearm wound with copper."""
    a = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0])) + 90
    L = math.hypot(wr[0] - el[0], wr[1] - el[1])
    out = limb(sh, el, 7.5 * s, 6.4 * s, "gunmetal", sh=1.4)
    fore = coil(el[0], el[1] - 3 * s, el[1] - L + 4 * s, 5.4 * s, 3.6 * s, 5)
    out += group(fore, rot=a, about=el)
    out += limb((wr[0] + (el[0] - wr[0]) * 0.12, wr[1] + (el[1] - wr[1]) * 0.12), (wr[0], wr[1] - 3 * s), 4.0 * s, 3.4 * s, "bone", sw=1.1, sh=0.9, hatch=False)
    out += circ(el[0], el[1], 4.6 * s, "gold", sh=1.1, sw=1.4, hatch=False) + circ(el[0], el[1], 1.6 * s, INK, sh=0, hl=0, sw=0)
    return out + poly([(sh[0] - 6 * f * s, sh[1] + 5 * s), (sh[0] - 5 * f * s, sh[1] - 4 * s), (sh[0] + 3 * f * s, sh[1] - 6 * s), (sh[0] + 13 * f * s, sh[1] - 10 * s),
                       (sh[0] + 8 * f * s, sh[1] + 2 * s), (sh[0] + 3 * f * s, sh[1] + 6 * s)], "gunmetal", sh=1.4) + line(
        f"M{sh[0] - 3.4 * f * s},{sh[1] - 3 * s} L{sh[0] + 3 * f * s},{sh[1] - 4.6 * s} L{sh[0] + 11 * f * s},{sh[1] - 8.4 * s}", 1.2, tones("gold")[1])


def conductor(prime):
    s = 1.2 if prime else 1.0
    sy, r = (-66, 13.5) if prime else (-55, 11.5)
    cy1 = -48 if prime else -39
    c = coil(0, -5, cy1, 12.4, 7.6, 10 if prime else 8)
    c += rect(-3.6, sy + r - 1, 7.2, cy1 - sy - r + 3, "gold", sw=1.2, sh=1, hatch=False)
    layers = [layer("cable", cables(3), -1, (20, -38), sway=0.035, sway_speed=1.7), layer("base", throne(prime), 0),
              layer("coil", c, 2, (0, -5), fire_scale=1.05)]
    # left hand cradles a sphere, right hand holds the baton (a lightning rod)
    shl, ell_, wrl = (-15, -34 * s), (-37 * s, -30 * s), (-36 * s, -51 * s)
    shr, elr, wrr = (15, -34 * s), (36 * s, -28 * s), (33 * s, -49 * s)
    hx, hy = wrl[0], wrl[1] - 3 * s
    left = fingers(hx, hy, s, ((-62, 42), (-22, 10), (20, -8)), 11)
    left += orb(hx + 0.5 * s, hy - 9.5 * s, 6.6 * s) + arm(shl, ell_, wrl, s, -1)
    left += ell(hx, hy, 4.4 * s, 3.4 * s, "bone", sw=1.1, sh=1.0, hatch=False) + fingers(hx + 1.6 * s, hy, s, ((64, -52),), 10)
    bx, by = wrr[0], wrr[1] - 4 * s
    rod = limb((bx + 5 * s, by + 14 * s), (bx - 8 * s, by - 22 * s), 2.6 * s, 1.6 * s, "gold", sw=1.2, hatch=False)
    rod += circ(bx + 5.4 * s, by + 15 * s, 2.8 * s, "blood", sw=1.2, sh=0.8, hatch=False)
    tip = (bx - 8.6 * s, by - 23.5 * s)
    right = fingers(bx, by, s, ((78, -6),), 8) + arm(shr, elr, wrr, s, 1) + rod + glow(tip[0], tip[1], 2.4 * s, VOLT, "#ffffff", 2.2)
    right += ell(bx, by, 4.2 * s, 3.8 * s, "bone", sw=1.1, sh=1.0, hatch=False)
    for i, dy in enumerate((-2.6, 0.2, 3.0)):
        right += limb((bx + 3.2 * s, by + dy * s), (bx - 3.4 * s, by + (dy - 0.6) * s), 2.7 * s, 2.0 * s, "bone", sw=0.9, sh=0.6, hl=0.4, hatch=False)
    layers += [layer("arm_l", left, 1, shl, sway=0.07, sway_speed=2.1, fire_move=(0, -3)),
               layer("arm_r", right, 1.1, shr, sway=0.10, sway_speed=2.1, sway_phase=1.4, fire_move=(0, 4))]
    # collar with an empty socket: the orbiting spheres rest in it
    yy = -23 if prime else -20
    socket = torus(0, yy - 5, 17, 6, "gold", 3.2) + circ(0, yy, 6.6, "gold", sh=1.2, sw=1.5, hatch=False) + circ(0, yy, 4.4, INK, sh=0, hl=0, sw=0)
    socket += line(f"M-3,{yy} H3 M0,{yy - 3} V{yy + 3}", 0.8, VOLT)
    layers += [layer("ring_far", torus(0, yy - 5, 17, 6, "gold", 3.2, False), 1.5, (0, yy - 5)), layer("ring", socket, 3, (0, yy))]
    n = 5 if prime else 3
    for i in range(n):
        layers.append(layer(f"orbit{i}", orb(0, yy, 4.8 if prime else 4.4, 1.35, 3 + i), 7 + i * 0.01, (0, yy),
                            orbit=(50, 16) if prime else (43, 14), orbit_speed=1.7, orbit_phase=i * math.tau / n))
    layers.append(layer("sphere", orb(0, sy, r), 4, (0, sy), pulse=0.05, pulse_speed=4, fire_scale=1.3))
    if prime:
        layers.append(layer("cap", crown(0, sy - r * 0.9, r * 0.92), 6, (0, sy - r), bob=1.8, bob_speed=2.4, fire_move=(0, -5)))
    else:
        layers.append(layer("cap", cap(0, sy - r * 0.55, r * 0.84, "gunmetal", "gold", 5), 6, (0, sy), bob=0.5, bob_speed=4, fire_move=(0, -4)))
    a = arc(-r * 0.9, sy - 2, hx + 7 * s, hy - 9 * s, 2.6, 5, 4, 1.3)
    b = arc(r * 0.9, sy + 1, tip[0] - 1, tip[1] + 1, 2.4, 4, 7, 1.3)
    layers += [layer("arc_a", a, 5, (0, sy), glow=0.0, glow_speed=9), layer("arc_b", b, 5.1, (0, sy), glow=0.05, glow_speed=6.3)]
    if prime:
        layers.append(layer("aura", aura(44, 20), -2, (0, 5), glow=0.35, glow_speed=3))
    return {"layers": layers, "muzzles": [[0, sy]]}


def aura(rx, ry, y=5):
    d = ell_d(0, y, rx, ry)
    s = line(d, 5, VOLT, opacity=0.25) + line(d, 1.7, VOLT)
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        x, yy = rx * math.cos(a), y + ry * math.sin(a)
        s += arc(x, yy, x * 1.12 + 2 * math.sin(i), y + (yy - y) * 1.22, 1.2, 3, i, 0.8)
    return s


def crown(x, y, r):
    """Floating crown of lightning rods."""
    s = ""
    for a, L in ((-58, 1.15), (58, 1.15), (-30, 1.4), (30, 1.4), (0, 1.75)):
        t = math.radians(a - 90)
        bx, by = x + r * 0.95 * math.sin(math.radians(a)), y - r * 0.12 * math.cos(math.radians(a))
        ex, ey = bx + math.cos(t) * r * L * 0.8, by + math.sin(t) * r * L * 0.8
        s += limb((bx, by), (ex, ey), r * 0.32, r * 0.14, "gold", sw=1.3, sh=0.9, hl=0.6, hatch=False) + glow(ex, ey, r * 0.14, VOLT, "#ffffff", 2.2)
    d = f"M{x - r},{y - r * 0.1} Q{x},{y + r * 0.42} {x + r},{y - r * 0.1} L{x + r * 0.94},{y + r * 0.34} Q{x},{y + r * 0.86} {x - r * 0.94},{y + r * 0.34} Z"
    s += shape(d, "gold", sw=1.5, sh=1.2, hl=0.8, hatch=False)
    return s + "".join(circ(x + k * r * 0.5, y + r * (0.36 - abs(k) * 0.08), r * 0.12, "blood", sw=0.8, sh=0.4, hatch=False) for k in (-1, 0, 1))


# ------------------------------------------------------------------ 4b / 5b: Overload

def capacitor(x, y, w, h, rot, about, n=3):
    """Copper-wound can with a glass head and a live electrode."""
    out = rect(x - w / 2, y - h, w, h, "gunmetal", r=2, sh=w * 0.13)
    for i in range(n):
        out += turn(x, y - h * (0.18 + 0.2 * i), w * 0.52, h * 0.13, sag=0.14)
    top = y - h
    out += rect(x - w * 0.62, top - 1.5, w * 1.24, 4, "brass", r=1, sw=1.3, sh=0.9, hatch=False)
    out += ell(x, top - 3.4, w * 0.42, 2.4, GLASS, sw=1.2, sh=0.8, hatch=False) + ell(x, top - 6.6, w * 0.32, 2.2, GLASS, sw=1.2, sh=0.7, hatch=False)
    out += glow(x, top - 9.6, w * 0.17, VOLT, "#ffffff", 2.4)
    return group(out, rot=rot, about=about)


def cap_tip(x, y, h, rot, about):
    a = math.radians(rot)
    dx, dy = x - about[0], y - h - 9.6 - about[1]
    return about[0] + dx * math.cos(a) - dy * math.sin(a), about[1] + dx * math.sin(a) + dy * math.cos(a)


def fangs(pts, mat="bone", w=2.0, sw=1.1):
    """Teeth: list of (x, y, length, lean); positive length points down."""
    return "".join(poly([(x - w, y), (x + lean, y + L), (x + w, y)], mat, sw=sw, sh=0.6, hl=0.6, hatch=False) for x, y, L, lean in pts)


def rotor(x, y, r, n=3):
    """Spinning breaker wheel that shows the core through its gaps."""
    s = circ(x, y, r, ("#c9d6ff", VOLT, "#3a2fa8"), sw=0, sh=0, hl=0, hatch=False) + flat(ell_d(x, y, r * 0.62, r * 0.62), "#c9d6ff")
    for i in range(n):
        a = math.tau * i / n
        p = [(x + q * r * math.cos(a + t), y + q * r * math.sin(a + t)) for q, t in ((0.2, -0.5), (1.02, -0.42), (1.02, 0.42), (0.2, 0.5))]
        s += poly_s(p, INK)
        q = [(x + k * r * math.cos(a + t), y + k * r * math.sin(a + t)) for k, t in ((0.42, -0.2), (0.86, -0.26), (0.86, 0.1), (0.42, 0.05))]
        s += poly_s(q, tones("gunmetal")[1])
    return s + circ(x, y, r * 0.3, "brass", sw=1.1, sh=0.7, hatch=False)


def overload(prime):
    s = dais(3)
    k = 1.0 if not prime else 1.13
    # feet and flanks of the reactor
    for f in (-1, 1):
        s += blob([(12 * f, -6), (27 * f, -8), (31 * f, 3), (29 * f, 13), (17 * f, 15), (12 * f, 8)], "gunmetal", tension=0.35, sh=1.6)
        s += "".join(poly([(23 * f + q * 3.6 - 1.8, 12), (23 * f + q * 4.4, 19), (23 * f + q * 3.6 + 1.8, 12)], "bone", sw=1.0, sh=0.5, hl=0.5, hatch=False) for q in (-1, 0, 1))
    # belly: one giant winding under an armoured breastplate, held shut by execution straps
    t = -36 * k
    s += poly_s([(-22, 8), (22, 8), (24 * k, -20), (18 * k, t), (-18 * k, t), (-24 * k, -20)], INK)
    for i, (y, w) in enumerate(((3, 25), (-4, 27.5), (-11, 28.5), (-18, 28), (-25, 25.5), (-32, 22))):
        s += turn(0, y * (k if y < 0 else 1) - 3, w * (k if y < 0 else 1), 5.6 * k, sag=0.10, sh=1.0)
    s += blob([(-15, 10), (-18 * k, -8), (-17.5 * k, -24), (-13 * k, t - 2), (13 * k, t - 2), (17.5 * k, -24), (18 * k, -8), (15, 10), (0, 13.5)], "gunmetal", tension=0.35, sh=1.9)
    s += rivets([(f * 13.6 * k, y) for f in (-1, 1) for y in (-29 * k, -22 * k)] + [(f * 13.4, 5) for f in (-1, 1)], 1.2)
    y = -26.5 * k
    s += poly([(-29 * k, y + 1), (0, y + 6), (29 * k, y + 1), (29 * k, y - 3.4), (0, y + 1), (-29 * k, y - 3.4)], "leather", sw=1.2, sh=0.8, hatch=False)
    s += rect(-5, y - 0.6, 10, 7.4, "brass", r=1, sw=1.2, sh=1, hatch=False) + rect(-2.4, y + 1.4, 4.8, 3.2, INK, sw=0, sh=0, hl=0, hatch=False)
    s += hazard(-10, 7.2, 20, 4.6, 4)
    s += circ(0, -7, 13, "copper", sh=1.6, sw=1.6, hatch=False) + circ(0, -7, 10, INK, sw=0, sh=0, hl=0)
    s += "".join(circ(11.5 * math.cos(q), -7 + 11.5 * math.sin(q), 1.0, "brass", sw=0.7, sh=0.4, hl=0.3, hatch=False) for q in (0.4, 1.2, 1.95, 2.75, 3.55, 4.3, 5.1, 5.9))
    bars = "".join(line(f"M{x},{-7 - h} V{-7 + h}", 3.2) + line(f"M{x - 0.2},{-7 - h} V{-7 + h}", 1.4, tones("iron")[1]) for x, h in ((-4.2, 9), (4.2, 9)))
    layers = [layer("cable", cables(3), -1, (20, -38), sway=0.035, sway_speed=1.7), layer("base", s, 0),
              layer("rotor", rotor(0, -7, 9.4), 2, (0, -7), spin=1.6, spin_fire=9), layer("bars", bars, 2.2, (0, -7))]
    # shoulders: capacitors lean out like horns
    if prime:
        caps = [(-1, -24, -27, 13, 25, -34), (1, 24, -27, 13, 25, 34), (-1, -27, -10, 11.5, 20, -70), (1, 27, -10, 11.5, 20, 70)]
    else:
        caps = [(-1, -21, -22, 13, 23, -33), (1, 21, -22, 13, 23, 33)]
    tips = []
    for i, (f, x, y, w, h, rot) in enumerate(caps):
        tips.append(cap_tip(x, y, h, rot, (x, y)))
        layers.append(layer(f"cap{i}", capacitor(x, y, w, h, rot, (x, y)), -0.2 - i * 0.1, (x, y), fire_move=(2.4 * f, -2), pulse=0.02, pulse_speed=7))
    # the sphere sits in a pair of armoured jaws
    sy, r = (-48, 11.5) if not prime else (-58, 15.5)
    back = blob([(-r * 1.28, sy + r * 0.9), (-r * 1.42, sy - r * 0.2), (-r * 0.95, sy - r * 1.12), (0, sy - r * 1.45), (r * 0.95, sy - r * 1.12), (r * 1.42, sy - r * 0.2),
                 (r * 1.28, sy + r * 0.9)], "gunmetal", tension=0.6, sh=2.0) + flat(ell_d(0, sy, r * 1.14, r * 1.1), INK)
    jaw = blob([(-r * 1.5, sy + r * 0.05), (-r * 1.05, sy + r * 0.52), (0, sy + r * 0.74), (r * 1.05, sy + r * 0.52), (r * 1.5, sy + r * 0.05), (r * 1.42, sy + r * 1.0),
                (r * 0.8, sy + r * 1.55), (-r * 0.8, sy + r * 1.55), (-r * 1.42, sy + r * 1.0)], "gunmetal", tension=0.35, sh=2.0)
    low = fangs([(q * r, sy + r * (0.80 - 0.5 * q * q), -r * h, q * 1.4) for q, h in ((-1.08, 0.62), (-0.66, 0.42), (-0.24, 0.34), (0.24, 0.34), (0.66, 0.42), (1.08, 0.62))], w=r * 0.17)
    jaw = low + jaw + rivets([(-r * 1.1, sy + r * 0.95), (-r * 0.6, sy + r * 1.18), (r * 0.6, sy + r * 1.18), (r * 1.1, sy + r * 0.95)], 1.2)
    jaw += rect(-r * 0.27, sy + r * 0.92, r * 0.54, r * 0.54, "brass", r=0.8, sw=1.1, sh=0.9, hatch=False) + line(f"M0,{sy + r * 1.14:.1f} V{sy + r * 1.3:.1f}", 1.4) + circ(0, sy + r * 1.12, 1.1, INK, sw=0, sh=0, hl=0)
    brow = blob([(-r * 1.55, sy - r * 0.15), (-r * 1.3, sy - r * 1.05), (-r * 0.55, sy - r * 1.62), (0, sy - r * 1.72), (r * 0.55, sy - r * 1.62), (r * 1.3, sy - r * 1.05),
                 (r * 1.55, sy - r * 0.15), (r * 0.95, sy - r * 0.62), (0, sy - r * 0.82), (-r * 0.95, sy - r * 0.62)], "gunmetal", tension=0.35, sh=1.8)
    brow = fangs([(q * r, sy - r * (0.84 - 0.42 * q * q), r * h, -q * 1.2) for q, h in ((-1.0, 0.5), (-0.55, 0.36), (0.55, 0.36), (1.0, 0.5))], w=r * 0.17) + brow
    brow += rivets([(-r * 1.0, sy - r * 1.0), (r * 1.0, sy - r * 1.0)], 1.2) + rect(-r * 0.16, sy - r * 1.72, r * 0.32, r * 0.84, "copper", r=0.6, sw=1.1, sh=0.8, hatch=False)
    if prime:
        for f in (-1, 1):
            c = [(1.02, 0.72), (1.62, 1.05), (1.98, 1.7), (1.82, 2.75), (1.62, 1.95), (1.28, 1.55), (0.82, 1.42)]
            horn = blob([(f * r * u, sy - r * v) for u, v in c], "copper", tension=0.75, sh=1.2, hatch=False)
            for u0, v0, u1, v1 in ((1.18, 1.44, 1.42, 0.98), (1.42, 1.62, 1.72, 1.26), (1.60, 1.9, 1.9, 1.66)):
                horn += line(f"M{f * r * u0:.1f},{sy - r * v0:.1f} L{f * r * u1:.1f},{sy - r * v1:.1f}", 1.4)
            brow = horn + glow(f * r * 1.82, sy - r * 2.72, 2.2, VOLT, "#ffffff", 2.3) + brow
    layers += [layer("jaw_back", back, 1, (0, sy)), layer("sphere", orb(0, sy, r, 1.4), 4, (0, sy), pulse=0.05, pulse_speed=6, fire_scale=1.25),
               layer("jaw", jaw, 5, (0, sy + r), bob=0.5, bob_speed=6, fire_move=(0, 3.5)),
               layer("brow", brow, 5.2, (0, sy - r), bob=0.7, bob_speed=6, bob_phase=3.1, fire_move=(0, -5))]
    a = arc(-r * 0.8, sy - 1, tips[0][0] + 1, tips[0][1], 2.6, 6, 4, 1.4)
    b = arc(r * 0.8, sy - 1, tips[1][0] - 1, tips[1][1], 2.6, 6, 8, 1.4)
    layers += [layer("arc_a", a, 6, (0, sy), glow=0.0, glow_speed=11), layer("arc_b", b, 6.1, (0, sy), glow=0.05, glow_speed=7.3)]
    if prime:
        layers += [layer("arc_c", arc(tips[0][0], tips[0][1], tips[2][0], tips[2][1], 3, 6, 5, 1.4) + arc(tips[1][0], tips[1][1], tips[3][0], tips[3][1], 3, 6, 6, 1.4), 6.2, (0, sy), glow=0.0, glow_speed=5.1),
                   layer("ladder", arc(-r * 1.7, sy - r * 2.66, r * 1.7, sy - r * 2.66, 3.4, 8, 12, 1.5), 6.3, (0, sy - r * 2.2), glow=0.0, glow_speed=8.2, bob=3, bob_speed=4.1),
                   layer("aura", aura(44, 20), -2, (0, 5), glow=0.35, glow_speed=3)]
    return {"layers": layers, "muzzles": [[0, sy]]}


def fit(spec, k, y0=14):
    """Scale a finished tower about its foot so the levels keep the sizes of the style guide."""
    for l in spec["layers"]:
        l["svg"] = group(l["svg"], scale=k, about=(0, y0))
        l["pivot"] = [l["pivot"][0] * k, y0 + (l["pivot"][1] - y0) * k]
        for q in ("orbit", "fire_move"):
            if q in l["anim"]:
                l["anim"][q] = tuple(round(v * k, 2) for v in l["anim"][q])
    spec["muzzles"] = [[round(x * k, 1), round(y0 + (y - y0) * k, 1)] for x, y in spec["muzzles"]]
    return spec


STATES = {"1": lambda: fit(seat(1), 0.9), "2": lambda: fit(seat(2), 0.92), "3": lambda: fit(seat(3), 0.94),
          "4a": lambda: fit(conductor(False), 0.94), "5a": lambda: fit(conductor(True), 0.89),
          "4b": lambda: overload(False), "5b": lambda: fit(overload(True), 0.94)}
