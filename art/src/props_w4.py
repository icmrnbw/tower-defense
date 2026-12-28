"""World 4, Black Foundry: a dead weapons plant. The shift ended, the leaks did not.

Everything is bolted to, torn out of or eaten into the same black floor plates (WORLDS[4] ground).
"""
import math
import random

import numpy as np

import ink
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, hazard, limb, line, mix, poly, poly_d,
                 poly_s, rect, rect_d, rivets, shape, skull, smooth_d, spots, tones, trefoil)

PLATE = ("#7b8390", "#414752", "#1c1f26")       # floor plate, one step lighter than the ground
STEEL = ("#99a2ae", "#555d69", "#262a32")
DARK = ("#69717d", "#343943", "#17191f")
RUST = ("#c0733c", "#76391c", "#331607")
YEL = ("#f2cb52", "#b07f14", "#523405")          # factory paint after the war
CONC = ("#a5a6a4", "#666869", "#2e3034")
BRICK = ("#93604c", "#57342c", "#261516")
WOOD = ("#a87c4c", "#614021", "#2b1a0c")
BONE = ("#ece0c0", "#b3a582", "#5f5338")
RUBBER = ("#5c616c", "#23252c", "#101116")
RED = ("#d9604c", "#8c1f1c", "#3a090c")
TOXIC = ("#dcff7a", "#8dbb1c", "#3f5f0a")
G = "#a6e01e"
FIRE = "#ff8a1e"


# ---------------------------------------------------------------- helpers (props_w5 uses them too)

def taper(pts, ws, mat, cap=(False, False), **kw):
    """Curved form along pts; ws = widths spread evenly along it. cap rounds an end."""
    fine = ink._sample(pts)
    n = len(fine)
    left, right, normal = [], [], []
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        t = i / (n - 1) * (len(ws) - 1)
        k = min(int(t), len(ws) - 2)
        r = (ws[k] + (ws[k + 1] - ws[k]) * (t - k)) / 2
        left.append((x + nx * r, y + ny * r))
        right.append((x - nx * r, y - ny * r))
        normal.append((nx, ny, r))

    def arc(i, sign):
        (x, y), (nx, ny, r) = fine[i], normal[i]
        a = math.atan2(ny * sign, nx * sign)
        return [(x + r * math.cos(a - math.pi * j / 8), y + r * math.sin(a - math.pi * j / 8)) for j in range(1, 8)]

    pts2 = left + (arc(n - 1, 1) if cap[1] else []) + right[::-1] + (arc(0, -1) if cap[0] else [])
    w = sum(ws) / len(ws)
    kw.setdefault("sh", max(0.6, w * 0.24))
    kw.setdefault("hl", max(0.5, w * 0.13))
    kw.setdefault("hatch", w > 6)
    kw.setdefault("sw", 1.5)
    return shape(poly_d(pts2), mat, **kw)


def clip(d, svg):
    """Paint svg only inside the path d."""
    c = ink._id("k")
    return f'<clipPath id="{c}"><path d="{d}"/></clipPath><g clip-path="url(#{c})">{svg}</g>'


def box(x, y, w, h, d, mat, skew=5.0, **kw):
    """Crate or slab: front face standing on y, lit top, black side. x = centre of the front face."""
    L, F, D = tones(mat)
    a, b = x - w / 2, x + w / 2
    s = ""
    if skew > 0:
        s += poly([(b, y), (b, y - h), (b + skew, y - h - d), (b + skew, y - d)], (F, mix(F, D, 0.8), INK), hl=0, hatch=False)
    elif skew < 0:
        s += poly([(a, y), (a, y - h), (a + skew, y - h - d), (a + skew, y - d)], (L, mix(F, L, 0.12), D), sh=0.6)
    s += poly([(a, y - h), (b, y - h), (b + skew, y - h - d), (a + skew, y - h - d)], (L, mix(F, L, 0.34), F), sh=0.8, hl=0.9, hatch=False)
    return s + poly([(a, y), (b, y), (b, y - h), (a, y - h)], mat, **kw)


def pipe(d, w, mat, sw=1.6):
    """Heavy pipe along an SVG path: flat colour, hard black belly, one light line."""
    L, F, D = tones(mat)
    return (line(d, w + 2 * sw, INK, "butt") + line(d, w, F, "butt")
            + f'<g transform="translate({w * .13:.2f},{w * .13:.2f})">{line(d, w * .74, D, "butt")}</g>'
            + f'<g transform="translate({-w * .06:.2f},{-w * .06:.2f})">{line(d, w * .7, F, "butt")}</g>'
            + f'<g transform="translate({w * .36:.2f},{w * .36:.2f})">{line(d, w * .28, INK, "butt")}</g>'
            + f'<g transform="translate({-w * .26:.2f},{-w * .26:.2f})">{line(d, w * .15, L, "butt")}</g>')


def flange(x, y, w, t, mat, rot=0):
    """Bolted collar across a pipe. w = across, t = along."""
    return group(rect(-w / 2, -t / 2, w, t, mat, r=t * 0.25, sh=1.1, sw=1.4, hatch=False)
                 + "".join(circ(k * w, -0.2, 0.75, tones(mat)[0], sw=0.5, sh=0, hl=0) for k in (-0.3, 0, 0.3)), x, y, rot=rot)


def chain(pts, size, mat=STEEL, sw=1.0):
    """Links along a curve, alternately seen flat and edge-on."""
    fine = ink._sample(pts, per=14)
    out, acc, k = "", 0.0, 0
    L, F, D = tones(mat)
    for (x0, y0), (x1, y1) in zip(fine, fine[1:]):
        acc += math.hypot(x1 - x0, y1 - y0)
        if acc >= size * 0.72:
            acc, k = 0.0, k + 1
            a = math.degrees(math.atan2(y1 - y0, x1 - x0))
            if k % 2:
                d = rect_d(-size * 0.62, -size * 0.34, size * 1.24, size * 0.68, size * 0.33)
                g = line(d, size * 0.24 + 2 * sw, INK) + line(d, size * 0.24, F) + line(f"M{-size * .3:.2f},{-size * .38:.2f} H{size * .3:.2f}", size * 0.12, L)
            else:
                g = rect(-size * 0.6, -size * 0.13, size * 1.2, size * 0.26, mat, sw=sw, sh=0.3, hl=0.4, hatch=False)
            out += group(g, x1, y1, rot=a)
    return out


def wobble_ring(rx, ry, seed, n=11, lo=0.8, hi=1.15):
    rng = random.Random(seed)
    return [(rx * math.cos(math.tau * i / n) * rng.uniform(lo, hi), ry * math.sin(math.tau * i / n) * rng.uniform(lo, hi)) for i in range(n)]


def scaled(pts, k, dx=0.0, dy=0.0):
    return [(x * k + dx, y * k + dy) for x, y in pts]


# ---------------------------------------------------------------- foundry vocabulary

def bubble(x, y, r):
    return (circ(x, y, r, TOXIC, sw=0.9, sh=r * 0.35, hl=0, hatch=False)
            + flat(ell_d(x - r * 0.3, y - r * 0.35, r * 0.34, r * 0.26), "#f6ffd0"))


def acid(x, y, rx, ry, seed=1, bubbles=3, crust=True, at=None):
    """Pool eaten into the floor: burnt lip, dark near wall, sick light on the far side, bubbles."""
    rng = random.Random(seed * 7 + 1)
    p = wobble_ring(rx, ry, seed)
    d = smooth_d(p)
    s = flat(smooth_d(scaled(p, 1.3)), G, 0.10)
    if crust:
        s += flat(smooth_d(scaled(wobble_ring(rx, ry, seed + 40, 15, 0.98, 1.3), 1.06)), INK)
    s += line(d, 4.2, INK) + line(d, 2.0, "#4a5a2a") + flat(d, "#3c5908")
    s += clip(d, flat(smooth_d(scaled(p, 1.0, 1.4, 2.0)), "#6f9614") + flat(smooth_d(scaled(p, 0.86, 2.0, 2.2)), "#88b41a")
              + "".join(brush([(cx - w, cy), (cx, cy + 0.7), (cx + w, cy - 0.3)], 1.3, "#e4ff8a") for cx, cy, w in
                        ((rx * 0.3, ry * 0.52, rx * 0.26), (-rx * 0.42, ry * 0.18, rx * 0.16), (rx * 0.42, -ry * 0.1, rx * 0.12))))
    for bx, by, br in at or ():
        s += bubble(bx, by, br)
    for _ in range(0 if at else bubbles):
        a, q = rng.random() * math.tau, rng.uniform(0.1, 0.62)
        s += bubble(rx * q * math.cos(a), ry * q * math.sin(a), rng.uniform(1.2, 2.5))
    for _ in range(3):
        a, q = rng.random() * math.tau, rng.uniform(1.25, 1.5)
        s += ell(rx * q * math.cos(a), ry * q * math.sin(a), rng.uniform(0.9, 1.7), rng.uniform(0.6, 1.0), "#8dbb1c", sw=0.9, sh=0, hl=0)
    return group(s, x, y)


def drip(x, y, l, w=2.4, color="#88b41a"):
    """One thick run of acid hanging down from (x, y)."""
    d = f"M{x - w * .55:.2f},{y} C{x - w * .3:.2f},{y + l * .4:.2f} {x - w * .75:.2f},{y + l * .62:.2f} {x - w * .6:.2f},{y + l * .84:.2f} A{w * .6:.2f},{w * .6:.2f} 0 0 0 {x + w * .6:.2f},{y + l * .84:.2f} C{x + w * .7:.2f},{y + l * .5:.2f} {x + w * .25:.2f},{y + l * .4:.2f} {x + w * .55:.2f},{y} Z"
    return (f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>' + flat(d, color)
            + line(f"M{x - w * .15:.2f},{y + l * .5:.2f} V{y + l * .8:.2f}", w * 0.26, "#f0ffb0"))


def chunk(x, y, r, seed, mat=PLATE):
    rng = random.Random(seed)
    n = rng.choice((4, 5))
    a0 = rng.random() * 6
    pts = [(x + r * math.cos(a0 + math.tau * i / n) * rng.uniform(0.7, 1.15), y + 0.66 * r * math.sin(a0 + math.tau * i / n) * rng.uniform(0.7, 1.15)) for i in range(n)]
    return poly(pts, mat, sw=1.1, sh=r * 0.28, hl=0.6, hatch=False)


def rubble(x, y, w, seed, n=5, mats=(PLATE, STEEL, RUST, CONC), size=2.6):
    """Broken plate, bolts and slag heaped at the foot of a prop. Biggest pieces in the middle."""
    rng = random.Random(seed)
    s = flat(smooth_d([(x + w * 1.15 * math.cos(math.tau * i / 9) * rng.uniform(0.85, 1.1), y + 1 + (2 + size * 0.7) * math.sin(math.tau * i / 9)) for i in range(9)]), INK)
    parts = sorted((rng.uniform(-1.6, 1.8), i) for i in range(n))
    for dy, i in parts:
        u = -1 + 2 * (i + 0.5) / n + rng.uniform(-0.15, 0.15)
        s += chunk(x + u * w, y + dy, size * rng.uniform(0.7, 1.2) * (1.25 - 0.5 * abs(u)), seed * 31 + i, rng.choice(mats))
    return s


