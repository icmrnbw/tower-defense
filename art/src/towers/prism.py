"""Prism Laser: a stolen crystal on a butcher's block -> all-seeing eye -> Solar Lance / Singularity Focus.

The crystal floats between grasping claws in every state. 4a throws the claws forward around a crystal lance,
4b has burst the crystal and holds the black hole that was inside it. Orbiting pieces go through orbiter(), so that
the rest pose (the shop icon) already shows them spread around the tower.
"""
import math

from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, flat, glow, group, limb, line, mix, poly, poly_d, poly_s, rect,
                 rivets, shape, skull, tones, tube)

LIGHT = "#e4f8ff"
SPECTRUM = ("#ff3d6e", "#ff9a2e", "#ffe45c", "#4df0a0", "#3fb4ff", "#a05cff")
SUN = "#ffc83a"
HOLE = "#b04ef0"
ICE = dict(tl="#d5f0fa", tm="#ffffff", tr="#6d9fbe", ml="#a6d2e4", mm="#eefaff", mr="#3a5c7a", bl="#6796b4", bm="#b4dceb", br="#1c3046")
SOLAR = dict(tl="#fff3c8", tm="#ffffff", tr="#d9a34a", ml="#ffe39a", mm="#fffbe8", mr="#9a5f1e", bl="#d99b3c", bm="#ffe9b0", br="#4a2808")
DARK = dict(tl="#8a63b8", tm="#c9a4f0", tr="#3b1f66", ml="#5f3a92", mm="#8b5cc4", mr="#2a1250", bl="#3f2270", bm="#6a42a0", br="#140726")


# ------------------------------------------------------------------ small tools

def spline(pts, per=9):
    out, n = [], len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


def horn(pts, w0, w1, mat, **kw):
    """Curved talon along pts, w0 wide at the root and w1 at the tip."""
    fine = spline(pts)
    n = len(fine)
    left, right = [], []
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]
        q = math.hypot(x1 - x0, y1 - y0) or 1
        r = (w0 + (w1 - w0) * (i / (n - 1)) ** 2.1) / 2
        left.append((x - (y1 - y0) / q * r, y + (x1 - x0) / q * r))
        right.append((x + (y1 - y0) / q * r, y - (x1 - x0) / q * r))
    kw.setdefault("sh", max(0.7, w0 * 0.12))
    kw.setdefault("hl", max(0.6, w0 * 0.14))
    kw.setdefault("hatch", w0 > 6)
    return shape(poly_d(left + right[::-1]), mat, **kw)


def ring_d(cx, cy, outer, inner):
    """Annulus path. outer is a function angle -> radius."""
    n = 96
    a = [math.tau * i / n for i in range(n)]
    return (poly_d([(cx + outer(t) * math.cos(t), cy + outer(t) * math.sin(t)) for t in a]) + " "
            + poly_d([(cx + inner * math.cos(t), cy + inner * math.sin(t)) for t in reversed(a)]))


def orbiter(name, art, z, centre, radii, speed, deg):
    """Piece art(x, y) circling round centre, drawn at its starting place on the orbit (deg) and not in the centre.

    The game adds the orbit to the drawn place, so the piece first needs a constant step back to the centre.
    A frozen sway (speed 0, phase 90 degrees) of one degree about a far pivot is exactly that step.
    """
    a, turn = math.radians(deg), 0.02
    x, y = centre[0] + radii[0] * math.cos(a), centre[1] + radii[1] * math.sin(a)
    dx, dy, c, s = centre[0] - x, centre[1] - y, math.cos(turn), math.sin(turn)
    k = 2 - 2 * c
    pivot = (x - ((c - 1) * dx + s * dy) / k, y - (-s * dx + (c - 1) * dy) / k)
    return layer(name, art(x, y), z, pivot, None, orbit=radii, orbit_speed=speed, orbit_phase=round(a, 4), sway=turn, sway_speed=0, sway_phase=round(math.pi / 2, 5))


