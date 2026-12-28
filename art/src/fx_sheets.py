"""Hand-inked effect animations, drawn frame by frame with the ink kit.

Every frame gets its own line wobble, so the drawings "boil" like cel animation.
Output: game/art/fx/<name>.png (grid) and fx.json {name: {cols, rows, frames, fps, size, anchor, loop}}.

Usage: python3 fx_sheets.py [name ...]     (add --sheet OUT.png for a contact sheet)
"""
import json
import math
import os
import random
import sys

from PIL import Image

import ink
from ink import (GAME_ART, INK, blob, brush, circ, ell, ell_d, flat, glow, group, limb, line, poly, poly_d, poly_s, smooth_d,
                 tones)

OUT = os.path.join(GAME_ART, "fx")
FIRE = [("#ffffff", "#fff3a0", "#ffc21f"), ("#fff3a0", "#ffb01f", "#e2570e"), ("#ffb545", "#ee5a12", "#8f1d08"), ("#c9481a", "#7a1f10", "#36100c"), ("#5b4a48", "#2f2729", "#171316"), ("#4a464b", "#242127", "#121015")]
GREY = ("#8d867c", "#57524c", "#2c2927")
ACID = ("#f4ffb0", "#a6e01e", "#4d7a08")


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def puffs_svg(puffs, outline=2.2):
    """Cloud of (x, y, r, tones) discs with one shared ink outline and a crescent of shade on each."""
    puffs = [p for p in puffs if p[2] > 0.6]
    s = "".join(f'<circle cx="{x + 0.6:.1f}" cy="{y + 0.9:.1f}" r="{r + outline:.1f}" fill="{INK}"/>' for x, y, r, _ in puffs)
    for x, y, r, (li, fl, de) in puffs:
        cid = ink._id("p")
        s += (f'<clipPath id="{cid}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/></clipPath><g clip-path="url(#{cid})">'
              f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{INK}"/>'
              f'<circle cx="{x - r * 0.10:.1f}" cy="{y - r * 0.12:.1f}" r="{r * 0.99:.1f}" fill="{de}"/>'
              f'<circle cx="{x - r * 0.26:.1f}" cy="{y - r * 0.30:.1f}" r="{r * 0.92:.1f}" fill="{fl}"/>'
              f'<circle cx="{x - r * 0.46:.1f}" cy="{y - r * 0.52:.1f}" r="{r * 0.60:.1f}" fill="{li}"/></g>')
    return s


def star(cx, cy, r0, r1, n, seed, mat, sw=2.4, squash=1.0):
    """Jagged comic burst."""
    rng = random.Random(seed)
    pts = []
    for i in range(n * 2):
        a = math.tau * i / (n * 2) + rng.uniform(-0.09, 0.09)
        r = (r1 * rng.uniform(0.72, 1.12)) if i % 2 == 0 else r0 * rng.uniform(0.85, 1.1)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * squash))
    return flat(poly_d(pts), INK) + f'<path d="{poly_d(pts)}" fill="{mat}" stroke="{INK}" stroke-width="{sw * 2}" stroke-linejoin="miter" paint-order="stroke"/>'


def heat(t, k=0.0):
    """Fire colour ramp: white hot to black smoke."""
    return FIRE[min(len(FIRE) - 1, max(0, int((t + k) * len(FIRE))))]


# ---------------------------------------------------------------- frames; each returns svg for time t in 0..1

