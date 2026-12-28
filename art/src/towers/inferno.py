"""Inferno: clay kiln with a scrap hound nozzle -> iron furnace demon -> gold-horned steel dragon ->
4a/5a Dragon Maw (a chained dragon skeleton whose ribcage is the furnace, winged and crowned in its final form)
4b/5b Magma Forge (a cracked obsidian volcano with a golem maw, then a titan with floating fists).

Heads aim to the right and have a separate lower jaw that drops on firing; fire is flat comic flame with ink edges.
"""
import math

import ink
from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, group, limb, line, mix, poly, poly_d, poly_s, rect, rivets, shape,
                 skull, smooth_d, tones, tube)

EMBER = "#ff7a14"
HOT = "#ffe08a"
DEEP = "#a02806"
SMOKE = ("#8a868c", "#4d4a52", "#28262d")
CLAY = ("#cf9468", "#84492c", "#3f2015")
GLOWRIM = "#c4581a"                                # furnace light on the underside of the heads
HORN = ("#f2e2b4", "#b09a68", "#5f4c2a")
CHAR = ("#8a7f9c", "#443b52", "#1c1724")           # obsidian a little lighter than the kit's, to survive on dark grass


# ---------------------------------------------------------------- helpers

def arc(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def drum(cx, y0, y1, r0, r1, ry0, ry1, mat, bulge=0.0, **kw):
    """Standing barrel seen from slightly above; the top ellipse is drawn separately."""
    side = [(r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t), y0 + (y1 - y0) * t) for t in (0.17, 0.33, 0.5, 0.67, 0.83)]
    pts = arc(cx, y0, r0, ry0, 180, 360) + [(cx + r, y) for r, y in side] + arc(cx, y1, r1, ry1, 0, 180) + [(cx - r, y) for r, y in side[::-1]]
    return shape(poly_d(pts), mat, **kw)


def band(cx, y, rx, ry, h, mat, a0=180, a1=0, **kw):
    top = arc(cx, y, rx, ry, a0, a1, 22)
    kw = {"sw": 1.3, "sh": 0.6, "hl": 0.7, "hatch": False, **kw}
    return shape(poly_d(top + [(x, yy + h) for x, yy in top[::-1]]), mat, **kw)


def clip(d, inner):
    cid = ink._id("f")
    return f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>'


def on_rim(xs, cy, rx, ry):
    return [(x, cy + ry * math.sqrt(1 - (x / rx) ** 2)) for x in xs]


def horn(pts, w0, w1, mat, rings=0, **kw):
    """Curved tapered solid along a spline: horns, ribs, claws, wing bones."""
    fine = ink._sample(pts)
    n = len(fine)
    a, b = [], []
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        r = (w0 + (w1 - w0) * i / (n - 1)) / 2
        a.append((x - (y1 - y0) / L * r, y + (x1 - x0) / L * r))
        b.append((x + (y1 - y0) / L * r, y - (x1 - x0) / L * r))
    m = max(w0, w1)
    kw = {"sw": 1.5, "sh": m * .16, "hl": m * .12, "hatch": False, **kw}
    s = shape(poly_d(a + b[::-1]), mat, **kw)
    for j in range(rings):
        i = int((j + 1) * n / (rings + 1.8))
        s += line(f"M{a[i][0]:.2f},{a[i][1]:.2f} L{b[i][0]:.2f},{b[i][1]:.2f}", 1.0)
    return s


def tooth(x, y, L, w, ang, mat="bone", **kw):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    kw = {"sw": .9, "sh": .5, "hl": .5, "hatch": False, **kw}
    return shape(poly_d([(x - uy * w / 2, y + ux * w / 2), (x + ux * L, y + uy * L), (x + uy * w / 2, y - ux * w / 2)]), mat, **kw)


TONGUES = [(-.46, .02), (-.6, .3), (-.44, .66), (-.27, .42), (-.13, .7), (.04, 1), (.15, .68), (.25, .45), (.5, .74), (.56, .32), (.44, .02), (0, -.07)]


def flame(x, y, w, h, lean=0.0, sw=1.5, core=True, mat="ember", flip=False):
    """Hard-edged comic fire standing on (x, y)."""
    def pts(kx, ky):
        return [(x + (-u if flip else u) * w * kx + lean * v * ky, y - v * h * ky) for u, v in TONGUES]
    s = shape(smooth_d(pts(1, 1), True, .85), mat, sw=sw, sh=min(1.4, w * .08), hl=0, hatch=False)
    s += flat(smooth_d(pts(.64, .66), True, .85), HOT if mat == "ember" else EMBER)
    return s + (flat(smooth_d(pts(.3, .36), True, .85), "#ffffff") if core else "")


def puff(x, y, r, seed=0):
    """Smoke cloud built from overlapping balls, lit from the upper left."""
    sets = [((-.62, .16, .52), (-.12, -.34, .66), (.52, .02, .56), (0, .36, .5)), ((-.5, -.2, .56), (.3, -.36, .6), (.6, .26, .44), (-.14, .34, .56)), ((-.56, .3, .46), (-.3, -.24, .6), (.34, -.12, .64), (.4, .4, .4))]
    c = [(x + a * r, y + b * r, q * r) for a, b, q in sets[seed % 3]]
    f = lambda k, o, col: "".join(f'<circle cx="{u + o * r:.2f}" cy="{v + o * r:.2f}" r="{q * k:.2f}" fill="{col}"/>' for u, v, q in c)
    s = "".join(f'<circle cx="{u:.2f}" cy="{v:.2f}" r="{q + 1.5:.2f}" fill="{INK}"/>' for u, v, q in c)
    s += f(1, 0, SMOKE[2]) + f(.84, -.09, SMOKE[1])
    u, v, q = c[1]
    return s + line(smooth_d(arc(u, v, q * .62, q * .62, 185, 285), False), max(.9, r * .13), SMOKE[0]) + line(smooth_d(arc(c[0][0], c[0][1], c[0][2] * .55, c[0][2] * .55, 180, 260), False), max(.8, r * .1), SMOKE[0])


def torch(x, y, L, w, seed=0):
    """Horizontal tongue of fire licking out of a mouth to the right."""
    return group(flame(x, y, w, L, 0, sw=1.4, flip=bool(seed % 2)), rot=90, about=(x, y))


def holes(outer, inner):
    """Path with real openings: outer runs clockwise, each inner path is reversed."""
    return smooth_d(outer[0], True, outer[1]) + " " + " ".join(smooth_d(q[::-1], True, k) for q, k in inner)


def chain(pts, w=2.6, mat="iron", closed=False):
    """Links along a sagging spline: alternating face-on and edge-on."""
    fine = ink._sample(pts, per=14)
    s, dist, last, i = "", 0, fine[0], 0
    step = w * 1.45
    for p, q in zip(fine, fine[1:]):
        dist += math.hypot(q[0] - p[0], q[1] - p[1])
        if dist >= step:
            dist = 0
            a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            if i % 2:
                k = ell_d(0, 0, w * .95, w * .62)
                g = line(k, w * .72 + 1.1) + line(k, w * .42, tones(mat)[1])
            else:
                g = line(f"M{-w * .8},0 H{w * .8}", w * .5 + 1.8) + line(f"M{-w * .8},0 H{w * .8}", w * .5, tones(mat)[0])
            s += f'<g transform="translate({q[0]:.2f},{q[1]:.2f}) rotate({a:.1f})">{g}</g>'
            i += 1
    return s


def halo(cx, cy, rx, ry, k=1.0):
    """Two flat steps of firelight, painted over the ironwork."""
    return flat(ell_d(cx, cy, rx, ry), EMBER, .13 * k) + flat(ell_d(cx, cy, rx * .72, ry * .72), EMBER, .17 * k)


def seam(pts, w, tip=0.15):
    """Lava crack: ink trench, ember, hot middle."""
    return brush(pts, w + 1.8, INK, taper=(tip, tip)) + brush(pts, w, EMBER, taper=(tip, tip)) + brush(pts, w * .42, HOT, taper=(tip, tip))


