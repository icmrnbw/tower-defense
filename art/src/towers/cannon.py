"""Cannon: bear-trap bombard on a fire ring -> beast-headed fortress gun -> mortar fan / siege howitzer.

The gun ("turret") aims; its lower jaw, throat fire and the red-hot ball in the mouth are children of it.
"""
import math

from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, limb, line, poly, poly_d, poly_s, rect, rivets,
                 shape, skull, smooth_d, tones, tube)
from towers.silo import drum, fit, on_wall, puffs, wall_d

EMBER = "#ff7a14"
HOT = "#ffe08a"
PIG_IRON = ("#c3cad2", "#737c87", "#363c45")   # lighter than "iron", so the level 2 head stands out from the gun


# ---------------------------------------------------------------- bases

def flames(x, y, w, h, n=3):
    """Hard-edged comic fire on y, w wide."""
    def tongue(k, col):
        p = [(x - w / 2 * k, y)]
        for i in range(n):
            u = -1 + (2 * i + 1) / n
            p += [(x + (u - 0.6 / n) * w / 2 * k, y - h * 0.34 * k), (x + (u + 0.25 / n) * w / 2 * k, y - h * k * (1.0 if i % 2 == n // 2 % 2 else 0.68)),
                  (x + (u + 0.7 / n) * w / 2 * k, y - h * 0.3 * k)]
        return flat(poly_d(p + [(x + w / 2 * k, y)]), col)
    return tongue(1.0, "#c9281e") + tongue(0.78, EMBER) + tongue(0.46, HOT)


def merlons(y, r, mat, w, h, n, q=0.46, front=True):
    """Battlements along the rim: the back ones or the front ones."""
    s = ""
    angs = [180 - 180 * (i + 0.5) / n for i in range(n)] if front else [180 + 180 * (i + 0.5) / n for i in range(n)]
    for a in sorted(angs, key=lambda a: math.sin(math.radians(a))):
        x, yy = r * math.cos(math.radians(a)), y + r * q * math.sin(math.radians(a))
        k = 0.45 + 0.55 * abs(math.sin(math.radians(a)))
        s += rect(x - w * k / 2, yy - h, w * k, h + 2.5, mat, r=0.8, sw=1.5, sh=1.3, hl=1.1, hatch=False)
    return s


def stack(x, y0, y1, w, mat="rust"):
    """Chimney behind the gun."""
    s = poly([(x - w * 0.62, y0), (x - w * 0.45, y1), (x + w * 0.45, y1), (x + w * 0.62, y0)], mat, sh=1.6)
    return s + rect(x - w * 0.62, y1 - 3.4, w * 1.24, 4.6, "iron", r=0.8, sw=1.5, sh=1) + rect(x - w * 0.6, (y0 + y1) / 2 - 1, w * 1.2, 2.6, "iron", sw=1, sh=0.6)


def smoke(x, y, k=1.0):
    return puffs([(x - 1 * k, y - 11 * k, 5 * k), (x + 3.4 * k, y - 5.6 * k, 4 * k), (x - 5 * k, y - 16 * k, 3.6 * k), (x, y - 1.6 * k, 2.4 * k)], ("#8d8577", "#5a544b", "#25221e"))


def grate(x, y, w, h):
    """Furnace mouth: (dark arch, fire and glowing bars)."""
    d = f"M{x - w / 2},{y} V{y - h * 0.55} Q{x - w / 2},{y - h} {x},{y - h} Q{x + w / 2},{y - h} {x + w / 2},{y - h * 0.55} V{y} Z"
    a = shape(d, "iron", sw=3.2, sh=0, hl=0) + line(d, 2.6, tones("rust")[1]) + flat(d, "#3a0d04")
    return a


# ---------------------------------------------------------------- the gun

def barrel(x0, x1, y, h0, h1, mat, hoops, hoop_mat, staves=0):
    """Tapered gun body from the breech x0 to x1, half heights h0 and h1."""
    d = (f"M{x1},{y - h1} L{x0 + 4},{y - h0} C{x0 - h0 * 0.55},{y - h0} {x0 - h0 * 0.55},{y + h0} {x0 + 4},{y + h0} L{x1},{y + h1} Z")
    s = circ(x0 - h0 * 0.55, y, h0 * 0.34, hoop_mat, sh=1.2) + shape(d, mat, sh=h0 * 0.24, hl=1.7)
    for i in range(1, staves):
        t = -1 + 2 * i / staves
        s += line(f"M{x0 - 2 + abs(t) * 4},{y + t * h0} L{x1},{y + t * h1}", 1.1)
    for x in hoops:
        h = h0 + (h1 - h0) * (x + 2.4 - x0) / (x1 - x0) + 1.5
        s += rect(x, y - h, 5, 2 * h, hoop_mat, r=1.6, sw=1.5, sh=1.2, hl=1.2, hatch=False) + rivets([(x + 2.4, y - h * 0.55), (x + 2.4, y + h * 0.42)], 1.0)
    return s


def teeth(p0, p1, n, h, side=1, mat="bone", lean=0.0):
    """Row of fangs along p0-p1, pointing to its right-hand side (side=1) or left (-1)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy * side, ux * side
    s = ""
    for i in range(n):
        a, b = L * i / n, L * (i + 0.92) / n
        k = h * (1.0 if i in (0, n - 1) else 0.72) if n > 2 else h
        m = (a + b) / 2 + lean
        s += poly([(x0 + ux * a, y0 + uy * a), (x0 + ux * m + nx * k, y0 + uy * m + ny * k), (x0 + ux * b, y0 + uy * b)], mat, sw=1.0, sh=0.5, hl=0.6, hatch=False)
    return s


def ball(x, y, r, hot=True):
    s = circ(x, y, r, "obsidian", sh=r * 0.3, hatch=False)
    if hot:
        s += flat(ell_d(x + r * 0.16, y, r * 0.72, r * 0.72), EMBER) + flat(ell_d(x + r * 0.26, y - r * 0.06, r * 0.4, r * 0.4), HOT)
        s += line(f"M{x - r * 0.7},{y - r * 0.2} L{x - r * 0.1},{y + r * 0.1} L{x + r * 0.1},{y + r * 0.8}", 1.0)
    return s


def beast(x, y, k, level):
    """Beast-head muzzle, neck at (x, y), about 38*k long. Returns (upper head, lower jaw, throat, hinge)."""
    def P(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    skin = PIG_IRON if level == 2 else "bone"
    th = flat(poly_d(P([(-4, -10), (24, -12), (30, -5), (28, 9), (22, 14), (-4, 12)])), INK)
    fire = flat(smooth_d(P([(-3, -6), (10, -7.5), (21, -5), (17, 0), (22, 5), (10, 8.5), (-3, 7)])), "#c9281e") + flat(smooth_d(P([(-3, -4), (8, -5), (15, -2), (12, 1), (15, 4), (7, 6), (-3, 5)])), EMBER) + flat(smooth_d(P([(-3, -2), (6, -2.6), (9, 0.6), (5, 3.4), (-3, 3)])), HOT)
    # lower jaw
    lo = teeth(P([(12, 8.4)])[0], P([(33, 6.4)])[0], 4, 6.4 * k, -1, lean=1.0 * k)
    lo += blob(P([(-6, 3), (4, 7), (18, 9.4), (31, 5.6), (36, 8), (34, 13.6), (22, 18.5), (6, 18), (-6, 13)]), skin, tension=0.7, sh=2.2 * k, hl=1.4)
    lo += brush(P([(2, 12), (12, 14), (24, 13)]), 1.8)
    if level > 2:
        lo += poly(P([(28, 14.5), (33, 23), (22, 17)]), "gold", sw=1.4, sh=0.8, hatch=False)
    # upper head
    up = ""
    if level > 2:
        up += shape(smooth_d(P([(9, -16), (-2, -25), (-17, -29), (-29, -25), (-17, -22.5), (-8, -17), (-2, -11)])), "gold", sh=1.8 * k, hl=1.5)
    else:
        up += poly(P([(7, -16), (-10, -27), (-4, -13)]), "rust", sh=1.4)
    up += teeth(P([(11, -5)])[0], P([(35, -5.5)])[0], 5, 7.0 * k, 1, lean=1.0 * k)
    up += blob(P([(-7, -2), (-8, -13), (2, -18.6), (15, -19.6), (20, -14.6), (30, -15), (38, -12.4), (39.5, -7), (35, -4.4), (22, -5.4), (10, -3), (2, 1)]), skin, tension=0.62, sh=2.4 * k, hl=1.7)
    ex, ey = P([(15.6, -11.6)])[0]
    up += eye(ex, ey, 3.0 * k, EMBER, 0.32) + brush(P([(5, -16.4), (14, -16), (23, -10.6)]), 3.6 * k)
    up += flat(ell_d(*P([(35, -10.4)])[0], 1.7 * k, 1.1 * k, 30), INK) + brush(P([(26, -13), (29, -10.4), (28, -7)]), 1.4) + brush(P([(3, -9), (7, -6), (10, -4.4)]), 1.6)
    if level == 2:
        up += rivets(P([(-3, -13), (-3.4, -7), (3, -13.6)]), 1.1)
    else:
        up += line("M%.1f,%.1f l%.1f,%.1f l%.1f,%.1f l%.1f,%.1f" % (*P([(0, -17.4)])[0], 2 * k, 4 * k, -2.4 * k, 2 * k, 2 * k, 3 * k), 1.0)
    return up, lo, th, fire, P([(-1, 5)])[0]


# ---------------------------------------------------------------- states

def cannon1():
    m = -19
    b = ell(0, 6, 26, 13, "fur", sh=1.6)
    for x, y, h, f in ((-24, 4, 17, -1), (-17, -4, 14, -0.7), (24, 3, 14, 1)):
        b += poly([(x - 3, y), (x + 5 * f - 1, y - h), (x + 3.4, y)], "wood", sh=1.2)
    b += "".join(limb((sx * 15, 7), (sx * 5, -20), 6.4, 5.4, "wood") for sx in (-1, 1)) + line("M-13,-3 L13,-3", 6) + line("M-13,-3.4 L13,-3.4", 2.6, tones("wood")[1])
    fire = flames(0, 13, 27, 17)
    st = ""
    for x, y, rx, ry, r in ((-22, 8, 7, 5.6, -20), (22, 8, 7, 5.4, 16), (-14, 14.6, 7.4, 5.6, 8), (13, 15, 8, 5.8, -8), (-1, 17.4, 7.4, 5, 0)):
        st += ell(x, y, rx, ry, "stone", rot=r, sh=1.8, hl=1.3)
    st += skull(-22, 1, 4.2)
    st += circ(23, 1, 3.6, "obsidian", sh=1) + circ(27, 6.4, 3.6, "obsidian", sh=1)
    g = barrel(-17, 17, m, 10.5, 9, "wood", (-14, -2, 10), "iron", staves=5)
    g += ell(18.5, m, 4, 10.4, "iron", sh=1) + flat(ell_d(19, m, 2.8, 8), INK)
    g += flat(ell_d(19.2, m, 2, 6), "#c9281e")
    trap_u = teeth((16, m - 8.6), (31, m - 6.4), 3, 6.4, 1, "steel") + poly([(7, m - 12.5), (18, m - 14), (32, m - 9.4), (31, m - 5.8), (17, m - 8), (8, m - 8.6)], "rust", sh=1.2, hl=1.2)
    trap_l = teeth((16, m + 8.6), (31, m + 6.4), 3, 6.4, -1, "steel") + poly([(7, m + 12.5), (18, m + 14), (32, m + 9.4), (31, m + 5.8), (17, m + 8), (8, m + 8.6)], "rust", sh=1.2, hl=1.2)
    trap_u += rivets([(13, m - 11)], 1.3)
    trap_l += rivets([(13, m + 11)], 1.3)
    fuse = brush([(-15, m - 9), (-19, m - 15), (-15, m - 19)], 2.8, "#c9b58a", taper=(1, 1)) + glow(-15, m - 19.5, 2.6, EMBER, HOT)
    return {"layers": [layer("base", b, 0), layer("fire", fire, 1, (0, 12), pulse=0.1, pulse_speed=8, glow=0.75, glow_speed=6), layer("stones", st, 1.5),
                       layer("turret", g, 2, (0, m), aim=True, recoil=7.5),
                       layer("ball", ball(21.5, m, 6), 3, (21, m), "turret", reload=(-13, 0)),
                       layer("jaw_u", trap_u, 4, (10, m - 10), "turret", sway=0.05, sway_speed=3), layer("jaw_l", trap_l, 4, (10, m + 10), "turret", sway=0.05, sway_speed=3, sway_phase=3.1),
                       layer("fuse", fuse, 5, (-15, m - 9), "turret", sway=0.08, sway_speed=5)],
            "muzzles": [[32, m]]}


def fort(level):
    """Round gun fortress. Returns (static svg, fire svg, fire pivot, gun height)."""
    y0, r0, y1, r1, mat, mer, slab, s0 = {
        2: (-7, 26, 9, 28, "iron", "rust", "stone", (10, 30.5, 13, 31.5)),
        3: (-9, 28, 9, 30.5, "gunmetal", "gold", "stone", (10, 33.5, 14, 35))}[level]
    s = ell(0, s0[0], s0[1], s0[1] * 0.46, slab, sh=1)
    s += merlons(y0, r0 - 1, mat, 10, 6, 5, front=False)
    s += ell(0, y0, r0, r0 * 0.46, mat, sh=0.8, hl=1.6, hatch=False) + flat(ell_d(0, y0 + 1, r0 - 4, (r0 - 4) * 0.46), INK)
    s += drum(s0[0], s0[1], s0[2], s0[3], slab, sh=0.8) + drum(y0, r0, y1, r1, mat)
    s += line(wall_d(y0 + 8, r0 + 0.7, y0 + 8.1, r0 + 0.7), 1.0)
    s += merlons(y0, r0, mer, 11, 6.5, 6)
    return s, m_of(level)


def m_of(level):
    return {2: -23, 3: -26}[level]


def cannon2():
    s, m = fort(2)
    st = stack(-21, -8, -42, 8, "rust")
    s += grate(0, 20.5, 17, 14) + rivets([on_wall(a, -7, 27, 9, 29, 0.75) for a in (156, 142, 38, 24)], 1.2)
    fire = flames(0, 20, 14, 11) + "".join(line(f"M{x},8.6 V20.4", 2.2) for x in (-4, 0.2, 4.4))
    g = barrel(-19, 10, m, 13, 11.5, "iron", (-13, 1), "rust")
    g += rect(-8, m - 6, 8, 12, "gunmetal", sh=1.4) + glow_line(f"M-6,{m - 2.6} H-2 M-6,{m + 0.6} H-2 M-6,{m + 3.8} H-2", EMBER, 1.5, HOT)
    up, lo, th, fi, h = beast(8, m - 0.5, 0.86, 2)
    return {"layers": [layer("stack", st, 0.5), layer("base", s, 1), layer("smoke", smoke(-21, -47, 0.8), 0.4, (-21, -45), bob=2, bob_speed=1.8, pulse=0.1, pulse_speed=2.2, fire_scale=1.5),
                       layer("fire", fire, 1.5, (0, 20), pulse=0.05, pulse_speed=9, glow=0.7, glow_speed=6),
                       layer("throat", th + fi, 2, (8, m), "turret", glow=0.6, glow_speed=5), layer("ball", ball(20, m + 0.6, 6), 3, (20, m), "turret", reload=(-16, 0)),
                       layer("jaw", lo, 4, h, "turret", sway=0.07, sway_speed=2.4, fire_move=(-1, 4)),
                       layer("turret", g + up, 5, (0, m), aim=True, recoil=8)],
            "muzzles": [[40, m]]}


def cannon3():
    s, m = fort(3)
    st = stack(-23, -8, -50, 9, "iron") + stack(-13, -10, -44, 7, "iron")
    s += grate(0, 21.5, 20, 16)
    for f in (-1, 1):
        s += limb((13 * f, 22), (15 * f, 4), 5, 3.4, "gold", sw=1.5) + poly([(12 * f, 6), (19 * f, 6), (17 * f, -3)], "gold", sh=0.9, hatch=False)
    s += skull(0, 5, 5.6)
    s += rivets([on_wall(a, -9, 29, 9, 31, 0.75) for a in (160, 148, 32, 20)], 1.3)
    fire = flames(0, 21, 17, 12) + "".join(line(f"M{x},10 V21.4", 2.4) for x in (-5, 0.2, 5.4))
    g = barrel(-22, 10, m, 15, 13, "gunmetal", (-16, 1), "gold")
    g += rect(-9, m - 8, 9, 16, "obsidian", sh=1.4) + glow_line(f"M-7,{m - 4.4} H-2.4 M-7,{m - 0.4} H-2.4 M-7,{m + 3.6} H-2.4", EMBER, 1.7, HOT)
    g += poly([(-18, m - 13), (-32, m - 21), (-24, m - 6)], "gold", sh=1.4) + poly([(-18, m + 13), (-32, m + 21), (-24, m + 7)], "gold", sh=1.4)
    up, lo, th, fi, h = beast(8, m - 0.5, 1.0, 3)
    return {"layers": [layer("stack", st, 0.5), layer("base", s, 1), layer("smoke", smoke(-22, -55, 0.95), 0.4, (-22, -53), bob=2, bob_speed=1.8, pulse=0.1, pulse_speed=2.2, fire_scale=1.5),
                       layer("fire", fire, 1.5, (0, 21), pulse=0.05, pulse_speed=9, glow=0.7, glow_speed=6),
                       layer("throat", th + fi, 2, (8, m), "turret", glow=0.6, glow_speed=5), layer("ball", ball(22, m + 0.6, 7), 3, (22, m), "turret", reload=(-18, 0)),
                       layer("jaw", lo, 4, h, "turret", sway=0.07, sway_speed=2.4, fire_move=(-1, 5)),
                       layer("turret", g + up, 5, (0, m), aim=True, recoil=9.5)],
            "muzzles": [[46, m]]}


def keep(level, side):
    """Fortress of the final tiers: wider, bone slab, turntable; level 5 has a skull furnace. Returns (svg, fire svg)."""
    slab = "stone" if level == 4 else "bone"
    y0, r0, y1, r1 = -9, 30, 9, 32
    s = ell(0, 10, 35, 16, slab, sh=1)
    s += merlons(y0, r0 - 1, "gunmetal", 10, 6, 5, front=False)
    s += ell(0, y0, r0, r0 * 0.46, "gunmetal", sh=0.8, hl=1.6, hatch=False) + flat(ell_d(0, y0 + 1, r0 - 4, (r0 - 4) * 0.46), INK)
    s += group(drum(0, 19, 11, 21, "iron", sh=1.2) + ell(0, 0, 19, 19 * 0.46, "gold", sh=1, hatch=False), 0, y0 - 9)
    s += drum(10, 35, 14, 36, slab, sh=0.8) + drum(y0, r0, y1, r1, "gunmetal")
    s += line(wall_d(y0 + 8, r0 + 0.7, y0 + 8.1, r0 + 0.7), 1.0) + merlons(y0, r0, "gold", 11.5, 6.8, 6)
    for f in (-1, 1):
        x, y = on_wall(90 - 52 * f, y0, r0, y1, r1, 0.62)
        s += circ(x, y, 4, "iron", sh=1.2) + flat(ell_d(x, y, 2.2, 2.2), EMBER) + flat(ell_d(x - 0.3, y - 0.3, 1, 1), HOT)
    if level == 4:
        s += grate(0, 22, 20, 16)
        for f in (-1, 1):
            s += limb((13 * f, 22.4), (15 * f, 4), 5, 3.4, "gold", sw=1.5) + poly([(12 * f, 6), (19 * f, 6), (17 * f, -3)], "gold", sh=0.9, hatch=False)
        s += skull(0, 5, 5.8)
        return s, flames(0, 21.4, 17, 12) + "".join(line(f"M{x},10 V21.8", 2.4) for x in (-5, 0.2, 5.4))
    for f in (-1, 1):
        s += shape(smooth_d([(9 * f, -2), (17 * f, -5), (23 * f, -15), (25.5 * f, -7), (21 * f, 3), (11 * f, 5)]), "gold", sw=1.6, sh=1.4, hl=1.3)
    s += blob([(-13.5, 3), (-11, -7), (0, -10.5), (11, -7), (13.5, 3), (11.5, 9), (12.5, 20), (8, 23.5), (-8, 23.5), (-12.5, 20), (-11.5, 9)], "bone", tension=0.75, sh=2.0, hl=1.7)
    d = "M-8.6,22 L-8.8,13.4 Q0,8.8 8.8,13.4 L8.6,22 Q0,25 -8.6,22 Z"
    s += shape(d, "#3a0d04", sw=1.2, sh=0, hl=0) + poly_s([(0, 4.6), (-2.4, 9), (2.4, 9)], INK)
    s += "".join(flat(ell_d(5.8 * f, 2.6, 4.2, 3.5, -14 * f), INK) + brush([(1.2 * f, 1.4), (6 * f, -2.6), (12 * f, -4)], 2.6) for f in (-1, 1))
    f = flames(0, 22.6, 15, 11) + "".join(poly([(x - 1.7, 11.6 + abs(x) * 0.12), (x, 17), (x + 1.7, 11.6 + abs(x) * 0.12)], "bone", sw=0.9, sh=0.4, hl=0.5, hatch=False) for x in (-6, -2, 2, 6))
    f += "".join(poly([(x - 1.7, 23.4 - abs(x) * 0.12), (x, 18.6), (x + 1.7, 23.4 - abs(x) * 0.12)], "bone", sw=0.9, sh=0.4, hl=0.5, hatch=False) for x in (-4, 0, 4))
    f += eye(-5.8, 2.6, 2.3, EMBER, 0.3) + eye(5.8, 2.6, 2.3, EMBER, -0.3)
    return s, f


def mortar(m, ang, r0, r1, w, mat="iron", trim="gold"):
    """One stubby tube of the fan, leaving the hub at angle ang (degrees, 0 = right)."""
    s = shape(poly_d([(r0, m - w * 0.36), (r1 - 7, m - w * 0.42), (r1, m - w * 0.6), (r1, m + w * 0.6), (r1 - 7, m + w * 0.42), (r0, m + w * 0.36)]), mat, sh=w * 0.13, hl=1.4, hatch=False)
    s += rect(r1 - 13, m - w * 0.52, 4, w * 1.04, trim, r=1, sw=1.4, sh=0.9, hatch=False)
    s += ell(r1, m, w * 0.26, w * 0.62, trim, sh=0.6, hatch=False, sw=1.6) + flat(ell_d(r1 + 0.4, m, w * 0.2, w * 0.46), INK)
    s += flat(ell_d(r1 + 0.5, m, w * 0.16, w * 0.36), EMBER) + flat(ell_d(r1 + 0.6, m, w * 0.09, w * 0.2), HOT)
    return group(s, rot=ang, about=(0, m))


def ember_aura():
    s = line(ell_d(0, 8, 43, 20), 4.6, EMBER, opacity=0.25) + line(ell_d(0, 8, 43, 20), 1.6, EMBER)
    for a in range(0, 360, 24):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += poly_s([(43 * c - 2, 8 + 20 * n), (43 * c + 2, 8 + 20 * n), (45 * c, 8 + 21 * n - 6)], EMBER)
    return s


def war_crown(y, k=1.0):
    """Iron crown with burning tips; y is its lower edge."""
    s = poly([(-13, y), (-16, y - 12), (-8.5, y - 6), (-6, y - 15), (-1, y - 7.5), (0, y - 19), (1, y - 7.5), (6, y - 15), (8.5, y - 6), (16, y - 12), (13, y), (0, y + 2.6)], "gold", sh=1.8)
    s += line(f"M-13.4,{y - 3} Q0,{y} 13.4,{y - 3}", 1.0) + skull(0, y - 3, 4.4)
    s += "".join(glow(x, y - b, 1.7, EMBER, HOT, 2.2) for x, b in ((-16, 13), (-6, 16), (0, 20), (6, 16), (16, 13)))
    return group(s, scale=k, about=(0, y))


def orbs(y):
    """Red-hot cannonballs circling the fortress; at rest they form the jewel on the skull's brow."""
    return [layer(f"orb{i}", ball(0, y, 4.4), 25, (0, y), orbit=(46, 21), orbit_speed=1.5, orbit_phase=i * 1.5708) for i in range(4)]


def chimneys(k):
    return stack(-25, -8, -46 * k, 9, "iron") + stack(-15, -10, -40 * k, 7, "iron")


def bombard(prime):
    """Cluster Bombard: a beast head in a mane of mortars."""
    s, fire = keep(5 if prime else 4, "a")
    m = -34 if prime else -31
    fan = ([(-112, 36, 14.5), (-80, 39, 14.5), (-48, 40, 14.5), (37, 37, 14.5)] if not prime else
           [(-134, 38, 14.5), (-22, 48, 14.5), (23, 48, 14.5), (-106, 43, 15.5), (-78, 46, 15.5), (-50, 48, 15.5), (51, 45, 15.5)])
    layers = [layer("base", s, 1), layer("fire", fire, 1.5, (0, 21), pulse=0.04, pulse_speed=9, glow=0.75, glow_speed=6)]
    muz = []
    for i, (a, r, w) in enumerate(fan):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        layers.append(layer(f"tube{i}", mortar(m, a, 6, r, w, "gunmetal" if prime else "iron"), 2 + i * 0.1, (0, m), "turret", fire_move=(-6 * c, -6 * n)))
        muz.append([round((r + 3) * c, 1), round(m + (r + 3) * n, 1)])
    k = 0.98 if prime else 0.84
    x = 1 if prime else -1
    up, lo, th, fi, h = beast(x, m, k, 3)
    hub = circ(-4, m, 17 * k + 2, "gunmetal", sh=3.4) + line(ell_d(-4, m, 13 * k, 13 * k), 1.2)
    hub += "".join(poly([(-14 * k, m + f * 13 * k), (-33 * k, m + f * 21 * k), (-20 * k, m + f * 4 * k)], "gold", sh=1.3) for f in (-1, 1))
    hub += circ(-14 * k, m, 6 * k, "iron", sh=1.4) + glow(-14 * k, m, 2.8 * k, EMBER, HOT, 2.0)
    layers += [layer("throat", th + fi, 4, (x + 4, m), "turret", glow=0.6, glow_speed=5),
               layer("ball", ball(x + 14 * k, m + 0.6, 6.4 * k), 4.2, (x + 14 * k, m), "turret", reload=(-14, 0)),
               layer("jaw", lo, 4.4, h, "turret", sway=0.07, sway_speed=2.4, fire_move=(-1, 4)),
               layer("turret", hub + up, 5, (0, m), aim=True, recoil=8)]
    muz = [[round(x + 40 * k, 1), m]] + muz
    if prime:
        layers += [layer("crown", war_crown(-90, 0.95), 1.8, (0, -95), bob=1.8, bob_speed=2.2), layer("aura", ember_aura(), -2, (0, 8), glow=0.35, glow_speed=3)] + orbs(-6)
    else:
        layers += [layer("stack", chimneys(1), 0.5), layer("smoke", smoke(-24, -52, 0.95), 0.4, (-24, -50), bob=2, bob_speed=1.8, pulse=0.1, pulse_speed=2.2, fire_scale=1.5)]
    return {"layers": layers, "muzzles": muz}


def howitzer(prime):
    """Siege Howitzer: one endless barrel that slides back through its cradle on pistons."""
    s, fire = keep(5 if prime else 4, "b")
    m = -33 if prime else -31
    k = 1.08 if prime else 0.98
    x = 42 if prime else 38
    hh = 13 if prime else 11.5
    up, lo, th, fi, h = beast(x, m, k, 3)
    rod = 14 if not prime else 16.5
    # sliding part
    b = "".join(limb((-8, m + f * rod), (x - 5, m + f * rod), 3.6, 3.6, "steel", sw=1.4, sh=0.9, hatch=False) for f in (-1, 1))
    b += shape(poly_d([(-12, m - hh), (x + 6, m - hh * 0.8), (x + 6, m + hh * 0.8), (-12, m + hh)]), "gunmetal", sh=3, hl=1.8)
    b += glow_line(f"M3,{m - 1} H{x - 13}", EMBER, 2.2, HOT)
    b += rect(x - 9, m - rod - 3.6, 5.6, 2 * rod + 7.2, "gold", r=1.6, sh=1.4) + rivets([(x - 6.2, m - rod), (x - 6.2, m + rod)], 1.4)
    if prime:
        b += rect(x - 21, m - hh - 0.6, 4.6, 2 * hh + 1.2, "gold", r=1.4, sh=1.2)
    # cradle and breech
    c = ""
    for f in (-1, 1):
        c += rect(-24, m + f * rod - 4.6, 31 if not prime else 29, 9.2, "iron", r=3, sh=1.8) + rect(1, m + f * rod - 5.4, 4.4, 10.8, "gold", r=1.2, sw=1.4, sh=1, hatch=False)
    c += blob([(-35, m - 9), (-28, m - 17), (-9, m - 16), (-1, m - 11), (-1, m + 11), (-9, m + 16), (-28, m + 17), (-35, m + 9)], "gunmetal", tension=0.5, sh=3.8)
    for f in (-1, 1):
        c += poly([(-28, m + f * 14), (-44 - 3 * prime, m + f * (23 + 3 * prime)), (-34, m + f * 5)], "gold", sh=1.4)
        if prime:
            c += poly([(-18, m + f * 16), (-29, m + f * 31), (-9, m + f * 16)], "gold", sh=1.4)
    c += rect(-26, m - 9, 13, 18, "obsidian", r=2, sh=1.4) + glow_line("".join(f"M-23,{m + o} H-16.4 " for o in (-5, 0, 5)), EMBER, 2.1, HOT)
    c += rivets([(-30, m - 6), (-30, m + 6), (-9, m - 11), (-9, m + 11), (-5, m - 5), (-5, m + 5)], 1.4)
    layers = [layer("base", s, 1), layer("fire", fire, 1.5, (0, 21), pulse=0.04, pulse_speed=9, glow=0.75, glow_speed=6),
              layer("throat", th + fi, 2, (x + 4, m), "turret", glow=0.6, glow_speed=5, fire_move=(-14, 0)),
              layer("ball", ball(x + 14 * k, m + 0.6, 7 * k), 2.2, (x + 14 * k, m), "turret", reload=(-20, 0)),
              layer("jaw", lo, 2.4, h, "turret", sway=0.07, sway_speed=2.4, fire_move=(-14, 4)),
              layer("barrel", b + up, 3, (x, m), "turret", fire_move=(-14, 0)),
              layer("turret", c, 4, (0, m), aim=True, recoil=10.5)]
    if prime:
        for i, rx in enumerate((11, 22)):
            ring = line(ell_d(rx, m, 4.2, hh + 4), 5.4) + line(ell_d(rx, m, 4.2, hh + 4), 2.6, EMBER) + line(ell_d(rx - 0.6, m - 0.6, 4.2, hh + 4), 0.9, HOT)
            layers.append(layer(f"ring{i}", ring, 3.5 + i * 0.1, (rx, m), "turret", pulse=0.08, pulse_speed=5, fire_scale=1.35))
        layers += [layer("crown", war_crown(-72, 0.95), 1.8, (0, -78), bob=1.8, bob_speed=2.2), layer("aura", ember_aura(), -2, (0, 8), glow=0.35, glow_speed=3)] + orbs(-6)
    else:
        layers += [layer("stack", chimneys(1), 0.5), layer("smoke", smoke(-24, -52, 0.95), 0.4, (-24, -50), bob=2, bob_speed=1.8, pulse=0.1, pulse_speed=2.2, fire_scale=1.5)]
    return {"layers": layers, "muzzles": [[round(x + 40 * k, 1), m]]}


STATES = {"1": lambda: fit(cannon1(), 0.86), "2": lambda: fit(cannon2(), 0.84), "3": lambda: fit(cannon3(), 0.84),
          "4a": lambda: fit(bombard(False), 0.87), "5a": lambda: fit(bombard(True), 0.86),
          "4b": lambda: fit(howitzer(False), 0.89), "5b": lambda: fit(howitzer(True), 0.90)}
