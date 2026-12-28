"""Frost Spire: a frozen grave marker with an ice crystal floating over it, a skull locked inside.

1 snowed-in headstone, 2 iron-banded obelisk, 3 black and gold obelisk in a crust of ice, 4a/5a Glacier Heart (a frozen heart
beats in a rib cage of ice), 4b/5b Blizzard Engine (the obelisk turns into a windmill of ice blades).
The orbiting shards are drawn on their pivot, each at its own angle, so in the rest pose they form a snowflake emblem.
"""
import math
import random

from build_towers import layer
from ink import (INK, _sample, blob, brush, circ, ell_d, flat, group, limb, line, poly, poly_d, poly_s, rect, rivets, shape,
                 skull, tones, tube)
from towers.tesla import fit

GLOW = "#8fe8ff"
ICE = ("#ffffff", "#8fd9ee", "#2f7da3")
DEEP = ("#c4f2ff", "#4f9fc0", "#1c4f70")
SNOW = ("#ffffff", "#cfe6ee", "#7ea8bd")
TOMB = ("#b4bdc9", "#697382", "#333a47")
BLACK = ("#8e97b4", "#3f4560", "#191c2b")
DEAD = ("#ffffff", "#c8dfe2", "#5d8b9c")


# ------------------------------------------------------------------ pieces

def halo(x, y, rx, ry):
    return "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx * k:.2f}" ry="{ry * k:.2f}" fill="{GLOW}" opacity="{o}"/>' for k, o in ((1.0, 0.16), (0.8, 0.24)))


def icecube(pts, facets, mat=ICE, sw=1.6):
    """Faceted ice: outline poly plus flat facet polys (list of (points, tone index or colour))."""
    s = poly(pts, mat, sw=sw, sh=0, hl=0, hatch=False)
    for p, c in facets:
        s += poly_s(p, tones(mat)[c] if isinstance(c, int) else c)
    return s


def spike(x, y, w, h, lean=0.0, mat=ICE, sw=1.5):
    """Ice spike growing up from (x, y)."""
    tip = (x + lean, y - h)
    m = (x + w * 0.08, y + w * 0.16)
    return icecube([(x - w / 2, y), tip, (x + w / 2, y), m], [([(x - w / 2, y), tip, (x - w * 0.12, y + w * 0.1)], 0), ([(x + w * 0.16, y + w * 0.1), tip, (x + w / 2, y)], 2)], mat, sw)


def icicles(items, mat=ICE, sw=1.1):
    """Hanging icicles: list of (x, y, width, length)."""
    s = ""
    for x, y, w, L in items:
        s += icecube([(x - w / 2, y), (x + w / 2, y), (x + w * 0.05, y + L)], [([(x - w / 2, y), (x - w * 0.12, y), (x, y + L * 0.8)], 0), ([(x + w * 0.2, y), (x + w / 2, y), (x + w * 0.05, y + L)], 2)], mat, sw)
    return s


def shard(x, y, L, w, rot, mat=ICE):
    """Loose sliver of ice."""
    s = icecube([(x, y - L / 2), (x + w / 2, y - L * 0.08), (x + w * 0.12, y + L / 2), (x - w / 2, y + L * 0.06)],
                [([(x, y - L / 2), (x - w / 2, y + L * 0.06), (x - w * 0.06, y)], 0), ([(x + w * 0.1, y - L * 0.02), (x + w / 2, y - L * 0.08), (x + w * 0.12, y + L / 2)], 2)], mat, 1.3)
    return group(s, rot=rot, about=(x, y))


def gem(x, y, w, h, r, z=4, bob=2.2):
    """Crystal layer plus its cold light behind everything."""
    return [layer("halo", halo(x, y, w * 0.98, h * 0.78), -1.5, (x, y), bob=bob, bob_speed=2.1, glow=0.55, glow_speed=2.1, fire_scale=1.3),
            layer("crystal", crystal(x, y, w, h, r), z, (x, y), bob=bob, bob_speed=2.1, fire_scale=1.15)]


def frozen_skull(x, y, r, dark=False):
    """Skull that glows from its sockets, seen through ice."""
    s = group(skull(x, y, 7.0, DEAD), scale=r / 7.0, about=(x, y))
    for f in (-1, 1):
        s += flat(ell_d(x + f * r * 0.36, y - r * 0.05, r * 0.25, r * 0.29), INK) + flat(ell_d(x + f * r * 0.35, y - r * 0.02, r * 0.15, r * 0.17), "#28b6ff") + flat(ell_d(x + f * r * 0.35, y - r * 0.04, r * 0.06, r * 0.07), "#ffffff")
    return s