def crystal(cx, cy, w, h, c=ICE, sw=1.8, spectrum=True, lean=0.08):
    """Double-pointed faceted crystal, w and h are half sizes."""
    def p(x, y):
        return cx + x * w, cy + y * h
    T, B = p(lean, -1), p(-lean, 1)
    l1, l2, r1, r2 = p(-1, -0.42), p(-0.86, 0.40), p(1, -0.50), p(0.90, 0.30)
    a1, a2, c1, c2 = p(-0.42, -0.30), p(-0.36, 0.50), p(0.42, -0.36), p(0.40, 0.44)
    s = f'<path d="{poly_d([T, r1, r2, B, l2, l1])}" fill="{INK}" stroke="{INK}" stroke-width="{2 * sw}" stroke-linejoin="round"/>'
    for pts, k in (((T, l1, a1), "tl"), ((T, a1, c1), "tm"), ((T, c1, r1), "tr"), ((l1, a1, a2, l2), "ml"), ((a1, c1, c2, a2), "mm"),
                   ((c1, r1, r2, c2), "mr"), ((l2, a2, B), "bl"), ((a2, c2, B), "bm"), ((c2, r2, B), "br")):
        s += poly_s(pts, c[k])
    s += flat(poly_d([c1, r1, r2, c2]), "url(#hatch45)", 0.8)
    if spectrum:  # light split into colours across the front facet
        n, y0, step = len(SPECTRUM), -0.02, 0.105
        for i, col in enumerate(SPECTRUM):
            ya, yb = y0 + i * step * 0.55, y0 + (i + 1) * step * 0.55 + 0.02
            yc, yd = y0 + 0.02 + i * step, y0 + 0.04 + (i + 1) * step
            s += poly_s([p(-0.39, ya - 0.16), p(0.41, yc - 0.2), p(0.405, yd - 0.2), p(-0.385, yb - 0.16)], col)
    e = max(0.5, w * 0.075)
    for q in ((T, a1), (T, c1), (l1, a1), (a1, c1), (c1, r1), (a1, a2), (c1, c2), (l2, a2), (a2, c2), (c2, r2), (a2, B), (c2, B)):
        s += line(f"M{q[0][0]:.2f},{q[0][1]:.2f} L{q[1][0]:.2f},{q[1][1]:.2f}", e, mix(c["br"], INK, 0.4))
    return s + poly_s([p(-0.82, -0.36), p(-0.66, -0.36), p(-0.62, 0.24), p(-0.74, 0.28)], "#ffffff")


def shard(x, y, w, h, rot=0, c=ICE, sw=1.2):
    return group(crystal(x, y, w, h, c, sw, spectrum=False), rot=rot, about=(x, y))


def burst(cx, cy, r0, r1, n, colors, w=0.10, r2=None):
    """Hard comic light spikes around a point."""
    s = ""
    for i in range(n):
        a = math.tau * i / n
        r = r1 if i % 2 == 0 or r2 is None else r2
        s += poly_s([(cx + r0 * math.cos(a - w), cy + r0 * math.sin(a - w)), (cx + r * math.cos(a), cy + r * math.sin(a)),
                     (cx + r0 * math.cos(a + w), cy + r0 * math.sin(a + w))], colors[i % len(colors)])
    return s


def halo(cx, cy, rx, ry, color):
    return flat(ell_d(cx, cy, rx, ry), color, 0.16) + flat(ell_d(cx, cy, rx * 0.74, ry * 0.76), color, 0.24)


def all_seeing(x, y, s, frame, iris):
    """Eye in a triangle: the sign of the tower, on the front of every base."""
    out = poly([(x, y - s), (x + s * 1.02, y + s * 0.72), (x - s * 1.02, y + s * 0.72)], frame, sh=s * 0.16, hl=s * 0.1, hatch=False, sw=1.4)
    out += poly_s([(x, y - s * 0.62), (x + s * 0.68, y + s * 0.5), (x - s * 0.68, y + s * 0.5)], INK)
    out += flat(f"M{x - s * 0.5},{y + s * 0.18} Q{x},{y - s * 0.32} {x + s * 0.5},{y + s * 0.18} Q{x},{y + s * 0.56} {x - s * 0.5},{y + s * 0.18} Z", iris)
    return out + flat(ell_d(x, y + s * 0.13, s * 0.11, s * 0.27), INK)


def big_eye(cx, cy, w, h, iris, hot="#ffffff"):
    """The occult eye. Returns (socket and lids, iris) so that the iris can move."""
    lid = f"M{cx - w},{cy + h * 0.15} Q{cx - w * 0.2},{cy - h * 1.75} {cx + w},{cy - h * 0.1} Q{cx + w * 0.1},{cy + h * 1.7} {cx - w},{cy + h * 0.15} Z"
    socket = f'<path d="{lid}" fill="{INK}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>' + flat(lid, mix(iris, INK, 0.72))
    socket += line(lid, 0.9, mix(iris, "#ffffff", 0.5))
    ball = (f'<circle cx="{cx}" cy="{cy}" r="{h * 1.5:.2f}" fill="{iris}" opacity="0.25"/><circle cx="{cx}" cy="{cy}" r="{h * 0.86:.2f}" fill="{iris}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{h * 0.6:.2f}" fill="{hot}"/>' + flat(ell_d(cx, cy, h * 0.19, h * 0.74), INK)
            + f'<circle cx="{cx - h * 0.38}" cy="{cy - h * 0.38}" r="{h * 0.15:.2f}" fill="#ffffff"/>')
    return socket, ball


