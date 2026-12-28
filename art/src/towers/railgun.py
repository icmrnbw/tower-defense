"""Railgun: a sniper rail on a spider-legged tripod with a red scope eye.

1 stolen railway track on a gallows tripod, 2 riveted iron rails, 3 black and gold rifle, 4a/5a Deadeye (a floating
mechanical eye spots for the gun; it is a second aiming layer), 4b/5b Executioner (guillotine on the muzzle, hooded breech).
Everything on the turret is a side view pointing right: scope up, belly down.
"""
import math

from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, flat, glow, group, limb, line, poly, poly_s, rect, rivets,
                 skull, tones, tube)

RED = "#ff2f2f"
HOOD = ("#c8403a", "#84141b", "#3c070c")
FRAME = ("#a0524a", "#5a1a1c", "#2a0a0e")
CABLE = ("#7d7788", "#35313d", "#17141c")
STEEL = ("#c9d0d6", "#7b848c", "#3a4047")


# ------------------------------------------------------------------ pieces

def lens(x, y, r, ring="gunmetal", slit=True, w=0.34):
    """Scope eye: heavy ring, black socket, burning iris with a slit pupil."""
    s = f'<circle cx="{x}" cy="{y}" r="{r * 1.75:.2f}" fill="{RED}" opacity="0.16"/>'
    s += circ(x, y, r, ring, sw=max(1.1, r * 0.17), sh=r * 0.17, hl=r * 0.15, hatch=False) + flat(ell_d(x, y, r * (1 - w) + 0.9, r * (1 - w) + 0.9), INK)
    q = r * (1 - w)
    s += flat(ell_d(x, y, q, q), "#8f0d16") + flat(ell_d(x, y, q * 0.82, q * 0.82), RED) + flat(ell_d(x - q * 0.12, y - q * 0.14, q * 0.5, q * 0.5), "#ff8a6a")
    if slit:
        s += flat(ell_d(x + q * 0.05, y, q * 0.2, q * 0.74), INK)
    return s + flat(ell_d(x - q * 0.38, y - q * 0.42, q * 0.2, q * 0.17), "#ffffff")


def leg(hip, knee, foot, w, mat, plate=None, claw="iron"):
    """One spider leg: thigh up to the knee, armoured shin down to a clawed foot."""
    s = "".join(poly([(foot[0] + q * w * 0.62 - w * 0.26, foot[1] - 1), (foot[0] + q * w * 0.85, foot[1] + w * 0.95), (foot[0] + q * w * 0.62 + w * 0.26, foot[1] - 1)],
                     claw, sw=1.1, sh=0.6, hl=0.5, hatch=False) for q in (-1, 0, 1))
    s += limb(hip, knee, w * 0.95, w * 0.85, mat, sh=w * 0.16, hatch=False)
    s += limb(knee, foot, w * 1.05, w * 0.85, mat, sh=w * 0.17, hatch=False)
    if plate:
        a = math.atan2(foot[1] - knee[1], foot[0] - knee[0])
        nx, ny = -math.sin(a), math.cos(a)
        p = lambda t, o: (knee[0] + (foot[0] - knee[0]) * t + nx * o * w, knee[1] + (foot[1] - knee[1]) * t + ny * o * w)
        s += poly([p(-0.28, 0), p(0.0, -0.72), p(0.62, -0.6), p(0.86, 0), p(0.62, 0.6), p(0.0, 0.72)], plate, sw=1.3, sh=w * 0.16, hatch=False)
        s += rivets([p(0.12, 0), p(0.5, 0)], 1.0)
    return s