def torn(x, y, w, h, seed=1):
    """Hole ripped in the floor. Returns (back, front): draw back, then the thing coming out, then front."""
    rng = random.Random(seed)
    back = flat(smooth_d([(x + px, y + py) for px, py in wobble_ring(w * 1.12, h * 1.15, seed, 12, 0.9, 1.12)]), INK)
    front = ""
    n = 10
    for i in range(n):
        a = math.tau * (i + rng.uniform(-0.2, 0.2)) / n
        a0, a1, q = a - 0.36, a + 0.32, rng.uniform(1.32, 1.6)
        lift = -h * rng.uniform(0.25, 0.6)
        p = [(x + w * math.cos(a0), y + h * math.sin(a0)), (x + w * q * math.cos(a), y + h * q * math.sin(a) + lift), (x + w * math.cos(a1), y + h * math.sin(a1))]
        piece = poly(p, PLATE if math.sin(a) > -0.2 else DARK, sw=1.2, sh=0.9, hl=0.9, hatch=False)
        if math.sin(a) > 0.05:
            front += piece
        else:
            back += piece
    return back, front


def slab(x, y, w, d, mat=PLATE, t=3.0, seed=0):
    """Bolted foot plate."""
    s = box(x, y + d * 0.5 + t * 0.5, w, t, d, mat, skew=0, sh=1.0, hatch=False)
    ys = y - d * 0.5 - t * 0.5
    return s + rivets([(x - w * 0.43, ys + d * 0.28), (x + w * 0.43, ys + d * 0.28), (x - w * 0.43, ys + d * 0.8), (x + w * 0.43, ys + d * 0.8)], 0.9)


def drum(mat=YEL, h=21, w=15, sign=True, dent=0.0):
    """Barrel standing on (0, 0)."""
    r = w / 2
    e = r * 0.36
    s = shape(f"M{-r},{-h} C{-r + dent},{-h * .6} {-r + dent},{-h * .5} {-r},0 Q0,{2 * e:.2f} {r},0 V{-h} Z", mat, sw=1.7, sh=2.6, hl=1.3)
    for t in (0.36, 0.68):
        s += line(f"M{-r},{-h * t:.2f} Q0,{-h * t + 2 * e:.2f} {r},{-h * t:.2f}", 1.7)
        s += line(f"M{-r + .6},{-h * t - 1.2:.2f} Q{-r * .4},{-h * t - 1.2 + 1.5 * e:.2f} 0,{-h * t - 1.2 + e:.2f}", 0.6, tones(mat)[0])
    s += ell(0, -h, r, e, (tones(mat)[0], mix(tones(mat)[1], tones(mat)[0], 0.25), tones(mat)[2]), sh=0.6, hatch=False, sw=1.5)
    s += line(ell_d(0, -h, r * 0.76, e * 0.7), 0.8) + circ(r * 0.35, -h, 1, INK, sw=0, sh=0, hl=0)
    if sign:
        s += trefoil(-0.6, -h * 0.5 + e + 0.2, w * 0.2, INK)
    return s


def puffs(circles, mat, sw=1.6):
    """Cumulus: one outline round the lot, a black crescent under every ball. circles = back to front."""
    s = "".join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r + sw:.2f}" fill="{INK}"/>' for x, y, r in circles)
    return s + "".join(ell(x, y, r, r * 0.96, mat, sw=0, sh=r * 0.26, hl=max(0.6, r * 0.12), hatch=r > 7) for x, y, r in circles)


def smoke(x, y, s, seed=1, mat=("#5d6655", "#383f36", "#1b1f1c"), n=4, lean=0.5, up=1.0):
    """Hard-edged comic smoke climbing from (x, y), growing and leaning with the wind."""
    rng = random.Random(seed)
    c = []
    for i in range(n * 2):
        k = i / (n * 2 - 1)
        r = s * (0.42 + 0.62 * k) * rng.uniform(0.85, 1.12)
        side = (1 if i % 2 else -1) * s * (0.12 + 0.42 * k)
        c.append((x + lean * s * 3.0 * k ** 1.5 + side, y - up * s * (0.25 + 3.2 * k) + rng.uniform(-0.15, 0.15) * s, r))
    return puffs(c[::-1], mat)


def flame(x, y, s, lean=0.0, col=("#c23c08", FIRE, "#ffe08a")):
    def t(k):
        p = [(-0.6, 0), (-0.78, -0.75), (-0.42, -1.15), (-0.5, -1.65), (0.02 + lean * 0.4, -1.3), (0.2 + lean, -2.25), (0.5, -1.35), (0.72, -1.55), (0.78, -0.7), (0.5, 0)]
        return smooth_d([(x + px * k * s, y + py * k * s) for px, py in p], True, 0.9)
    return line(t(1), 2.2, INK) + flat(t(1), col[0]) + flat(t(0.74), col[1]) + flat(t(0.42), col[2])


# ---------------------------------------------------------------- small props

def leaky_barrels():
    """Two drums, one on its side and empty into the floor."""
    s = acid(-3, 5, 27, 8.5, 5, 4)
    s += group(drum(RUST, 20, 14, False), 13, 0, rot=5) + group(drum(YEL, 22, 15.5, dent=1.6), -3, -2, rot=-4)
    s += drip(-7.5, -13, 12, 2.6) + drip(-3.4, -11, 7, 1.8) + brush([(-10, -14), (-6, -13), (-2, -11.5)], 1.8)
    s += group(drum(YEL, 20, 14, True), -9, 7, rot=-76) + flat(ell_d(-29, 2.4, 1.9, 4.4, 14), INK) + drip(-29, 3.4, 5, 3.4)
    return s + rubble(15, 7, 9, 3, 4) + skull(3, 7, 3.8, BONE)


def lone_barrel():
    s = acid(5, 4, 17, 6, 9, 2)
    s += group(drum(YEL, 23, 16, False), -2, 1, rot=7)
    s += group(circ(-1.6, -9.4, 5.2, INK, sw=0, sh=0, hl=0) + skull(-1.6, -9.2, 3.7, (YEL[0], "#d29a1c", YEL[2])), rot=7) + drip(6, -12, 13, 2.6) + brush([(1, -14), (5, -12.6), (7, -13)], 1.6)
    return s + rubble(-9, 5, 7, 6, 4)


def puddle(seed, rx=22, ry=9, extra=0):
    spots_at = {8: ((-4.6, 0.6, 2.7), (-1.0, -1.4, 1.5), (-0.6, 1.9, 1.0)), 23: ((5.0, -0.4, 2.2), (2.0, 1.5, 1.1), (7.6, 1.4, 0.9), (4.4, 2.4, 0.7)), 3: ((9.6, 1.4, 2.4), (12.6, -0.8, 1.3), (-11, 0.6, 1.6)),
                 14: ((5.4, 3.0, 2.6), (9.0, 3.6, 1.5), (7.8, 0.8, 1.2), (3.0, 5.0, 0.9))}
    s = acid(0, 0, rx, ry, seed, 4, at=spots_at.get(seed))      # placed by hand: two equal bubbles look like a face
    if extra == 1:      # somebody nearly got out
        for x, h, a in ((-6, 9, -18), (-3.2, 12, -6), (0, 12.4, 4), (3, 10.4, 15), (7.4, 6, 48)):
            s += group(limb((0, 0), (0, -h * 0.55), 2.4, 2, BONE, sw=1.1, hatch=False) + limb((0, -h * 0.55), (0.6, -h), 2, 1.3, BONE, sw=1.1, hatch=False), x * 0.45, -4, rot=a)
        s += blob([(-4, 2), (-4.4, -4), (0, -6), (4, -4), (3.6, 2)], BONE, sh=1, sw=1.2) + brush([(-8.4, -1), (-7.6, 2), (-3.6, 3.6)], 1.3, "#e4ff8a") + brush([(1, 4), (5.4, 3), (7.4, 0.6)], 1.3, "#e4ff8a")
    elif extra == 2:    # half-eaten plate and a bubble skin
        s += poly([(rx * 0.5, -ry * 0.9), (rx * 1.05, -ry * 1.3), (rx * 1.25, -ry * 0.2), (rx * 0.86, ry * 0.1), (rx * 0.7, -ry * 0.35)], PLATE, sh=1.4)
        s += group(rect(-9, -1.4, 18, 2.8, RUST, sh=0.8), -rx * 0.7, -1, rot=32)
    return s


def valve_wheel(x, y, r, mat=RED, squash=0.5):
    d = ell_d(x, y, r, r * squash)
    s = "".join(line(f"M{x},{y} L{x + r * math.cos(a):.2f},{y + r * squash * math.sin(a):.2f}", 3.2) for a in (0.3, 2.4, 4.4))
    s += "".join(line(f"M{x},{y} L{x + r * math.cos(a):.2f},{y + r * squash * math.sin(a):.2f}", 1.2, mat[1]) for a in (0.3, 2.4, 4.4))
    s += line(d, 4.8, INK) + line(d, 2.2, mat[1]) + line(f"M{x - r * .92:.2f},{y - r * squash * .4:.2f} Q{x - r * .5:.2f},{y - r * squash * 1.02:.2f} {x + r * .1:.2f},{y - r * squash:.2f}", 0.9, mat[0])
    return s + circ(x, y, r * 0.24, STEEL, sw=1, sh=0.4, hatch=False)


def valve_pipe():
    """Goes in, comes out, and drips in between."""
    s = acid(-14, 7, 13, 4.6, 12, 2) + slab(-17, 0, 17, 8) + slab(18, -1, 17, 8)
    s += pipe("M-17,-2 V-14 Q-17,-21 -10,-21 H11 Q18,-21 18,-14 V-3", 8.4, RUST)
    s += flange(-17, -4.4, 14, 4, STEEL) + flange(18, -5.4, 14, 4, STEEL) + flange(-8, -21, 13, 4, STEEL, 90) + flange(10, -21, 13, 4, STEEL, 90)
    s += box(1, -14.6, 10, 13, 3, STEEL, skew=0, sh=2) + limb((1, -29), (1, -35), 3, 2.6, STEEL, sw=1.3) + valve_wheel(1, -36, 9)
    s += drip(-14, -2.6, 9, 2.2) + brush([(-19, -13), (-15, -11), (-16, -8)], 1.3) + drip(-7, -15.6, 7, 1.7)
    return s + rubble(6, 4, 7, 4, 4, size=2)


def broken_pipe():
    """Main line, snapped off and still running."""
    back, front = torn(15, -1, 11, 5, 3)
    s = acid(-15, 7, 21, 6.4, 21, 4) + back
    s += pipe("M15,0 V-9 Q15,-18 6,-18 H-11", 14, STEEL)
    s += flange(5, -18, 20, 5, YEL, 90)
    s += flat(poly_d([(-10, -25.4), (-15, -23), (-12.6, -20), (-17, -17.6), (-13, -14.6), (-15, -11.6), (-10, -10.6)]), INK)
    s += shape(poly_d([(-9, -25), (-14.4, -23), (-11.6, -20.4), (-15.6, -17.6), (-11.8, -15), (-13.6, -12), (-9, -11)]), STEEL, sw=0.4, sh=0, hl=0.8, hatch=False)
    s += flat(ell_d(-11, -18, 2.8, 5.4), INK)
    d = "M-13,-18 C-20,-17.6 -21.4,-9 -21,5 L-14,6 C-14.6,-3 -14,-9 -10,-12.6 Z"
    s += line(d, 2.4) + flat(d, "#6f9614") + line("M-14,-15.6 C-18.4,-14 -18.4,-6 -18,4", 1.6, "#d6ff6a") + bubble(-21, 6, 2.6) + bubble(-13, 7.4, 2)
    return s + front + rubble(26, 4, 6, 8, 3)