def mapper(m, k):
    return lambda *v: [(x * k, m + y * k) for x, y in v]


def smokes(spots):
    return [layer(f"smoke{i}", puff(x, y, r, i), z, (x, y), bob=2.2 + i * .5, bob_speed=1.5 + i * .35, bob_phase=i * 1.9, pulse=.09, pulse_speed=1.8 + .3 * i, fire_scale=1.3)
            for i, (x, y, r, z) in enumerate(spots)]


def sparks(spots):
    """Drifting embers."""
    d = lambda x, y, r, c: poly_s([(x, y - r * 1.5), (x + r, y), (x, y + r * 1.5), (x - r, y)], c)
    return [layer(f"spark{i}", f'<circle cx="{x}" cy="{y}" r="{r * 2.4:.2f}" fill="{EMBER}" opacity=".2"/>' + d(x, y, r + 1.1, INK) + d(x, y, r, EMBER) + d(x, y, r * .5, HOT), 5, (x, y),
                  bob=4, bob_speed=1.6 + i * .5, bob_phase=i * 2, glow=.4, glow_speed=5 + i) for i, (x, y, r) in enumerate(spots)]


# ---------------------------------------------------------------- level 1: clay kiln, hound head made of a kettle and a shovel

def level1():
    m = -23
    s = flat(ell_d(2, 13, 30, 11), EMBER, .16)
    for x, y, r in ((-23, 11, 5), (-14, 15.4, 5.4), (15, 15, 5.6), (24, 10, 5)):
        s += ell(x, y, r, r * .72, "stone", sh=1)
    s += tube("M-14,-8 C-25,-12 -25,-20 -24,-30", 7, "rust") + ell(-24, -31, 5.6, 2.6, "rust", sw=1.4, sh=0) + flat(ell_d(-24, -31, 3.8, 1.4), INK) + rect(-28.6, -23, 9, 3.4, "iron", sh=.6)
    s += limb((13, 3), (33, 8), 7, 6.6, "wood") + limb((12, 9), (31, 15), 7.4, 7, "wood") + "".join(ell(x, y, 2.9, 3.5, "wood", sw=1.1, sh=.5) + line(ell_d(x, y, 1.2, 1.6), .7) for x, y in ((33, 8), (31, 15)))
    s += blob([(-22, 8), (-23.4, -4), (-17, -15), (-7, -19.4), (7, -19.4), (17, -15), (22.6, -4), (21, 9), (12, 14.6), (-1, 16.4), (-13, 14.6)], CLAY, tension=.8, sh=2.4)
    s += brush([(-21, -8), (-15, -6.4), (-12, -8)], 1.2) + brush([(12, -6), (17, -5), (22, -7)], 1.2) + brush([(13, 5), (17, 5.4), (21, 3)], 1.2) + brush([(-9, -19), (-10, -14), (-7, -12)], 1.1) + brush([(8, -19), (10, -14.6), (14, -14)], 1.1) + brush([(16, -5), (15, 0), (16, 5)], 1.1)
    s += flat(smooth_d(arc(-2, 4, 11.8, 12.4, 180, 360) + [(9.6, 12), (-13.6, 12)], True, .4), INK)
    door = "M-11.4,13 V4 C-11.4,-4 -8,-6.4 -2,-6.4 C4,-6.4 7.4,-4 7.4,4 V13 Z"
    fire = clip(door, flat(door, mix(DEEP, EMBER, .35)) + flame(-7.4, 14, 11, 17, -1, sw=0) + flame(4, 14, 11, 16, 1, sw=0, flip=True) + flame(-2, 14.6, 13, 21, 0, sw=0))
    front = "".join(line(f"M{x},{y0} V14", 2.5) + line(f"M{x - .5},{y0 + 3} V8", .8, tones("iron")[0]) for x, y0 in ((-7, -5), (-2, -6), (3, -5)))
    front += line("M-12.4,4 H8.4", 2.5) + line("M-11,3.6 H7", .8, tones("iron")[0])
    front += shape(poly_d(arc(-2, 4, 14, 14.4, 180, 360) + arc(-2, 4, 10.4, 11, 360, 180)), "stone", sw=1.4, sh=.8, hl=.9, hatch=False) + "".join(line(f"M{-2 + 10.4 * math.cos(a):.1f},{4 + 11 * math.sin(a):.1f} L{-2 + 14 * math.cos(a):.1f},{4 + 14.4 * math.sin(a):.1f}", 1.1) for a in (-2.6, -2.05, -1.57, -1.09, -.54))
    front += rect(-15.4, 12, 27, 4.6, "iron", sh=.7) + ell(0, -19, 10.4, 4.4, "iron", sh=1)
    # head
    P = mapper(m, 1)
    head = horn(P((-7, -6), (-14, -11), (-15, -18)), 4, .8, "iron") + horn(P((-1, -8), (-5, -15), (-2, -21)), 4.4, .8, "iron")
    head += blob(P((-13, 0), (-9, -8), (0, -9.6), (9, -8), (20, -8.6), (27, -6.6), (28, -2), (18, -.6), (8, 1), (4, 8), (-6, 9)), "rust", tension=.75, sh=1.4, rim=GLOWRIM)
    head += poly(P((8, -9), (24, -9), (29, -6), (28.6, -2.6), (9, -2)), "iron", sh=1) + rivets(P((11.6, -6), (23.4, -6)), .9)
    head += "".join(tooth(x, m + y, L, 3.4, 92) for x, y, L in ((26, -2.4, 6), (20.4, -2, 4), (15, -1.6, 4.6)))
    head += circ(-4, m + 1, 4.4, "iron", sh=1) + circ(-4, m + 1, 1.4, INK, sw=0, sh=0, hl=0) + eye(3.6, m - 4.4, 2, EMBER, .3)
    jaw = blob(P((-4, 4), (8, 5.4), (20, 5), (29, 1.6), (30, 5), (24, 10), (10, 11.4), (-3, 9)), "iron", tension=.55, sh=.8, rim=GLOWRIM)
    jaw += "".join(tooth(x, m + y, L, 3.2, -88) for x, y, L in ((23, 5, 4.4), (17, 6, 3.6)))
    throat = flat(smooth_d(P((4, 0), (16, -1), (27, -1.6), (27, 3), (16, 6.4), (5, 6))), EMBER) + flat(smooth_d(P((14, 2.4), (20, 1.4), (27, 1), (20, 3.4))), HOT)
    return {"layers": [layer("base", s, 0), layer("fire", fire, .5, (-2, 13), glow=.7, glow_speed=7, fire_scale=1.06), layer("front", front, 1),
                       layer("heat", halo(-2, 4, 20, 18), .3, (-2, 4), glow=.35, glow_speed=5),
                       layer("throat", throat, 2, (4, m + 2), "turret", glow=.55, glow_speed=6, fire_scale=1.15), layer("jaw", jaw, 2.5, (-3, m + 6), "turret", sway=.05, sway_speed=2.6, fire_move=(-1, 3.5)),
                       layer("pilot", torch(27, m + 1.6, 11, 6.4), 2.2, (26, m + 1.6), "turret", pulse=.14, pulse_speed=11, fire_scale=2),
                       layer("turret", head, 3, (0, m), aim=True, recoil=3)] + smokes([(-25, -37.6, 5, -.5), (-29, -46, 3.4, -.6)]),
            "muzzles": [[32, m + 1]]}


# ---------------------------------------------------------------- level 2: riveted iron furnace with bellows and a horned demon

def _teeth(P, k, up, low, mat="bone"):
    """Two rows of teeth: (x, y, length, width) in head units."""
    row = lambda T, a: "".join(tooth(*P((x, y))[0], L * k, w * k, a + (x % 3 - 1) * 4, mat) for x, y, L, w in T)
    return row(up, 92), row(low, -88)