def chain(pts, r=1.9, mat="iron"):
    """Alternating links along a line of points."""
    s = ""
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        a, q = math.degrees(math.atan2(y1 - y0, x1 - x0)), math.hypot(x1 - x0, y1 - y0) / 2 + 0.7
        d = ell_d((x0 + x1) / 2, (y0 + y1) / 2, q, r if i % 2 == 0 else r * 0.45, a)
        s += line(d, 2.9) + line(d, 1.2, tones(mat)[0 if i % 2 == 0 else 1])
    return s


# ------------------------------------------------------------------ bases

def base(level, c=ICE, iris=None):
    """Static foot and the light pool under the crystal."""
    if level == 1:  # chopping block
        s = blob([(-28, 14), (-19, 7), (-17, -3), (17, -3), (18, 6), (26, 12), (18, 17), (9, 14), (2, 19), (-8, 15), (-18, 18)], "wood", tension=0.7, sh=1.9)
        s += brush([(-12, 3), (-13, 9), (-20, 14)], 1.6) + brush([(11, 4), (12, 9), (18, 13)], 1.6) + brush([(-8, 4), (-8, 10)], 1.1)
        s += ell(0, -4, 18, 7.2, ("#d8a468", "#9c6b3c", "#4a2c14"), sh=1.5) + line(ell_d(1, -4, 12, 4.4), 0.9) + brush([(-15, -6), (-8, -5), (-3, -6)], 1.3)
        s += line("M1,4.6 L7.4,14.4 L-5.6,14.4 Z", 3.2) + line("M1,4.6 L7.4,14.4 L-5.6,14.4 Z", 1.4, "#fff6dc") + flat(ell_d(1, 11, 2.4, 1.5), "#fff6dc")
        s += circ(1, 11, 0.8, INK, sh=0, hl=0, sw=0, hatch=False)
        s += shard(-21, 6, 3, 7.5, -24, c) + shard(-14.5, 10, 2.2, 5, 14, c)
        return s + halo(0, -4, 11, 4.4, LIGHT)
    if level == 2:  # riveted iron drum
        s = ell(0, 8, 29, 12.5, "iron", sh=2)
        s += blob([(-24, 7), (-20, -6), (20, -6), (24, 7), (12, 14), (-12, 14)], "iron", tension=0.4, sh=2)
        for x in (-15.5, 15.5):
            s += poly([(x - 5.5, 12 - abs(x) * 0.12), (x - 5, -3), (x + 5, -3), (x + 5.5, 12 - abs(x) * 0.12)], "rust", sh=1.1)
        s += rivets([(-15, 0), (-16, 7), (15, 0), (16, 7)], 1.3)
        s += ell(0, -6, 21, 8.4, "iron", sh=1.6) + line(ell_d(0, -6.2, 14.5, 5.4), 1.1)
        s += all_seeing(0, 7.6, 8.4, "rust", LIGHT) + shard(-24, 5, 3, 8, -20, c) + shard(-18, 12, 2.2, 5.4, 14, c)
        return s + halo(0, -6, 14, 5.2, LIGHT)
    iris = iris or (LIGHT if c is ICE else "#e2b8ff")
    s = ell(0, 9, 35, 15, "obsidian", sh=2.2)
    s += blob([(-28, 7), (-23, -8), (23, -8), (28, 7), (14, 16), (-14, 16)], "gunmetal", tension=0.4, sh=2.4)
    for x in (-18.5, 18.5):
        k = 1 if x > 0 else -1
        s += poly([(x - 6 + k, 12), (x - 5.5, -5), (x + 5.5, -5), (x + 6 + k, 11)], "steel" if c is ICE else "bruise", sh=1.4)
        s += brush([(x - 2, -1), (x, 4), (x - 1, 8)], 1.3)
    s += tube("M-28,8 Q-14,18 0,18 Q14,18 28,8", 2.6, "gold", sw=1.3)
    s += ell(0, -8, 24, 9.4, "steel" if c is ICE else "obsidian", sh=1.8) + line(ell_d(0, -8.2, 18, 6.6), 2.8) + line(ell_d(0, -8.2, 18, 6.6), 1.5, tones("gold")[1])
    s += all_seeing(0, 7.4, 10.4, "gold", iris)
    s += shard(-29, 3, 3.6, 10, -22, c) + shard(-23.5, 11, 2.5, 6.4, 10, c) + shard(29, 8, 2.8, 7.4, 24, c)
    return s + halo(0, -8, 16, 5.8, iris)


# ------------------------------------------------------------------ levels 1 to 3: floating crystal

def rays(c, r0, r1, r2, n, colors=(LIGHT, "#ff8fb0", LIGHT, "#8fe8c0", LIGHT, "#ffe48a"), k=0.75):
    return halo(*c, r1 * k, r1 * k, colors[0]) + burst(*c, r0, r1, n, colors, 0.13, r2)