def cowl_vent():
    """Breathes out. Nobody should breathe in."""
    s = slab(6, 0, 21, 10, PLATE)
    s += smoke(-12, -36, 5.4, 6, ("#8a9c60", "#465330", "#20281a"), 4, -0.5, 0.8)
    cowl = [(1, -6), (0.4, -19), (-6, -24), (-10, -40), (2, -45), (12, -41), (16, -30), (13.4, -18), (13, -6)]
    s += blob(cowl, STEEL, tension=0.7, sh=3.4) + brush([(1, -44), (8, -36), (10, -24)], 1.4)
    s += line("M0,-15 Q7,-12.4 13.6,-15", 1.5) + flange(7, -5, 19, 4.4, YEL)
    s += ell(-9, -31, 6.6, 11.4, YEL, rot=10, sh=1.0, hl=1.0, hatch=False) + flat(ell_d(-9.4, -31, 4.6, 9, 10), INK) + clip(ell_d(-9.4, -31, 4.6, 9, 10), flat(ell_d(-8.4, -28, 4.4, 7.4, 10), "#4a690c") + flat(ell_d(-7.8, -26.6, 2.8, 4.6, 10), "#88b41a"))
    s += "".join(line(f"M{-14.6 + i * .3:.1f},{y} L{-4.6 + i * .3:.1f},{y + 1.4}", 2.0) + line(f"M{-14.2 + i * .3:.1f},{y - .3} L{-5 + i * .3:.1f},{y + 1}", 0.8, "#99a2ae") for i, y in enumerate((-37, -32.6, -28.2, -24)))
    s += drip(-11, -21.6, 8, 1.8) + brush([(4, -40), (6, -36), (4, -33)], 1.8, "#76391c")
    return s + rubble(18, 5, 6, 11, 4, size=2.2) + rubble(-5, 7, 6, 4, 3, size=2)


def fan():
    """Floor fan the size of a grave, still turning, lit from below."""
    s = ell(1, 3, 22, 12.5, DARK, sh=2) + ell(0, 0, 21, 11.6, STEEL, sh=1.4, hl=1.2)
    s += flat(ell_d(0, 0.4, 17, 9), INK) + flat(ell_d(1.4, 2.0, 14, 6.6), "#31480b") + flat(ell_d(2.0, 3.0, 9, 3.8), "#6f9716")
    for k in range(5):
        a = math.tau * k / 5 + 0.25
        p = [(2.4 * math.cos(a - 0.6), 1.3 * math.sin(a - 0.6)), (15.6 * math.cos(a - 0.12), 8.2 * math.sin(a - 0.12)), (15.8 * math.cos(a + 0.42), 8.3 * math.sin(a + 0.42)), (3 * math.cos(a + 0.5), 1.6 * math.sin(a + 0.5))]
        s += blob(p, STEEL if k in (2, 3) else DARK, tension=0.5, sw=1.0, sh=0.9, hl=0.7, hatch=False)
    s += ell(0, 0, 3.6, 2.2, YEL, sh=0.6, hatch=False, sw=1.1)
    s += rivets([(19 * math.cos(a), 10.3 * math.sin(a)) for a in (0.5, 1.6, 2.7, 3.7, 4.8, 5.8)], 0.9)
    return s + rubble(-17, 9, 6, 5, 3, size=2)


def crates():
    """Ammunition, opened in a hurry."""
    s = box(7, 3, 25, 16, 8, ("#8f9468", "#4c5236", "#22261a"), 5, sh=2.6)
    s += line("M-5.4,-7.4 H19.4 M-5.4,-2.4 H19.4", 1.2) + rect(-5.4, -13, 3.6, 16, STEEL, sh=0.8, sw=1) + rect(15.8, -13, 3.6, 16, STEEL, sh=0.8, sw=1)
    s += skull(7, -6, 4.6, ("#c8b98a", "#c09a3a", "#6b5120"))
    s += box(-14, 6, 19, 13, 7, WOOD, 4, sh=2.2)
    s += line("M-23.4,-2.6 H-4.6 M-23.4,1.6 H-4.6", 1.1) + limb((-22, 4), (-6, -5), 3, 3, WOOD, sw=1.1, sh=0.7)
    s += flat(poly_d([(-22, -7.6), (-6, -7.6), (-2.6, -13), (-18.4, -13)]), INK)      # open top, shells inside
    for x in (-17, -12.4, -7.8):
        s += group(limb((0, 0), (0, -6), 3.8, 3.8, "#8a6a2a", sw=1.1, hatch=False) + poly([(-1.9, -6), (0, -11.4), (1.9, -6)], RED, sh=0.7, sw=1.1), x + 1, -8.6, rot=6)
    s += poly([(-23.4, -7), (-4.6, -7), (-4.6, -3.6), (-23.4, -3.6)], WOOD, sh=0.6, sw=1.2, hatch=False)
    s += group(poly([(-10, 0), (9, -1), (10, 2), (-9, 3)], WOOD, sh=0.9, sw=1.2) + line("M-8,1.2 H8", 0.8), 12, 8, rot=-9)
    return s + rubble(-20, 9, 7, 9, 3, size=1.8)


def robot():
    """Sat down when the power went. One circuit has not been told."""
    s = flat(ell_d(2, 4, 27, 8), INK)
    s += brush([(10, 0), (19, 6), (27, 4), (31, 8)], 2.2, "#0b0a0e") + brush([(10, 0), (19, 5.4), (27, 3.6), (30, 7)], 0.9, "#b03a2a")
    s += limb((-10, -20), (-20, -8), 7, 5.4, DARK, sw=1.6) + limb((-20, -8), (-17, 3), 5.4, 5, STEEL, sw=1.6)
    for a in (-0.7, 0.05, 0.8):
        s += group(taper([(0, 0), (0.6, 4), (-0.6, 7)], [2.8, 2.4, 1], STEEL, sw=1.1), -17, 4, rot=math.degrees(a))
    b = blob([(-12, 2), (-13.4, -20), (-8, -26), (9, -26), (14, -20), (11, 2)], YEL, tension=0.45, sh=4)
    b += rect(-7, -20, 13, 10, DARK, r=1.4, sh=1.4) + brush([(-4, -17.6), (0, -13), (3.4, -17)], 1.1, "#c0392b") + brush([(-3, -13), (1, -17), (4, -13)], 1.0, "#c9a227")
    b += hazard(-11.6, -6, 22.4, 4, 5) + spots(6, -22, 4, 5, 0.9, RUST[1]) + rivets([(-10, -22), (10.6, -21)], 1)
    s += group(b, 1, -1, rot=8)
    s += circ(17, -20, 4.6, DARK) + brush([(17, -20), (22, -15), (20, -11), (25, -7)], 1.6) + brush([(17, -20), (24, -17), (23, -13)], 1.4, "#c9a227")
    h = limb((0, 4), (0, -2), 6, 6, RUBBER, sw=1.3)
    h += blob([(-10.4, -1), (-10, -11), (-5, -16.4), (5, -16.4), (10, -11), (10.4, -1), (6, 2.6), (-6, 2.6)], STEEL, tension=0.6, sh=3)
    h += flat(rect_d(-8, -11, 16, 6.4, 2.6), INK) + glow(3.6, -7.8, 1.8, "#ffc21e", "#ffffff", 2.1) + circ(-3.8, -7.8, 2.2, DARK, sw=0.7, sh=0.8, hl=0.4, hatch=False)
    h += line("M-5,-8.8 l2.4,2 M-2.6,-8.8 l-2.4,2", 0.9) + "".join(line(f"M{x},-2.4 V1.4", 1.3) for x in (-4.2, -1.4, 1.4, 4.2))
    h += limb((-6, -15), (-10, -22), 1.6, 1.3, STEEL, sw=1) + circ(-10.4, -23, 1.7, RED, sw=1, sh=0.4, hatch=False) + brush([(3, -16), (6, -12), (4, -11)], 1.2)
    s += group(h, -3, -28, rot=-17)
    for x, y, a in ((-7, 5, 14), (10, 6, -12)):      # legs toward the viewer
        s += limb((x * 0.8, -1), (x * 1.35, 5), 8, 7.4, DARK, sw=1.6)
        s += group(blob([(-6.4, 3), (-6, -4), (0, -6.4), (6, -4), (6.4, 3), (0, 4.6)], YEL if x < 0 else RUST, tension=0.6, sh=1.6) + line("M-4,-1 H4", 1), x * 1.6, 6, rot=a)
    return s


def claw_arm():
    """The last thing the press operator saw."""
    back, front = torn(0, 1, 13, 5, 8)
    s = back + limb((1, 2), (6, -14), 10, 8, YEL, sw=1.7, sh=2.6) + hazard(-3.4, -6.6, 9.6, 3.4, 3)
    s += brush([(-4, 0), (-9, -9), (2, -17), (0, -24)], 2.4) + brush([(-4, 0), (-9, -9), (2, -17), (0, -24)], 1.0, "#8c1f1c")
    s += limb((6, -15), (-4, -29), 7, 6, STEEL, sw=1.6) + limb((8.4, -11), (3, -25), 2.2, 2.2, "#c9ced4", sw=1.1, hatch=False) + circ(6, -15, 5.4, DARK) + circ(6, -15, 2, YEL, sw=0.8, sh=0.5, hatch=False)
    s += circ(-4, -30, 5.2, DARK)
    for pts in ([(-6, -33), (-14, -36), (-15, -44), (-9, -49)], [(-3, -34), (-1, -42), (-4, -48), (-7, -52)], [(-1, -32), (7, -36), (8, -43), (3, -47)]):
        s += taper(pts, [4.4, 5, 3.8, 0.8], STEEL, sh=1.2) + circ(*pts[1], 1.3, DARK, sw=0.8, sh=0.3, hl=0.3, hatch=False)
    s += circ(-4, -31, 2.2, "#ffc21e", sw=1, sh=0.8, hatch=False)
    return s + front + rubble(-15, 6, 7, 14, 4) + rubble(15, 6, 6, 2, 3)