def level2():
    m = -31
    s = flat(ell_d(2, 13, 36, 14), EMBER, .16)
    s += drum(0, 3, 8.6, 27, 29, 9.6, 10.4, "stone", sh=1.4) + "".join(line(f"M{x},{y} v4.6", 1.1) for x, y in on_rim((-22, -14, -4, 7, 16, 23), 4.6, 28, 9.8))
    s += tube("M-13,-12 C-26,-14 -27,-24 -26,-39", 8, "rust") + rect(-31.6, -31, 10.6, 3.6, "iron", sh=.6) + ell(-26, -40, 6.6, 3, "rust", sw=1.4, sh=0) + flat(ell_d(-26, -40, 4.6, 1.7), INK)
    s += tube("M14,-10 C24,-12 25,-16 25,-24", 6.4, "rust") + ell(25, -24.6, 5.2, 2.4, "rust", sw=1.4, sh=0) + flat(ell_d(25, -24.6, 3.5, 1.3), INK)
    s += drum(0, -20, 3, 20, 23.5, 7.6, 9.4, "iron", bulge=2.6, sh=2.2)
    s += poly([(12, -17), (21, -20.4), (23.6, -8), (14, -4)], "rust", sh=1) + rivets([(14.4, -14.6), (20.2, -17), (15.6, -6.6), (21.4, -9.6)], .9)
    s += band(0, -17.6, 22, 7.8, 3.6, "gunmetal") + rivets(on_rim((-18, -10, 0, 10, 18), -15.8, 22, 7.8), .9)
    s += ell(0, -21, 18.6, 7, "gunmetal", sh=1.2, hl=1) + limb((0, -20), (0, m), 10, 9, "iron", sh=1.6)
    # furnace mouth: jagged iron teeth over the fire
    q = (-3, 1.4)
    door = smooth_d([(-17.6, -4), (-10, -8), (-3, -8.6), (5, -8), (12, -4.6), (10.6, 5.6), (5, 11), (-3, 12.4), (-11, 11), (-16.4, 6)], True, .8)
    fire = clip(door, flat(door, mix(DEEP, EMBER, .35)) + flame(-11, 13, 13, 19, -1.4, sw=0) + flame(6, 13, 13, 18, 1.4, sw=0, flip=True) + flame(-2.6, 14, 15, 24, 0, sw=0))
    frame = shape(holes(([(-21, -5), (-12, -11.6), (-3, -12.6), (7, -11.6), (15.6, -6), (14, 7), (7, 14), (-3, 15.8), (-14, 14), (-20, 7)], .8),
                        [([(-17.6, -4), (-10, -8), (-3, -8.6), (5, -8), (12, -4.6), (10.6, 5.6), (5, 11), (-3, 12.4), (-11, 11), (-16.4, 6)], .8)]), "gunmetal", sw=1.4, sh=.7, hl=.9, hatch=False)
    frame += rivets([(-18.6, .6), (-15.2, 9.4), (-3, 14.2), (9.6, 9.6), (13.2, .6), (8.4, -8.6), (-3, -10.6), (-13.6, -8)], .9)
    frame += "".join(tooth(x, y, L, 5, a, "iron", sw=1.1) for x, y, L, a in ((-12.6, -7, 7.6, 84), (-6, -8.4, 9, 90), (.6, -8.6, 7.6, 90), (7, -7.6, 8.6, 98), (-12, 10.6, 6.4, -80), (-4.6, 12.2, 8, -90), (3.4, 11.6, 6.6, -96)))
    bell = poly([(-33, -13), (-17.6, -5), (-17.6, 4), (-33, 9)], "leather", sh=1.4) + "".join(line(f"M{x},{y0} L{x + 1},{y1}", 1.3) for x, y0, y1 in ((-29, -10.6, 7), (-25, -8.6, 5.8), (-21, -6.8, 4.6)))
    bell += limb((-36, -15.4), (-17, -5.8), 4, 3.4, "wood", sh=.7) + limb((-36, 11), (-17, 4.6), 4, 3.4, "wood", sh=.7)
    # head
    P = mapper(m, 1.12)
    k = 1.12
    head = horn(P((-9, -7), (-19, -10), (-24, -18), (-21, -25)), 7, 1, "bone", rings=3) + horn(P((-1, -9), (-8, -15), (-9, -23), (-4, -29)), 7.6, 1, "bone", rings=3)
    head += "".join(tooth(*P((x, y))[0], 9, 7, a, "iron", sw=1.4) for x, y, a in ((-13, 1, 172), (-11, 7, 150)))
    head += blob(P((-15, -3), (-10, -10.6), (0, -12), (9, -10), (14, -6.6), (22, -8), (28.6, -9), (32, -5.6), (31, -.6), (20, .8), (9, 1.4), (4, 8.6), (-6, 10.6), (-13, 6)), "iron", tension=.8, sh=1.6, rim=GLOWRIM)
    head += blob(P((-4, -10), (4, -13.4), (13, -9), (15.6, -4.4), (9, -6.4), (2, -7)), "rust", tension=.7, sh=.7) + rivets(P((-1, -9), (4, -10)), .9)
    head += rivets(P((20, -4), (25.4, -4.6), (-10, 2), (-6, 7)), 1) + flat(ell_d(28.6 * k, m - 6.4 * k, 1.7, 1.2, 20), INK) + brush(P((14, -2.6), (18, -5.6), (24, -7)), 1.2)
    up, low = _teeth(P, k, [(29, -.8, 7.6, 4.4), (23.4, 0, 4.6, 3.6), (18.4, .4, 5.4, 3.8), (13, 1, 4, 3.4)], [(27, 7.8, 5.6, 4), (21, 9, 4, 3.4), (15.6, 9.6, 4.6, 3.6)])
    head += up + eye(7 * k, m - 3.6 * k, 2.5, EMBER, .35)
    jaw = blob(P((-5, 5), (7, 8), (19, 8.4), (29.6, 4.4), (32, 8), (27, 14), (13, 16), (-2, 12.4)), "rust", tension=.6, sh=.8, rim=EMBER) + low + rivets(P((6, 11.4), (13, 12.4)), .9)
    throat = flat(smooth_d(P((4, 0), (18, -1), (30, -2), (30, 7), (18, 10), (5, 9))), EMBER) + flat(smooth_d(P((12, 5), (20, 3), (30, 2), (29, 4.6), (19, 6.2))), HOT)
    return {"layers": [layer("base", s, 0), layer("heat", halo(-3, 1, 25, 21), .3, (-3, 1), glow=.35, glow_speed=5), layer("fire", fire, .5, (-3, 13), glow=.7, glow_speed=7, fire_scale=1.05),
                       layer("bellows", bell, .8, (-17, -1), pulse=.07, pulse_speed=2.4, fire_scale=.8), layer("front", frame, 1),
                       layer("throat", throat, 2, (5, m + 4), "turret", glow=.55, glow_speed=6, fire_scale=1.12), layer("pilot", torch(31, m + 3, 13, 8), 2.2, (30, m + 3), "turret", pulse=.14, pulse_speed=11, fire_scale=2.1),
                       layer("jaw", jaw, 2.5, P((-4, 7))[0], "turret", sway=.05, sway_speed=2.4, fire_move=(-1.4, 4.5)), layer("turret", head, 3, (0, m), aim=True, recoil=3.5)]
            + smokes([(-29, -47.6, 5.8, -.5), (-37, -55.6, 4, -.6), (27, -30, 3.8, -.5)]), "muzzles": [[37, m + 3]]}


# ---------------------------------------------------------------- level 3: dark steel furnace, skull door, gold-horned dragon