def boom(t):
    rng = random.Random(4)
    s = ""
    if t < 0.2:
        q = t / 0.2
        s += star(0, 0, 14 + 14 * q, 30 + 16 * q, 11, 3, "#ff7a14", 2.2)
        return s + star(0, 0, 8 + 10 * q, 20 + 12 * q, 9, 5, "#fff3a0", 0.8)
    q = (t - 0.2) / 0.8
    ps = []
    for i in range(15):
        a = math.tau * i / 15 * 2 + rng.uniform(-0.25, 0.25)
        d = (rng.uniform(17, 26) if i < 9 else rng.uniform(0, 11)) * (0.55 + 0.75 * q ** 0.5)
        r = rng.uniform(9, 14) * (1.12 - smoothstep(0.35, 1.0, q) * rng.uniform(1.0, 1.25))
        ps.append((math.cos(a) * d, math.sin(a) * d * 0.85 - q * 13, r, heat(q * 1.02, rng.uniform(-0.12, 0.10) - d / 170)))
    ps.sort(key=lambda p: -math.hypot(p[0], p[1]))
    for i in range(10):  # flying chunks
        a, v = rng.random() * math.tau, rng.uniform(28, 46)
        x, y = math.cos(a) * v * (0.35 + q), math.sin(a) * v * (0.3 + q) * 0.8 + 26 * q * q
        s += group(poly_s([(-3, -2), (2, -3), (3.4, 1), (-1, 3)], INK), x, y, 1.3 * (1 - q * 0.8), i * 40 + q * 300)
    return s + puffs_svg(ps)


def mushroom(t):
    """Nuclear mushroom cloud; ground zero at (0, 0), about 300 units tall."""
    rng = random.Random(11)
    s = ""
    rise = 1 - (1 - min(t / 0.62, 1)) ** 2.4
    fade = smoothstep(0.66, 1.0, t)
    top = -lerp(24, 214, rise)
    cap = lerp(20, 92, min(1, rise * 1.05)) * (1 + 0.08 * t)
    if t < 0.09:  # first instants: a dome of white fire
        q = t / 0.09
        return star(0, -30, 60 + 40 * q, 90 + 50 * q, 16, 2, "#ff7a14", 3, 0.52) + star(0, -30, 40 + 30 * q, 66 + 34 * q, 13, 6, "#ffffff", 1, 0.52)
    back, front = [], []
    # rolling dust skirt along the ground
    for i in range(26):
        a = math.tau * i / 26 + rng.uniform(-0.1, 0.1)
        d = lerp(26, 138, min(1, t / 0.7) ** 0.55) * rng.uniform(0.8, 1.06)
        r = rng.uniform(13, 23) * (0.75 + 0.5 * min(1, t * 2)) * (1 - fade * rng.uniform(0.9, 1.35))
        p = (math.cos(a) * d, math.sin(a) * d * 0.30 - r * 0.45 - 4 * t, r, heat(0.40 + t * 0.55, rng.uniform(-0.16, 0.10)) if t < 0.5 else (GREY if i % 3 else FIRE[4]))
        (back if math.sin(a) < 0 else front).append(p)
    # stem
    stem = []
    n = 13
    for i in range(n):
        f = i / (n - 1)
        y = lerp(-6, top + 16, f)
        wob = math.sin(f * 7 + t * 9) * 5
        r = (22 - 9 * math.sin(f * math.pi) + rng.uniform(-2, 3)) * (0.7 + 0.4 * rise) * (1 - fade * rng.uniform(0.75, 1.3))
        for side in (-1, 1):
            stem.append((side * r * 0.55 + wob, y, r, heat(0.10 + t * 0.80, 0.16 * abs(f - 0.5) + rng.uniform(-0.09, 0.08))))
    # cap: a rolling torus seen from the side; the underside glows
    capb, capf = [], []
    for ring in range(3):
        m = (15, 13, 9)[ring]
        for i in range(m):
            a = math.tau * i / m + ring * 0.3 + rng.uniform(-0.05, 0.05)
            spread = (1.0, 0.72, 0.36)[ring]
            lift = (0.02, -0.30, -0.52)[ring]
            x = math.cos(a) * cap * spread
            y = top + math.sin(a) * cap * 0.26 * spread + cap * lift
            r = cap * (0.30, 0.34, 0.40)[ring] * rng.uniform(0.85, 1.12) * (1 - fade * rng.uniform(0.8, 1.4))
            under = 0.0 if (ring == 0 and math.sin(a) > 0.1) else 0.20 + ring * 0.05
            col = heat(0.05 + t * 0.74 + under, rng.uniform(-0.08, 0.10))
            (capf if (ring > 0 or math.sin(a) > 0) else capb).append((x, y, r, col))
    glowr = cap * 0.5 * (1 - fade)
    s += puffs_svg(back, 2.6) + puffs_svg(capb, 3) + puffs_svg(stem, 2.8)
    # condensation ring around the stem
    if 0.22 < t < 0.8:
        q = (t - 0.22) / 0.58
        rx = lerp(26, 118, q)
        w = 7.5 * (1 - q)
        s += line(ell_d(0, lerp(-60, -92, q), rx, rx * 0.22), w + 4, INK) + line(ell_d(0, lerp(-60, -92, q), rx, rx * 0.22), w, "#efe6d0")
    s += puffs_svg(sorted(capf, key=lambda p: p[1] - p[2] * 0.2, reverse=True), 3)
    s += puffs_svg(front, 2.6)
    for i in range(16):  # embers and debris
        a, v = rng.uniform(math.pi, math.tau), rng.uniform(70, 185)
        q = min(1, t * 1.3)
        x, y = math.cos(a) * v * q, math.sin(a) * v * q * 1.1 + 150 * q * q * 0.6
        if y < 6 and q < 1:
            s += circ(x, y, 3.0 * (1.1 - q), "#ff7a14" if i % 2 else INK, sw=1.2, sh=0, hl=0, hatch=False)
    return s