def spool():
    """Cable drum rolled off its axle."""
    s = brush([(9, 6), (22, 9), (32, 5), (39, 9)], 4.4, INK, taper=(1, 1)) + brush([(9, 6), (22, 9), (32, 5), (39, 9)], 2.4, "#3a3e48", taper=(1, 1))
    s += "".join(line(f"M39,9 l{dx},{dy}", 0.9, "#d08a3a") for dx, dy in ((4, -2), (4.6, 0.6), (3.4, 2.6)))
    s += ell(12, -15, 9.4, 18, WOOD, sh=3)                     # far disc
    s += shape(f"M-6,-29 L12,-28 A6.6,13 0 0 1 12,-2 L-6,-1 Z", RUBBER, sh=3)
    s += "".join(line(f"M{x},{-29 + (x + 6) * .06:.1f} Q{x + 6.6},-15 {x},{-1 - (x + 6) * .06:.1f}", 1.0, "#6d7380" if x < 8 else "#3a3e48") for x in (0, 3, 6, 9, 12))
    s += ell(-7, -15, 9.8, 18.6, WOOD, sh=2.8, hl=1.6)
    s += line("M-9.4,-32.4 V2.4 M-4.6,-33 V3 M-13.4,-27 V-3 M-0.4,-28 V-2", 1.0) + ell(-7, -15, 3.6, 6.8, RUST, sh=1.2, hatch=False) + flat(ell_d(-7, -15, 1.7, 3.4), INK)
    s += brush([(-14, -24), (-9, -20), (-11, -14)], 1.2) + rivets([(-7, -26.4), (-7, -3.6)], 0.9)
    s += poly([(-19, 6), (-11, -1), (-8, 6)], WOOD, sh=1, sw=1.3) + poly([(12, 6), (20, 1), (22, 6)], WOOD, sh=1, sw=1.3)
    return s + rubble(-19, 7, 5, 7, 3, size=1.8)


def sign():
    s = slab(0, 3, 14, 6) + limb((0, 1), (2, -26), 3.2, 3, STEEL)
    b = poly([(-15, -20), (0, -46), (15, -20)], ("#ffd95e", "#c08c16", "#5a3a06"), sh=2.4) + line("M-10.6,-22.4 L0,-41 L10.6,-22.4 Z", 1.4)
    b += skull(0, -28.6, 4.8, (INK, INK, INK)) + "".join(flat(ell_d(k * 1.9, -28.8, 1.2, 1.4), "#c08c16") for k in (-1, 1))
    b += limb((-5, -24.2), (5, -21.4), 1.3, 1.3, INK, sw=0, sh=0, hl=0) + limb((-5, -21.4), (5, -24.2), 1.3, 1.3, INK, sw=0, sh=0, hl=0)
    b += circ(7.8, -25, 1.4, INK, sw=0.5, sh=0, hl=0) + circ(-4.6, -34.6, 1.1, INK, sw=0.5, sh=0, hl=0) + brush([(13, -21), (8, -19), (4, -22)], 1.6, "#76391c")
    s += group(b, 1.4, -1, rot=-11, about=(0, -24))
    return s + drip(-4, -19.6, 6, 1.5, "#76391c") + rubble(8, 5, 6, 12, 3, size=1.9)


def gear_d(cx, cy, r, n, squash=1.0, rot=0.0, tooth=0.2):
    pts = []
    for i in range(n):
        a = math.tau * i / n + rot
        w = math.tau / n
        for da, q in ((-0.3, 1 - tooth), (-0.2, 1.0), (0.14, 1.0), (0.24, 1 - tooth)):
            pts.append((cx + r * q * math.cos(a + da * w), cy + r * q * squash * math.sin(a + da * w)))
    return poly_d(pts)


def gears():
    """Drive train of something that no longer needs one."""
    s = flat(ell_d(2, 3, 28, 8), INK)
    big = shape(gear_d(3.4, 1.2, 21, 12, 1, 0.1), RUST, sh=2) + shape(gear_d(0, 0, 21, 12, 1, 0.1), RUST, sh=3.6, hl=1.6)
    big += circ(0, 0, 12.4, DARK, sh=2.4) + "".join(group(rect(-2.2, -12.6, 4.4, 25, RUST, sh=0.9, sw=1.3), rot=a) for a in (18, 78, 138)) + circ(0, 0, 4.6, STEEL, sh=1.4) + circ(0, 0, 1.6, INK, sw=0, sh=0, hl=0)
    big += brush([(-15, -8), (-11, -12), (-13, -4)], 1.2)
    s += clip("M-60,-80 H60 V5 H-60 Z", group(big, -7, -10, rot=0))
    s += shape(gear_d(16, 5.6, 14, 9, 0.52, 0.3), STEEL, sh=1.4) + shape(gear_d(15, 2.6, 14, 9, 0.52, 0.3), STEEL, sh=1.6) + ell(15, 2.6, 5, 2.6, DARK, sh=0.8, hatch=False) + flat(ell_d(15.4, 3, 2.4, 1.2), INK)
    return s + rubble(-12, 6, 15, 13, 6, size=2.7)


def fence():
    """Chain-link with a hole the size of a man, and what stayed in it."""
    d = poly_d([(-26, -1), (-26, -29), (-10, -27.4), (4, -29), (4, -17), (9, -13), (6, -7), (11, -2), (3, 0)])
    d2 = poly_d([(26, 1), (26, -29), (13, -28), (15, -21), (11.6, -17), (17, -10), (15, -4), (19, 0)])
    mesh = "".join(line(f"M{x},4 l38,-38 M{x},-34 l38,38", 1.0, "#646b77") for x in range(-64, 40, 5))
    s = flat(ell_d(2, 2, 29, 4), INK)
    for q in (d, d2):
        s += flat(q, INK, 0.45) + clip(q, f'<g transform="translate(.8,.8)">{mesh.replace("#646b77", INK)}</g>' + mesh) + line(q, 0.9, "#565d69")
    s += pipe("M-26,-29.6 H-12 Q-4,-27 4,-29.6 H26", 2.2, STEEL, 1.1)
    for x, lean in ((-27, -2), (27, 5)):
        s += group(limb((0, 3), (0, -34), 4, 3.6, STEEL) + limb((0, -34), (5, -40), 2.2, 1.8, STEEL, sw=1.2), x, 0, rot=lean)
    s += line("M-24,-37 Q-10,-32 2,-37 T30,-38", 1.9) + line("M-24,-37 Q-10,-32 2,-37 T30,-38", 0.8, "#99a2ae")
    s += "".join(line(f"M{x},{y} l2.6,2.6 M{x + 2.6},{y} l-2.6,2.6", 1.1, "#99a2ae") for x, y in ((-18, -36.6), (-9, -36), (1, -38.4), (11, -40), (21, -40)))
    s += blob([(9, -13), (15, -16), (19, -12), (17, -8), (20, -3), (14, -5), (11, -1), (12, -8)], RED, tension=0.4, sh=1.2, sw=1.2)
    s += group(poly([(-6.6, -5.4), (6.6, -5.4), (6.6, 5.4), (-6.6, 5.4)], YEL, sh=1, sw=1.3) + trefoil(-0.3, -0.2, 4), -15, -16, rot=6)
    return s + rubble(-26, 4, 6, 3, 3, size=2.2) + rubble(27, 4, 6, 9, 3, size=2.2)


def lamp():
    """Still lights the way to work."""
    s = flat(ell_d(-11, 4, 23, 8.6), "#b7a02c", 0.13) + flat(ell_d(-11, 4, 15, 5.4), "#e0c840", 0.17)
    s += poly_s([(-19, -40), (-10, -40), (3, 5), (-26, 5)], "#e6cf4a").replace("/>", ' opacity="0.10"/>')
    s += slab(4, 1, 14, 7) + limb((4, 0), (4.6, -9), 6, 5, DARK) + taper([(4.6, -7), (4, -28), (7, -46), (0, -53), (-10, -49)], [4, 3.4, 3, 2.8, 2.6], STEEL)
    s += rivets([(4.4, -4)], 0.9) + brush([(5.4, -20), (10, -24), (6, -32), (10, -40), (4, -51)], 1.2)
    s += blob([(-22, -40), (-19, -47), (-12, -50.6), (-7, -47), (-6.4, -41)], DARK, tension=0.7, sh=2) + glow(-14.4, -40, 3.0, "#ffe04a", "#ffffff", 2.5) + line("M-22,-41 H-6.6", 1.6)
    s += rect(1, -20, 8, 10, YEL, sh=1.2, sw=1.3) + poly_s([(6, -18.6), (3.4, -14.6), (5, -14.6), (4, -11.6), (7, -15.6), (5.4, -15.6)], INK)
    return s + rubble(11, 5, 7, 15, 4, size=2)


def barrier():
    """Checkpoint block, hit by something that did not stop."""
    s = flat(ell_d(3, 3, 30, 7), INK)

    def block(a, b, cut):       # Jersey profile from x=a to x=b, `cut` = broken right end
        front = [(a, 4), (a, -2), (a + 4, -7), (a + 4.6, -18)] + ([(b - 8, -18), (b - 5, -13), (b - 9, -9), (b - 1, -6), (b - 3, -1), (b + 2, 4)] if cut else [(b - 4.6, -18), (b - 4, -7), (b, -2), (b, 4)])
        top = [(a + 4.6, -18), (a + 8, -22.6), (b - (6 if cut else 1.6), -22.6), (b - (8 if cut else 4.6), -18)]
        o = "" if cut else poly([(b, 4), (b, -2), (b - 4, -7), (b - 4.6, -18), (b - 1.6, -22.6), (b + 2, -11), (b + 5, -6), (b + 5, 0)], (CONC[1], CONC[2], INK), hl=0, sh=0, hatch=False)
        return (o + poly(top, (CONC[0], "#8b8c8a", CONC[1]), sh=0.4, hatch=False) + poly(front, CONC, sh=2.4, hatch=False)
                + clip(poly_d(front), hazard(a, -16.4, b - a, 5.4, 5) + "".join(brush([(x, -17), (x + .6, -8), (x, y)], 2, "#3a3b40") for x, y in ((a + 9, -1), (a + 16, -5)))))
    s += "".join(brush(p, 2.4, INK, taper=(1, 1)) + brush(p, 1.1, "#b8622c", taper=(1, 1)) for p in ([(-6, -13), (2, -17), (4, -23)], [(-4, -8), (4, -9), (9, -14)]))
    s += block(-30, 0, True) + group(block(3, 29, False), rot=11, about=(16, 0), dx=1, dy=3)
    s += brush([(-20, -17), (-17, -10), (-21, -3), (-18, 4)], 1.6) + brush([(-17, -10), (-11, -7)], 1.1)
    s += "".join(circ(x, y, 1.2, INK, sw=0.4, sh=0, hl=0) for x, y in ((-13, -4), (-9, -1), (-24, 0), (15, -2), (19, 1)))
    return s + rubble(1, 6, 10, 10, 6, (CONC, CONC, PLATE), 3) + rubble(-27, 6, 6, 1, 3, (CONC, CONC), 2)