def crystal(x, y, w, h, r):
    """The big gem with the skull of the first victim inside. r = skull size."""
    a, b = w / 2, h / 2
    top, bot = (x - w * 0.04, y - b), (x + w * 0.05, y + b)
    L1, L2, R1, R2 = (x - a, y - b * 0.38), (x - a * 0.86, y + b * 0.36), (x + a * 0.92, y - b * 0.46), (x + a, y + b * 0.28)
    tl, tr, bl, br = (x - a * 0.42, y - b * 0.5), (x + a * 0.46, y - b * 0.54), (x - a * 0.38, y + b * 0.52), (x + a * 0.44, y + b * 0.48)
    s = icecube([top, R1, R2, bot, L2, L1], [([top, tl, L1], 0), ([L1, tl, bl, L2], "#c9f1fb"), ([top, tr, tl], "#b4ebfa"), ([top, R1, tr], 1), ([tr, R1, R2, br], 2), ([L2, bl, bot], 1),
                                              ([bl, br, bot], DEEP[1]), ([br, R2, bot], DEEP[2]), ([tl, tr, br, bl], "#63bcdc")], ICE, 1.8)
    s += frozen_skull(x, y - b * 0.03, r)
    s += "".join(line(f"M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}", 0.7, "#ffffff", opacity=0.75) for p, q in ((top, tl), (top, tr), (L1, tl), (L2, bl), (bl, bot), (br, bot), (tl, bl)))
    # glints cut across the skull so it sits inside the ice
    s += flat(poly_d([(x - a * 0.30, y - b * 0.5), (x - a * 0.10, y - b * 0.5), (x - a * 0.36, y + b * 0.14), (x - a * 0.40, y - b * 0.05)]), "#ffffff", 0.55)
    return s + flat(poly_d([(x + a * 0.30, y + b * 0.02), (x + a * 0.40, y - b * 0.1), (x + a * 0.26, y + b * 0.46), (x + a * 0.14, y + b * 0.48)]), "#ffffff", 0.4)


def rune(d, w=1.5):
    return line(d, w * 2.6, GLOW, opacity=0.25) + line(d, w, GLOW) + line(d, w * 0.4, "#ffffff")


def motes(pts):
    """Slivers of ice dust hanging in the air: (x, y, size, angle)."""
    s = ""
    for x, y, r, a in pts:
        s += group(poly([(x, y - r * 1.5), (x + r * 0.75, y), (x, y + r * 1.5), (x - r * 0.75, y)], ICE, sw=1.1, sh=0, hl=0, hatch=False)
                   + poly_s([(x, y - r * 1.5), (x - r * 0.75, y), (x, y)], "#ffffff"), rot=a, about=(x, y))
    return s


def crust(rim, h, seed=1, L=8.0, step=5.0):
    """Snow lying along the rim of the base (list of points, left to right), melting into uneven icicles."""
    rnd = random.Random(seed)
    fine = _sample(rim, 1.0, 10)
    total = sum(math.dist(p, q) for p, q in zip(fine, fine[1:]))
    n = max(4, int(total / step))
    pts = [fine[min(len(fine) - 1, round(i * (len(fine) - 1) / n))] for i in range(n + 1)]
    up, low, ice = [], [], ""
    for i, (x, y) in enumerate(pts):
        e = math.sin(math.pi * i / n) ** 0.5
        up.append((x, y - h * (0.15 + e * rnd.uniform(0.45, 1.0))))
        drop = h * (0.1 + e * (rnd.uniform(0.55, 0.95) if i % 2 else rnd.uniform(0.1, 0.3)))
        low.append((x + rnd.uniform(-1, 1), y + drop))
        if i % 2 and rnd.random() < 0.85:
            ice += icicles([(x, y + drop * 0.6, rnd.uniform(2.6, 4.0), L * rnd.uniform(0.45, 1.2))])
    return ice + blob(up + low[::-1], SNOW, tension=0.8, hatch=False, sw=1.4, sh=0.7, hl=0.9)


def horn(pts, w0, w1, mat=ICE, sw=1.5, **kw):
    """Tapered curved horn, blade or rib along pts."""
    fine = _sample(pts, 1.0, 8)
    n, le, ri = len(fine), [], []
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]
        q = math.hypot(x1 - x0, y1 - y0) or 1
        r = (w0 + (w1 - w0) * i / (n - 1)) / 2
        le.append((x - (y1 - y0) / q * r, y + (x1 - x0) / q * r))
        ri.append((x + (y1 - y0) / q * r, y - (x1 - x0) / q * r))
    kw.setdefault("sh", 1.0)
    return shape(poly_d(le + ri[::-1]), mat, sw=sw, hl=1.0, hatch=False, **kw)


# ------------------------------------------------------------------ levels 1 to 3

def hourglass(x, y, r):
    """Death's hourglass: the rune that slows everything down."""
    return rune(f"M{x - r},{y - r * 1.4} H{x + r} L{x - r},{y + r * 1.4} H{x + r} Z")