def smoke(t):
    rng = random.Random(8)
    ps = []
    for i in range(7):
        a = rng.random() * math.tau
        d = rng.uniform(2, 9) * (0.4 + t)
        ps.append((math.cos(a) * d, math.sin(a) * d * 0.7 - t * 13, rng.uniform(5, 9) * (0.6 + 0.7 * min(1, t * 2.4)) * (1 - smoothstep(0.35, 1, t) * rng.uniform(1.0, 1.3)), GREY if i % 2 else ("#b9b0a2", "#7d766c", "#3f3b36")))
    return puffs_svg(ps, 1.6)


def dust(t):
    """Ring of dust when a tower slams down."""
    rng = random.Random(9)
    ps = []
    for i in range(14):
        a = math.tau * i / 14 + rng.uniform(-0.1, 0.1)
        d = lerp(20, 50, t ** 0.5) * rng.uniform(0.9, 1.1)
        ps.append((math.cos(a) * d, math.sin(a) * d * 0.55 - 6 * t, rng.uniform(6, 11) * (1 - t * rng.uniform(0.85, 1.25)), ("#c9bda4", "#8f836c", "#4a4335")))
    s = "".join(brush([(math.cos(a) * 30 * (1 + t), math.sin(a) * 17 * (1 + t)), (math.cos(a) * (40 + 32 * t), math.sin(a) * (22 + 18 * t))], 3.4 * (1 - t))
                for a in [math.tau * (i + 0.5) / 9 for i in range(9)] if t < 0.8)
    return s + puffs_svg(sorted(ps, key=lambda p: p[1]), 1.7)


def acid_splash(t):
    rng = random.Random(12)
    s = ""
    n = 11
    up = math.sin(min(1, t * 1.25) * math.pi)
    wide = lerp(8, 34, min(1, t * 1.6) ** 0.7)
    if t < 0.8:  # crown
        pts = []
        for i in range(n * 2):
            a = math.tau * i / (n * 2)
            tip = i % 2 == 0
            r = wide * (1.15 if tip else 0.8)
            h = up * (26 * rng.uniform(0.6, 1.1) if tip else 7)
            pts.append((math.cos(a) * r, math.sin(a) * r * 0.45 - h))
        s += blob(pts, ACID, tension=0.8, sh=2.6, sw=2.0)
        s += flat(ell_d(0, 0, wide * 0.6, wide * 0.24), ACID[2])
    for i in range(14):
        a, v = rng.random() * math.tau, rng.uniform(16, 44)
        q = min(1, t * 1.15)
        x, y = math.cos(a) * v * q, math.sin(a) * v * q * 0.5 - rng.uniform(26, 58) * q * (1 - q) * 2.2
        s += circ(x, y, max(0.4, rng.uniform(1.8, 4.2) * (1.15 - q)), ACID, sw=1.3, sh=0.8, hl=0.6, hatch=False)
    return s