def tripod(level):
    """Static base. Returns (svg, y of the gun axis)."""
    if level == 1:
        s = limb((-3, -12), (-15, -2), 4.6, 4.2, "wood", sh=0.9)  # rear leg
        s += limb((-2, -15), (-24, 11), 5.4, 5.0, "wood", sh=0.9, hatch=False) + limb((2, -15), (24, 11), 5.4, 5.0, "wood", sh=0.9, hatch=False)
        s += limb((-17, 2.5), (17, 2.5), 3.0, 3.0, "wood", sh=0.6, hatch=False)
        s += limb((0, -14), (1.5, 16), 5.8, 5.4, "wood", sh=0.9, hatch=False)
        for x, y in ((-24.4, 11.5), (24.4, 11.5), (1.6, 16.6)):
            s += ell(x, y, 5.2, 2.8, "rust", sw=1.3, sh=0.8, hatch=False)
        s += line("M-3.6,0.4 L4.4,5 M-3.6,4.6 L4.4,0.8", 3.2) + line("M-3.6,0.4 L4.4,5 M-3.6,4.6 L4.4,0.8", 1.5, tones("bone")[1])
        # what is left of the last man who tried to steal the track
        s += line("M-13,1.5 V6", 1.8) + skull(-13, 8, 4.4)
        s += ell(0, -15, 9, 5, "iron", sh=1.1, hatch=False) + rect(-3.4, -22, 6.8, 8, "rust", r=1, sh=1, hatch=False)
        return s, -24
    if level == 2:
        s = limb((-4, -12), (-14, -4), 6, 5, "gunmetal", sh=1)
        s += leg((-5, -10), (-20, -13), (-27, 9), 7.0, "iron", "rust") + leg((5, -10), (20, -13), (27, 9), 7.0, "iron", "rust")
        s += blob([(-13, -16), (13, -16), (15, -8), (9, 0), (-9, 0), (-15, -8)], "gunmetal", tension=0.4, sh=1.8)
        s += leg((0, -8), (0, -5), (0, 15), 7.6, "iron", "rust")
        s += ell(0, -17, 13.5, 6, "iron", sh=1.3, hatch=False) + line(ell_d(0, -17.4, 9, 3.6), 1.0) + rect(-4.4, -25, 8.8, 9, "rust", r=1, sh=1.2, hatch=False)
        return s, -28
    s = limb((-4, -12), (-16, -5), 7, 6, "gunmetal", sh=1)
    s += leg((-6, -12), (-23, -18), (-31, 10), 8.2, "gunmetal", "gunmetal", "bone") + leg((6, -12), (23, -18), (31, 10), 8.2, "gunmetal", "gunmetal", "bone")
    for f in (-1, 1):
        s += poly([(18 * f, -18), (28 * f, -31), (27.5 * f, -16)], "gold", sw=1.3, sh=0.9, hatch=False) + line(f"M{24 * f},-13.5 L{29.6 * f},5", 1.5, tones("gold")[1])
    s += blob([(-15, -19), (15, -19), (18, -10), (11, 1), (-11, 1), (-18, -10)], "gunmetal", tension=0.4, sh=2)
    s += leg((0, -8), (0, -6), (0, 16), 9.0, "gunmetal", "gunmetal", "bone")
    s += poly([(-8, -11), (8, -11), (9.5, -2), (0, 11), (-9.5, -2)], "gold", sw=1.5, sh=1.2, hatch=False) + skull(0, -3.6, 6.4)
    s += flat(ell_d(-2.3, -3.9, 1.0, 1.1), RED) + flat(ell_d(2.3, -3.9, 1.0, 1.1), RED)
    s += ell(0, -20, 16.5, 7, "gunmetal", sh=1.4, hatch=False) + line(ell_d(0, -20.4, 12, 4.6), 2.6) + line(ell_d(0, -20.4, 12, 4.6), 1.1, tones("gold")[1])
    return s + rect(-5, -30, 10, 11, "gunmetal", r=1, sh=1.4, hatch=False), -32


def fins(x0, x1, n, m, h0, h1, mat):
    """Cooling fins: upright plates across the barrel."""
    out = poly_s([(x0, m - h0 * 0.55), (x1, m - h1 * 0.55), (x1, m + h1 * 0.55), (x0, m + h0 * 0.55)], INK)
    for i in range(n):
        t = i / max(1, n - 1)
        x, h = x0 + (x1 - x0) * t, h0 + (h1 - h0) * t
        out += rect(x - 1.5, m - h, 3.0, 2 * h, mat, r=1, sw=1.0, sh=0.7, hl=0.7, hatch=False)
    return out


def rails(m, x0, x1, gap, w, mat, prong=0.0, glow_w=0.0):
    """Two conductor bars with the firing channel between them; prong flares the tips."""
    s = poly_s([(x0, m - gap - w * 0.3), (x1 - 3, m - gap - w * 0.3), (x1 - 3, m + gap + w * 0.3), (x0, m + gap + w * 0.3)], INK)
    if glow_w:
        s += line(f"M{x0},{m} H{x1 - 2}", glow_w * 2.2, "#8f0d16") + line(f"M{x0},{m} H{x1 - 1}", glow_w, RED) + line(f"M{x0},{m} H{x1 - 4}", glow_w * 0.35, "#ffd0c0")
    for f in (-1, 1):
        y = m + f * (gap + w / 2)
        a, b = y - w / 2, y + w / 2
        if f < 0:
            p = [(x0, a), (x1 - 9, a), (x1 - 4, a - prong), (x1 + 2, a - prong * 0.3), (x1 - 1, b), (x0, b)]
        else:
            p = [(x0, b), (x1 - 9, b), (x1 - 4, b + prong), (x1 + 2, b + prong * 0.3), (x1 - 1, a), (x0, a)]
        s += poly(p, mat, sw=1.4, sh=w * 0.24, hl=w * 0.22, hatch=False)
    return s


def slug(m, x, L, mat, h=1.7):
    return (line(f"M{x - L},{m} H{x - 3}", h * 2 + 2.2) + line(f"M{x - L},{m} H{x - 3}", h * 2, tones(mat)[1]) + line(f"M{x - L},{m - h * 0.4} H{x - 4}", h * 0.7, tones(mat)[0])
            + poly([(x - 4, m - h * 1.7), (x + 4, m), (x - 4, m + h * 1.7)], mat, sw=1.0, sh=0.5, hl=0.5, hatch=False))