def grave():
    s = blob([(-28, 8), (-22, -1), (0, -4), (22, -1), (28, 8), (19, 16), (0, 18.5), (-20, 16)], TOMB, tension=0.6, sh=1.8)
    s += brush([(-4, 17), (-2, 12), (-5, 8)], 1.4, taper=(1, 0)) + brush([(7, 17), (9, 13)], 1.3, taper=(1, 0))
    stone = [(-13.5, 8), (-15, -11), (-13, -19), (-5.5, -24), (4, -24.5), (11.5, -20), (14.5, -11), (15, 8)]
    s += blob([(x + 4, y - 1.6) for x, y in stone], TOMB, tension=0.35, sh=2.6, hatch=False)
    s += blob(stone, TOMB, tension=0.35, sh=1.7)
    s += brush([(10, -21.5), (6, -16), (9, -11), (6, -6)], 1.7, taper=(1, 0)) + brush([(9, -11), (13, -8.4)], 1.1, taper=(1, 0))
    # boards nailed over the grave so that it stays shut
    s += group(rect(-18, -2.6, 37, 5.6, "wood", sw=1.4, sh=1.0, hatch=False) + line("M-9,0.6 H2 M7,-0.4 H13", 0.8), rot=-9, about=(0, 0)) + rivets([(-13, 2.0), (14, -2.2)], 1.0, "iron")
    # the grave digger left in a hurry
    s += limb((22.5, 9), (26, -23), 3.2, 3.0, "wood", sh=0.6, hatch=False) + line("M22.4,-24 H30", 5.4) + line("M22.4,-24 H30", 2.5, tones("wood")[1]) + line("M22.4,-24.6 H29", 0.8, tones("wood")[0])
    s += poly([(18, 2), (27, 3), (26, 12), (21.4, 15), (17.4, 11)], "iron", sw=1.4, sh=1.0, hatch=False)
    s += crust([(-27, 7), (-20, 12.6), (-8, 14.6)], 5.4, 3)
    s += crust([(10, 14.6), (19, 13), (27, 8)], 4.0, 6, 6)
    s += icicles([(-13, -14, 3, 7), (-6, -19.6, 2.6, 5)]) + blob([(-16, -11), (-14.4, -20), (-6, -26), (4, -27), (10.4, -24), (7, -21), (3, -22.6), (0, -19.4), (-4, -20.4), (-7, -16.6), (-10, -18), (-12, -10.6)], SNOW, tension=0.7, hatch=False, sw=1.4, sh=0.7, hl=0.9)
    return s + icicles([(-11, 4.0, 2.8, 5.4), (8, 1.4, 2.8, 5.6), (12, 0.8, 2.2, 3.8)])


def tier1():
    layers = [layer("base", grave(), 0), layer("rune", hourglass(-1.4, -10.6, 3.6), 1, (-1, -11), glow=0.25, glow_speed=2.2)]
    layers += gem(-1, -38.5, 18, 26, 6.1, bob=2.0)
    layers.append(layer("motes", motes([(-17, -31, 1.9, 20), (14, -47, 1.8, -25), (-14, -50, 1.5, 10), (16, -33, 1.4, 40)]), 5, (0, -40), bob=2.6, bob_speed=1.3, bob_phase=1.5, sway=0.09, sway_speed=0.9))
    return {"layers": layers, "muzzles": [[-1, -38.5]]}


def obelisk(mat, w0, w1, y0, y1, side=5.0):
    """Tapered pillar with a lit front face, a dark right side and a pyramid cap."""
    s = poly([(w0, y0), (w0 + side, y0 - 3), (w1 + side * 0.7, y1 - 2), (w1, y1)], (tones(mat)[1], mix_dark(mat), INK), sw=1.7, sh=1.0, hl=0, hatch=False)
    s += poly([(-w0, y0), (-w1, y1), (w1, y1), (w0, y0)], mat, sw=1.7, sh=1.7)
    return s


def mix_dark(mat):
    a, b = tones(mat)[1], tones(mat)[2]
    return "#" + "".join(f"{(int(a[i:i + 2], 16) + int(b[i:i + 2], 16) * 2) // 3:02x}" for i in (1, 3, 5))