def hazmat():
    """The cleaning crew. All of it."""
    s = acid(9, 7, 20, 5.6, 31, 2) + box(3, -1, 17, 19, 6, DARK, 4, sh=2.4) + rivets([(-3.4, -17), (9.4, -17), (9.4, -4)], 0.9)
    s += limb((6, -14), (15, -5), 6, 5, YEL, sw=1.6) + limb((15, -5), (17, 3), 5, 4.4, YEL, sw=1.6)
    s += "".join(line(f"M17,4 l{dx},{dy}", 2.6) + line(f"M17,4 l{dx},{dy}", 1.1, BONE[0]) for dx, dy in ((-2.4, 3.6), (0, 4.4), (2.6, 3.8)))
    s += blob([(-10, 3), (-11, -13), (-5, -19), (4, -19), (10, -13), (9, 3)], YEL, tension=0.7, sh=3) + rect(-8.4, -7, 16, 3, RUBBER, sh=0.5, sw=1)
    s += brush([(0, -17), (1, -8), (-0.6, 2)], 1.2) + trefoil(-4.4, -12, 2.7)
    s += limb((-9, -13), (-16, -4), 6, 5, YEL, sw=1.6) + limb((-16, -4), (-10, 3), 5, 4.6, YEL, sw=1.6) + circ(-9.4, 3.4, 2.7, RUBBER, sw=1.2)
    h = blob([(-9, 2), (-9.6, -7), (-4, -14), (4, -14), (9.6, -7), (9, 2), (0, 5)], YEL, sh=2.6)
    h += blob([(-6.6, -3), (-6, -9), (0, -10.6), (6, -9), (6.6, -3), (3, 2), (-3, 2)], RUBBER, tension=0.7, sh=0.8, sw=1.1)
    h += circ(-3.2, -5.6, 2.5, "#6f9614", sw=0.9, sh=0.7, hl=0.5, hatch=False) + circ(3.2, -5.6, 2.5, DARK, sw=0.9, sh=0.8, hl=0.5, hatch=False) + line("M1.6,-7 L3.4,-5.4 L2.4,-4 M3.4,-5.4 L5,-5.8", 0.7, "#c9d0c0")
    h += circ(0, 1, 2.9, STEEL, sw=1.1, sh=0.9, hatch=False) + line("M-1.4,1 H1.4", 0.8)
    s += group(h, -2, -20, rot=15)
    for x, a in ((-6, 16), (6, -14)):
        s += limb((x * 0.7, 0), (x * 1.2, 5), 7, 6.6, YEL, sw=1.6) + group(blob([(-4.6, 3), (-4.6, -3), (0, -5.4), (4.6, -3), (4.6, 3), (0, 4.6)], RUBBER, tension=0.7, sh=1), x * 1.5, 7.4, rot=a)
    return s


def scrap(seed=1):
    """Swept into a corner and forgotten."""
    s = flat(ell_d(1, 2, 25, 7), INK)
    if seed == 1:
        s += pipe("M-14,2 L-20,-19", 5.4, RUST) + flat(ell_d(-20.6, -20.6, 2.7, 1.6), INK) + group(rect(-13, -2, 26, 4, STEEL, sh=1.2), 9, -13, rot=-52)
        s += shape(gear_d(4, -8, 11, 9), RUST, sh=2) + circ(4, -8, 4, DARK) + chunk(-9, -6, 9, 4, PLATE) + chunk(-10, 0, 8, 12, DARK)
        s += group(rect(-7, -5, 14, 10, YEL, r=1, sh=1.8) + line("M-4,-2 H4 M-4,1 H4", 1.2), 15, -3, rot=17)
        s += brush([(-2, -4), (6, 0), (12, -4), (20, 3)], 2.6) + brush([(-2, -4), (6, 0), (12, -4), (20, 3)], 1.1, "#8c1f1c")
    else:
        s += group(rect(-15, -2.4, 30, 4.8, STEEL, sh=1.4) + line("M-13,0 H13", 1), 2, -10, rot=-31) + chunk(10, -5, 9, 7, STEEL) + chunk(9, 0, 7, 3, RUST) + chunk(-9, -2, 10, 5, PLATE)
        s += group(blob([(-8, 3), (-8, -6), (0, -11), (8, -6), (8, 3)], YEL, tension=0.6, sh=2) + flat(rect_d(-6, -5, 12, 4.4, 1.8), INK) + circ(-2.6, -2.8, 1.2, "#7a2a1a", sw=0, sh=0, hl=0), -6, -8, rot=-24)
        s += chunk(14, 0, 7, 21, DARK)
    return s + rubble(0, 5, 21, seed + 20, 7, size=3)


def grate():
    """Drain in the floor: something down there still burns green."""
    o, i = [(-17, 6), (-13.6, -8), (15, -8), (18, 6)], [(-13, 3.6), (-10.6, -5.8), (12, -5.8), (14, 3.6)]
    s = flat(poly_d([(-19, 8), (-15, -10), (17, -10), (20.6, 8)]), INK) + poly(o, PLATE, sh=1.2, sw=1.4)
    s += poly_s(i, INK) + clip(poly_d(i), flat(ell_d(2, 1.6, 12, 4.6), "#3d5a0a") + flat(ell_d(3, 2.4, 7.4, 2.6), "#8dbb1c")
                               + "".join(line(f"M{x * .9 - .4},-7 L{x * 1.12 + .4},5", 1.9, "#23262d") + line(f"M{x * .9 - 1},-7 L{x * 1.12 - .2},5", 0.7, "#79818e") for x in (-10, -6, -2, 2, 6, 10)) + line("M-14,-1.4 H15", 1.7, "#23262d"))
    return s + rivets([(-15, 4.6), (-12, -6.8), (13.4, -6.8), (15.8, 4.6)], 0.9)


def floor_plate(seed):
    """Lifted tread plate: breaks up the bare floor."""
    rng = random.Random(seed)
    w = rng.uniform(15, 19)
    mat = ("#646b77", "#333842", "#17191f")
    q = [(-w, 6), (-w * 0.82, -7), (w * 0.8, -8), (w, 5)]
    s = flat(poly_d([(-w - 2.4, 8.4), (-w * 0.82 - 2, -8), (w * 0.8 + 2.4, -9.6), (w + 3.4, 7.6)]), INK)
    if seed % 2:
        a, b = (w * 0.22, -7.6), (w * 0.93, 0.6)
        q = [q[0], q[1], a, b, q[3]]
        s += flat(poly_d([a, (w * 0.8, -8), b]), INK)
    s += poly(q, mat, sh=1.1, sw=1.0, hatch=False)
    tread = "".join(line(f"M{x + (y % 2) * 2.4},{y * 3.1 - 6} l1.8,{1.3 if (x // 5) % 2 else -1.3}", 0.9, "#5d6470") for x in range(-18, 18, 5) for y in range(5))
    s += clip(poly_d(scaled(q, 0.86)), tread) + rivets([(-w * 0.86, 4), (-w * 0.72, -5.4)], 0.9)
    if seed % 3 == 0:
        s += clip(poly_d(q), hazard(-w, 1.4, w * 2, 3.4, 9))
    if seed % 2:        # corner peeled up from the fold
        s += poly([a, (w * 0.52, -17), (w * 1.02, -12), b], ("#9aa3af", "#555c68", "#262a32"), sh=1.8, sw=1.3, hl=1.1) + rivets([(w * 0.66, -13)], 0.9)
    return s + brush([(-w * 0.3, -6), (-w * 0.1, -1), (-w * 0.25, 4)], 1.1) + chunk(rng.uniform(-w, w), 9, 2.2, seed)


def cables(seed):
    """Ripped out of the wall, still arguing with each other."""
    if seed % 2:
        runs = (("M-13,-3 C-4,-12 6,-8 3,0 C0,7 -9,3 -4,-2 C2,-7 14,-6 23,-9", "#6b1d1a", (23, -9, 3, -1.4)), ("M-13,0 C-8,9 6,9 12,3 C16,-1 22,1 27,5", "#4a505c", (27, 5, 3, 1.6)), ("M-13,-1 C-2,-1 8,-2 13,6", "#8a6414", (13, 6, 1.6, 2.6)))
        body = box(-17, 5, 11, 10, 5, YEL, 3, sh=1.6) + flat(poly_d([(-20, -3), (-13, -3), (-12.6, 3), (-20, 3)]), INK) + line("M-19,-1 h4 M-19,1.4 h3", 0.9, "#c0392b")
    else:
        runs = (("M-25,3 C-14,-9 -6,-7 -4,0 C-2,7 7,8 10,1 C12,-5 18,-7 24,-4", "#4a505c", (24, -4, 3, 0.6)), ("M-24,-4 C-15,4 -6,5 2,-3 C8,-9 14,-3 19,5", "#6b1d1a", (19, 5, 1.6, 2.6)))
        body = group(rect(-5, -2.6, 10, 5.2, RUST, sh=1.2, sw=1.3) + line("M-5,0 H5", 1), -24, 0, rot=-28)
    s = ""
    for d, col, (x, y, dx, dy) in runs:
        s += "".join(line(f"M{x},{y} l{dx + kx},{dy + ky}", 0.9, "#d08a3a") for kx, ky in ((0.4, -1.6), (0.8, 0.2), (-0.6, 1.4)))
        s += line(d, 4.4) + line(d, 2.3, col) + f'<g transform="translate(-.5,-.6)">{line(d, 0.7, mix(col, "#ffffff", 0.35))}</g>'
    return s + body + chunk(5, 8, 2.4, seed) + chunk(-9, 8, 2.0, seed + 1)


def bolts(seed):
    """Dropped tools. Their owners left faster."""
    if seed % 2:
        w = rect(-8, -1.5, 15, 3, STEEL, sw=1.2, sh=0.8, hatch=False) + shape(poly_d([(6, -3.6), (10, -4.4), (13, -2.6), (9.6, -1.2), (9.6, 1.2), (13, 2.6), (10, 4.4), (6, 3.6)]), STEEL, sw=1.2, sh=0.8, hl=0.6, hatch=False)
        s = group(w + circ(-8, 0, 3, STEEL, sw=1.2, sh=0.8, hatch=False) + circ(-8, 0, 1.3, INK, sw=0, sh=0, hl=0), -1, 1, rot=-24)
    else:
        s = group(limb((-9, 0), (4, 0), 2.6, 2.6, WOOD, sw=1.2, hatch=False) + rect(2, -5, 5, 10, RUST, r=0.6, sh=1.2, sw=1.3, hatch=False), 0, 0, rot=28)
    for x, y, a in ((9, 5, 30), (-10, 6, -50)):
        s += group(rect(-0.6, -1.1, 5.4, 2.2, STEEL, sw=0.9, sh=0.4, hatch=False) + rect(-3.2, -2.1, 2.8, 4.2, RUST, sw=0.9, sh=0.6, hatch=False), x, y, rot=a)
    s += ell(1, 8, 2.5, 1.8, STEEL, sw=1, sh=0.5, hatch=False) + flat(ell_d(1, 7.9, 1.1, 0.7), INK)
    return s + chunk(12, -3, 2, seed)


# ---------------------------------------------------------------- landmarks