def dragon(m, k, mat, trim):
    """Armoured dragon head: returns (upper head, jaw, throat, eye position, hinge)."""
    P = mapper(m, k)
    s = horn(P((-8, -8), (-20, -11), (-30, -10), (-38, -18)), 8.4 * k, 1.2, trim, rings=4)
    s += "".join(tooth(*P((x, y))[0], L * k, 7.4 * k, a, mat, sw=1.5, sh=.8, hl=.8) for x, y, L, a in ((-13, -2, 15, -174), (-13, 4, 14, 164), (-9, 9, 11, 142)))
    s += blob(P((-16, -3), (-11, -11.6), (-1, -14), (8, -12.4), (14, -7.6), (22, -8.4), (28, -11), (33.6, -7.6), (35, -1), (34, 4.6), (30.6, 1.2), (21, 1.6), (11, 2.2), (5, 9.6), (-5, 12), (-13, 7)), mat, tension=.8, sh=1.6 * k, rim=GLOWRIM)
    s += brush(P((-10, -4), (-5, 1), (-7, 7)), 1.4) + brush(P((-4, -2), (0, 3), (-1, 8)), 1.3) + brush(P((15, -4.6), (21, -4), (27, -6)), 1.3)
    s += horn(P((0, -11), (-8, -19), (-19, -21), (-26, -31)), 9 * k, 1.2, trim, rings=4)
    s += blob(P((-6, -10.6), (4, -15.6), (13, -10.6), (18.6, -4.6), (10, -7.2), (2, -7.6)), trim, tension=.7, sh=.8)
    s += "".join(tooth(*P((x, y))[0], 6.6 * k, 5 * k, -112, trim, sw=1.2) for x, y in ((20, -8.4), (26.4, -10.4)))
    s += flat(ell_d(30 * k, m - 6.6 * k, 2.2 * k, 1.4 * k, 25), INK) + flat(ell_d(30.2 * k, m - 6.4 * k, 1.1 * k, .7 * k, 25), EMBER)
    up, low = _teeth(P, k, [(27, 1.4, 7, 4.4), (21.4, 1.6, 4.6, 3.6), (16.2, 2, 6, 4), (11, 3, 4, 3.4)], [(29.4, 8.6, 7, 4.2), (23.4, 10.4, 4.4, 3.6), (17.6, 11, 5.4, 3.8), (12.6, 11, 3.8, 3.2)])
    jaw = blob(P((-6, 6), (7, 9.6), (20, 10), (30, 6.4), (34, 3), (34.6, 9), (29, 15.4), (15, 18), (-2, 14.4)), mat, tension=.65, sh=.7 * k, rim=EMBER) + low
    throat = flat(smooth_d(P((4, 1), (18, 0), (31, -1), (32, 7), (18, 12), (5, 11))), EMBER) + flat(smooth_d(P((13, 6.4), (22, 4.2), (32, 3), (31, 6), (21, 7.8))), HOT)
    return s + up, jaw, throat, (8.4 * k, m - 4.6 * k), P((-4, 8))[0]


def level3():
    m = -42
    s = flat(ell_d(2, 13, 40, 15), EMBER, .16)
    s += drum(0, 1, 8.4, 28, 31, 10, 10.6, "gunmetal", sh=1.3)
    for x in (-27, -18, 18, 27):
        s += tooth(x, 14 - abs(x) * .22, 11, 7.6, -90 + x * .9, "gold", sw=1.3, sh=.8)
    for x, y0, y1, w in ((-26, -8, -46, 9), (26, -6, -36, 8)):
        s += tube(f"M{x * .5},{y0} C{x},{y0 - 2} {x},{y0 - 12} {x},{y1}", w, "iron") + rect(x - w * .72, y1 + 8, w * 1.44, 3.8, "gold", sh=.6) + rect(x - w * .72, y1 + 1, w * 1.44, 4, "gunmetal", sh=.6) + ell(x, y1, w * .8, w * .34, "iron", sw=1.4, sh=0) + flat(ell_d(x, y1, w * .54, w * .19), DEEP)
    s += drum(0, -29, 0, 21.6, 25, 7.8, 9.6, "gunmetal", bulge=3, sh=2.4)
    s += band(0, -26, 24, 8, 3.8, "gold") + rivets(on_rim((-19, 19), -24, 24, 8), .9, "iron") + band(0, -1, 26, 9.6, 3.6, "gold")
    s += ell(0, -30, 20, 7.4, "iron", sh=1.2) + drum(0, m + 8, -31, 9, 12, 3, 4.4, "gunmetal", sh=1.4)
    # skull-shaped furnace door with real openings
    eyeL = [(-12.4, -11), (-6, -8.4), (-2.6, -5), (-5, -1.4), (-10, -1.6), (-13, -5)]
    eyeR = [(12.4, -11), (13, -5), (10, -1.6), (5, -1.4), (2.6, -5), (6, -8.4)]
    nose = [(0, -2), (2.4, 2.4), (-2.4, 2.4)]
    maw = [(-11, 4.6), (-5, 4), (0, 5), (5, 4), (11, 4.6), (9.4, 11), (5, 14.6), (-5, 14.6), (-9.4, 11)]
    outer = [(-17.4, -8), (-13, -17), (0, -20), (13, -17), (17.4, -8), (16, 1), (13.4, 6), (12, 14), (6, 18.4), (-6, 18.4), (-12, 14), (-13.4, 6), (-16, 1)]
    back = flat(smooth_d(outer), INK)
    door = smooth_d([(x * .9, y * .9) for x, y in outer])
    fire = clip(door, flat(door, mix(DEEP, EMBER, .4)) + flame(-8, 15, 15, 27, -2, sw=0) + flame(8, 15, 15, 26, 2, sw=0, flip=True) + flame(0, 16, 14, 25, 0, sw=0))
    face = shape(holes((outer, .8), [(eyeL, .5), (eyeR, .5), (nose, .1), (maw, .5)]), "steel", sw=1.6, sh=1, hl=1.2)
    face += "".join(line(f"M{x},{y0} V{y1}", 2.6) + line(f"M{x - .5},{y0 + 1} V{y1 - 3}", .8, "#d8dde0") for x, y0, y1 in ((-6, 4, 14), (-2, 4.6, 15), (2, 4.6, 15), (6, 4, 14)))
    face += brush([(-14, -13.4), (-7, -11.6), (-1.6, -7)], 2.6) + brush([(14, -13.4), (7, -11.6), (1.6, -7)], 2.6) + brush([(4, -19), (6, -15), (4, -13), (7, -11)], 1.2) + rivets([(-14.8, -3), (14.8, -3), (0, -16.6)], 1.1, "gold")
    head, jaw, throat, (ex, ey), hinge = dragon(m, 1.08, "gunmetal", "gold")
    ch = chain([(-20, -21), (-30, -10), (-25, 4)], 2.7)
    ch2 = chain([(20, -21), (31, -8), (24, 5)], 2.7)
    return {"layers": [layer("base", s + back, 0), layer("heat", halo(0, 0, 29, 25), .3, (0, 0), glow=.35, glow_speed=5), layer("fire", fire, .5, (0, 15), glow=.7, glow_speed=7, fire_scale=1.04), layer("front", face, 1),
                       layer("chainL", ch, 1.3, (-20, -21), sway=.07, sway_speed=2), layer("chainR", ch2, 1.3, (20, -21), sway=.07, sway_speed=2.3, sway_phase=1.6),
                       layer("throat", throat, 2, (6, m + 5), "turret", glow=.55, glow_speed=6, fire_scale=1.12), layer("pilot", torch(33, m + 4.6, 15, 9), 2.2, (32, m + 4.6), "turret", pulse=.14, pulse_speed=11, fire_scale=2.2),
                       layer("jaw", jaw, 2.5, hinge, "turret", sway=.05, sway_speed=2.2, fire_move=(-2, 5.5)), layer("turret", head, 3, (0, m), aim=True, recoil=4),
                       layer("eye", eye(ex, ey, 2.9, EMBER, .38), 3.5, (ex, ey), "turret", glow=.6, glow_speed=3)]
            + smokes([(-35, -51, 6.4, -.5), (-43, -61, 4.4, -.6), (30, -43, 5, -.5)]), "muzzles": [[40, m + 5]]}