def tier2():
    s = blob([(-32, 9), (-27, -1), (27, -1), (32, 9), (24, 17), (0, 20.5), (-24, 17)], "gunmetal", tension=0.3, sh=1.6)
    s += spike(-21, 7, 11, 25, -6, DEEP) + spike(23, 7, 10, 20, 6, DEEP)
    s += blob([(-21, 8), (-18, -4), (18, -4), (22, 8), (15, 13), (-15, 13)], TOMB, tension=0.3, sh=1.3, hatch=False)
    s += obelisk(TOMB, 13.5, 10.5, 7, -25)
    s += poly([(-10.5, -25), (-8, -30), (8, -30), (10.5, -25)], TOMB, sw=1.6, sh=0.8, hatch=False)
    # iron prongs that keep the crystal from drifting away
    for f in (-1, 1):
        s += tube(f"M{9 * f},-25 Q{19 * f},-30 {17 * f},-43", 4.0, "iron", sw=1.4) + poly([(17 * f - 2.6, -41), (14.4 * f, -53), (17 * f + 2.6, -41)], "rust", sw=1.3, sh=0.7, hatch=False)
    for y, w in ((-19, 12.4), (1, 14.6)):
        s += rect(-w, y - 2.7, 2 * w, 5.6, "rust", r=0.6, sw=1.4, sh=1.0, hatch=False) + rivets([(-w + 3, y), (0, y), (w - 3, y)], 1.0)
    s += brush([(-12.4, -12), (-7.6, -10), (-9, -5)], 1.5, taper=(1, 0)) + brush([(11, -15), (7.6, -12), (9.6, -8), (7, -5)], 1.4, taper=(1, 0))
    s += crust([(-31, 7), (-23, 13.6), (-6, 16.6)], 6, 8)
    s += crust([(8, 16.8), (23, 13.6), (31, 7.6)], 4.4, 9, 7)
    s += skull(-15.4, 9, 5.2, DEAD) + spike(15, 11.6, 6.6, 11, 2.6) + spike(20.4, 11, 5, 7, 2.4)
    s += icicles([(-9, -16.4, 3.2, 8.4), (-4.4, -16.4, 2.6, 5), (8.4, -16.4, 3.2, 7), (-11.4, 3.6, 3.2, 6), (3.4, 3.6, 2.8, 5)])
    chain = _chain([(-18, -35), (-14, -28), (-7, -24.4), (2, -24), (10, -27), (17, -34)])
    layers = [layer("base", s, 0), layer("rune", hourglass(-0.4, -8.6, 3.9), 1, (0, -8.6), glow=0.25, glow_speed=2.2),
              layer("chain", chain, 2, (0, -30), bob=0.7, bob_speed=2.1)]
    layers += gem(0, -49, 23, 33, 7.8)
    layers.append(layer("motes", motes([(-23, -40, 2.0, 15), (22, -58, 2.0, -20), (-17, -64, 1.7, 30), (15, -68, 1.5, 0), (24, -42, 1.5, 35)]), 5, (0, -48), bob=2.6, bob_speed=1.3, bob_phase=1.5, sway=0.09, sway_speed=0.9))
    return {"layers": layers, "muzzles": [[0, -49]]}


def _chain(pts):
    s = ""
    for i, (x, y) in enumerate(pts[:-1]):
        x1, y1 = pts[i + 1]
        a = math.degrees(math.atan2(y1 - y, x1 - x))
        for k in (0.25, 0.75):
            cx, cy = x + (x1 - x) * k, y + (y1 - y) * k
            r = 1.0 if k > 0.5 else 1.8
            s += line(ell_d(cx, cy, 2.5, r, a), 2.6) + line(ell_d(cx, cy, 2.5, r, a), 1.1, tones("steel")[1])
    return s


def plinth(k=1.0):
    """Black and gold base of the higher levels, half swallowed by ice."""
    s = blob([(-35, 9), (-29, -3), (29, -3), (35, 9), (27, 18), (0, 22.5), (-27, 18)], BLACK, tension=0.3, sh=1.6)
    s += line("M-32,8.6 L-24,15 L0,18.8 L24,15 L32,8.6", 3.6) + line("M-32,8.3 L-24,14.7 L0,18.5 L24,14.7 L32,8.3", 1.8, tones("gold")[1])
    s += spike(-25, 8, 12, 30 * k, -7, DEEP) + spike(26, 8, 12, 25 * k, 7, DEEP) + spike(-17, 9, 10, 18 * k, -5) + spike(18.5, 9, 10, 15 * k, 5)
    return s


def frontice():
    s = spike(-27, 13, 9, 14, -5) + spike(28, 13, 9, 11, 5)
    s += crust([(-35, 7), (-26, 14.6), (-9, 18)], 7, 12, 9)
    s += crust([(14, 17.4), (26, 14.6), (35, 7)], 5.4, 14, 8.5)
    return s + spike(-20, 14, 7, 12, -2.6) + spike(-14.6, 15, 5, 7.6, -1.4) + spike(20, 14.6, 6.4, 10, 2.4)


def tier3(top=-33):
    s = plinth()
    s += obelisk(BLACK, 17, 12.4, 7, top, 6)
    # forked head of the spire
    head = [(-12.4, top + 1), (-19, top - 5), (-22, top - 23), (-13, top - 9), (0, top - 4), (13, top - 9), (22, top - 23), (19, top - 5), (12.4, top + 1)]
    s += poly(head, "gold", sw=1.7, sh=1.3, hatch=False) + line(f"M-17.6,{top - 9} L-11.6,{top - 2.4} H11.6 L17.6,{top - 9}", 1.1, tones("gold")[2])
    for y, w in ((top + 7, 13.2), (-3, 16.4)):
        s += rect(-w - 0.6, y - 2.4, 2 * w + 1.2, 5, "gold", r=0.6, sw=1.4, sh=0.9, hatch=False)
    s += brush([(13.6, -20), (10, -17), (12, -12), (9, -8)], 1.5, taper=(1, 0))
    s += frozen_skull(0, 7.4, 7.4)
    s += frontice()
    s += icicles([(-11.6, top + 9.6, 3.6, 10), (-7, top + 9.6, 2.8, 5.6), (10, top + 9.6, 3.6, 8.4), (-14, -0.4, 3.4, 7), (13.6, -0.4, 3.4, 8)])
    return s + icicles([(-19.6, top - 9, 3, 8), (19.6, top - 9, 3, 9)])