def reactor():
    """Cooling tower, cracked to the core. The green light comes from the inside."""
    s = flat(ell_d(4, 10, 74, 19), INK)
    # the second tower, already gone: a hollow, broken shell
    c2 = ("#83868a", "#4a4c52", "#212227")
    s += blob([(-64, -36), (-58, -46), (-52, -40), (-46, -52), (-40, -44), (-35, -48), (-33, -20), (-62, -20)], ("#4a4c52", "#2b2c32", "#141519"), tension=0.15, sh=2)
    s += blob([(-73, 5), (-67, -14), (-64, -37), (-60, -30), (-57, -33), (-52, -22), (-46, -26), (-41, -14), (-36, -19), (-34, -40), (-31, -34), (-30, 5)], c2, tension=0.12, sh=4, hl=1.6)
    s += line("M-69,-10 Q-52,-4 -34,-10", 1.4) + brush([(-63, -28), (-60, -16), (-63, -4), (-59, 4)], 1.7) + brush([(-46, -25), (-48, -14), (-44, -6)], 1.5)
    s += "".join(brush(p, 1.9, INK, taper=(1, 1)) + brush(p, 0.8, "#b8622c", taper=(1, 1)) for p in ([(-52, -22), (-54, -29), (-50, -33)], [(-46, -26), (-45, -32), (-41, -34)]))
    s += smoke(9, -94, 11, 5, ("#92a45e", "#4a572f", "#222919"), 4, 0.62, 0.72)
    s += flat(ell_d(4, -96, 27, 9), G, 0.35)
    prof = [(38, 6), (31, -20), (25.6, -48), (24.6, -72), (27.6, -92)]
    d = smooth_d([(x + 4, y) for x, y in prof], False) + " L" + smooth_d([(-x + 4, y) for x, y in reversed(prof)], False)[1:] + " Z"
    s += shape(d, CONC, sw=2.4, sh=8, hl=2.2)
    inner = "".join(line(smooth_d([(4 + x * k, y) for x, y in prof], False), 1.0, INK, opacity=0.65) for k in (-0.72, -0.4, -0.06, 0.3, 0.62))
    inner += "".join(line(f"M-40,{y} Q4,{y + b} 48,{y}", 1.1, INK, opacity=0.65) for y, b in ((-80, 9), (-62, 10), (-44, 11), (-26, 13)))
    inner += "".join(brush([(x, y), (x + 1, y + l * 0.5), (x - 0.4, y + l)], 2.8, "#43454a") for x, y, l in ((-18, -86, 26), (-10, -84, 16), (13, -83, 30), (-14, -40, 22)))
    s += clip(d, inner)
    # the split
    s += flat(poly_d([(9, -86), (15, -72), (9, -64), (17, -50), (8, -38), (14, -28), (7, -20), (4, -30), (-1, -38), (6, -50), (0, -62), (6, -72), (2, -84)]), INK)
    s += glow_line("M6,-83 L10,-72 L5,-63 L11,-50 L4,-38 L8,-26", G, 3.4, "#f2ffb8")
    s += brush([(5, -63), (-6, -58), (-11, -60)], 1.8) + brush([(11, -50), (20, -45), (23, -38)], 1.8) + brush([(4, -38), (-8, -32), (-12, -24)], 1.8)
    s += ell(4, -92, 27.6, 8.6, (CONC[0], "#7d7f7f", CONC[2]), sh=0.8, hatch=False, sw=2.2) + flat(ell_d(4, -91.4, 23, 6.4), INK) + flat(ell_d(5, -89.6, 19, 4.4), "#5d8010") + flat(ell_d(6, -88.4, 12, 2.6), "#c4f03a")
    # air inlet: struts with the glow behind them
    band = poly_d([(-36, 8), (-33.4, -9), (41.4, -9), (44, 8)])
    s += flat(band, INK) + clip(band, flat(ell_d(4, 4, 34, 8), "#4a690c") + flat(ell_d(4, 5, 22, 5), "#88b41a")
                                + "".join(line(f"M{x},-10 L{x + 5},9 M{x + 10},-10 L{x + 5},9", 3.4) + line(f"M{x},-10 L{x + 5},9 M{x + 10},-10 L{x + 5},9", 1.5, "#8b8d8c") for x in range(-37, 44, 10)))
    s += rect(-36, -13, 80, 5.4, CONC, r=1, sh=1.6) + rect(-41, 7, 90, 7, CONC, r=1.6, sh=2)
    s += clip(rect_d(-41, 7, 90, 7), hazard(-41, 8.4, 90, 4.2, 13))
    s += trefoil(-13, -53, 7.4, INK, "#c08c16") + brush([(-20, -59), (-16, -52), (-19, -47)], 1.4)
    # pump house and pipes
    s += pipe("M44,2 H51 Q58,2 58,9 V13", 7, RUST) + pipe("M-37,-2 H-46 Q-54,-2 -54,6 V12", 8, RUST) + flange(48, 2, 12, 4, STEEL, 90) + flange(-42, -2, 13, 4, STEEL, 90)
    s += box(-55, 16, 25, 17, 7, DARK, 4, sh=2.4) + flat(rect_d(-64, -4, 8, 6), "#88b41a") + line("M-60,-4 V2 M-64,-1 H-56", 1.1) + rect(-52, 1, 7, 13, RUST, sh=1)
    s += acid(55, 18, 18, 5.6, 6, 4) + drip(58, 8, 9, 3) + skull(38, 19, 4.6, BONE)
    return s + rubble(-22, 17, 17, 4, 7, (CONC, CONC, PLATE, RUST), 4) + rubble(14, 18, 13, 9, 5, (CONC, PLATE), 3) + rubble(-68, 12, 9, 2, 4, (CONC,), 3.4)


def furnace():
    """The foundry god: fed by the shovel, paid in iron."""
    s = flat(ell_d(3, 10, 66, 17), INK)
    s += smoke(-41, -94, 8.5, 3, ("#5f6068", "#33353c", "#17181d"), 4, -0.55, 0.6) + smoke(43, -100, 8, 9, ("#5f6068", "#33353c", "#17181d"), 3, 0.5, 0.62)
    for k in (-1, 1):      # chimney horns
        pts = [(k * 26, -58), (k * 41, -66), (k * 45, -80), (k * (39 if k < 0 else 41), -96)]
        s += taper(pts, [17, 14, 11.6, 10.6], DARK, sh=3, sw=2)
        x, y = pts[-1]
        s += ell(x, y, 7.4, 2.9, RUST, sh=0.6, hatch=False) + flat(ell_d(x, y, 5, 1.7), "#ff8a1e") + line(f"M{k * 35},-57 L{k * 45},-68", 2)
        s += "".join(brush([(k * 45 - 6.4, yy), (k * 45, yy + 1.6), (k * 45 + 6.4, yy)], 1.7, INK, taper=(1, 1)) for yy in (-74, -83))
    s += poly([(-56, 14), (-50, -4), (50, -6), (58, 14)], BRICK, sh=4)
    s += clip(poly_d([(-56, 14), (-50, -4), (50, -6), (58, 14)]), "".join(line(f"M-60,{y} H60", 1.1) for y in (1, 7)) + "".join(line(f"M{x},{y} v6", 1.1) for i, y in enumerate((-5, 1, 7)) for x in range(-58 + 5 * (i % 2), 60, 10)))
    head = [(-43, -34), (-42, -60), (-27, -80), (0, -87), (27, -81), (43, -61), (44, -35), (37, -22), (31, -19), (30, 6), (-29, 7), (-30, -18), (-37, -22)]
    s += blob(head, STEEL, tension=0.6, sh=7, hl=2.4, sw=2.6)
    plates = "".join(brush(p, 1.8, INK, taper=(1, 1)) for p in ([(0, -87), (1, -70), (0, -55)], [(-41, -52), (-22, -61), (0, -56), (23, -62), (43, -53)], [(-24, -79), (-20, -70), (-22, -60)], [(25, -80), (21, -70), (23, -61)]))
    s += clip(smooth_d(head, True, 0.6), plates + "".join(brush([(x, y), (x + 1, y + 9), (x, y + 20)], 3, "#6b3a20") for x, y in ((-34, -50), (12, -84), (33, -50))))
    s += rivets([(-34, -57), (-28, -72), (-14, -80), (-14, -62), (-5, -60), (7, -60), (14, -80), (28, -73), (35, -58), (30, -64), (-4, -80), (5, -80)], 1.5)
    s += brush([(13, -86), (8, -76), (15, -70), (9, -63)], 2.2)
    for k in (-1, 1):      # sockets
        sock = [(k * 9, -36), (k * 12, -47), (k * 26, -54), (k * 35, -48), (k * 33, -34), (k * 21, -28)]
        s += line(smooth_d(sock, True, 0.7), 3) + flat(smooth_d(sock, True, 0.7), INK)
        e = smooth_d([(k * 12.6, -37), (k * 15, -41.5), (k * 30, -48), (k * 31.4, -39), (k * 21, -31.6)], True, 0.6)
        s += flat(e, "#b8330a") + clip(e, flat(ell_d(k * 22, -34, 10, 8.4), FIRE) + flat(ell_d(k * 21, -33.4, 5.6, 5.2), "#ffe08a"))
        s += taper([(k * 6, -42), (k * 18, -52), (k * 38, -58)], [6, 5.4, 2.4], STEEL, sh=1.6, sw=1.6)
    s += flat(poly_d([(0, -37), (-6, -23), (-1, -25), (1, -25), (6.4, -23.4)]), INK) + flat(poly_d([(-0.6, -32), (-3, -25.6), (3, -25.8)]), "#b8330a")
    # mouth: teeth are the grate
    m = [(-27, -16), (0, -19), (28, -17), (27, 7), (-26, 8)]
    s += line(smooth_d(m, True, 0.4), 4) + flat(smooth_d(m, True, 0.4), "#7a1c06")
    s += clip(smooth_d(m, True, 0.4), flat(ell_d(0, 5, 25, 14), "#c23c08") + "".join(flame(x, 9, r, 0.1) for x, r in ((-19, 7), (-7, 8.4), (6, 7.6), (18, 8))) + flat(ell_d(0, 9, 21, 5), "#ffe08a"))
    for i, x in enumerate((-22.6, -14, -5, 4.4, 13.6, 22.4)):
        h = (11, 13, 14.6, 14, 9, 11.6)[i]
        s += poly([(x - 4, -18.4), (x + 4.2, -18.6), (x + 3, -18 + h), (x, -15 + h), (x - 2.8, -18 + h)], BONE, sh=1.5, sw=1.5)
    for i, x in enumerate((-18, -9.6, 9.4, 18)):
        s += poly([(x - 3.8, 9), (x - 2.6, 0.6), (x, -2.4), (x + 2.6, 0.4), (x + 3.8, 9)], BONE, sh=1.3, sw=1.5)
    # tapping spout
    s += poly([(-8, 7), (8, 6.6), (13, 17), (-12, 18)], DARK, sh=1.6) + flat(poly_d([(-4.4, 5), (4.8, 5), (8.6, 17.4), (-8, 18)]), "#c23c08") + flat(poly_d([(-2.4, 5), (3, 5), (5.4, 17.4), (-5, 18)]), "#ffb03a")
    s += flat(smooth_d([(-20, 21), (-10, 16.4), (9, 16), (21, 20), (12, 25), (-8, 25.6)]), INK) + flat(smooth_d([(-16, 21), (-8, 17.8), (8, 17.4), (16, 20.4), (9, 23), (-7, 23.6)]), "#c23c08") + flat(smooth_d([(-9, 20.6), (0, 18), (9, 20), (1, 22)]), "#ffc04a")
    s += rubble(-38, 17, 17, 3, 7, (("#4a4c55", "#23242a", "#121317"), BRICK), 4.4) + rubble(38, 17, 15, 6, 6, (BRICK, STEEL, BRICK), 3.8)
    s += limb((-50, 12), (-36, -8), 2.8, 2.6, WOOD) + poly([(-58, 14), (-53, 9), (-46, 14), (-51, 22), (-57, 21)], STEEL, sh=1.4) + skull(27, 17, 4.6, BONE)
    return s