def bigskull(x, y, r):
    """Clean skull with burning sockets (no hatching)."""
    s = group(skull(x, y, 7.0), scale=r / 7.0, about=(x, y))
    return s + "".join(flat(ell_d(x + f * r * 0.36, y - r * 0.04, r * 0.16, r * 0.18), RED) + flat(ell_d(x + f * r * 0.36, y - r * 0.06, r * 0.06, r * 0.07), "#ffffff") for f in (-1, 1))


# ------------------------------------------------------------------ levels 1 to 3

def rifle(level):
    base, m = tripod(level)
    if level == 1:
        s = ""
        for i, x in enumerate((14, 24, 34, 44)):
            s += rect(x - 2.4, m - 8.4 + (i % 2) * 0.8, 4.8, 16.2, "wood", sw=1.3, sh=1.0, hatch=False)
        for f in (-1, 1):
            y = m + f * 4.2
            s += rect(-10, y - 1.7, 63 + f * 1.5, 3.4, STEEL, sw=1.3, sh=0.8, hl=0.8, hatch=False)
        s += rivets([(x, m + f * 4.2) for x in (14, 24, 34, 44) for f in (-1, 1)], 0.8, "rust")
        s += blob([(-9, m - 5), (-22, m - 4), (-31, m - 1), (-32, m + 9), (-25, m + 8), (-17, m + 5), (-9, m + 6)], "wood", tension=0.4, sh=1.4)
        s += line(f"M-28,{m + 3} Q-20,{m + 1} -12,{m + 1.5}", 0.8)
        s += blob([(-12, m - 9), (5, m - 9), (8, m - 5), (8, m + 7), (4, m + 10), (-12, m + 9)], "rust", tension=0.3, sh=1.7)
        s += rivets([(-9, m + 6), (4, m + 6.4), (-9, m - 6)], 1.0) + rect(-4, m + 9, 5, 8, "wood", r=1, sh=1, hatch=False)
        s += limb((-9, m - 13.5), (3, m - 13.5), 5.4, 6.4, "brass", sh=1.1, hatch=False) + rect(-6, m - 11.5, 3, 4, "iron", sh=0.6, hatch=False)
        s += lens(5, m - 13.6, 5.6, "brass")
        # rag that keeps the glass clean
        rag = blob([(-10, m - 14), (-9, m - 9), (-13, m - 3), (-15, m + 3), (-18.5, m - 1), (-17, m - 8), (-14, m - 14)], "blood", tension=0.6, sw=1.2, sh=1.0, hatch=False)
        layers = [layer("base", base, 0), layer("rag", rag, 1.9, (-11, m - 13), "turret", sway=0.16, sway_speed=2.6),
                  layer("turret", s, 2, (0, m), aim=True, recoil=8), layer("slug", slug(m, 30, 15, "iron"), 3, (22, m), "turret", reload=(-14, 0)),
                  layer("spark", glow(9.5, m, 2.0, RED), 3.1, (9.5, m), "turret", glow=0.25, glow_speed=4)]
        return {"layers": layers, "muzzles": [[55, m]]}
    if level == 2:
        x1 = 64
        s = rails(m, 4, x1, 2.0, 3.9, STEEL, 2.0, 1.5)
        for x in (37, 50):
            s += rect(x - 2.2, m - 8.2, 4.4, 16.4, "rust", r=1, sw=1.3, sh=1.0, hatch=False) + rivets([(x, m - 5.4), (x, m + 5.4)], 0.8)
        s += fins(14, 28, 5, m, 10.5, 8.5, "iron")
        s += poly([(-14, m - 6), (-36, m - 5), (-39, m + 11), (-32, m + 12), (-24, m + 5), (-14, m + 6)], "rust", sh=1.6) + rect(-41, m - 5.5, 4.6, 17.6, "iron", r=1, sh=1.1, hatch=False)
        s += blob([(-18, m - 9), (6, m - 10.5), (12, m - 7), (12, m + 7), (6, m + 10.5), (-18, m + 9)], "iron", tension=0.3, sh=1.9)
        s += rect(-13, m - 5, 13, 9, "rust", r=1, sw=1.2, sh=1.1, hatch=False) + rivets([(-15.6, m - 6), (-15.6, m + 6), (8, m - 6.6), (8, m + 6.6)], 1.1)
        s += "".join(line(f"M{x},{m - 2.6} V{m + 1.8}", 1.2) for x in (-10, -7, -4))
        s += rect(-5, m + 10, 6, 9, "gunmetal", r=1, sh=1.1, hatch=False)
        s += tube(f"M-14,{m + 9} Q-8,{m + 21} 8,{m + 17} Q20,{m + 15} 20,{m + 8}", 2.6, CABLE, sw=1.1)
        s += rect(-9, m - 14, 4, 6, "gunmetal", sh=0.8, hatch=False) + rect(2, m - 14, 4, 6, "gunmetal", sh=0.8, hatch=False)
        s += limb((-16, m - 16.6), (6, m - 16.6), 7.0, 8.0, "gunmetal", sh=1.4, hatch=False) + rect(-7, m - 21, 3.6, 9, "rust", r=0.6, sw=1.0, sh=0.8, hatch=False)
        s += lens(9, m - 16.8, 7.2, "rust")
        layers = [layer("base", base, 0), layer("turret", s, 2, (0, m), aim=True, recoil=9), layer("slug", slug(m, 34, 14, "blood", 1.4), 1.8, (25, m), "turret", reload=(-14, 0)),
                  layer("heat", _heat(m, 14, 28, 5, 6.6), 3, (21, m), "turret", glow=0.1, glow_speed=2.4), layer("ant", _antenna(-12, m - 19, 20), 1.7, (-12, m - 18), "turret", sway=0.10, sway_speed=3.1)]
        return {"layers": layers, "muzzles": [[x1 + 4, m]]}
    s = body3(m, 74)
    layers = [layer("base", base, 0), layer("turret", s, 2, (0, m), aim=True, recoil=10),
              layer("heat", _heat(m, 17, 35, 6, 8), 3, (26, m), "turret", glow=0.1, glow_speed=2.4),
              layer("eye", lens(11, m - 20, 9.0, "gold"), 4, (11, m - 20), "turret", pulse=0.05, pulse_speed=3, fire_scale=1.25),
              layer("chain", _chain(-31, m + 11, 4), 1.8, (-31, m + 9), "turret", sway=0.12, sway_speed=2.3)]
    return {"layers": layers, "muzzles": [[78, m]]}