def flakes(n, x, y, L, w, orbit, speed):
    """Orbiting shards; together at rest they are a snowflake."""
    out = []
    for i in range(n):
        out.append(layer(f"shard{i}", shard(x, y, L, w, 180.0 * i / n), 6 + i * 0.01, (x, y), orbit=orbit, orbit_speed=speed, orbit_phase=i * math.tau / n))
    return out


def spire():
    cy = -57
    layers = [layer("base", tier3(), 0), layer("rune", _setting(0, -14, 7.0), 1, (0, -14), glow=0.45, glow_speed=2.2)]
    layers += gem(0, cy, 27, 39, 9.2) + flakes(3, 0, -14, 15, 5.0, (40, 14), 1.3)
    layers.append(layer("motes", motes([(-27, -45, 2.2, 15), (27, -66, 2.2, -20), (-21, -74, 1.8, 30), (19, -79, 1.7, 0), (29, -47, 1.7, 35)]), 5, (0, -55), bob=2.6, bob_speed=1.3, bob_phase=1.5, sway=0.09, sway_speed=0.9))
    return {"layers": layers, "muzzles": [[0, cy]]}


def _setting(x, y, r):
    """Carved star that the shards come from."""
    s = f'<circle cx="{x}" cy="{y}" r="{r * 1.25:.2f}" fill="{GLOW}" opacity="0.2"/>'
    return s + rune("".join(f"M{x - r * math.sin(t):.1f},{y - r * math.cos(t):.1f} L{x + r * math.sin(t):.1f},{y + r * math.cos(t):.1f} " for t in (0, math.pi / 3, 2 * math.pi / 3)), 1.3)


# ------------------------------------------------------------------ 4a / 5a: Glacier Heart

HEART = ("#ee7c74", "#931a26", "#3c050d")


def heart(x, y, r):
    """Frozen heart: real vessels, glowing cold veins and a crust of ice."""
    P = lambda *a: [(x + u * r, y + v * r) for u, v in a]  # noqa: E731
    D = lambda *a: "M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % tuple(c for q in P(*a) for c in q)  # noqa: E731
    s = tube(D((0.35, -0.55), (0.55, -1.0), (1.0, -1.02)), r * 0.26, DEEP, sw=1.4)
    s += tube(D((-0.45, -0.5), (-0.62, -0.9), (-0.5, -1.3)), r * 0.28, ("#d98a94", "#7a2a3c", "#35101c"), sw=1.4)
    s += tube(D((0.0, -0.5), (-0.1, -1.35), (0.5, -1.36)), r * 0.36, HEART, sw=1.4)
    s += flat(ell_d(*P((0.53, -1.36))[0], r * 0.09, r * 0.15), INK) + flat(ell_d(*P((1.02, -1.02))[0], r * 0.07, r * 0.11), INK) + flat(ell_d(*P((-0.5, -1.32))[0], r * 0.12, r * 0.07), INK)
    s += blob(P((-0.86, -0.25), (-0.58, -0.72), (-0.1, -0.60), (0.36, -0.78), (0.84, -0.48), (0.90, 0.08), (0.58, 0.62), (0.16, 1.04), (-0.12, 0.98), (-0.56, 0.52), (-0.88, 0.12)),
              HEART, tension=0.95, sh=r * 0.17, hl=r * 0.1, sw=1.8)
    s += brush(P((-0.06, -0.58), (0.06, -0.2), (-0.02, 0.2), (0.14, 0.62)), r * 0.13)
    s += rune("M" + " L".join("%.1f,%.1f" % q for q in P((-0.70, -0.30), (-0.42, -0.12), (-0.46, 0.14), (-0.22, 0.42), (-0.24, 0.66))) + " M" + " L".join(
        "%.1f,%.1f" % q for q in P((-0.42, -0.12), (-0.2, -0.28))) + " M" + " L".join("%.1f,%.1f" % q for q in P((0.30, -0.52), (0.44, -0.22), (0.34, 0.06), (0.50, 0.30))) + " M" + " L".join(
        "%.1f,%.1f" % q for q in P((0.44, -0.22), (0.68, -0.14))), max(1.1, r * 0.09))
    # ice grips the tip
    tip = P((-0.5, 0.56), (-0.24, 0.40), (0.0, 0.66), (0.22, 0.48), (0.52, 0.66), (0.24, 1.10), (0.06, 1.5), (-0.14, 1.06))
    s += icecube(tip, [([tip[0], tip[1], tip[7]], 0), ([tip[1], tip[2], tip[6], tip[7]], "#c9f1fb"), ([tip[4], tip[5], tip[6], tip[3]], 2)], ICE, 1.4)
    return s