def crane():
    """Crawler crane that made one last catch."""
    s = flat(ell_d(-10, 10, 62, 15), INK)
    ax, ay, bx, by = -20, -34, 36, -116                       # boom foot and head
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = -uy, ux
    s += line(f"M{bx},{by} L-46,-66", 2.6) + line(f"M{bx},{by} L-46,-66", 1.0, "#79818e") + line("M-46,-66 L-50,-36", 2.6) + line("M-46,-66 L-50,-36", 1.0, "#79818e")
    s += taper([(-36, -34), (-41, -52), (-46, -67)], [5, 4.4, 4], STEEL)
    n, wid = 8, 7.2
    pa, pb = [], []
    for i in range(n + 1):
        t = i / n
        w = wid * min(1, 0.35 + 3 * t, 0.3 + 3 * (1 - t))
        cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
        pa.append((cx + nx * w, cy + ny * w)), pb.append((cx - nx * w, cy - ny * w))
    zig = "".join(f"M{pa[i][0]:.1f},{pa[i][1]:.1f} L{pb[i + 1][0]:.1f},{pb[i + 1][1]:.1f} M{pb[i][0]:.1f},{pb[i][1]:.1f} L{pb[i + 1][0]:.1f},{pb[i + 1][1]:.1f} "
                  f"M{pa[i][0]:.1f},{pa[i][1]:.1f} L{pa[i + 1][0]:.1f},{pa[i + 1][1]:.1f} M{pb[i][0]:.1f},{pb[i][1]:.1f} L{pa[i + 1][0]:.1f},{pa[i + 1][1]:.1f}" if False else
                  f"M{(pa if i % 2 else pb)[i][0]:.1f},{(pa if i % 2 else pb)[i][1]:.1f} L{(pb if i % 2 else pa)[i + 1][0]:.1f},{(pb if i % 2 else pa)[i + 1][1]:.1f} " for i in range(n))
    zig += "".join(f"M{pa[i][0]:.1f},{pa[i][1]:.1f} L{pb[i][0]:.1f},{pb[i][1]:.1f} " for i in range(1, n))
    s += line(zig, 4.0) + line(zig, 1.7, "#8a6414")
    for side, col, lt in ((pa, "#8a6414", YEL[1]), (pb, YEL[1], YEL[0])):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in side)
        s += line(d, 6.0) + line(d, 3.4, col) + f'<g transform="translate(-.8,-.6)">{line(d, 0.8, lt)}</g>'
    s += circ(bx, by, 5.6, STEEL) + circ(bx, by, 1.8, INK, sw=0, sh=0, hl=0) + glow(bx - 3, by - 8, 2.0, "#ff3a1e", "#ffd0a0", 2.4)
    # hook and its catch
    hx = bx + 5
    s += line(f"M{hx},{by} V-74 M{hx - 4},{by + 2} V-74", 2.6) + line(f"M{hx},{by} V-74 M{hx - 4},{by + 2} V-74", 1.0, "#99a2ae")
    s += rect(hx - 10, -78, 16, 15, YEL, r=2.4, sh=2.4) + clip(rect_d(hx - 10, -78, 16, 15, 2.4), hazard(hx - 10, -69, 16, 4.4, 3)) + circ(hx - 2, -73.4, 2.6, STEEL, sw=1, sh=0.6, hatch=False)
    s += taper([(hx - 2, -62), (hx - 2, -55), (hx + 7.4, -49), (hx + 6, -39), (hx - 5, -36.4), (hx - 12.4, -42), (hx - 12, -48)], [4.4, 5, 5.6, 6.6, 6.2, 4.4, 1], STEEL, sh=1.6)
    r = chain([(hx - 7, -39), (hx - 13, -34), (hx - 13, -27)], 4.6) + chain([(hx - 1, -38), (hx + 7, -34), (hx + 8, -28)], 4.6)
    head = blob([(-15, 6), (-16, -8), (-9, -17), (9, -17), (16, -8), (15, 6), (8, 10), (-8, 10)], RUST, tension=0.55, sh=4)
    head += flat(rect_d(-12, -9, 24, 9, 3), INK) + eye(-5.4, -4.8, 2.4, "#ffc21e", 0.24) + circ(5.8, -4.6, 3, DARK, sw=0.8, sh=1) + line("M4,-6.4 l3.4,3.4 M7.4,-6.4 l-3.4,3.4", 1)
    head += "".join(line(f"M{x},3 V8", 1.5) for x in (-6, -2, 2, 6)) + limb((9, -16), (14, -25), 1.8, 1.4, STEEL, sw=1.1)
    head += "".join(brush([(x, 10), (x + dx, 16), (x + dx * 0.3, y)], 1.8) + brush([(x, 10), (x + dx, 16), (x + dx * 0.3, y)], 0.7, c) for x, dx, y, c in ((-5, -3, 22, "#c0392b"), (0, 3, 25, "#c9a227"), (5, 2, 20, "#c0392b")))
    s = flat(ell_d(hx + 2, 13, 26, 6.4), INK) + s + group(head, hx - 2, -14, rot=-9) + r
    # body
    s += box(-26, -8, 50, 26, 8, YEL, -5, sh=5)
    s += rect(-49, -28, 21, 13, DARK, r=1, sh=1.4) + "".join(line(f"M{x},-26.4 V-17", 1.6) for x in (-45, -41, -37, -33)) + clip(rect_d(-51, -14, 50, 6), hazard(-51, -13.6, 50, 5, 9))
    s += poly([(-24, -34), (-23, -52), (-7, -54), (0, -34)], YEL, sh=2.4) + poly([(-20.4, -36.4), (-19.6, -48.4), (-9.4, -49.8), (-5, -36.6)], ("#51606a", "#1e262c", "#0e1216"), sh=1.2, sw=1.2)
    s += skull(-13, -41, 4.6, BONE) + line("M-9.4,-49.8 L-13,-46 L-17,-47 M-5,-37 L-9,-40", 0.9, "#c9d0d4")
    for x, w in ((-24, 78),):
        s += shape(rect_d(x - w / 2, -9, w, 20, 9.6), RUBBER, sh=2.6, sw=2.2) + line(rect_d(x - w / 2 + 2.4, -6.6, w - 4.8, 15.2, 7.4), 1.3, "#565d69")
        s += "".join(circ(xx, 1, 5.4, RUST, sh=1.4) + circ(xx, 1, 1.7, DARK, sw=0.7, sh=0, hl=0) for xx in (-52, -38, -24, -10, 4))
        s += "".join(line(f"M{xx},-10.4 v3 M{xx},9.6 v3", 2.2) for xx in range(-54, 10, 6))
    s += rubble(-45, 14, 16, 5, 6, size=3.2) + rubble(8, 14, 12, 8, 5, size=2.8)
    return s + rubble(42, 17, 15, 21, 6, size=3)


def acid_tank():
    """Batch 9. Do not tap the glass."""
    s = acid(-12, 18, 50, 12, 17, 6) + flat(ell_d(4, 8, 46, 12), INK)
    s += "".join(limb((x, -14), (x + dx, y), 7, 6, DARK) for x, dx, y in ((-28, -5, 9), (36, 6, 8), (4, 0, 13)))
    body = "M-36,-84 V-20 Q4,2 44,-20 V-84 Z"
    s += shape(body, ("#9da97e", "#5a6446", "#282e20"), sw=2.6, sh=5.6, hl=2.4)
    s += clip(body, "".join(line(f"M-36,{y} Q4,{y + 22} 44,{y}", 1.6) for y in (-70, -34)) + line("M-14,-90 V0 M24,-90 V0", 1.4)
              + "".join(brush([(x, y), (x + 1, y + l * .5), (x, y + l)], 3.2, "#6b3a20") for x, y, l in ((-28, -72, 30), (33, -70, 26), (28, -34, 22), (-24, -32, 16))))
    s += rivets([(-33 + i * 9.2, -73.4 + 11 * math.sin(math.pi * (3 + i * 9.2) / 80)) for i in range(9)] + [(-33 + i * 9.2, -30 + 11 * math.sin(math.pi * (3 + i * 9.2) / 80)) for i in range(9)], 1.1)
    # domed lid, hatch and chimney
    s += blob([(-38, -84), (-30, -95), (4, -101), (38, -95), (46, -84), (24, -76), (4, -74), (-16, -76)], ("#b3bd95", "#6d7855", "#333a28"), tension=0.8, sh=4, hl=2)
    s += rect(-9, -109, 17, 11, RUST, r=2, sh=2) + valve_wheel(-0.6, -110, 9.6) + pipe("M26,-92 V-104 Q26,-111 33,-111 H51 Q59,-111 59,-103 V9", 7.6, RUST) + flange(59, -52, 13, 4, STEEL) + flange(59, 4, 15, 5, STEEL) + flange(40, -111, 13, 4, STEEL, 90)
    # window
    s += circ(-6, -44, 22, STEEL, sh=3.4, hl=2) + rivets([(-6 + 19.4 * math.cos(a), -44 + 19.4 * math.sin(a)) for a in [math.tau * i / 10 for i in range(10)]], 1.3)
    w = ell_d(-6, -44, 16, 16)
    s += line(w, 3) + flat(w, "#3c5908")
    inside = flat(ell_d(-5, -34, 17, 16), "#6f9614") + flat(ell_d(-3, -32, 12, 11), "#a6d424") + flat(poly_d([(-24, -52), (-14, -50), (-4, -53), (6, -50), (14, -52), (14, -62), (-24, -62)]), "#22330a")
    inside += line("M-24,-52 L-14,-50 L-4,-53 L6,-50 L14,-52", 1.2, "#e4ff8a")
    pale = ("#f4ffc0", "#c3d676", "#5f7a16")
    inside += "".join(brush([(-14, y), (-8, y - 1.6), (-1, y)], 2.2, "#c3d676") for y in (-27, -31)) + line("M-8,-20 V-33", 2.4) + skull(-9, -41, 7.0, pale)
    inside += line("M-1,-28 L4,-39", 4.2) + line("M-1,-28 L4,-39", 2.2, "#c3d676") + "".join(line(f"M4,-41 l{dx},{dy}", 3.2) for dx, dy in ((-2.6, -4.6), (0.4, -6.4), (3.4, -5.4))) + "".join(line(f"M4,-41 l{dx},{dy}", 1.5, "#e4f0a0") for dx, dy in ((-2.6, -4.6), (0.4, -6.4), (3.4, -5.4), (4.4, -1)))
    s += clip(w, inside + "".join(bubble(x, y, r) for x, y, r in ((-16, -36, 1.8), (-14, -44, 1.2), (4, -30, 2.0)))) + line("M-17,-52 Q-13,-57 -7,-58", 2, "#ecffc0") + line("M3,-57 L-1,-50 L3,-46 M-1,-50 L-6,-52", 1.1, "#ecffc0")
    # split seam pouring out
    s += flat(poly_d([(-31, -26), (-24, -22), (-26, -17), (-19, -13), (-24, -10), (-31, -15), (-29, -19), (-34, -21)]), INK)
    d = "M-29,-20 C-40,-19 -45,-6 -45,17 L-32,19 C-33,6 -31,-4 -22,-11 Z"
    s += line(d, 3) + flat(d, "#6f9614") + line("M-29,-17 C-37,-14 -40,-2 -40,14", 2.2, "#c4f03a") + line("M-26,-13 C-33,-8 -35,2 -35.4,15", 1.4, "#e4ff8a")
    s += "".join(bubble(x, y, r) for x, y, r in ((-46, 17, 3.6), (-38, 20, 4.4), (-30, 18, 3)))
    s += drip(12, -9, 20, 3.4) + drip(28, -15, 12, 2.4)
    # ladder and sign
    s += line("M35,-86 V8 M43,-86 V7", 3.2) + line("M35,-86 V8 M43,-86 V7", 1.3, "#99a2ae") + "".join(line(f"M35,{y} H43", 2.8) + line(f"M35,{y} H43", 1.1, "#79818e") for y in range(-80, 6, 8) if y not in (-40, -48))
    s += group(poly([(-8, 6), (0, -9), (8.6, 6)], ("#ffd95e", "#c08c16", "#5a3a06"), sh=1.2, sw=1.5) + skull(0, 1.4, 2.7, (INK, INK, INK)), 25, -46, rot=9)
    return s + rubble(44, 15, 15, 5, 6, size=3.4) + rubble(8, 21, 9, 3, 4, size=2.6) + skull(-58, 15, 4.6, BONE)