def frost(t):
    rng = random.Random(21)
    s = ""
    g = min(1, t / 0.25)
    fade = smoothstep(0.5, 1, t)
    for i in range(16):
        a = math.tau * i / 16 + rng.uniform(-0.12, 0.12)
        L = rng.uniform(26, 44) * g
        r0 = lerp(6, 22, t)
        w = rng.uniform(3.5, 6) * (1 - fade)
        if w < 0.5:
            continue
        c, d = math.cos(a), math.sin(a)
        p = lambda r, o: (c * r - d * o, (d * r + c * o) * 0.72)
        s += poly([p(r0, -w), p(r0 + L * 0.35, -w * 1.2), p(r0 + L, 0), p(r0 + L * 0.35, w * 1.2), p(r0, w)], "ice", sw=1.5, sh=1.6)
    for i in range(12):
        a, v = rng.random() * math.tau, rng.uniform(20, 48)
        s += poly([(math.cos(a) * v * t * 1.1 + k[0], math.sin(a) * v * t * 0.8 + k[1]) for k in ((-2.4, 0), (0, -3), (2.4, 0), (0, 3))], "ice", sw=0.9, sh=0, hl=0) if t < 0.85 else ""
    return s


def splat(t):
    """Monster hit / death burst. White areas are tinted by the game."""
    rng = random.Random(31)
    s = ""
    W = ("#ffffff", "#d0d0d0", "#6a6a6a")
    q = t ** 0.5
    for i in range(13):
        a, v = rng.random() * math.tau, rng.uniform(12, 40)
        x, y = math.cos(a) * v * q, math.sin(a) * v * q * 0.8 + 10 * t * t
        r = rng.uniform(2.6, 6.8) * (1 - t * 0.92)
        L = 7 * (1 - t)
        s += limb((x, y), (x - math.cos(a) * L, y - math.sin(a) * L), max(0.8, r * 2), max(0.4, r * 0.7), W, sw=1.4, hatch=False)
    if t < 0.5:
        s += star(0, 0, 9 * (1 - t), 21 * (1 - t * 0.7), 9, 7, "#d0d0d0", 1.7)
    return s


def muzzle(t):
    """Flash pointing right from (0, 0)."""
    L = (30, 40, 26, 12)[min(3, int(t * 4))]
    w = (9, 11, 8, 4)[min(3, int(t * 4))]
    rng = random.Random(int(t * 4) + 3)
    pts = [(-4, 0), (4, -w), (L * 0.34, -w * 0.45), (L * 0.62, -w * rng.uniform(0.8, 1.1)), (L * 0.6, -w * 0.25), (L, 0), (L * 0.6, w * 0.25), (L * 0.62, w * rng.uniform(0.8, 1.1)), (L * 0.34, w * 0.45), (4, w)]
    inner = [(x * 0.66, y * 0.5) for x, y in pts]
    return poly(pts, ("#fff3a0", "#ffb01f", "#ff7a14"), sw=1.8, sh=0, hl=0) + flat(poly_d(inner), "#ffffff")


def hit(t):
    q = t
    return star(0, 0, 5 * (1 - q * 0.8), 13 + 7 * q, 7, 5 + int(t * 5), "#ffffff" if t < 0.4 else "#ffe08a", 1.5) if t < 0.75 else "".join(
        brush([(math.cos(a) * 12, math.sin(a) * 12), (math.cos(a) * 19, math.sin(a) * 19)], 2.2) for a in [math.tau * i / 6 for i in range(6)])


def zap(t):
    rng = random.Random(int(t * 6) * 7 + 1)
    s = ""
    for i in range(6):
        a = math.tau * i / 6 + rng.uniform(-0.4, 0.4)
        pts, r = [(0, 0)], 0
        for k in range(4):
            r += rng.uniform(5, 9)
            a2 = a + rng.uniform(-0.5, 0.5)
            pts.append((math.cos(a2) * r, math.sin(a2) * r))
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        w = 4 * (1 - t * 0.7)
        s += line(d, w + 3.2, INK) + line(d, w, "#7a9cff") + line(d, w * 0.4, "#ffffff")
    return s + star(0, 0, 6, 11, 7, int(t * 6), "#e0f0ff", 1.4)