# ---------------------------------------------------------------- 4a / 5a: Dragon Maw

def _skull_head(m, k, big):
    """Horned dragon skull, pivot at the neck. Returns (cranium, jaw, throat, eye position, hinge)."""
    P = mapper(m, k)
    s = horn(P((-7, -8), (-19, -13), (-31, -10), (-41, -17)), 9 * k, 1.2, HORN, rings=5)
    if big:
        s += "".join(horn(P((x, y), (x - 6, y + 3), (x - 12, y + 2 + i * 4)), 5 * k, 1, HORN) for i, (x, y) in enumerate(((-12, 1), (-9, 8))))
    s += horn(P((1, -8), (-9, -20), (-23, -22), (-34, -33)), 10 * k, 1.2, HORN, rings=5)
    s += horn(P((29, -5), (31.6, -11), (30.6, -17)), 6 * k, 1, HORN)
    s += blob(P((-15, -5), (-10, -12.6), (1, -14.6), (9, -11.6), (15.6, -6), (24, -5.2), (31, -8), (37.4, -5.2), (40.4, 1), (39.6, 9.8), (35.4, 3.8), (25, 2.6), (15, 3.4), (9.6, 5), (6, 12), (0, 8), (-6, 11), (-12, 6)), "bone", tension=.75, sh=1.7 * k, hl=1.4, rim=GLOWRIM)
    # sockets: fire shows through the bone
    s += flat(smooth_d(P((0, -8.6), (8, -7), (13, -2.6), (9, 1.6), (2, 1.8), (-2.4, -3)), True, .8), INK)
    s += flat(smooth_d(P((-10.6, -5.6), (-6, -7.4), (-5, -1), (-7.4, 4), (-11, 1))), INK) + flat(smooth_d(P((-9.4, -2), (-6.8, -3), (-7.4, 2.4), (-9.6, .8))), EMBER)
    s += flat(smooth_d(P((27, -2.6), (32, -5.4), (35.8, -2.4), (31, -.4))), INK) + flat(smooth_d(P((29.6, -2.4), (32.6, -3.8), (34, -2))), EMBER)
    s += blob(P((-5, -9.4), (3, -13.6), (12, -10.4), (18.4, -2.6), (10.6, -5.2), (2, -7.6)), "bone", tension=.55, sh=.6 * k, hl=1.2, sw=1.3, hatch=False) + brush(P((14, -4.6), (19, -2), (24, -2.4)), 1.3) + brush(P((-11, -9), (-7.4, -10), (-6.6, -12.4)), 1.2) + brush(P((18.6, -6), (20.4, -4), (19, -1.6)), 1.1) + brush(P((-1, 3.6), (3, 5.6), (4.6, 9)), 1.2)
    ivory = ("#ffffff", "#f1e6c2", "#9c8a5c")
    up, low = _teeth(P, k, [(31.6, 3, 9, 4.6), (26.4, 2.4, 5.4, 3.8), (21, 2.6, 7.6, 4.4), (15.8, 3, 4.6, 3.6), (11.6, 4, 5.4, 3.6)], [(33, 9.6, 9, 4.6), (27, 11.6, 5, 3.8), (21, 12.4, 6.6, 4), (15.4, 12.4, 4.4, 3.4)], ivory)
    if big:  # one gilded fang
        up += tooth(*P((21, 2.6))[0], 8.6 * k, 4.8 * k, 92, "gold", sw=1.1)
    jaw = blob(P((-6, 6), (2, 9), (8, 12), (20, 12.4), (31, 8.8), (37.6, 5), (38.4, 10.6), (32, 17.4), (17, 20), (3, 17), (-4, 12)), ("#efe0b4", "#b8a578", "#665532"), tension=.65, sh=.9 * k, rim=EMBER) + low
    jaw += brush(P((8, 15), (14, 15.4), (18, 17.6)), 1.1)
    throat = flat(smooth_d(P((3, 1), (18, 0), (33, 0), (34, 8), (19, 14), (4, 12))), EMBER) + flat(smooth_d(P((12, 7.4), (22, 5), (34, 4), (33, 7), (22, 9.4))), HOT)
    ex, ey = 5.4 * k, m - 2.8 * k
    glare = flat(smooth_d(P((.6, -5.6), (6, -4), (11, -1.4), (7, .8), (2, .4))), DEEP) + glow(ex, ey, 2.2 * k, EMBER)
    glare += poly_s(P((-1.6, -7), (12.6, -4), (12, -1.4), (0, -5.2)), INK)
    return s + up, jaw, throat, glare, (ex, ey), P((-3, 9))[0]


def _wing(side):
    """Burnt wing: bone fingers with a torn membrane."""
    Q = lambda *v: [(side * x, y) for x, y in v]
    hide = ("#c4553a", "#7a2320", "#350e10")
    mem = [(9, -38), (22, -54), (41, -68), (56, -58), (69, -45), (60, -36), (60, -26), (66, -14), (55, -11), (51, -4), (50, 7), (39, 0), (28, -2), (12, 4)]
    hole = [(49, -38), (55, -30), (50, -24), (46, -30)]
    hole2 = [(32, -20), (37, -12), (32, -8)]
    pts, h1, h2 = Q(*mem), Q(*hole), Q(*hole2)
    if side < 0:
        pts, h1, h2 = pts[::-1], h1[::-1], h2[::-1]
    s = shape(holes((pts, .45), [(h1, .5), (h2, .4)]), hide, sw=1.7, sh=2, hl=1.2, rim=EMBER if side > 0 else GLOWRIM)
    for tip in ((68, -44), (65, -14), (49, 6)):
        s += horn(Q((41, -67), ((41 + tip[0]) / 2 + 3, (-67 + tip[1]) / 2 - 3), tip), 4.2, 1.4, "bone")
    s += horn(Q((9, -34), (22, -51), (41, -67)), 7.2, 5, "bone") + circ(side * 41, -67, 3.8, "bone", sh=.8)
    return s


def _ribs(k=1.0):
    """Ribcage around the furnace core: spine and three pairs of ribs."""
    s = ""
    for y, w, d in ((-38, 16, 12), (-29, 20, 13), (-20, 22, 13), (-11, 21, 13)):
        for q in (-1, 1):
            s += horn([(q * 2, y), (q * w * .66, y - 2.4), (q * w, y + d * .4), (q * w * .86, y + d * .86), (q * w * .5, y + d * 1.12)], 5.2, 2.2, "bone", sh=.8, sw=1.3)
    return s + "".join(blob([(-4.4, y - 3.6), (4.4, y - 3.6), (5.4, y + 1), (3, y + 4), (-3, y + 4), (-5.4, y + 1)], "bone", tension=.6, sh=.9, sw=1.3) for y in (-41, -33, -25))


def _skullfire(x, y, r):
    """Burning skull that circles the tower."""
    return flame(x, y + r * .7, r * 2.1, r * 3.3, r * .3, sw=1.2, core=False) + skull(x, y, r, HORN) + "".join(f'<circle cx="{x + q * r * .36:.2f}" cy="{y - r * .02:.2f}" r="{r * .2:.2f}" fill="{EMBER}"/>' for q in (-1, 1))