def level1():
    c = (0, -22)
    left = horn([(-14, -1), (-25, -7), (-27, -21), (-20, -32), (-10.5, -32)], 6.4, 0.4, "rust") + circ(-14, -1, 3.4, "iron", sh=1, hatch=False)
    lash = "M-21,-8 L-28,-12 M-22,-11.5 L-29,-15.5 M-23,-15 L-29.5,-18.5"
    left += line(lash, 2.6) + line(lash, 1.3, "#d3c39a")
    right = horn([(14, -1), (24, -4), (28, -16), (22, -27), (11.5, -25.5)], 6.4, 0.4, "rust") + circ(14, -1, 3.4, "iron", sh=1, hatch=False)
    tag = chain([(26.5, -10), (27.2, -6.6), (26.6, -3.2), (27, 0)], 1.6) + skull(27, 4, 4.2)
    layers = [layer("rays", rays(c, 9, 27, 21, 12), -2, c, spin=0.22, glow=0.5, glow_speed=2.2),
              layer("base", base(1), 0),
              layer("crystal", crystal(*c, 8.6, 15), 2, c, bob=1.5, bob_speed=2.0),
              layer("claw_l", left, 3, (-14, -1), sway=0.035, sway_speed=2.0, sway_phase=0.0),
              layer("claw_r", right, 3.1, (14, -1), sway=0.035, sway_speed=2.0, sway_phase=3.14),
              layer("tag", tag, 3.2, (26.5, -10), "claw_r", sway=0.16, sway_speed=2.4)]
    return {"layers": layers, "muzzles": [list(c)]}


def saw(cx, cy, r, inner, teeth, mat, hook=0.16, sh=1.4):
    """Circular saw ring, teeth leaning clockwise."""
    pts = []
    for i in range(teeth):
        a = math.tau * i / teeth
        pts += [(cx + r * 0.84 * math.cos(a), cy + r * 0.84 * math.sin(a)), (cx + r * math.cos(a + hook), cy + r * math.sin(a + hook))]
    hole = [(cx + inner * math.cos(math.tau * i / 40), cy + inner * math.sin(math.tau * i / 40)) for i in range(40, 0, -1)]
    return shape(poly_d(pts) + " " + poly_d(hole), mat, sh=sh, hl=0.9, hatch=False, sw=1.5)


def talon(side, knee, pts, mat, root, w0=8, cuff=None, sw=1.8, rim=None):
    """Mechanical claw: lower arm, knuckle, hooked talon. pts start at the knee."""
    s = limb(root, knee, w0 * 0.95, w0 * 0.8, "gunmetal", sw=sw) + horn([knee] + pts, w0, 0.5, mat, sw=sw, rim=rim, hatch=False, sh=w0 * 0.15)
    s += circ(*knee, w0 * 0.56, cuff or "iron", sh=1.2, hatch=False) + circ(*knee, 1.2, INK, sh=0, hl=0, sw=0, hatch=False)
    return s + circ(*root, w0 * 0.5, "iron", sh=1.2, hatch=False)


def level2():
    c = (0, -28)
    ring = saw(*c, 24, 15.5, 14, "iron", sh=1.0) + rivets([(c[0] + 18 * math.cos(a), c[1] + 18 * math.sin(a)) for a in (0.4, 1.97, 3.54, 5.11)], 1.1, "rust")
    left = talon(-1, (-27, -13), [(-29, -26), (-22, -38), (-11, -39)], "rust", (-17, -2))
    right = talon(1, (27, -12), [(30, -23), (24, -34), (12, -33)], "rust", (17, -2))
    tag = chain([(28, -9), (28.8, -5.4), (28.2, -1.8), (28.8, 1.6)], 1.7) + skull(28.8, 6, 4.4)
    cable = tube("M-24,-9 Q-34,-2 -27,9", 2.4, "leather", sw=1.2)
    layers = [layer("rays", rays(c, 12, 33, 26, 12), -3, c, spin=-0.2, glow=0.5, glow_speed=2.2),
              layer("saw", ring, -1, c, spin=0.7, spin_fire=6),
              layer("base", base(2) + cable, 0),
              layer("crystal", crystal(*c, 10, 17.5), 2, c, bob=1.6, bob_speed=2.0),
              layer("claw_l", left, 3, (-17, -2), sway=0.035, sway_speed=2.0, sway_phase=0.0),
              layer("claw_r", right, 3.1, (17, -2), sway=0.035, sway_speed=2.0, sway_phase=3.14),
              layer("tag", tag, 3.2, (28, -9), "claw_r", sway=0.16, sway_speed=2.4)]
    return {"layers": layers, "muzzles": [list(c)]}