def flame(t):
    """Looping fire tongue, base at (0, 0)."""
    def tongue(x, h, w, ph):
        sway = math.sin(t * math.tau + ph) * w * 0.45
        flick = h * (1 + 0.16 * math.sin(t * math.tau * 2 + ph))
        return [(x - w, -1), (x - w * 0.95, -flick * 0.4), (x + sway * 0.4 - w * 0.2, -flick * 0.72), (x + sway, -flick), (x + w * 0.5 + sway * 0.3, -flick * 0.55), (x + w, -flick * 0.25), (x + w * 0.8, -0.5), (x, 2.4)]
    s = blob(tongue(-5, 22, 6, 0), "ember", tension=0.8, sh=0, hl=0, sw=1.8) + blob(tongue(6, 27, 6.4, 2.1), "ember", tension=0.8, sh=0, hl=0, sw=1.8)
    s += blob(tongue(0, 34, 9, 4.0), "ember", tension=0.8, sh=1.6, hl=0, hatch=False, sw=1.8)
    s += flat(smooth_d([(x * 0.6, y * 0.6) for x, y in tongue(0, 32, 9, 4.0)]), "#ffc21f") + flat(smooth_d([(x * 0.34, y * 0.34) for x, y in tongue(0, 32, 9, 4.0)]), "#fff3a0")
    a = t * math.tau
    return s + circ(8 * math.sin(a), -36 - 8 * t, 1.4 * (1 - t) + 0.3, "#ff7a14", sw=0.8, sh=0, hl=0, hatch=False)


def _pool(t, mat, bubble, seed, extra=None):
    """Looping bubbling puddle, about 104 x 74, centred on (0, 0)."""
    rng = random.Random(seed)
    n = 13
    pts = []
    for i in range(n):
        a = math.tau * i / n
        r = rng.uniform(0.84, 1.06) + 0.03 * math.sin(t * math.tau + i * 2.4)
        pts.append((math.cos(a) * 50 * r, math.sin(a) * 34 * r))
    li, fl, de = mat
    s = blob([(x * 1.04, y * 1.05 + 2.2) for x, y in pts], (de, de, INK), tension=1, sh=2.4, sw=2.4)
    s += flat(smooth_d(pts), fl)
    inner = [(x * 0.74 + 2, y * 0.70 + 2) for x, y in pts]
    s += flat(smooth_d(inner), ink.mix(fl, de, 0.35))
    s += line(smooth_d([(x * 0.88, y * 0.86) for x, y in pts[7:12]], False), 2.2, li)  # light lip, upper left
    for i in range(5):  # drops around the rim
        a, d = rng.random() * math.tau, rng.uniform(1.12, 1.26)
        s += ell(math.cos(a) * 50 * d, math.sin(a) * 34 * d, 3.4, 2.5, mat, sw=1.4, sh=0.8, hatch=False)
    for i in range(7):  # bubbles swell, pop and leave a ring
        ph = (t + rng.random()) % 1.0
        a, d = rng.random() * math.tau, rng.uniform(0.05, 0.72)
        x, y, R = math.cos(a) * 46 * d, math.sin(a) * 30 * d, rng.uniform(3.6, 7.4)
        if ph < 0.7:
            r = R * math.sin(ph / 0.7 * math.pi / 2)
            s += circ(x, y - r * 0.4, r, bubble, sw=1.4, sh=r * 0.24, hl=r * 0.16, hatch=False) + flat(ell_d(x - r * 0.34, y - r * 0.8, r * 0.24, r * 0.18), "#ffffff")
        elif ph < 0.9:
            q = (ph - 0.7) / 0.2
            s += line(ell_d(x, y, R * (1 + q * 0.7), R * 0.62 * (1 + q * 0.7)), 1.5 * (1 - q) + 0.3)
            for k in range(5):
                b = math.pi * (k + 0.5) / 5
                s += circ(x + math.cos(b) * R * (1.1 + q), y - math.sin(b) * R * (1.1 + q * 1.3), 1.4 * (1 - q) + 0.2, bubble, sw=0.9, sh=0, hl=0, hatch=False)
    return s + (extra(t, rng) if extra else "")