def _heat(m, x0, x1, n, h):
    """Red heat in the slots between the cooling fins."""
    s = ""
    for i in range(n - 1):
        x = x0 + (x1 - x0) * (i + 0.5) / (n - 1)
        s += line(f"M{x:.1f},{m - h * 0.8} V{m + h * 0.8}", 1.3, RED)
    return s


def _antenna(x, y, L):
    return line(f"M{x},{y} L{x - 3},{y - L}", 2.8) + line(f"M{x},{y} L{x - 3},{y - L}", 1.0, tones("steel")[1]) + glow(x - 3, y - L, 1.4, RED)


def _chain(x, y, n, end="skull"):
    s = ""
    for i in range(n):
        s += line(ell_d(x, y + i * 3.4, 1.3 if i % 2 else 1.9, 2.3), 2.6) + line(ell_d(x, y + i * 3.4, 1.3 if i % 2 else 1.9, 2.3), 1.1, tones("steel")[1])
    return s + (skull(x, y + n * 3.4 + 2.6, 4.0) if end else "")


def body3(m, x1, scope=True):
    """Black and gold rifle of level 3."""
    s = rails(m, 6, x1, 2.1, 4.3, "gunmetal", 3.0, 1.8)
    for x in (46, 60):
        if x < x1 - 8:
            s += poly([(x - 2.6, m - 8.6), (x + 1.4, m - 10.6), (x + 2.6, m - 8.6), (x + 2.6, m + 8.6), (x + 1.4, m + 10.6), (x - 2.6, m + 8.6)], "gold", sw=1.3, sh=1.0, hatch=False)
    s += fins(17, 35, 6, m, 13, 9.5, "gunmetal")
    s += line(f"M15.6,{m - 13} L36.4,{m - 9.5}", 3.4) + line(f"M15.6,{m - 13} L36.4,{m - 9.5}", 1.5, tones("gold")[1])
    # skeleton stock
    s += blob([(-14, m - 7), (-32, m - 9), (-41, m - 6), (-41, m + 13), (-35, m + 14), (-26, m + 7), (-14, m + 7)], "gunmetal", tension=0.25, sh=1.7)
    s += poly([(-18, m - 2.5), (-33, m - 3), (-35.5, m + 7), (-28, m + 2.5), (-18, m + 2.5)], INK, sw=0, sh=0, hl=0, hatch=False)
    s += rect(-44, m - 7, 5, 21, "gold", r=1, sh=1.2, hatch=False)
    s += blob([(-20, m - 10), (-6, m - 13), (10, m - 12), (15, m - 7), (15, m + 7), (9, m + 12), (-14, m + 12), (-20, m + 8)], "gunmetal", tension=0.3, sh=2.0)
    s += bigskull(-3.5, m, 8.2)
    s += line(f"M-17.5,{m - 7.6} L-6,{m - 10.2} L9,{m - 9.4}", 1.2, tones("gold")[1]) + rivets([(-16.4, m + 7), (11, m + 7), (11.6, m - 5.6)], 1.1, "gold")
    s += poly([(-9, m + 12), (-1, m + 12), (-4, m + 23), (-11, m + 23)], "gunmetal", sh=1.2, hatch=False)
    s += tube(f"M8,{m + 12} Q14,{m + 22} 26,{m + 18} Q34,{m + 15} 33,{m + 9}", 3.0, CABLE, sw=1.2)
    if scope:
        s += rect(-10, m - 17, 4.4, 6, "gunmetal", sh=0.9, hatch=False) + rect(3, m - 17, 4.4, 6, "gunmetal", sh=0.9, hatch=False)
        s += limb((-19, m - 20), (8, m - 20), 8.0, 10.5, "gunmetal", sh=1.6, hatch=False)
        s += rect(-22.5, m - 24.4, 4.4, 8.8, "gold", r=1, sw=1.2, sh=0.9, hatch=False) + rect(-8, m - 25.6, 4, 11.2, "gold", r=0.6, sw=1.2, sh=0.9, hatch=False)
    return s