def runes_on(cx, cy, r, n, size, color, w=0.9):
    """Little angular signs standing on a circle."""
    glyphs = ("M0,-1 V1 M0,-1 L.7,-.3 L0,.2", "M-.5,-1 V1 M.5,-1 V1 M-.5,-.2 L.5,.3", "M0,1 V-1 M-.6,-.4 L0,-1 L.6,-.4", "M-.5,-1 L.5,0 L-.5,1",
              "M0,-1 V1 M-.6,-.6 L.6,.2", "M-.6,1 L0,-1 L.6,1 M-.3,.3 H.3")
    s = ""
    for i in range(n):
        a = 360 * i / n
        s += (f'<g transform="translate({cx},{cy}) rotate({a}) translate(0,{-r}) scale({size})">'
              + line(glyphs[i % len(glyphs)], 2.4 * w / size, color, opacity=0.3) + line(glyphs[i % len(glyphs)], w / size, color) + "</g>")
    return s


def rune_ring(cx, cy, r, inner, mat, n, color, spikes=0):
    s = "".join(group(poly([(cx - 2.6, cy - r + 1), (cx, cy - r - 7), (cx + 2.6, cy - r + 1)], "bone", sh=0.8, hatch=False), rot=360 * (i + 0.5) / spikes, about=(cx, cy))
                for i in range(spikes))
    s += shape(ring_d(cx, cy, lambda a: r, inner), mat, sh=1.3, hl=0.9, hatch=False, sw=1.6)
    return s + runes_on(cx, cy, (r + inner) / 2, n, (r - inner) * 0.36, color, 1.2)


def level3():
    c = (0, -34)
    outer = rune_ring(*c, 25, 19, "gunmetal", 12, LIGHT, 6)
    left = talon(-1, (-31, -16), [(-35, -31), (-27, -46), (-13, -48)], "bone", (-20, -3), 9, "gold")
    right = talon(1, (31, -15), [(36, -28), (29, -42), (14.5, -41)], "bone", (20, -3), 9, "gold")
    tag = chain([(32, -11), (33, -7), (32.4, -3), (33, 1)], 1.8) + skull(33, 6, 4.8)
    socket, iris = big_eye(0, -34, 9.6, 5.6, "#59c8ff")
    layers = [layer("rays", rays(c, 14, 39, 30, 14), -3, c, spin=-0.2, glow=0.5, glow_speed=2.2),
              layer("ring", outer, -1, c, spin=0.45, spin_fire=5),
              layer("base", base(3), 0),
              layer("crystal", crystal(*c, 12.5, 21) + socket, 2, c, bob=1.6, bob_speed=2.0),
              layer("iris", iris, 2.1, c, "crystal", look=2.4, pulse=0.05, pulse_speed=4, fire_scale=1.3),
              layer("claw_l", left, 3, (-20, -3), sway=0.03, sway_speed=2.0, sway_phase=0.0),
              layer("claw_r", right, 3.1, (20, -3), sway=0.03, sway_speed=2.0, sway_phase=3.14),
              layer("tag", tag, 3.2, (32, -11), "claw_r", sway=0.16, sway_speed=2.4)]
    return {"layers": layers, "muzzles": [list(c)]}


# ------------------------------------------------------------------ 4a / 5a: Solar Lance

def star(cx, cy, r0, r1, n, w, mat, bend=0.0, phase=0.0):
    """Ring of bold sun rays; bend curls them into flames."""
    s = ""
    for i in range(n):
        a = math.tau * (i + phase) / n
        def q(r, da):
            return cx + r * math.cos(a + da), cy + r * math.sin(a + da)
        mid = (r0 + r1) / 2
        d = (f"M{q(r0, -w)[0]:.2f},{q(r0, -w)[1]:.2f} Q{q(mid, -w * 0.75 - bend * 0.7)[0]:.2f},{q(mid, -w * 0.75 - bend * 0.7)[1]:.2f} {q(r1, bend)[0]:.2f},{q(r1, bend)[1]:.2f} "
             f"Q{q(mid, w * 0.45 - bend * 0.7)[0]:.2f},{q(mid, w * 0.45 - bend * 0.7)[1]:.2f} {q(r0, w)[0]:.2f},{q(r0, w)[1]:.2f} Z")
        s += shape(d, mat, sw=1.5, sh=0.8, hl=1.0, hatch=False)
    return s