def pool_acid(t):
    return _pool(t, ACID, ("#fbffd0", "#c6f23f", "#6f9e10"), 41)


def pool_fire(t):
    return _pool(t, ("#ffe08a", "#ff7a14", "#8a1d06"), ("#fff3a0", "#ffb01f", "#c43c08"), 43)


def pool_rad(t):
    """Fallout: a black-rimmed glowing burn with a pulsing trefoil."""
    p = 0.5 + 0.5 * math.sin(t * math.tau)
    rng = random.Random(5)
    pts = [(math.cos(math.tau * i / 15) * 50 * rng.uniform(0.86, 1.06), math.sin(math.tau * i / 15) * 34 * rng.uniform(0.86, 1.06)) for i in range(15)]
    s = blob(pts, ("#6b5a1c", "#3a3212", INK), sh=3, sw=2.6)
    s += flat(smooth_d([(x * 0.82, y * 0.82) for x, y in pts]), ink.mix("#6e7a10", "#b8d418", p * 0.6))
    s += f'<g transform="scale(1,0.68)">{ink.trefoil(0, 0, 27 + p * 2, INK)}</g>'
    for i in range(6):
        q = (t + i / 6) % 1
        x = (rng.random() - 0.5) * 78
        s += circ(x, -q * 26 + 10, 2.4 * (1 - q) + 0.3, "#e6ff3a", sw=1.0, sh=0, hl=0, hatch=False)
    return s


def portal(t):
    s = ell(0, 0, 27, 21, "void", sh=3, sw=2.6) + flat(ell_d(0, 0, 21, 16), INK)
    for arm in range(3):
        pts = []
        for k in range(14):
            a = t * math.tau / 3 * 1 + arm * math.tau / 3 + k * 0.33
            r = 20 * (1 - k / 14)
            pts.append((math.cos(a) * r, math.sin(a) * r * 0.76))
        s += brush(pts, 5.0, "#b04ef0", taper=(1, 0)) + brush(pts, 1.8, "#f0c8ff", taper=(1, 0))
    return s + glow(0, 0, 2.6, "#f0c8ff")


def warp(t):
    """Teleport burst."""
    s = ""
    for i in range(12):
        a = math.tau * i / 12 + 0.2
        r0, r1 = 8 + 40 * t, 8 + 40 * t + 20 * (1 - t)
        s += brush([(math.cos(a) * r0, math.sin(a) * r0 * 0.8), (math.cos(a + 0.25) * r1, math.sin(a + 0.25) * r1 * 0.8)], 6.5 * (1 - t)) + brush([(math.cos(a) * r0, math.sin(a) * r0 * 0.8), (math.cos(a + 0.25) * r1, math.sin(a + 0.25) * r1 * 0.8)], 3.4 * (1 - t), "#b04ef0")
    return s + (star(0, 0, 10 * (1 - t), 24 * (1 - t), 8, 2, "#f0c8ff", 1.6, 0.8) if t < 0.7 else "")


# ---------------------------------------------------------------- still decals (white parts tinted by the game)

def decal_splat(i):
    rng = random.Random(60 + i)
    W = "#c8c8c8"
    n = 12
    pts = [(math.cos(math.tau * k / n) * rng.uniform(8, 19), math.sin(math.tau * k / n) * rng.uniform(5, 13)) for k in range(n)]
    s = flat(smooth_d([(x * 1.12, y * 1.14 + 0.8) for x, y in pts]), INK) + flat(smooth_d(pts), W)
    for _ in range(9):
        a, d = rng.random() * math.tau, rng.uniform(18, 30)
        r = rng.uniform(1, 3)
        x, y = math.cos(a) * d, math.sin(a) * d * 0.7
        s += flat(ell_d(x, y, r + 0.9, r * 0.8 + 0.9), INK) + flat(ell_d(x, y, r, r * 0.8), W)
    return s