# ------------------------------------------------------------------ 4a / 5a: Deadeye

def eyeball(x, y, r, prime):
    """Floating mechanical eye that looks to the right: steel shell, torn lids, burning iris."""
    s = f'<circle cx="{x + r * 0.35:.2f}" cy="{y}" r="{r * 1.5:.2f}" fill="{RED}" opacity="0.14"/>'
    # horned shell behind the ball
    for f, L in ((-1, 1.0), (1, 0.7)):
        s += poly([(x - r * 0.95, y + f * r * 0.35), (x - r * 1.75, y + f * r * 1.15 * L), (x - r * 0.35, y + f * r * 0.95)], "gold", sw=1.4, sh=1.0, hatch=False)
    s += circ(x, y, r, ("#fff2dc", "#cdb894", "#7d5a48"), sw=1.8, sh=r * 0.16, hl=r * 0.08, hatch=False)
    for pts in (((-0.72, -0.3), (-0.4, -0.18), (-0.22, -0.3)), ((-0.8, 0.12), (-0.5, 0.1), (-0.3, 0.24), (-0.14, 0.2)), ((-0.45, 0.62), (-0.2, 0.48), (-0.05, 0.52))):
        s += brush([(x + r * a, y + r * b) for a, b in pts], r * 0.09, "#b3222a", taper=(1, 0))
    ix = x + r * 0.34
    s += flat(ell_d(ix, y, r * 0.60, r * 0.66), INK) + flat(ell_d(ix, y, r * 0.52, r * 0.58), "#8f0d16") + flat(ell_d(ix + r * 0.02, y, r * 0.43, r * 0.48), RED)
    s += flat(ell_d(ix - r * 0.04, y - r * 0.04, r * 0.28, r * 0.32), "#ff8a6a") + flat(ell_d(ix + r * 0.05, y, r * 0.13, r * 0.36), INK)
    s += line(f"M{ix - r * 0.56},{y} H{ix - r * 0.3} M{ix + r * 0.36},{y} H{ix + r * 0.54} M{ix},{y - r * 0.6} V{y - r * 0.42} M{ix},{y + r * 0.42} V{y + r * 0.6}", 1.1, "#ffd0c0")
    s += flat(ell_d(ix - r * 0.2, y - r * 0.24, r * 0.09, r * 0.08), "#ffffff")
    # armoured lids: heavy frown above, lower lid below
    q = lambda a, k=1.0: (x + r * k * math.cos(math.radians(a)), y + r * k * math.sin(math.radians(a)))
    up = [q(a, 1.12) for a in range(172, 341, 14)] + [(x + r * 1.12, y - r * 0.34), (x + r * 0.55, y - r * 0.40), (x - r * 0.1, y - r * 0.52), (x - r * 0.75, y - r * 0.28)]
    s += poly(up, "gunmetal", sw=1.6, sh=r * 0.1, hl=r * 0.08, hatch=False)
    lo = [q(a, 1.12) for a in range(172, 24, -14)] + [(x + r * 0.95, y + r * 0.44), (x + r * 0.35, y + r * 0.62), (x - r * 0.3, y + r * 0.5), (x - r * 0.8, y + r * 0.22)]
    s += poly(lo, "gunmetal", sw=1.6, sh=r * 0.12, hl=r * 0.06, hatch=False)
    s += rivets([q(a, 0.94) for a in (200, 232, 268, 304)] + [q(a, 0.94) for a in (140, 106, 72)], max(1.0, r * 0.07), "gold")
    if prime:
        for i, a in enumerate((206, 234, 262, 290, 318)):
            L = (1.42, 1.56, 1.68, 1.56, 1.42)[i]
            s = poly([q(a - 9, 1.05), q(a + 2, L), q(a + 9, 1.05)], "gold", sw=1.4, sh=1.0, hatch=False) + s
    return s