def maw(prime):
    m = -50 if not prime else -58
    k = 1.18 if not prime else 1.36
    s = flat(ell_d(0, 13, 44, 18), EMBER, .16)
    # iron brazier with claws
    for x in (-30, -16, 16, 30):
        s += horn([(x * .8, 6), (x * 1.06, 15 - abs(x) * .1), (x * 1.16, 26 - abs(x) * .22)], 8, 2.4, "gold" if prime else "iron")
    s += drum(0, -2, 10.4, 31, 24, 10, 9, "gunmetal", bulge=2, sh=1) + ell(0, -2, 31.6, 10.4, "iron", sw=1.7, sh=0, hl=1.2) + flat(ell_d(0, -2, 27.6, 8), INK)
    s += flat(ell_d(0, 0, 25.6, 6.6), DEEP) + flat(smooth_d([(-17, -2), (-19, -20), (-14, -38), (0, -44), (14, -38), (19, -20), (17, -2), (0, 4)]), INK)
    fire = flame(-9, 3, 21, 36, -2, sw=1.3, core=False) + flame(9, 3, 21, 34, 2, sw=1.3, core=False, flip=True) + flame(0, 4, 22, 46, 0, sw=1.2)
    coals = "".join(blob([(x - r, y + r * .5), (x - r * .7, y - r * .7), (x + r * .3, y - r), (x + r, y - r * .1), (x + r * .6, y + r * .8), (x - r * .3, y + r)], CHAR, tension=.3, sw=1.2, sh=.8, hl=.8, hatch=False) + seam([(x - r * .5, y - r * .5), (x + r * .05, y - r * .05), (x - r * .1, y + r * .7)], 1)
                    for x, y, r in ((-22, -1.6, 4.6), (-12.6, 1.6, 5.2), (-2, 3.4, 5.6), (8.4, 2.4, 4.8), (17.4, 0, 5), (24.6, -3.4, 3.6)))
    lip = band(0, -1.4, 31.4, 10.4, 4, "iron" if not prime else "gold") + rivets(on_rim((-26, -17, -6, 6, 17, 26), .6, 31.4, 10.4), 1, "steel" if not prime else "iron")
    neck = "".join(blob([(-5.4 * q, y - 3.4), (5.4 * q, y - 3.4), (7.4 * q, y + .4), (3.6 * q, y + 4), (-3.6 * q, y + 4), (-7.4 * q, y + .4)], "bone", tension=.6, sh=.9, sw=1.4) for y, q in ((-41, 1.1), (m + 6, 1)))
    collar = band(0, m + 11, 11, 4, 5.4, "iron", sw=1.6) + rivets(on_rim((-7, 0, 7), m + 13.6, 11, 4), 1)
    stake = lambda x: horn([(x, 14), (x * 1.04, 2), (x * 1.12, -9)], 6.4, 5, "rust") + circ(x * 1.12, -9, 3.6, "iron", sh=.8) + circ(x * 1.12, -9, 1.2, INK, sw=0, sh=0, hl=0, hatch=False)
    head, jaw, throat, glare, (ex, ey), hinge = _skull_head(m, k, prime)
    z = stake(-32) + stake(32)
    layers = [layer("base", s, 0), layer("heat", halo(0, -14, 33, 32), .2, (0, -14), glow=.35, glow_speed=5),
              layer("fire", fire, .5, (0, 4), pulse=.05, pulse_speed=8, glow=.8, glow_speed=9, fire_scale=1.14),
              layer("ribs", neck + _ribs(), 1, (0, 0), pulse=.02, pulse_speed=2, fire_scale=1.05), layer("front", coals + lip + z, 1.2),
              layer("chainL", chain([(-35.4, -10), (-29, -20), (-20, -28), (-9, m + 14)], 3), 1.4, (-35.4, -10), sway=.04, sway_speed=2.1),
              layer("chainR", chain([(35.4, -10), (29, -19), (20, -27), (9, m + 14)], 3), 1.4, (35.4, -10), sway=.04, sway_speed=2.4, sway_phase=1.5), layer("collar", collar, 1.5),
              layer("throat", throat, 2, (6 * k, m + 6 * k), "turret", glow=.55, glow_speed=6, fire_scale=1.1), layer("pilot", torch(35 * k, m + 6 * k, 15 * k, 9 * k), 2.2, (34 * k, m + 6 * k), "turret", pulse=.14, pulse_speed=11, fire_scale=2.2),
              layer("jaw", jaw, 2.5, hinge, "turret", sway=.06, sway_speed=2, fire_move=(-3, 8)), layer("turret", head, 3, (0, m), aim=True, recoil=5),
              layer("eye", glare, 3.5, (ex, ey), "turret", glow=.65, glow_speed=3, fire_scale=1.15)]
    if prime:
        layers += [layer("wingL", _wing(-1), -1, (-9, -38), sway=.05, sway_speed=1.8), layer("wingR", _wing(1), -1, (9, -38), sway=.05, sway_speed=1.8, sway_phase=math.pi)]
        P = mapper(m, k)
        mane = "".join(group(flame(x * k, m + y * k, w * k, h * k, 0, sw=1.4, core=False, flip=bool(i % 2)), rot=a, about=(x * k, m + y * k)) for i, (x, y, w, h, a) in enumerate(((-10, 6, 11, 20, -108), (-11, -2, 13, 27, -84), (-7, -9, 12, 22, -58))))
        layers.append(layer("mane", mane, 2.9, P((-8, -2))[0], "turret", pulse=.09, pulse_speed=7, fire_scale=1.25))
        crown = shape(poly_d(P((-4, -13), (-8, -23), (-1, -18.6), (3, -27), (6.4, -18), (13, -20.4), (11.6, -10.6), (4, -13.8))), "gold", sw=1.7, sh=1.1, hl=1.1, hatch=False) + glow(*[round(v, 2) for v in P((3.4, -16))[0]], 1.7, "#ff3a1e")
        layers.append(layer("crown", crown, 3.2, P((4, -13))[0], "turret"))
        ringf = line(ell_d(0, 9, 47, 22), 5.4, EMBER, opacity=.25) + line(ell_d(0, 9, 47, 22), 3.4) + line(ell_d(0, 9, 47, 22), 1.6, EMBER)
        ringf += "".join(flame(round(47 * math.cos(a), 2), round(9 + 22 * math.sin(a) + 1.4, 2), 5.4, 9 + i % 3 * 2, 0, sw=1.1, core=False, flip=bool(i % 2)) for i, a in enumerate(math.tau * j / 9 + .2 for j in range(9)))
        layers.append(layer("aura", ringf, -2, (0, 8), glow=.55, glow_speed=4))
        layers += sparks([(-60, -84, 2), (62, -84, 1.7)])
        for i in range(3):  # orbiters share one rest point: the burning heart in the ribcage
            layers.append(layer(f"skull{i}", _skullfire(0, -14, 5.8), 1.6, (0, -14), orbit=(56, 17), orbit_speed=1.1, orbit_phase=.3 + i * 2.094))
    else:
        layers += sparks([(-38, -36, 2.2), (40, -26, 1.8), (-45, -52, 1.6)])
    return {"layers": layers, "muzzles": [[42 * k, m + 6 * k]]}


# ---------------------------------------------------------------- 4b / 5b: Magma Forge

def rock(x, y, r, seed=0, rot=0):
    """Molten boulder: obsidian crust, glowing underside and crack."""
    w = [1, .8, 1.1, .92, .84, 1.12, .9]
    pts = [(x + r * w[(i + seed) % 7] * math.cos(math.tau * i / 7 + rot), y + r * w[(i + seed) % 7] * math.sin(math.tau * i / 7 + rot)) for i in range(7)]
    return blob(pts, CHAR, tension=.15, sw=1.4, sh=r * .16, hl=r * .16, hatch=False, rim=EMBER, rim_w=max(1.2, r * .22)) + seam([(x - r * .55, y - r * .35), (x - r * .05, y + r * .02), (x + r * .1, y + r * .55)], max(1.1, r * .2))