def ribs_svg(Y, k):
    """Three pairs of ice ribs that sweep round the heart; their tips stop at its edge."""
    s = ""
    for y, w, h, t in ((-17, 21, 15, 11), (-31, 27, 19, 14.5), (-46, 24, 21, 13)):
        for f in (-1, 1):
            q = lambda u, v: (f * u * k, Y(y + v))  # noqa: E731,B023
            s += horn([q(1, 0), q(w * 0.55, -3.4), q(w * 0.96, h * 0.12), q(w, h * 0.55), q(w * 0.8, h * 0.9), q(t, h * 1.06)], 6.4 * k, 1.6 * k, ICE)
            if f < 0:
                s += brush([q(w * 0.7, -1.0), q(w * 0.98, h * 0.24), q(w * 0.98, h * 0.5)], 1.3, "#ffffff")
            else:
                s += brush([q(w * 0.96, h * 0.2), q(w * 0.97, h * 0.55), q(w * 0.78, h * 0.86)], 1.6, ICE[2])
    return s


def split_obelisk(k):
    """The old spire, burst open from the inside."""
    s = ""
    for f in (-1, 1):
        P = lambda *a: [(f * u * k, 4 + (v - 4) * k) for u, v in a]  # noqa: E731,B023
        s += poly(P((7, 5), (19, 5), (30, -40), (22, -47), (20, -38), (16, -41), (15, -30), (10, -27), (12, -16), (7, -10)), BLACK, sh=1.5, sw=1.7)
        s += poly(P((8.2, -4), (22.4, -4), (23.8, -9), (7.4, -9)), "gold", sw=1.3, sh=0.8, hatch=False)
        s += poly(P((17.6, -32.6), (29.4, -33.6), (30.4, -38.4), (21.6, -37.4)), "gold", sw=1.3, sh=0.8, hatch=False)
    return s


def ribcage(prime):
    k = 1.17 if prime else 1.0
    Y = lambda v: 2 + v * k  # noqa: E731
    s = plinth(1.0) + split_obelisk(k)
    # spine: stacked ice vertebrae up to the neck
    s += limb((0, 2), (0, Y(-58)), 9 * k, 6 * k, DEEP, sh=1.2, hatch=False)
    for i in range(8):
        yy = Y(-4 - i * 7.4)
        s += poly([(-6.4 * k, yy - 1), (-3 * k, yy - 3.2), (3 * k, yy - 3.2), (6.4 * k, yy - 1), (3 * k, yy + 2), (-3 * k, yy + 2)], ICE, sw=1.2, sh=0.8, hatch=False)
    s += blob([(-11, -3), (-15, 4), (-7, 9), (0, 5), (7, 9), (15, 4), (11, -3), (0, -6)], ICE, tension=0.7, sw=1.6, sh=1.2, hatch=False)
    s += frozen_skull(0, 10.4, 6.6) + frontice()
    r = 14.6 * k
    hy = Y(-28)
    ribs = ribs_svg(Y, k)
    # shoulder blades: clusters of spikes
    sh = ""
    for f in (-1, 1):
        for dx, dy, w, h, a in ((13, -49, 8, 21, 46), (19, -44, 7, 16, 68), (8, -52, 7, 15, 24)):
            bx, by = f * dx * k, Y(dy)
            sh += group(spike(bx, by, w * k, h * k, 0, ICE if f < 0 else DEEP), rot=f * a, about=(bx, by))
    back = sh + ribs + blob([(x * k, Y(y)) for x, y in ((-16, -52), (-8, -50.6), (0, -48), (8, -50.6), (16, -52), (14, -47.4), (0, -43.4), (-14, -47.4))], ICE, tension=0.6, sw=1.5, sh=0.9, hatch=False)
    # the outer half of every rib comes round in front of the heart
    e = r * 0.93
    front = f'<clipPath id="ribclip{int(prime)}"><path d="M-90,-130 H{-e} V60 H-90 Z M{e},-130 H90 V60 H{e} Z"/></clipPath><g clip-path="url(#ribclip{int(prime)})">{ribs}</g>'
    cy = Y(-73)
    layers = [layer("base", s, 0), layer("cold", halo(0, hy, r * 1.65, r * 1.6), 1, (0, hy), pulse=0.10, pulse_speed=5.0, glow=0.5, glow_speed=5.0),
              layer("heart", heart(0, hy, r), 2, (0, hy), pulse=0.075, pulse_speed=5.0, fire_scale=1.22),
              layer("ribs_back", back, 0.5, (0, Y(-34)), pulse=0.018, pulse_speed=2.5, fire_scale=1.06), layer("ribs", front, 3, (0, Y(-34)), pulse=0.018, pulse_speed=2.5, fire_scale=1.06)]
    gems = gem(0, cy, 27 if prime else 24, 37 if prime else 32, 9.4 if prime else 8.2, z=5)
    if prime:
        gems[1]["svg"] = antlers(0, cy, 1.0) + gems[1]["svg"]
        layers += flakes(5, 0, Y(-49.5), 15, 5.0, (47, 16), 1.3)
        layers.append(layer("aura", aura(45, 20), -2, (0, 5), glow=0.35, glow_speed=3))
        dust = [(-32, -66, 2.3, 15), (33, -74, 2.3, -20), (-26, -94, 2.0, 30), (24, -100, 1.8, 0), (38, -56, 1.7, 35)]
    else:
        dust = [(-27, -62, 2.2, 15), (27, -70, 2.2, -20), (-20, -86, 1.8, 30), (20, -88, 1.7, 0)]
    layers += gems + [layer("motes", motes(dust), 5.5, (0, cy), bob=2.6, bob_speed=1.3, bob_phase=1.5, sway=0.09, sway_speed=0.9)]
    return {"layers": layers, "muzzles": [[0, round(cy, 1)]]}