def lance_crystal(x0, x1, y, h):
    """The crystal pulled out into a spear that points right."""
    L = x1 - x0
    def q(t, v):
        return x0 + t * L, y + v * h
    top = [q(0, -0.6), q(0.14, -1), q(0.72, -0.72), q(1, 0.05)]
    low = [q(0.76, 0.66), q(0.12, 1), q(0, 0.6)]
    r = [q(0, -0.1), q(0.16, -0.38), q(0.70, -0.24)], [q(0.72, 0.26), q(0.15, 0.4), q(0, 0.25)]
    s = f'<path d="{poly_d(top + low)}" fill="{INK}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
    s += poly_s(top[:3] + r[0][::-1], ICE["ml"]) + poly_s([top[2], top[3], r[0][2]], "#ffffff")
    s += poly_s(r[0] + r[1], ICE["mm"]) + poly_s([r[0][2], top[3], r[1][0]], ICE["bm"])
    s += poly_s([r[1][2], r[1][1], r[1][0], low[0], low[1], low[2]], ICE["mr"]) + flat(poly_d([r[1][2], r[1][1], r[1][0], low[0], low[1], low[2]]), "url(#hatch45)", 0.8)
    s += poly_s([r[1][0], top[3], low[0]], ICE["br"])
    for i, col in enumerate(SPECTRUM):
        t = 0.50 + i * 0.026
        s += poly_s([q(t + 0.03, -0.27), q(t + 0.058, -0.27), q(t + 0.028, 0.29), q(t, 0.29)], col)
    for a, b in ((top[1], r[0][1]), (r[0][0], r[0][1]), (r[0][1], r[0][2]), (r[0][2], top[2]), (r[0][2], top[3]), (r[1][2], r[1][1]), (r[1][1], r[1][0]),
                 (r[1][0], top[3]), (r[1][0], low[0]), (r[1][1], low[1]), (r[0][1], r[1][1]), (r[0][2], r[1][0])):
        s += line(f"M{a[0]:.2f},{a[1]:.2f} L{b[0]:.2f},{b[1]:.2f}", 0.9, "#142234")
    return s + poly_s([q(0.17, -0.84), q(0.44, -0.72), q(0.44, -0.58), q(0.17, -0.66)], "#ffffff")


def lens(x, y, rx, ry):
    """Glass disc in a gold rim, seen from the side."""
    s = f'<path d="{ell_d(x, y, rx, ry)}" fill="#bfeaff" opacity="0.38"/>' + poly_s([(x - rx * 0.5, y - ry * 0.62), (x + rx * 0.1, y - ry * 0.8), (x - rx * 0.1, y + ry * 0.1), (x - rx * 0.7, y + ry * 0.2)], "#ffffff")
    s += line(ell_d(x, y, rx, ry), 5.6) + line(ell_d(x, y, rx, ry), 2.9, tones("gold")[1]) + line(f"M{x - rx},{y + ry * 0.3} Q{x - rx * 0.95},{y - ry * 0.8} {x},{y - ry}", 1.1, "#fff3b8")
    return s + "".join(poly([(x - 2.2, y + k * ry), (x, y + k * (ry + 5.5)), (x + 2.2, y + k * ry)], "gold", sh=0.6, hatch=False, sw=1.3) for k in (-1, 1))


def solar(prime):
    k = 1.18 if prime else 1.0
    m = -40 if prime else -36
    dx, r, tip = -13, 14.5 * k, 78 if prime else 62
    d = (dx, m)
    flames = star(*d, 12 * k, 27 * k, 7, 0.38, "ember", 0.34, 0.5)
    sun = star(*d, 12 * k, 29 * k if prime else 27, 7, 0.30, "gold")
    body = lance_crystal(-4, tip, m, 8.8 * k)
    grip = 34 * k
    for v in (-1, 1):
        body += horn([(dx + 6, m + v * 10 * k), (dx + 16 * k, m + v * 19.5 * k), (dx + 36 * k, m + v * 16 * k), (grip, m + v * 6.4 * k)], 8.4 * k, 0.6, "bone")
        body += circ(dx + 9 * k, m + v * 14 * k, 4.2 * k, "gold", sh=1.1, hatch=False)
    body += circ(*d, r, "gunmetal", sh=1.6) + line(ell_d(*d, r * 0.86, r * 0.86), 2.8) + line(ell_d(*d, r * 0.86, r * 0.86), 1.5, tones("gold")[1])
    socket, iris = big_eye(*d, 11.8 * k, 7 * k, SUN)
    mount = poly([(-10, -6), (-5, m + 6), (7, m + 6), (12, -6)], "gunmetal", sh=1.6) + rect(-11, -11, 24, 5, "gold", r=1.5, sh=1)
    left = talon(-1, (-34, -14), [(-45, -26), (-46, -38), (-40, -46)], "bone", (-20, -3), 9, "gold")
    right = talon(1, (34, -13), [(43, -9), (51, -12), (55, -20)], "bone", (20, -3), 9, "gold")
    tag = chain([(35, -9), (36, -5), (35.4, -1), (36, 3)], 1.8) + skull(36, 8, 4.8)
    layers = [layer("base", base(3, ICE, "#ffe08a") + mount, 0),
              layer("claw_l", left, 0.5, (-20, -3), sway=0.04, sway_speed=1.8, sway_phase=0.0),
              layer("claw_r", right, 0.6, (20, -3), sway=0.04, sway_speed=1.8, sway_phase=3.14),
              layer("tag", tag, 0.7, (35, -9), "claw_r", sway=0.14, sway_speed=2.2),
              layer("flames", flames, 1, d, "turret", spin=0.5, spin_fire=5),
              layer("sun", sun, 1.5, d, "turret", spin=-0.3, spin_fire=4),
              layer("turret", body + socket, 2, (0, m), aim=True, recoil=2.0),
              layer("iris", iris, 3, d, "turret", pulse=0.06, pulse_speed=4, fire_scale=1.3)]
    glasses = ((20, 8.6), (47, 12.5)) if not prime else ((21, 10), (42, 13), (62, 16.5))
    for i, (x, ry) in enumerate(glasses):
        layers.append(layer(f"lens{i}", lens(x, m, 3.4 + ry * 0.12, ry), 3.5 + i * 0.1, (x, m), "turret", pulse=0.05, pulse_speed=3.4, fire_scale=1.3))
    if prime:
        layers.append(layer("rays", burst(*d, 20, 47, 14, ("#fff3b8", SUN, "#ffffff", "#ff9a2e"), 0.13, 39), -1, d, "turret", spin=0.16, glow=0.35, glow_speed=2.6))
        layers += crown_aura(-79, SUN, ICE, -4, 0.8)
        for i, col in enumerate(("#ff3d6e", "#4df0a0", "#3fb4ff", "#a05cff")):  # split light circling on the ring
            layers.append(orbiter(f"spark{i}", lambda x, y: circ(x, y, 3.4, INK, sh=0, hl=0, sw=0, hatch=False) + glow(x, y, 2.4, col, halo=2.6), 7, (0, 6), RING, 1.1, 45 + 90 * i))
    return {"layers": layers, "muzzles": [[tip + 3, m]]}