def _missile(h, body, nose, mark=0):
    """Standing on (0, 0)."""
    s = "".join(poly(p, nose, sh=1.4) for p in ([(-6, -4), (-13, 4), (-12, -6), (-6, -19)], [(6, -4), (13, 4), (12, -6), (6, -19)]))
    s += poly([(-4.4, 2), (-6, 6), (6, 6), (4.4, 2)], DARK, sh=1)
    d = smooth_d([(-7.4, 2), (-7.6, -h * 0.5), (-7.2, -h * 0.76), (-4.4, -h * 0.92), (0, -h), (4.4, -h * 0.92), (7.2, -h * 0.76), (7.6, -h * 0.5), (7.4, 2)], True, 0.8)
    s += shape(d, body, sh=3.4, sw=2)
    s += clip(d, flat(rect_d(-12, -h - 4, 24, h * 0.27 + 4), nose[1]) + flat(poly_d([(3, -h - 4), (12, -h - 4), (12, -h * .73), (4.4, -h * .73)]), nose[2]) + flat(rect_d(4.8, -h, 4, h + 4), INK)
              + line(f"M-9,{-h * .73:.1f} Q0,{-h * .73 + 4:.1f} 9,{-h * .73:.1f} M-9,{-h * .34:.1f} Q0,{-h * .34 + 4:.1f} 9,{-h * .34:.1f} M-9,-9 Q0,-5 9,-9", 1.5)
              + line(f"M-3.6,{-h * .92:.1f} L-6,{-h * .74:.1f}", 1.3, nose[0]))
    if mark == 1:       # shark grin
        y = -h * 0.64
        s += clip(d, flat(poly_d([(-9, y - 1), (9, y - 2), (9, y + 7), (-9, y + 8)]), INK) + "".join(poly_s([(x - 1.7, y), (x + 1.7, y - 0.2), (x, y + 3.6)], BONE[0]) for x in (-5, -1.6, 1.8, 5))
                  + "".join(poly_s([(x - 1.5, y + 7), (x + 1.5, y + 6.8), (x, y + 3.8)], BONE[0]) for x in (-6.6, -3.4, 0, 3.4))) + eye(-2.4, y - 4.6, 1.5, "#ffc21e", 0.3)
    elif mark == 2:
        s += trefoil(-0.8, -h * 0.52, 4.2, INK, "#c08c16")
    elif mark == 3:
        s += skull(-0.8, -h * 0.52, 5, BONE)
    return s


def missiles():
    """Four left. There were five."""
    s = flat(ell_d(3, 10, 72, 17), INK)
    s += poly([(-60, -1), (58, -3), (66, 11), (-66, 13)], (PLATE[0], "#4a515d", PLATE[2]), sh=2, hatch=False) + poly([(-68, 13), (68, 11), (68, 19), (-68, 21)], DARK, sh=1.6)
    s += clip(poly_d([(-68, 13), (68, 11), (68, 19), (-68, 21)]), hazard(-68, 13.6, 136, 4.6, 18))
    for x in (-60, 56):                                       # gantry
        s += limb((x, 4), (x, -72), 7, 6, YEL, sh=1.6) + "".join(line(f"M{x - 2.4},{y} l5,-7", 1.3) for y in range(-2, -66, -11))
    s += pipe("M-62,-70 H60", 6, STEEL) + pipe("M-60,-30 H58", 5, STEEL)
    olive, red = ("#a3a87e", "#5b6145", "#282c1f"), ("#e0604c", "#99231c", "#430b0c")
    s += group(_missile(98, olive, red, 1), -43, 4) + group(_missile(92, STEEL, YEL, 2), -18, 5)
    # the empty cradle: scorch mark, cut cables
    s += flat(smooth_d([(-5, 6), (2, -1), (14, 1), (18, 7), (8, 11)]), INK) + ell(7, 5, 8, 3.4, DARK, sh=0.8, hatch=False) + flat(ell_d(7, 5, 5, 1.8), INK)
    s += "".join(brush([(x, -69), (x + dx, -57), (x + dx * 0.4, y)], 3, taper=(1, 0.5)) + brush([(x, -69), (x + dx, -57), (x + dx * 0.4, y)], 1.3, c, taper=(1, 0.5)) for x, dx, y, c in ((2, -4, -46, "#c0392b"), (7, 3, -40, "#79818e"), (12, 4, -50, "#c9a227")))
    s += group(_missile(98, STEEL, red, 3), 31, 4)
    s += group(_missile(88, olive, YEL, 0), 57, 9, rot=13) + acid(70, 17, 13, 4.6, 8, 2)
    for x in (-43, -18, 31):                                  # clamps
        s += rect(x - 10.6, -35, 21, 6, YEL, r=1, sh=1.4, sw=1.5) + circ(x - 8, -32, 1, INK, sw=0, sh=0, hl=0) + circ(x + 8, -32, 1, INK, sw=0, sh=0, hl=0)
        s += rect(x - 9.4, 4, 19, 5, DARK, r=1, sh=1)
    s += glow(-60, -75, 2.4, "#ff3a1e", "#ffd0a0", 2.4)
    s += box(-50, 26, 20, 13, 6, DARK, 4, sh=2) + circ(-54, 19, 1.9, RED, sw=1, sh=0.5, hatch=False) + circ(-48, 19, 1.9, "#6f9614", sw=1, sh=0.5, hatch=False) + line("M-57,23.4 H-44", 1.1, "#79818e")
    s += line("M-40,22 C-28,27 -18,16 -8,22", 3) + line("M-40,22 C-28,27 -18,16 -8,22", 1.2, "#565d69")
    return s + rubble(16, 21, 15, 7, 6, size=3.2)


def paint_floor(c, wd, seed, dist):
    """Optional ground pass, called by maps.bake between paint_ground and paint_road: bolted plates of uneven age."""
    k = c.w / 1680.0
    W, H = 112.0, 84.0
    row = np.floor(c.y / H)
    x = c.x + np.mod(row, 2) * W * 0.5
    col = np.floor(x / W)
    fx, fy = np.mod(x, W), np.mod(c.y, H)
    ex, ey = np.minimum(fx, W - fx), np.minimum(fy, H - fy)
    h = np.mod(np.sin(col * 127.1 + row * 311.7 + seed) * 43758.55, 1.0)          # one number per plate
    c.put((h > 0.80).astype(np.float32), wd["ground"][0], 0.42)
    c.put((h < 0.14).astype(np.float32), wd["ground"][3], 0.22)
    worn = np.clip((ink.noise(c.w, c.h, 30 * k, seed + 61) - 0.24) * 9, 0, 1)
    d = np.minimum(ex, ey)
    c.put(np.clip((1.5 - np.minimum(fx, fy)) / 0.7 + 0.5, 0, 1) * worn * (np.minimum(fx, fy) > 0.7), wd["ground"][3], 0.55)      # lit edge
    c.put(np.clip((0.75 - d) / 0.7 + 0.5, 0, 1) * worn, INK, 0.9)
    c.put(np.clip((1.7 - np.hypot(ex - 7, ey - 7)) / 0.7 + 0.5, 0, 1), INK, 0.8)
    c.put(np.clip((0.8 - np.hypot(ex - 6.6, ey - 6.6)) / 0.7 + 0.5, 0, 1), wd["ground"][3], 0.9)


def _box(up):
    """View box of a small prop drawn `up` units tall. Keep it tight: maps.py takes the height from it to keep tall things off the road."""
    return (-46, -up - 8, 92, up + 30)


def _p(f, *a):
    g = lambda: f(*a)
    g.__name__ = f.__name__ + ("_" + "_".join(str(v) for v in a) if a else "")
    return g


PROPS = [  # (draw function, view box from its height, footprint radius, weight)
    (leaky_barrels, _box(29), 23, 4), (lone_barrel, _box(27), 15, 5), (_p(puddle, 3, 22, 9, 1), _box(19), 22, 3), (_p(puddle, 14, 25, 9.5, 2), _box(15), 25, 3),
    (_p(puddle, 8, 14, 5.6), _box(9), 15, 3), (_p(puddle, 23, 16, 5), _box(8), 16, 3), (valve_pipe, _box(43), 24, 4), (broken_pipe, _box(30), 24, 4), (cowl_vent, _box(59), 20, 3), (fan, _box(14), 21, 3),
    (crates, _box(24), 21, 4), (robot, _box(50), 22, 3), (claw_arm, _box(54), 21, 2), (spool, _box(36), 22, 3), (sign, _box(49), 18, 3), (gears, _box(33), 23, 4),
    (fence, _box(43), 26, 3), (lamp, _box(57), 22, 3), (barrier, _box(25), 24, 4), (hazmat, _box(37), 19, 2), (_p(scrap, 1), _box(27), 22, 4), (_p(scrap, 2), _box(22), 20, 4),
    (grate, _box(11), 17, 5), (_p(floor_plate, 1), _box(19), 18, 6), (_p(floor_plate, 4), _box(10), 18, 5), (_p(floor_plate, 3), _box(19), 18, 5),
    (_p(cables, 2), _box(9), 18, 5), (_p(cables, 5), _box(13), 18, 4), (_p(bolts, 1), _box(9), 9, 8), (_p(bolts, 6), _box(7), 9, 7),
]
MBOX = (-94, -150, 190, 190)
LANDMARKS = [(reactor, MBOX, 56), (furnace, MBOX, 52), (crane, MBOX, 56), (acid_tank, MBOX, 54), (missiles, MBOX, 58)]
COUNT = 95