def antlers(x, y, k):
    """Crown of ice horns behind the crystal."""
    s = ""
    for f in (-1, 1):
        for bx, by, w, h, a in ((9, -8, 8, 15, 78), (9, -11, 8.4, 23, 48), (4.6, -14, 7, 15, 20)):
            px, py = x + f * bx * k, y + by * k
            s += group(spike(px, py, w * k, h * k, -2 * f, ICE if f < 0 else DEEP), rot=f * a, about=(px, py))
    return s


def aura(rx, ry, y=5):
    d = ell_d(0, y, rx, ry)
    s = line(d, 5, GLOW, opacity=0.25) + line(d, 1.7, GLOW)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        px, py = rx * math.cos(a), y + ry * math.sin(a)
        s += group(poly([(px, py - 4.4), (px + 1.7, py), (px, py + 3.4), (px - 1.7, py)], ICE, sw=1.0, sh=0, hl=0, hatch=False), rot=math.degrees(math.atan2(math.sin(a), math.cos(a))) + 90, about=(px, py))
    return s


# ------------------------------------------------------------------ 4b / 5b: Blizzard Engine

def rotor(x, y, r, n, mat=ICE, w=1.0, hub=8.0):
    """Wheel of ice scythes: thick blunt back, sharp hooked tip."""
    s = ""
    for i in range(n):
        k = r / 36.0
        P = lambda pts: [(x + u * k * w, y - hub * 0.5 - (v - 6) * (r - hub * 0.5) / 30.0) for u, v in pts]  # noqa: E731,B023
        lead = _sample(P([(-4, 6), (-9, 13), (-11, 22), (-6, 31), (4, 35.6), (15, 34)]))
        trail = _sample(P([(15, 34), (6, 30), (1.6, 24), (2.4, 15), (5, 6)]))
        mid = _sample(P([(-3, 7), (-4.6, 14), (-5.6, 22), (-1.6, 29), (5, 33), (14, 33.8)]))
        b = icecube(lead + trail, [(lead + mid[::-1], 0), (P([(5, 7), (2.4, 15), (1.6, 24), (4, 28.4), (0.6, 25), (-0.6, 17)]), 2)], mat, 1.6)
        c = P([(-9.4, 15), (-4.6, 19), (-1.0, 24), (-8.8, 27.6), (-3.4, 27)])
        b += brush(c[:3], 1.2, tones(mat)[2], taper=(1, 0)) + brush(c[3:], 1.1, tones(mat)[2], taper=(1, 0))
        s += group(b, rot=360.0 * i / n, about=(x, y))
    return s