RING = (45, 20)


def crown_aura(y, color, c, x=0, z=8):
    """Final form extras: floating crown of crystals and a burning ring on the ground."""
    crown = "".join(shard(x + px, y - py, w, h, rot, c, 1.4) for px, py, w, h, rot in ((-11, 0.5, 2.8, 6.5, -26), (11, 0.5, 2.8, 6.5, 26), (-6, 3.4, 3.2, 8, -13), (6, 3.4, 3.2, 8, 13), (0, 5, 4.2, 10.5, 0)))
    crown += shape(f"M{x - 14},{y} Q{x},{y + 8} {x + 14},{y} L{x + 13},{y + 6} Q{x},{y + 13} {x - 13},{y + 6} Z", "gold", sh=1.1, hatch=False) + glow(x, y + 7.2, 2, color)
    ring = line(ell_d(0, 6, *RING), 5.4, color, opacity=0.28) + line(ell_d(0, 6, *RING), 2, color)
    return [layer("crown", crown, z, (x, y), bob=1.8, bob_speed=2.2), layer("aura", ring, -5, (0, 6), glow=0.35, glow_speed=3)]


# ------------------------------------------------------------------ 4b / 5b: Singularity Focus

def arc_pts(cx, cy, rx, ry, rot, a0, a1, n=14):
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * c - y * s_, cy + x * s_ + y * c))
    return out


def disc(cx, cy, rx, ry, rot, front, w):
    """Half of the ring of bent light: the front half passes over the sphere, the back half behind it."""
    p = arc_pts(cx, cy, rx, ry, rot, -8, 188) if front else arc_pts(cx, cy, rx, ry, rot, 180, 360)
    hot = arc_pts(cx, cy - w * 0.12, rx * 0.97, ry * 0.94, rot, 20, 172) if front else p
    return brush(p, w + 3.4) + brush(p, w, HOLE) + brush(p, w * 0.62, "#dca4ff") + brush(hot, w * 0.3, "#ffffff")


def swirl(cx, cy, r0, r1, n, sweep, w):
    """Light and dust dragged into the hole: a flat spiral."""
    s = halo(cx, cy, r1 * 0.9, r1 * 0.9, HOLE)
    for i in range(n):
        a0, big = math.tau * i / n, i % 2 == 0
        pts = []
        for j in range(12):
            t = j / 11
            a, r = a0 + sweep * t, r0 + (r1 * (1.0 if big else 0.8) - r0) * t ** 0.85
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        s += horn(pts, w, 0.3, ("#dca4ff", "#7a3cc0", "#2a1050") if big else ("#a06ae0", "#4f2488", "#2a1050"), sw=1.5, sh=0.9, hl=1.0, hatch=False)
    return s