def nerves(x, y, r):
    """Optic nerve cables trailing behind the eye."""
    s = ""
    for dy, L, c, w in ((0.42, 1.5, 0.75, 2.2), (-0.25, 1.75, -0.3, 2.2), (0.1, 2.1, 0.45, 3.0)):
        s += tube(f"M{x - r * 0.7:.1f},{y + r * dy:.1f} Q{x - r * 1.5:.1f},{y + r * (dy - 0.2):.1f} {x - r * (0.7 + L * 0.72):.1f},{y + r * (dy + c):.1f}", w, "flesh" if w < 3 else CABLE, sw=1.1)
    return s


def deadeye(prime):
    base, m = tripod(3)
    m += 2
    x1 = 84 if prime else 79
    s = rails(m, 6, x1, 1.9, 3.7, "gunmetal", 3.4, 1.7)
    for x in ((44, 56, 68) if not prime else (42, 53, 64, 75)):
        s += poly([(x - 2.2, m - 7.2), (x + 2.2, m - 9.4), (x + 2.2, m + 7.2), (x - 2.2, m + 9.4)], "gold", sw=1.3, sh=0.9, hatch=False)
    s += fins(16, 34, 6, m, 12, 8.5, "gunmetal") + line(f"M14.6,{m - 12.4} L35.4,{m - 8.6}", 3.4) + line(f"M14.6,{m - 12.4} L35.4,{m - 8.6}", 1.5, tones("gold")[1])
    s += blob([(-12, m - 6), (-34, m - 7), (-44, m - 10), (-42, m + 2), (-45, m + 13), (-36, m + 10), (-26, m + 5), (-12, m + 6)], "gunmetal", tension=0.25, sh=1.6)
    s += line(f"M-41,{m - 7} L-33,{m - 4.4} H-18", 1.2, tones("gold")[1])
    s += blob([(-20, m - 8), (-8, m - 11.5), (9, m - 11), (15, m - 6), (15, m + 6), (9, m + 11), (-14, m + 11), (-20, m + 7)], "gunmetal", tension=0.3, sh=1.9)
    s += bigskull(-3.5, m, 7.6) + rivets([(-16, m + 6), (10.6, m + 6), (11, m - 5)], 1.1, "gold")
    s += poly([(-9, m + 11), (-1, m + 11), (-4, m + 21), (-11, m + 21)], "gunmetal", sh=1.2, hatch=False)
    s += tube(f"M8,{m + 11} Q14,{m + 20} 25,{m + 16} Q33,{m + 13} 32,{m + 8}", 3.0, CABLE, sw=1.2)
    s += poly([(-8, m - 11), (6, m - 11), (3, m - 16), (-5, m - 16)], "gold", sw=1.3, sh=0.9, hatch=False) + glow(-1, m - 16.5, 1.6, RED)
    r = 16.5 if prime else 13.0
    ex, ey = 0, m - (41 if prime else 34)
    layers = [layer("base", base, 0), layer("turret", s, 2, (0, m), aim=True, recoil=10),
              layer("heat", _heat(m, 16, 34, 6, 7), 3, (26, m), "turret", glow=0.1, glow_speed=2.4),
              layer("nerves", nerves(ex, ey, r), 5, (ex - r * 0.6, ey), "eye", sway=0.12, sway_speed=2.6),
              layer("eye", eyeball(ex, ey, r, prime), 6, (ex, ey), aim=True, bob=2.2, bob_speed=2.0, fire_scale=1.12)]
    if prime:
        for i in range(3):
            layers.append(layer(f"drone{i}", drone(-1, m - 16.5), 7 + i * 0.01, (-1, m - 16.5), orbit=(44, 15), orbit_speed=1.4, orbit_phase=i * math.tau / 3))
        layers.append(layer("aura", aura(44, 20), -2, (0, 5), glow=0.35, glow_speed=3))
    return {"layers": layers, "muzzles": [[x1 + 2, m]]}


def drone(x, y):
    """Little spotter lens that circles the gun."""
    s = "".join(poly([(x + f * 4, y - 1.8), (x + f * 9.5, y - 4.4), (x + f * 4, y + 2.2)], "gold", sw=1.1, sh=0.6, hatch=False) for f in (-1, 1))
    return s + lens(x, y, 5.6, "gunmetal")


def aura(rx, ry, y=5):
    """Targeting ring on the ground."""
    d = ell_d(0, y, rx, ry)
    s = line(d, 5, RED, opacity=0.25) + line(d, 1.7, RED)
    for a in (0, 90, 180, 270):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += line(f"M{rx * c * 0.9:.1f},{y + ry * q * 0.9:.1f} L{rx * c * 1.12:.1f},{y + ry * q * 1.12:.1f}", 2.4, RED)
    return s


# ------------------------------------------------------------------ 4b / 5b: Executioner