def engine(prime):
    k = 1.18 if prime else 1.0
    hy = -45 if not prime else -53
    r = 29.0 if not prime else 36.0
    top = -50 if not prime else -62
    s = plinth(1.0) + obelisk(BLACK, 18, 13, 7, top, 6)
    for y, w in ((-3, 17.2),):
        s += rect(-w - 0.6, y - 2.4, 2 * w + 1.2, 5, "gold", r=0.6, sw=1.4, sh=0.9, hatch=False)
    # intake pipes from the ice into the engine
    for f in (-1, 1):
        s += tube(f"M{22 * f},8 Q{31 * f},-10 {24 * f},-22 Q{20 * f},-30 {11 * f},-32", 5.4 * k, "iron", sw=1.6)
        s += rect(27 * f - 4.6 * k, -12, 9.2 * k, 4.6, "brass", r=1, sw=1.3, sh=0.8, hatch=False)
    s += frozen_skull(0, 7.4, 7.4) + frontice()
    # nacelle
    R = 15.5 * k
    cowl = circ(0, hy, R, "iron", sh=2.0, sw=1.8) + circ(0, hy, R * 0.72, INK, sh=0, hl=0, sw=0)
    cowl += rivets([(R * 0.86 * math.cos(math.tau * i / 10), hy + R * 0.86 * math.sin(math.tau * i / 10)) for i in range(10)], 1.2)
    layers = [layer("base", s, 0), layer("cowl", cowl, 1, (0, hy)), layer("rune", hourglass(-0.6, -11.6, 2.9), 0.5, (0, -11.6), glow=0.25, glow_speed=2.2)]
    layers.append(layer("gust", gust(0, hy, r * 1.06), -1, (0, hy), spin=-1.6 if prime else 1.6, spin_fire=5, glow=0.45, glow_speed=2.6))
    if prime:
        ring = line(ell_d(0, hy, r * 0.80, r * 0.80), 5.4) + line(ell_d(0, hy, r * 0.80, r * 0.80), 2.8, tones("gold")[1]) + line(ell_d(-0.4, hy - 0.5, r * 0.80, r * 0.80), 0.8, tones("gold")[0])
        back = rotor(0, hy, r * 1.04, 8, ("#79adc6", "#386f8c", "#163a54"), -0.8, 9)
        layers += [layer("rotor_back", back, 1.5, (0, hy), spin=-2.2, spin_fire=6), layer("ring", ring, 1.8, (0, hy))]
        layers.append(layer("rotor", rotor(0, hy, r * 0.92, 6, ICE, 0.95, 10), 2, (0, hy), spin=2.8, spin_fire=7))
    else:
        layers.append(layer("rotor", rotor(0, hy, r, 6, ICE, 0.95, 9), 2, (0, hy), spin=2.6, spin_fire=7))
    # hub: the skull crystal, now a round lens in a gold clamp
    q = 10.5 * k
    hexa = [(q * math.cos(math.radians(a)), hy + q * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    hub = circ(0, hy, q * 1.22, "gold", sh=1.6, sw=1.6, hatch=False)
    hub += icecube(hexa, [([hexa[0], hexa[5], hexa[4], (0, hy)], 0), ([hexa[4], hexa[3], (0, hy)], "#b4ebfa"), ([hexa[1], hexa[2], (0, hy)], 2), ([hexa[2], hexa[3], (0, hy)], DEEP[1])], ICE, 1.4)
    hub += frozen_skull(0, hy + 0.4, 7.6 * k)
    layers += [layer("light", halo(0, hy, q * 1.9, q * 1.9), 1.2, (0, hy), glow=0.5, glow_speed=3, fire_scale=1.4), layer("hub", hub, 4, (0, hy), pulse=0.03, pulse_speed=3, fire_scale=1.16)]
    if prime:
        cy = hy - r - 7
        crown = icicles([(-9.6, cy + 6, 3.4, 8), (-4, cy + 7, 3, 5), (4, cy + 7, 3.4, 9), (10, cy + 6, 3, 6)])
        for u, h, lean, w in ((-12.6, 14, -8, 7), (12.6, 13, 8, 7), (-6.6, 19, -4, 7.4), (6.6, 17, 4, 7.4), (0, 24, 0, 8)):
            crown += spike(u, cy + 3 - abs(u) * 0.12, w, h, lean, ICE if u <= 0 else DEEP)
        band = f"M-17,{cy - 1.6} Q0,{cy + 4.4} 17,{cy - 1.6} L15,{cy + 6} Q0,{cy + 12} -15,{cy + 6} Z"
        crown += shape(band, "gold", sw=1.6, sh=1.1, hl=0.9, hatch=False) + group(skull(0, cy + 5.4, 5.0, DEAD))
        crown += rivets([(-9.4, cy + 4), (9.4, cy + 4)], 1.2, "iron")
        layers.append(layer("crown", crown, 6, (0, cy), bob=1.6, bob_speed=2.4, fire_move=(0, -4)))
        layers += flakes(4, 0, 7.4, 13, 4.6, (47, 16), 1.6)
        for l in layers[-4:]:
            l["z"] -= 6.5  # they wait behind the plinth skull
        layers.append(layer("aura", aura(45, 20), -2, (0, 5), glow=0.35, glow_speed=3))
    else:
        layers.append(layer("motes", motes([(-34, -62, 2.2, 15), (33, -70, 2.2, -20), (-24, -80, 1.8, 30), (36, -34, 1.8, 0), (-37, -36, 1.8, 40)]), 5, (0, hy), sway=0.16, sway_speed=1.3, bob=2, bob_speed=1.7))
    return {"layers": layers, "muzzles": [[0, hy]]}


def gust(x, y, r):
    """Thin streaks of driven snow round the wheel."""
    s = ""
    for i in range(4):
        for q0, t0, L, w in ((1.0, 0.0, 0.8, 1.9), (1.12, 0.45, 0.5, 1.4)):
            pts = [(x + r * q0 * math.cos(math.tau * i / 4 + t0 + L * j / 5), y + r * q0 * math.sin(math.tau * i / 4 + t0 + L * j / 5)) for j in range(6)]
            s += f'<g opacity="0.8">{brush(pts, w, "#e6f9ff", taper=(0, 0))}</g>'
    return s


STATES = {"1": lambda: fit(tier1(), 0.9), "2": lambda: fit(tier2(), 0.9), "3": lambda: fit(spire(), 0.92),
          "4a": lambda: fit(ribcage(False), 0.88), "5a": lambda: fit(ribcage(True), 0.94),
          "4b": lambda: engine(False), "5b": lambda: fit(engine(True), 0.92)}