def black_hole(cx, cy, r):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r * 1.62:.2f}" fill="{HOLE}" opacity="0.22"/><circle cx="{cx}" cy="{cy}" r="{r * 1.34:.2f}" fill="{HOLE}" opacity="0.35"/>'
    s += circ(cx, cy, r + 3.4, INK, sh=0, hl=0, sw=0, hatch=False)
    s += circ(cx, cy, r + 2.4, HOLE, sh=0, hl=0, sw=0, hatch=False) + circ(cx, cy, r + 1.3, "#f6e4ff", sh=0, hl=0, sw=0, hatch=False)
    s += circ(cx, cy, r, "#050308", sh=0, hl=0, sw=0, hatch=False)
    s += brush(arc_pts(cx, cy, r * 0.8, r * 0.8, 0, 195, 285), r * 0.16, "#4b2480") + brush(arc_pts(cx, cy, r * 0.78, r * 0.78, 0, 20, 75), r * 0.1, "#2f1552")
    return s


def rock(cx, cy, r, seed=0):
    pts = [(cx + r * q * math.cos(a), cy + r * q * math.sin(a)) for a, q in ((0.2 + seed, 1), (1.1 + seed, 0.8), (2.2 + seed, 1.05), (3.3 + seed, 0.85), (4.2 + seed, 1.1), (5.3 + seed, 0.8))]
    return poly(pts, "stone", sh=r * 0.28, hatch=False, sw=1.4, rim=HOLE, rim_w=0.9)


def singularity(prime):
    k = 1.2 if prime else 1.0
    c = (0, -44) if prime else (0, -38)
    r = 13 * k
    cx, cy = c
    if prime:
        left = talon(-1, (-34, -18), [(-43, -36), (-38, -56), (-23, -65)], "bone", (-21, -3), 10, "gold", rim=HOLE)
        right = talon(1, (34, -17), [(44, -33), (40, -52), (25, -58.5)], "bone", (21, -3), 10, "gold", rim=HOLE)
    else:
        left = talon(-1, (-32, -16), [(-39, -32), (-33, -48), (-20, -54)], "bone", (-20, -3), 9.4, "gold")
        right = talon(1, (32, -15), [(40, -29), (35, -44), (22, -48.5)], "bone", (20, -3), 9.4, "gold")
    ty = -13 - 2 * prime
    tag = chain([(34, ty), (35, ty + 4.4), (34.4, ty + 8.8), (35, 1)], 1.8) + skull(35, 6, 5)
    layers = [layer("swirl", swirl(*c, r * 1.1, 30 * k, 6, 1.25, 7 * k), -3, c, spin=-0.9, spin_fire=6),
              layer("base", base(3, DARK), 0),
              layer("disc_back", disc(*c, 27 * k, 7.5 * k, -16, False, 3.6 * k), 1, c, sway=0.10, sway_speed=1.3),
              layer("hole", black_hole(*c, r), 2, c, pulse=0.05, pulse_speed=2.6, fire_scale=1.18),
              layer("disc_front", disc(*c, 27 * k, 7.5 * k, -16, True, 4.8 * k), 3, c, sway=0.10, sway_speed=1.3),
              layer("claw_l", left, 4, (-20, -3), sway=0.03, sway_speed=2.0, sway_phase=0.0),
              layer("claw_r", right, 4.1, (20, -3), sway=0.03, sway_speed=2.0, sway_phase=3.14),
              layer("tag", tag, 4.2, (34, ty), "claw_r", sway=0.16, sway_speed=2.4)]
    if prime:
        slit = flat(ell_d(cx, cy - 1, r * 0.36, r * 0.74), HOLE) + flat(ell_d(cx, cy - 1, r * 0.22, r * 0.62), "#ffffff") + flat(ell_d(cx, cy - 1, r * 0.08, r * 0.5), "#050308")
        layers.append(layer("iris", slit, 2.5, c, "hole", look=3.0, glow=0.75, glow_speed=5))
        layers += crown_aura(-82, HOLE, DARK)
    # the rest of the crystal, and whatever stood too close
    orbit = (43, 13) if not prime else (54, 17)
    debris = (lambda x, y: shard(x, y, 3.8, 9.5, 30, DARK, 1.4), lambda x, y: skull(x, y, 5), lambda x, y: rock(x, y, 5.4, 2),
              lambda x, y: shard(x, y, 3.2, 8, -40, ICE, 1.4), lambda x, y: saw(x, y, 7, 2.6, 8, "rust", sh=0.9), lambda x, y: rock(x, y, 4.6, 5))
    for i, deg in enumerate((20, 158, 212, 318) if not prime else (14, 48, 139, 172, 214, 331)):
        layers.append(orbiter(f"debris{i}", debris[i], 6, (cx, cy + 4), orbit, 1.1, deg))
    return {"layers": layers, "muzzles": [list(c)]}


STATES = {"1": level1, "2": level2, "3": level3, "4a": lambda: solar(False), "5a": lambda: solar(True),
          "4b": lambda: singularity(False), "5b": lambda: singularity(True)}