def guillotine(m, x, w, h, drop, prime):
    """Frame round the muzzle. Returns (frame svg, blade svg)."""
    top = m - h
    s = ""
    for q in (x, x + w):
        s += rect(q - 2.6, top, 5.2, h + 13, FRAME, r=0.6, sw=1.5, sh=1.2, hatch=False)
        s += line(f"M{q},{top + 6} V{m - 11}", 1.2)
    s += rect(x - 6, top - 5, w + 12, 6.4, FRAME, r=1, sw=1.6, sh=1.4, hatch=False)
    for q in (x - 3, x + w + 3):
        s += poly([(q - 3, top - 5), (q + (2 if q > x else -2), top - 13), (q + 3, top - 5)], "iron", sw=1.2, sh=0.7, hatch=False)
    # lunette: the collar the barrel is locked in
    s += rect(x - 5, m - 9.4, w + 10, 8.4, "iron", r=1, sw=1.5, sh=1.2, hatch=False) + rect(x - 5, m + 1, w + 10, 10, "iron", r=1, sw=1.5, sh=1.4, hatch=False)
    s += rivets([(x - 1.6, m - 5.4), (x + w + 1.6, m - 5.4), (x - 1.6, m + 6.4), (x + w + 1.6, m + 6.4)], 1.1)
    # the blade runs in front of the posts and is wider than the frame
    b0, l, r = top + 4, x - 5.5, x + w + 5.5
    b = line(f"M{x + w / 2},{top - 1} V{b0 + 3}", 3.4) + line(f"M{x + w / 2},{top - 1} V{b0 + 3}", 1.5, tones("bone")[1])
    e0, e1 = (l, b0 + drop * 0.42), (r, b0 + drop)
    b += poly([(l + 3, b0), (r - 3, b0), (r, b0 + 4), e1, e0, (l, b0 + 4)], ("#e6ebee", "#a3abb1", "#565d64"), sw=1.7, sh=1.1, hl=1.2, hatch=False)
    b += poly_s([(l, e0[1] - 4.4), (r, e1[1] - 4.4), e1, e0], "#f2f5f6") + line(f"M{l},{e0[1] - 4.4} L{r},{e1[1] - 4.4}", 1.0)
    at = lambda t, up: (l + (r - l) * t, e0[1] + (e1[1] - e0[1]) * t - up)  # noqa: E731
    b += poly_s([at(0.40, 0), at(0.52, 4.4), at(0.60, 3.2), at(0.68, 8.4), at(0.76, 5.6), at(0.86, 11.5), at(0.93, 7.2), at(1, 9), at(1, 0)], "#a8161c")
    b += rivets([(l + 5, b0 + 4.2), (x + w / 2, b0 + 4.2), (r - 5, b0 + 4.2)], 1.2, "iron")
    b += line(f"M{l + 4},{b0 + drop * 0.27} l5,2.2 M{l + 11},{b0 + drop * 0.42} l7,3", 0.8)
    return s, b


def hood(m, k=1.0):
    """The headsman: a crimson hood pulled over the breech, facing right."""
    P = lambda *a: [(x * k, m + y * k) for x, y in a]
    s = blob(P((-30, 10), (-27, -8), (-23, -24), (-33, -35), (-13, -33), (6, -25), (15, -13), (17, 0), (13, 11), (4, 8), (-6, 13), (-16, 8), (-22, 14)), HOOD, tension=0.55, sh=2.2, hl=1.4)
    s += brush(P((-24, -23), (-19, -14), (-21, -2), (-18, 7)), 2.0) + brush(P((-14, -29), (-9, -20), (-12, -12)), 1.6) + brush(P((-7, 8), (-6, 1), (-9, -5)), 1.6)
    # eye slits
    for x, y, r in ((-2.5, -11.5, 1.3), (11, -10.5, 1.0)):
        s += poly_s(P((x - 6.4 * r, y - 3.4 * r), (x + 5.4 * r, y - 0.4 * r), (x + 3.4 * r, y + 4.2 * r), (x - 4.4 * r, y + 3.2 * r)), INK)
        s += poly_s(P((x - 4.0 * r, y - 0.9 * r), (x + 4.0 * r, y + 0.7 * r), (x + 2.2 * r, y + 2.8 * r), (x - 2.8 * r, y + 2.0 * r)), RED)
        s += poly_s(P((x - 1.2 * r, y + 0.2 * r), (x + 1.8 * r, y + 0.7 * r), (x + 1.0 * r, y + 1.8 * r), (x - 1.0 * r, y + 1.5 * r)), "#ffe0d0")
    s += "".join(line("M%.1f,%.1f L%.1f,%.1f" % (*P((x, y0))[0], *P((x + 0.6, y0 + 3.6))[0]), 1.2) for x, y0 in ((1, -1), (4.6, -0.6), (8.2, -0.4)))
    return s