def shard(x, y, L, w, ang, hot=0.0, mat=CHAR):
    """Obsidian spike with a facet; hot = glowing share of the tip."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    P = lambda t, o: (x + ux * L * t - uy * w * o, y + uy * L * t + ux * w * o)
    s = shape(poly_d([P(-.1, -.5), P(.35, -.56), P(1, 0), P(.45, .5), P(-.1, .5)]), mat, sw=1.6, sh=w * .1, hl=w * .1, hatch=False)
    s += poly_s([P(-.1, .1), P(.4, .06), P(1, 0), P(.45, .5), P(-.1, .5)], tones(mat)[2])
    if hot:
        s += poly_s([P(1 - hot, -.46 * hot / .6), P(1, 0), P(1 - hot, .42 * hot / .6), P(1 - hot * .84, 0)], EMBER) + poly_s([P(1 - hot * .5, -.2 * hot / .6), P(1, 0), P(1 - hot * .5, .18 * hot / .6), P(1 - hot * .36, 0)], HOT)
    return s


def lava(pts, crust=(), **kw):
    """Running lava: ember body, hot heart, drifting crust plates."""
    cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
    s = blob(pts, "ember", tension=.8, **{"sw": 1.6, "sh": 1.1, "hl": 1, "hatch": False, **kw})
    s += clip(smooth_d(pts, True, .8), flat(smooth_d([(cx + (x - cx) * .5, cy + (y - cy) * .86) for x, y in pts], True, .8), HOT))
    return s + "".join(blob([(x - r, y), (x - r * .3, y - r * .7), (x + r, y - r * .3), (x + r * .7, y + r * .6), (x - r * .5, y + r * .6)], CHAR, tension=.3, sw=.7, sh=.4, hl=.4, hatch=False) for x, y, r in crust)


def _golem(m, k, big):
    """Blocky basalt muzzle with an underbite, pivot at the neck."""
    P = mapper(m, k)
    hot = .55 if big else 0
    s = "".join(shard(*P((x, y))[0], L * k, w * k, a, hot) for x, y, L, w, a in ((-9, 0, 24, 10, 176), (-10, -7, 27, 11, -160), (-5, -12, 26, 11, -134), (4, -13, 20, 9, -112)))
    s += blob(P((-17, 0), (-15, -10), (-5, -16.4), (8, -15.4), (14, -10), (27, -11.4), (35, -6), (36, 2), (25, 3.4), (11, 3), (6, 11), (-6, 13.6), (-15, 9)), CHAR, tension=.14, sh=1.7 * k, hl=1.5, rim=EMBER)
    s += poly_s(P((-15, -9), (-5, -15.4), (0, -9), (-9, -4)), "#5d5274") + poly_s(P((16, -9.4), (26.6, -10.4), (33, -6), (20, -5.4)), "#5d5274") + poly_s(P((-9, -4), (0, -9), (3, 2), (-5, 5)), mix(CHAR[1], CHAR[2], .35))
    s += seam(P((-16, 1), (-9, -1), (-7, 5), (0, 7), (1, 11)), 1.8 * k) + seam(P((-5, -15), (-2, -9), (3, -9.6)), 1.5 * k) + seam(P((20, -10), (22, -5), (28, -3), (29, 2)), 1.5 * k)
    s += blob(P((-1, -11.6), (9, -12.6), (17, -6.4), (17.6, -2.8), (8, -6.6), (-1, -6)), CHAR, tension=.14, sh=.5, hl=1.2, sw=1.4)
    up = "".join(shard(*P((x, 2))[0], L * k, w * k, a) for x, L, w, a in ((29.6, 6.4, 5, 94), (21.4, 4.6, 4.4, 88)))
    jaw = blob(P((-8, 7), (3, 11.4), (10, 12), (28, 13.4), (38.6, 8), (41, 13), (36, 22), (18, 25.4), (-1, 19)), CHAR, tension=.14, sh=.9 * k, hl=1.4, rim=EMBER)
    jaw += poly_s(P((11, 13.4), (28, 14.8), (24, 18.4), (9, 17)), "#5d5274") + seam(P((4, 13), (9, 17), (16, 17.6), (19, 23)), 1.7 * k) + seam(P((30, 15), (32, 19), (37, 17)), 1.3 * k)
    jaw += "".join(shard(*P((x, y))[0], L * k, w * k, a, h) for x, y, L, w, a, h in ((35.6, 11, 17 if not big else 20, 7.4, -80, .5), (25.4, 13.6, 6.4, 4.8, -92, 0), (15, 13, 5, 4.4, -88, 0)))
    throat = flat(smooth_d(P((5, 1), (20, 0), (35, 0), (36, 11), (22, 16), (6, 14))), EMBER) + flat(smooth_d(P((14, 7.4), (24, 5.6), (35, 4.6), (34, 8.6), (23, 10.4))), HOT)
    ex, ey = P((9.4, -4))[0]
    return s + up, jaw, throat, (ex, ey), P((-5, 9))[0]


def _fist(side):
    """Floating basalt fist, knuckles forward, molten wrist."""
    x0, y0 = (-47, -20) if side < 0 else (51, -6)
    Q = lambda *v: [(x0 + side * x, y0 + y) for x, y in v]
    s = lava(Q((-7, 9), (7, 9), (6, 15), (2, 21), (-2, 17), (-6, 19)), sw=1.5)
    s += blob(Q((-12, -6), (-7, -12), (6, -13), (12, -7), (13, 5), (8, 12), (-7, 12), (-13, 5)), CHAR, tension=.14, sh=1.8, hl=1.5, rim=EMBER)
    s += "".join(blob(Q((x - 3, -13), (x + 2.6, -13.4), (x + 3.2, -5.4), (x - 2.6, -5)), CHAR, tension=.2, sh=.7, hl=1, sw=1.3, hatch=False) for x in (-8.6, -2.6, 3.4, 9.4))
    s += blob(Q((-13, -3), (-2, -4), (3, 0), (1, 4.6), (-10, 5)), CHAR, tension=.2, sh=.9, hl=1.1, sw=1.4, hatch=False)
    return s + seam(Q((5, -4), (8, 1), (5, 5), (7, 11)), 1.8) + seam(Q((-8, 6), (-3, 8), (-2, 12)), 1.4)


def volcano(prime):
    m = -45 if not prime else -53
    k = 1.1 if not prime else 1.3
    ty = -33 if not prime else -39
    s = flat(ell_d(0, 14, 44, 17), EMBER, .16) if not prime else ""
    # lava pool around the foot
    s += lava([(-37, 13), (-26, 7), (0, 10), (27, 6), (37, 11), (33, 19), (20, 20), (10, 25), (-1, 22), (-14, 25.6), (-28, 21)], ((-29, 15, 3), (23, 16.4, 3), (6, 21.6, 2.4)))
    s += "".join(shard(x, y, L, w, a, .4 if prime else 0) for x, y, L, w, a in ((-29, 10, 27, 10, -112), (-22, 2, 27, 11, -122), (30, 10, 25, 10, -66), (23, 2, 24, 11, -56)))
    body = [(-34, 11), (-30, 2), (-27, -4), (-26, -11), (-21, -17), (-20, -26), (-15, ty), (15, ty), (19, -28), (20, -18), (26, -11), (27, -3), (31, 3), (34, 10), (24, 15), (9, 18), (-8, 18), (-23, 16)]
    s += blob(body, CHAR, tension=.1, sh=2.4, hl=1.7)
    pale, dark = "#5d5274", mix(CHAR[1], CHAR[2], .45)
    for q in ([(-19, -25), (-14, ty + 2), (-10, -20), (-18, -12)], [(-25, -10), (-20, -16), (-18, -11), (-22, 0), (-26, -3)], [(-29, 2), (-22, 0), (-16, 10), (-32, 9)]):
        s += poly_s(q, pale)
    for q in ([(9, ty + 3), (14, ty + 3), (17, -26), (12, -14)], [(12, -14), (18, -16), (24, -9), (20, 0)], [(20, 0), (26, -1), (31, 9), (17, 12)]):
        s += poly_s(q, dark)
    s += "".join(line(d, 1.2) for d in ("M-18,-12 L-22,0 L-16,10", "M-10,-20 L-18,-12", "M12,-14 L20,0 L17,12"))
    s += seam([(-16, -28), (-19, -19), (-15, -14), (-21, -6), (-19, 1), (-25, 9)], 2.6) + seam([(16, -26), (13, -18), (19, -11), (16, -4), (23, 3), (21, 11)], 2.6)
    s += seam([(-21, -6), (-27, -5)], 1.6) + seam([(16, -4), (10, -1), (11, 6)], 1.7) + seam([(19, -11), (25, -8)], 1.5)
    # iron clamps that hold the mountain together, burst by the flow
    for q in ((-1, 1) if prime else (-1,)):
        s += poly([(q * 28, -17), (q * 9, -10.6), (q * 9, -5.4), (q * 29, -11.4)], "iron" if not prime else "gold", sh=.8, sw=1.4, hatch=False) + rivets([(q * 24, -13), (q * 13, -9.4)], 1.1, "steel" if not prime else "iron")
    # crater
    s += ell(0, ty, 16.6, 6.2, CHAR, sw=1.7, sh=0, hl=1.4) + flat(ell_d(0, ty + .4, 13.6, 4.4), EMBER) + flat(ell_d(-1, ty + 1.2, 10, 2.8), HOT)
    flow = lava([(-9, ty + 2), (0, ty + 4), (8, ty + 2), (6, ty + 10), (8, -14), (4, -7), (6, 2), (12, 11), (4, 18), (-9, 17), (-7, 8), (-3.4, 1), (-6, -8), (-3, -16), (-8, ty + 10)], ((-1, -17, 3), (2.4, -3, 2.6), (-1, 10, 3.4)))
    head, jaw, throat, (ex, ey), hinge = _golem(m, k, prime)
    layers = [layer("base", s, 0), layer("flow", flow, 1, (0, 14), glow=.82, glow_speed=2.6, pulse=.02, pulse_speed=2),
              layer("neck", lava([(-10, ty), (-8, m + 6), (8, m + 6), (10, ty), (5, ty + 5), (-5, ty + 5)], ((-4, ty - 1, 2.4), (4.4, ty + 1.6, 2))), 1.5, (0, ty), pulse=.04, pulse_speed=3),
              layer("throat", throat, 2, (6 * k, m + 7 * k), "turret", glow=.6, glow_speed=4, fire_scale=1.1), layer("pilot", torch(36 * k, m + 6.6 * k, 15 * k, 10 * k), 2.2, (35 * k, m + 6.6 * k), "turret", pulse=.14, pulse_speed=11, fire_scale=2.2),
              layer("jaw", jaw, 2.5, hinge, "turret", sway=.05, sway_speed=1.7, fire_move=(-2, 8)), layer("turret", head, 3, (0, m), aim=True, recoil=6),
              layer("eye", eye(ex, ey, 2.5 * k, EMBER, .32), 3.5, (ex, ey), "turret", glow=.6, glow_speed=2.4)]
    if prime:
        layers += [layer("chainL", chain([(-27, -13), (-31, -4), (-29, 5), (-33, 12)], 3), 1.3, (-27, -13), sway=.12, sway_speed=2),
                   layer("chainR", chain([(27, -13), (30, -4), (27, 4), (29, 9)], 3), 1.3, (27, -13), sway=.12, sway_speed=2.3, sway_phase=1.4)]
    else:
        layers.append(layer("chain", chain([(-27, -12), (-14, 0), (2, 4), (17, -1), (29, -11)], 3.1) + circ(29, -12, 3.4, "iron", sh=.7), 1.3, (0, -12), sway=.02, sway_speed=2.2, fire_scale=1.05))
    # side vents
    layers += [layer("ventL", flame(-26, -8, 13, 25 if not prime else 30, -3, core=False), -.2, (-26, -8), pulse=.1, pulse_speed=9, fire_scale=1.3),
               layer("ventR", flame(27, -6, 11, 20 if not prime else 26, 3, core=False, flip=True), -.2, (27, -6), pulse=.1, pulse_speed=10, pulse_phase=2, fire_scale=1.3)]
    rocks = [(-47, -40, 5.4), (45, -13, 4.4), (-47, -14, 3.4)] if not prime else [(-54, -60, 5.4), (62, -68, 4.4)]
    layers += [layer(f"float{i}", rock(x, y, r, i, i * .7), 4, (x, y), bob=3, bob_speed=1.2 + i * .3, bob_phase=i * 2.1, sway=.2, sway_speed=.8) for i, (x, y, r) in enumerate(rocks)]
    # orbiting boulders rest together as one crust plate on the lava stream
    n, rx, ry, yy = (3, 46, 14, -8) if not prime else (5, 60, 18, -8)
    layers += [layer(f"rock{i}", rock(1, yy, 5.6 if not i else 4 + i % 2), 6 - i * .01, (1, yy), orbit=(rx, ry), orbit_speed=1.0, orbit_phase=.5 + i * math.tau / n) for i in range(n)]
    if prime:
        layers += [layer("fistL", _fist(-1), 1.8, (-47, -20), bob=3, bob_speed=1.7, sway=.06, sway_speed=1.3), layer("fistR", _fist(1), 1.8, (51, -6), bob=3, bob_speed=1.7, bob_phase=2.2, sway=.06, sway_speed=1.3, sway_phase=2)]
        cy = m - 29
        ring = line(ell_d(0, cy - 3, 20, 5.4), 7) + line(ell_d(0, cy - 3, 20, 5.4), 3.6, tones("gold")[2])
        ring += "".join(shard(x, cy - 2 + y, L, 8.4, -90 + x * 1.5, .5) for x, y, L in ((-9, -4, 20), (9, -4, 20), (-18, -1, 17), (18, -1, 17), (0, 1, 26)))
        ring += band(0, cy - 4, 20.6, 5.6, 5.6, "gold", sw=1.7, sh=.8, hl=1) + glow(0, cy + 4.4, 1.9, "#ff3a1e") + rivets(on_rim((-15, -8, 8, 15), cy - 1.2, 20.6, 5.6), 1, "iron")
        layers.append(layer("crown", ring, 5, (0, cy), bob=2, bob_speed=1.9, pulse=.03, pulse_speed=3))
        aura = line(ell_d(0, 9, 49, 24), 6, EMBER, opacity=.25) + line(ell_d(0, 9, 49, 24), 3.6) + line(ell_d(0, 9, 49, 24), 1.7, EMBER)
        aura += "".join(shard(round(49 * math.cos(a), 2), round(10 + 24 * math.sin(a), 2), 8 + i % 2 * 3, 6, -90 + 24 * math.cos(a), .5) for i, a in enumerate(math.tau * j / 9 + .15 for j in range(9)))
        layers.append(layer("aura", aura, -2, (0, 8), glow=.55, glow_speed=3))
    else:
        layers += smokes([(-30, -37, 4.8, -.4), (-36, -47, 3.4, -.5)])
    return {"layers": layers, "muzzles": [[43 * k, m + 6.6 * k]]}


# ---------------------------------------------------------------- shared: draw freely, then bring each state to its size on the pad

def fit(spec, k, gy=14):
    """Scale a whole state around the ground point (0, gy)."""
    S = lambda p: [p[0] * k, gy + (p[1] - gy) * k]
    for l in spec["layers"]:
        l["svg"], l["pivot"] = group(l["svg"], scale=k, about=(0, gy)), S(l["pivot"])
        for a in ("orbit", "fire_move"):
            if a in l["anim"]:
                l["anim"][a] = [round(v * k, 2) for v in l["anim"][a]]
        for a in ("bob", "recoil"):
            if a in l["anim"]:
                l["anim"][a] = round(l["anim"][a] * k, 2)
    spec["muzzles"] = [[round(v, 1) for v in S(p)] for p in spec["muzzles"]]
    return spec


STATES = {"1": lambda: fit(level1(), .92), "2": lambda: fit(level2(), .86), "3": lambda: fit(level3(), .86),
          "4a": lambda: fit(maw(False), .84), "5a": lambda: fit(maw(True), .84),
          "4b": lambda: fit(volcano(False), .86), "5b": lambda: fit(volcano(True), .83)}