def decal_crater(i):
    rng = random.Random(80 + i)
    n = 18
    pts = [(math.cos(math.tau * k / n) * 46 * (rng.uniform(0.85, 1.25) if k % 2 else 0.8), math.sin(math.tau * k / n) * 32 * (rng.uniform(0.85, 1.25) if k % 2 else 0.8)) for k in range(n)]
    s = f'<g opacity="0.72">{flat(smooth_d(pts, True, 0.7), INK)}</g>'
    s += ell(0, 0, 25, 16, ("#5a5042", "#2f2a24", "#171411"), sh=3, sw=1.6) + flat(ell_d(2, 2, 17, 10), INK)
    for k in range(9):
        a = math.tau * k / 9 + rng.uniform(-0.2, 0.2)
        s += brush([(math.cos(a) * 26, math.sin(a) * 17), (math.cos(a + 0.12) * rng.uniform(40, 58), math.sin(a + 0.12) * rng.uniform(27, 40))], 2.6, taper=(1, 0))
    return s


# name: (function, frames, fps, view box, pixels per unit, columns, loop)
SHEETS = {
    "boom": (boom, 15, 22, (-60, -64, 120, 116), 1.9, 5, False),
    "mushroom": (mushroom, 30, 13, (-170, -312, 340, 372), 1.15, 6, False),
    "smoke": (smoke, 10, 18, (-28, -38, 56, 60), 1.9, 5, False),
    "dust": (dust, 9, 20, (-78, -50, 156, 96), 1.6, 3, False),
    "acid_splash": (acid_splash, 11, 20, (-52, -50, 104, 84), 1.9, 4, False),
    "frost": (frost, 11, 20, (-74, -56, 148, 112), 1.6, 4, False),
    "splat": (splat, 8, 22, (-46, -40, 92, 90), 1.7, 4, False),
    "muzzle": (muzzle, 4, 28, (-10, -18, 56, 36), 2.0, 4, False),
    "hit": (hit, 5, 26, (-26, -26, 52, 52), 1.9, 5, False),
    "zap": (zap, 6, 24, (-40, -40, 80, 80), 1.8, 3, False),
    "flame": (flame, 10, 14, (-20, -52, 40, 58), 1.9, 5, True),
    "pool_acid": (pool_acid, 14, 11, (-68, -54, 136, 104), 1.6, 4, True),
    "pool_fire": (pool_fire, 14, 11, (-68, -54, 136, 104), 1.6, 4, True),
    "pool_rad": (pool_rad, 12, 10, (-60, -46, 120, 92), 1.6, 4, True),
    "portal": (portal, 10, 14, (-33, -28, 66, 56), 1.8, 5, True),
    "warp": (warp, 8, 20, (-72, -62, 144, 124), 1.5, 4, False),
    "decal_splat": (decal_splat, 4, 0, (-36, -28, 72, 56), 1.7, 4, False),
    "decal_crater": (decal_crater, 2, 0, (-66, -48, 132, 96), 1.6, 2, False),
}


def build(name):
    fn, n, fps, box, k, cols, loop = SHEETS[name]
    if fps == 0:
        svgs = [fn(i) for i in range(n)]
    else:
        svgs = [fn(i / n if loop else i / (n - 1)) for i in range(n)]
    ims = ink.render_many([(s, box) for s in svgs], k, wobble=0.55, seed=len(name) * 5)
    w, h = ims[0].size
    rows = math.ceil(n / cols)
    sheet = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, name + ".png"), optimize=True)
    return {"cols": cols, "rows": rows, "frames": n, "fps": fps, "box": list(box), "loop": loop}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.endswith(".png") and a != "--sheet"]
    path = os.path.join(OUT, "fx.json")
    meta = json.load(open(path)) if os.path.exists(path) else {}
    for name in args or SHEETS:
        meta[name] = build(name)
        print("built", name, flush=True)
    with open(path, "w") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