def executioner(prime):
    base, m = tripod(3)
    k = 1.14 if prime else 1.0
    x1 = 80 if prime else 75
    s = blob([(-16, m - 8), (-36, m - 9), (-47, m - 5), (-47, m + 9), (-36, m + 11), (-16, m + 9)], "gunmetal", tension=0.25, sh=1.8)
    s += rect(-50, m - 8, 6, 20, "iron", r=1, sh=1.2, hatch=False) + "".join(rect(x, m - 9.5, 4, 20, "iron", r=1, sw=1.2, sh=1, hatch=False) for x in (-38, -30))
    # heavy square barrel with a red channel
    s += rect(6, m - 7.6 * k, x1 - 14, 15.2 * k, "gunmetal", sh=1.7) + line(f"M8,{m} H{x1 - 6}", 5.2) + line(f"M8,{m} H{x1 - 6}", 2.4, RED) + line(f"M8,{m} H{x1 - 10}", 0.8, "#ffd0c0")
    s += poly([(x1 - 10, m - 9 * k), (x1, m - 11 * k), (x1 + 4, m - 4), (x1 - 2, m), (x1 + 4, m + 4), (x1, m + 11 * k), (x1 - 10, m + 9 * k)], "iron", sh=1.3, hatch=False)
    s += fins(17, 32, 5, m, 13 * k, 12 * k, "iron")
    s += blob([(-20, m - 9), (6, m - 13), (15, m - 9), (15, m + 9), (8, m + 13), (-14, m + 13), (-20, m + 9)], "gunmetal", tension=0.3, sh=2.0)
    s += poly([(-9, m + 13), (0, m + 13), (-3, m + 24), (-11, m + 24)], "gunmetal", sh=1.2, hatch=False) + rivets([(-14, m + 8.6), (-4, m + 9.6), (6, m + 9)], 1.2)
    s += tube(f"M8,{m + 12} Q14,{m + 23} 25,{m + 19} Q32,{m + 16} 30,{m + 11}", 3.2, CABLE, sw=1.2)
    gx, gw, gh, dr = (41, 25, 45, 38) if prime else (43, 20, 39, 32)
    frame, blade = guillotine(m, gx, gw, gh, dr, prime)
    layers = [layer("base", base, 0), layer("turret", s, 2, (0, m), aim=True, recoil=12),
              layer("heat", _heat(m, 17, 32, 5, 9), 3, (24, m), "turret", glow=0.1, glow_speed=2.4),
              layer("frame", frame, 3.2, (gx + gw / 2, m), "turret"),
              layer("blade", blade, 3.3, (gx + gw / 2, m - gh), "turret", bob=0.8, bob_speed=1.6, fire_move=(0, 11)),
              layer("hood", hood(m, k), 4, (-8, m), "turret", pulse=0.018, pulse_speed=2.2, fire_scale=1.08),
              layer("chain", _chain(gx + gw + 3, m + 12, 3), 1.8, (gx + gw + 3, m + 10), "turret", sway=0.16, sway_speed=2.7)]
    if prime:
        layers.append(layer("chain2", _chain(gx - 2, m + 12, 2), 1.7, (gx - 2, m + 10), "turret", sway=0.16, sway_speed=2.2, sway_phase=1.0))
        cape = blob([(-22, m - 26), (-37, m - 24), (-48, m - 17), (-61, m - 19), (-55, m - 11), (-63, m - 5), (-51, m - 4), (-54, m + 6), (-42, m + 1), (-34, m + 9), (-20, m + 6)],
                    HOOD, tension=0.45, sh=2.0) + brush([(-24, m - 17), (-38, m - 14), (-50, m - 11)], 1.8) + brush([(-22, m - 6), (-34, m - 5), (-45, m - 2)], 1.6)
        layers.append(layer("cape", cape, 2.5, (-24, m - 8), "turret", sway=0.09, sway_speed=2.8))
        layers.append(layer("crown", group(spikes(-7 * k, m - 35.5 * k), rot=13, about=(-7 * k, m - 35.5 * k)), 5, (-7 * k, m - 35.5 * k), "turret", bob=1.4, bob_speed=2.4))
        for i in range(4):
            layers.append(layer(f"trophy{i}", bigskull(0, -3.6, 6.6), 7 + i * 0.01, (0, -3.6), orbit=(46, 16), orbit_speed=1.2, orbit_phase=i * math.tau / 4))
        layers.append(layer("aura", aura(44, 20), -2, (0, 5), glow=0.35, glow_speed=3))
    return {"layers": layers, "muzzles": [[x1 + 5, m]]}


def spikes(x, y):
    """Iron crown that floats over the hood."""
    p = [(x - 14, y + 4), (x - 19, y - 9), (x - 9, y - 3), (x - 7, y - 16), (x, y - 5), (x + 7, y - 16), (x + 9, y - 3), (x + 19, y - 9), (x + 14, y + 4)]
    return poly(p, "gold", sw=1.6, sh=1.4, hatch=False) + glow(x, y - 0.6, 2.2, RED) + rivets([(x - 8.4, y + 1), (x + 8.4, y + 1)], 1.2, "blood")


STATES = {"1": lambda: rifle(1), "2": lambda: rifle(2), "3": lambda: rifle(3), "4a": lambda: deadeye(False), "5a": lambda: deadeye(True),
          "4b": lambda: executioner(False), "5b": lambda: executioner(True)}
