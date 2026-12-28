"""Nuke Silo: a warhead in a root cellar -> armoured launch bunker -> MIRV battery / Tsar Bomb.

Layer order in every state: "base" (back wall, open hatch) < missile (reload) < "front" (front rim and
wall, hides the lower half of the missile while it rises) < lamps, steam, fumes.
"""
import math

from build_towers import layer
from ink import (INK, _id, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, line, mix, poly, poly_d,
                 poly_s, rect, rivets, shape, skull, smooth_d, spots, tones, trefoil, tube)

NUKE = "#f2b90f"
TOXIC = "#a6e01e"
RED = "#ff3a1e"


# ---------------------------------------------------------------- geometry of round things seen from above

def arc(cx, cy, rx, ry, a0, a1, n=20):
    """Points on an ellipse; 0 = right, 90 = front (down), 180 = left, 270 = back."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def wall_d(yt, rt, yb, rb, q=0.46, cx=0, a=0):
    """Front half of a drum wall between two heights. a > 0 cuts off that many degrees at both ends."""
    return poly_d(arc(cx, yb, rb, rb * q, 180 - a, a) + arc(cx, yt, rt, rt * q, a, 180 - a))


def lip_d(y, r, hy, hr, q=0.46, cx=0):
    """Front half of the top face, between the outer edge and the hatch hole."""
    return poly_d(arc(cx, y, r, r * q, 180, 0) + arc(cx, hy, hr, hr * q, 0, 180))


def on_wall(ang, yt, rt, yb, rb, t, q=0.46, cx=0):
    """Point on the drum wall: ang 90 = front centre, t 0 = top edge, 1 = bottom edge."""
    r, y = rt + (rb - rt) * t, yt + (yb - yt) * t
    a = math.radians(ang)
    return cx + r * math.cos(a), y + r * q * math.sin(a)


def stripes(d, box, step=7.0, slant=1.0, mat="nuke", sw=1.4, dirt=0):
    """Warning stripes inside any path; box = (x0, y0, x1, y1) around it."""
    x0, y0, x1, y1 = box
    cid = _id("z")
    k = (y1 - y0) * slant
    out, x = "", x0 - abs(k) - step
    while x < x1 + abs(k):
        out += poly_s([(x, y1), (x + step * 0.5, y1), (x + step * 0.5 + k, y0), (x + k, y0)], INK)
        x += step
    light, col, _ = tones(mat)
    return (f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{2 * sw}" stroke-linejoin="round"/>'
            f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})"><path d="{d}" fill="{col}"/>'
            f'{out}<path d="{d}" fill="none" stroke="{light}" stroke-width="0.9" transform="translate(0.5,0.6)" opacity="0.8"/>'
            + (spots((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, dirt, 0.9, "#5a3a10", 3) if dirt else "") + "</g>")


def fit(spec, k):
    """Scale a finished state around the pad centre, so detail can be drawn at a comfortable size."""
    for l in spec["layers"]:
        l["svg"] = group(l["svg"], scale=k)
        l["pivot"] = [v * k for v in l["pivot"]]
        for key in ("recoil", "bob", "fire_move", "reload", "orbit"):
            if key in l["anim"]:
                v = l["anim"][key]
                l["anim"][key] = [round(a * k, 2) for a in v] if isinstance(v, (tuple, list)) else round(v * k, 2)
    spec["muzzles"] = [[round(a * k, 1) for a in m] for m in spec["muzzles"]]
    return spec


# ---------------------------------------------------------------- props

def wisp(x, y, h, w, f=1, color=TOXIC):
    """Poison fume curling up from (x, y)."""
    p = []
    for i in range(13):
        t = i / 12
        p.append((x + f * w * (0.5 + 0.75 * t) * math.sin(t * 6.6), y - h * t))
    q = [(a - w * 0.16, b) for a, b in p[2:9]]
    return brush(p, w + 2.8, INK) + brush(p, w, color) + brush(q, w * 0.32, "#f0ff9a")


def puffs(circles, mat="paper", lit=2):
    """One inked cloud out of circles; the first `lit` ones get a highlight."""
    light, col, deep = tones(mat)
    s = "".join(f'<circle cx="{x}" cy="{y}" r="{r + 1.6}" fill="{INK}"/>' for x, y, r in circles)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{deep}"/>' for x, y, r in circles)
    s += "".join(f'<circle cx="{x - 0.9}" cy="{y - 1.1}" r="{r - 0.6}" fill="{col}"/>' for x, y, r in circles)
    for x, y, r in circles[:lit]:
        s += line(f"M{x - r * 0.62:.2f},{y - r * 0.1:.2f} A{r * 0.66:.2f},{r * 0.66:.2f} 0 0 1 {x:.2f},{y - r * 0.68:.2f}", max(1.0, r * 0.3), light)
    return s


def fog(x, y, f=1, k=1.0):
    """Heavy green gas spilling out of the hatch and down over the lip."""
    return puffs([(x + 1 * f * k, y - 3.4 * k, 4.8 * k), (x - 5.4 * f * k, y + 1.8 * k, 4.2 * k), (x + 7 * f * k, y - 3.6 * k, 3.2 * k), (x + 1.6 * f * k, y + 3 * k, 3.8 * k),
                  (x - 2.4 * f * k, y + 7.4 * k, 3 * k), (x - 1.6 * f * k, y + 11.4 * k, 1.7 * k)], "toxic")


def lamp(x, y, r=3.4, color=NUKE):
    """(unlit housing, lit dome) of a caged warning lamp standing on y."""
    dome = f"M{x - r},{y} V{y - r * 0.9} C{x - r},{y - r * 2.3} {x + r},{y - r * 2.3} {x + r},{y - r * 0.9} V{y} Z"
    body = shape(dome, mix(color, INK, 0.6), sw=1.4, sh=0.8, hl=0, hatch=False) + rect(x - r - 1.2, y - 0.6, 2 * r + 2.4, 2.8, "iron", sw=1.2, sh=0.7)
    cy = y - r * 0.95
    lit = (f'<circle cx="{x}" cy="{cy}" r="{r * 3:.1f}" fill="{color}" opacity="0.17"/><circle cx="{x}" cy="{cy}" r="{r * 2:.1f}" fill="{color}" opacity="0.28"/>'
           + flat(dome, color) + flat(ell_d(x - r * 0.15, cy, r * 0.5, r * 0.65), "#ffffff") + line(f"M{x},{y} V{y - r * 1.9}", 0.8, opacity=0.75))
    return body, lit


def klaxon(x, y, s=1.0, flip=1):
    """Horn on a bracket, blaring to one side."""
    h = rect(x - 1.6, y - 1, 3.2, 9 * s, "iron", sw=1.2, sh=0.8)
    h += shape(poly_d([(x - 4 * s * flip, y - 2.6 * s), (x + 3 * s * flip, y - 3 * s), (x + 11 * s * flip, y - 9 * s), (x + 11 * s * flip, y + 5 * s),
                       (x + 3 * s * flip, y + 1.4 * s), (x - 4 * s * flip, y + 1.4 * s)]), "crimson", sw=1.4, sh=1.4, hl=0.9, hatch=False)
    return h + ell(x + 11 * s * flip, y - 2 * s, 2.8 * s, 7.2 * s, "crimson", sw=1.4, sh=0.9) + flat(ell_d(x + 11.3 * s * flip, y - 2 * s, 1.5 * s, 5 * s), INK)


def lattice(x, yb, yt, w, mat="iron", n=4):
    """Steel lattice mast (open: the background shows through)."""
    l, r = x - w / 2, x + w / 2
    s, d = "", ""
    step = (yb - yt) / n
    for i in range(n):
        a, b = yb - i * step, yb - (i + 1) * step
        d += f"M{l},{a} L{r},{b} " if i % 2 else f"M{r},{a} L{l},{b} "
        d += f"M{l},{b} H{r} "
    s += line(d, 3.4) + line(d, 1.3, tones(mat)[0])
    for q in (l, r):
        s += rect(q - 1.6, yt, 3.2, yb - yt, mat, sw=1.4, sh=0.8, hl=0.8, hatch=False)
    return s


def chain(x0, y0, x1, y1, r=1.9, mat="steel"):
    n = max(2, round(math.hypot(x1 - x0, y1 - y0) / (r * 2.1)))
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    s = ""
    for i in range(n):
        t = (i + 0.5) / n
        d = ell_d(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r * 1.35, r * (0.95 if i % 2 else 0.4), a)
        s += line(d, 3.0) + line(d, 1.2, tones(mat)[0 if i % 2 else 1])
    return s


def warhead(cx, yb, yn, ys, w, bw, body, head, neck=None, tip="crimson", sh=3.0):
    """Standing missile: body of width bw from yb up to the neck, a fat head of width w, nose at yn."""
    neck = neck if neck is not None else ys + w * 0.42
    s = rect(cx - bw / 2, neck - 2, bw, yb - neck + 2, body, sh=sh * 0.85, hl=1.6)
    d = (f"M{cx - bw / 2:.2f},{neck:.2f} C{cx - w / 2:.2f},{neck - 1.5:.2f} {cx - w / 2:.2f},{ys + 4:.2f} {cx - w / 2:.2f},{ys:.2f} "
         f"C{cx - w / 2:.2f},{ys - (ys - yn) * 0.55:.2f} {cx - w * 0.2:.2f},{yn + (ys - yn) * 0.12:.2f} {cx:.2f},{yn:.2f} "
         f"C{cx + w * 0.2:.2f},{yn + (ys - yn) * 0.12:.2f} {cx + w / 2:.2f},{ys - (ys - yn) * 0.55:.2f} {cx + w / 2:.2f},{ys:.2f} "
         f"C{cx + w / 2:.2f},{ys + 4:.2f} {cx + w / 2:.2f},{neck - 1.5:.2f} {cx + bw / 2:.2f},{neck:.2f} Z")
    s += shape(d, head, sh=sh, hl=1.8)
    if tip:
        s += poly([(cx - 2.6, yn + 3), (cx - 1.1, yn - 4), (cx + 1.1, yn - 4), (cx + 2.6, yn + 3)], tip, sw=1.4, sh=0.8, hatch=False)
    return s


def door(pts, plank=False, mat="iron", edge=True, level=1):
    """Hatch leaf standing open. pts: hinge front, hinge back, top back, top front."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    s = poly([(x0 + 1.6, y0 + 2.4), (x1 + 1.6, y1 + 2.4), (x2 + 1.6, y2 + 2.4), (x3 + 1.6, y3 + 2.4)], "obsidian", sh=0, hl=0) if not plank else ""
    s += poly(pts, mat, sh=2.2, hl=1.5)

    def at(u, v):  # u along the hinge, v up the leaf
        ax, ay, bx, by = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, x3 + (x2 - x3) * u, y3 + (y2 - y3) * u
        return ax + (bx - ax) * v, ay + (by - ay) * v
    if plank:
        for u in (0.34, 0.67):
            (a, b), (c, e) = at(u, 0.02), at(u, 0.98)
            s += line(f"M{a:.1f},{b:.1f} L{c:.1f},{e:.1f}", 1.1)
        for v in (0.22, 0.78):
            (a, b), (c, e) = at(-0.02, v), at(1.02, v)
            s += line(f"M{a:.1f},{b:.1f} L{c:.1f},{e:.1f}", 3.8) + line(f"M{a:.1f},{b:.1f} L{c:.1f},{e:.1f}", 1.7, tones("iron")[1])
    elif edge:
        q = [at(0, 0.72), at(1, 0.72), at(1, 1), at(0, 1)]
        xs, ys = [p[0] for p in q], [p[1] for p in q]
        s += stripes(poly_d(q), (min(xs), min(ys), max(xs), max(ys)), 6.4, 0.6)
        s += rivets([at(0.16, 0.12), at(0.84, 0.12), at(0.16, 0.58), at(0.84, 0.58)], 1.1)
    return s, at


# ---------------------------------------------------------------- level 1 to 3

def silo1():
    hy, hr = -11, 16.5
    base = ell(0, 9, 28, 13, "fur", sh=2)
    # lantern pole behind the well
    base += tube("M19,2 L22,-34 L16,-37", 2.4, "wood", sw=1.3)
    base += ell(0, -10, 23, 10.6, "wood", sh=1.5) + flat(ell_d(0, hy, hr, hr * 0.46), INK)
    base += line(poly_d(arc(0, hy, hr - 1, hr * 0.46 - 1, 195, 345))[:-2], 1.6, TOXIC, opacity=0.9)
    dl, at = door([(-15, -5), (-13, -17), (-27, -31), (-32, -17)], plank=True, mat="wood")
    dl += "".join(circ(*at(0.5, 0.5), 5.2, "nuke", sw=1, sh=0.8, hatch=False) for _ in (0,)) + trefoil(*at(0.5, 0.5), 3.9)
    dr, _ = door([(15, -5), (13, -17), (27, -24), (31, -11)], plank=True, mat="wood")
    m = warhead(0, -2, -38, -24, 19, 15, "rust", "nuke", neck=-16, tip="iron", sh=2.4)
    m += trefoil(-0.6, -24.5, 6.4) + line("M-7,-10 H7.4", 1.4) + rivets([(-5, -13), (0, -13), (5, -13)], 0.9)
    m += poly([(2, -34), (8, -31.4), (7, -27), (1.6, -30)], "iron", sw=0.9, sh=0.6, hatch=False)
    f = shape(lip_d(-10, 23, hy, hr), "wood", sh=1.0, hl=1.0, hatch=False)
    f += shape(wall_d(-10, 23, 9, 26), "wood", sh=2.6, hl=1.2)
    for a in (150, 128, 108, 88, 68, 48, 28):
        (x0, y0), (x1, y1) = on_wall(a, -10, 23, 9, 26, 0.04), on_wall(a, -10, 23, 9, 26, 1)
        f += line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 1.2)
    f += shape(wall_d(-4.4, 23.8, -0.8, 24.4), "iron", sw=1.1, sh=0.9, hl=0.8, hatch=False)
    f += rivets([on_wall(a, -4.4, 23.8, -0.8, 24.4, 0.5) for a in (140, 105, 70, 40)], 1.0)
    for x, y, r in ((-20, 13, -12), (20, 13.5, 10), (-8, 18.5, -4), (9, 18.5, 6), (-1, 12.5, 2)):
        f += ell(x, y, 8.6, 5, "sand", rot=r, sh=1.6, hl=1) + line(f"M{x - 5},{y - 0.6} q4,1.8 8,0.6", 0.8)
    f += skull(-14, 20, 3.6)
    un, lit = lamp(14.5, -29, 2.8)
    lam = group(line("M14.5,-35 V-37", 1.4) + un, 0, 0)
    return {"layers": [layer("base", base, 0), layer("door_l", dl, 1, (-14, -9), fire_move=(-3, 1)),
                       layer("door_r", dr, 1.1, (14, -9), fire_move=(3, 1)),
                       layer("fume_b", wisp(-12, -14, 22, 3, -1), 1.5, (-9, -14), bob=2.2, bob_speed=1.7, glow=0.45, glow_speed=1.3),
                       layer("missile", m, 2, (0, -10), reload=(0, 23)), layer("front", f, 3),
                       layer("lantern", lam, 4, (16, -37), sway=0.10, sway_speed=2.1), layer("light", lit, 5, (16, -37), sway=0.10, sway_speed=2.1, glow=0.3, glow_speed=3.2),
                       layer("fog", fog(12, -3, 1, 0.8), 6, (12, 0), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9)],
            "muzzles": [[0, -40]]}


def drum(y0, r0, y1, r1, mat, sh=1.5, hl=1.4):
    """Drum wall: flat colour stays visible, the black shadow sits on the right end like a brush stroke."""
    s = shape(wall_d(y0, r0, y1, r1), mat, sh=sh, hl=hl, hatch=False)
    deep = poly_d(arc(0, y1, r1, r1 * 0.46, 58, 0, 8) + arc(0, y0, r0, r0 * 0.46, 0, 50, 8))
    dark = poly_d(arc(0, y1, r1, r1 * 0.46, 34, 0, 8) + arc(0, y0, r0, r0 * 0.46, 0, 26, 8))
    h = y1 - y0
    if h > 8:
        s += flat(deep, tones(mat)[2]) + flat(deep, "url(#hatch45)", 0.9)
    return s + flat(dark, INK)


def bunker(level, hy, hr):
    """Round launch bunker. Returns (back svg, front svg)."""
    y0, r0, y1, r1, mat, slab, s0 = {
        2: (-11, 25, 8, 27.5, "iron", "concrete", (9, 31, 13, 32)),
        3: (-14, 27, 8, 30, "gunmetal", "stone", (9, 34, 13, 35.5)),
        4: (-13, 31, 8, 33, "gunmetal", "stone", (9, 35, 13, 36)),
        5: (-13, 32, 8, 33, "gunmetal", "bone", (9, 35, 13, 36))}[level]
    trim = "iron" if level == 2 else "gold"
    back = ell(0, s0[0], s0[1], s0[1] * 0.46, slab, sh=1)
    back += ell(0, y0, r0, r0 * 0.46, trim, sh=0.8, hl=1.6, hatch=False)
    back += flat(ell_d(0, hy, hr, hr * 0.46), INK)
    back += glow_line(poly_d(arc(0, hy, hr - 1.4, hr * 0.46 - 1.2, 190, 350))[:-2], NUKE if level > 2 else TOXIC, 1.4)
    f = drum(s0[0], s0[1], s0[2], s0[3], slab, sh=0.8, hl=1.4)
    f += drum(y0, r0, y1, r1, mat)

    def plate(a0, a1, top, bot, m, grow=1.2):
        q = shape(poly_d(arc(0, y0 + top, r0 + grow, (r0 + grow) * 0.46, a0, a1, 6) + arc(0, y1 + bot, r1 + grow, (r1 + grow) * 0.46, a1, a0, 6)), m, sw=1.4, sh=1.2, hl=1.1, hatch=False)
        return q + rivets([on_wall((a0 + a1) / 2 + k, y0, r0 + grow, y1, r1 + grow, t) for k in (-4, 4) for t in (0.52, 0.86)], 0.9)
    if level == 2:
        f += plate(150, 124, 7, -1, "rust") + plate(60, 34, 9, -2, "rust")
        x, y = on_wall(120, y0, r0, y1, r1, 0.7)
        f += line(f"M{x},{y} l3,-3 l1,4 l4,-2", 0.9)
    else:
        for a0, a1 in ((164, 144), (134, 118), (62, 46), (36, 16)):
            f += plate(a0, a1, 5, 2.4 if abs(a0 - 90) > 50 and abs(a1 - 90) > 50 else 0, "iron", 1.8)
    f += shape(lip_d(y0, r0, hy, hr), trim, sh=0, hl=1.0, hatch=False)
    f += stripes(wall_d(y0 + 0.8, r0 + 0.8, y0 + 6.4, r0 + 1.2), (-r0, y0, r0, y0 + 6.4 + r0 * 0.46), 7.4, 0.42)
    return back, f


def sign(x, y, r):
    return circ(x, y, r * 1.36, "nuke", sw=1.6, sh=1.0, hl=1, hatch=False) + trefoil(x, y, r)


def emblem(cx, cy, s, color=NUKE):
    """Bone skull with burning eyes: the seal of the silo from level 3 on."""
    k = s / 6.9
    return (group(skull(0, 0, 6.9), cx, cy, k) + eye(cx - 2.5 * k, cy - 0.3 * k, 1.35 * k, color, 0.3) + eye(cx + 2.5 * k, cy - 0.3 * k, 1.35 * k, color, -0.3))


def pipe(x, y0, y1, side):
    """Steam stack standing on the slab with a bent, open mouth."""
    s = tube(f"M{x},{y0} V{y1 + 4} Q{x},{y1} {x + 4 * side},{y1}", 5, "rust", sw=1.5)
    s += rect(x - 3.8, y0 - 5, 7.6, 3, "iron", sw=1.1, sh=0.7) + ell(x + 5 * side, y1, 1.8, 3.6, "iron", sw=1.2, sh=0.4) + flat(ell_d(x + 5.2 * side, y1, 0.9, 2.2), INK)
    return s


def silo2():
    hy, hr = -12, 17.5
    back, front = bunker(2, hy, hr)
    dl, at = door([(-15.5, -5), (-13, -19), (-29, -37), (-35, -20)])
    dr, _ = door([(15.5, -5), (13, -19), (28, -33), (34, -15)])
    m = warhead(0, -2, -45, -29, 23, 17, "steel", "nuke", neck=-19, sh=2.8)
    m += rect(-8.5, -14, 17, 4, INK, sw=0, sh=0, hl=0) + rect(-8.5, -13, 17, 2, "crimson", sw=0, sh=0, hl=0) + trefoil(-0.8, -30, 7.6)
    front += sign(0, 10, 5.4) + pipe(-27, 16, -1, -1)
    front += group(klaxon(25, 6, 0.95), 0, 0)
    l1, g1 = lamp(-20.5, -5.5, 3.0)
    l2, g2 = lamp(20.5, -5.5, 3.0)
    front += l1 + l2
    return {"layers": [layer("base", back, 0), layer("door_l", dl, 1, (-14, -10), fire_move=(-4, 1)), layer("door_r", dr, 1.1, (14, -10), fire_move=(4, 1)),
                       layer("fume_b", wisp(-13.5, -15, 30, 3.4, -1), 1.5, (-9, -15), bob=2.2, bob_speed=1.7, glow=0.45, glow_speed=1.3),
                       layer("missile", m, 2, (0, -10), reload=(0, 26)), layer("front", front, 3),
                       layer("lamp_l", g1, 4, (-20.5, -8), glow=0.15, glow_speed=3.4), layer("lamp_r", g2, 4, (20.5, -8), glow=0.15, glow_speed=4.6),
                       layer("steam", puffs([(-35, -5, 3), (-38, -9.5, 4), (-34, -13, 2.6)]), 5, (-33, -3), bob=1.8, bob_speed=2.6, pulse=0.1, pulse_speed=2.6, fire_scale=1.4),
                       layer("fog", fog(-14, -3, -1, 0.8), 3.5, (-14, 0), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9)],
            "muzzles": [[0, -49]]}


def silo3():
    hy, hr = -15, 19
    back, front = bunker(3, hy, hr)
    mast = lattice(-25, -8, -54, 9, "iron", 5) + rect(-32, -57, 14, 4.4, "gold", sh=1.0)
    mast += tube("M-20,-44 Q-13,-46 -11,-36", 2.2, "rust", sw=1.2)
    un, g0 = lamp(-25, -57, 3.4, RED)
    mast += un
    dl, _ = door([(-17, -7), (-14, -22), (-30, -37), (-38, -20)], mat="gunmetal")
    dr, _ = door([(17, -7), (14, -22), (31, -40), (39, -23)], mat="gunmetal")
    m = warhead(0, -4, -54, -36, 28, 20, "steel", "nuke", neck=-25, tip="blood", sh=3.2)
    m += stripes(poly_d([(-13.6, -33), (13.6, -33), (12.4, -27), (-12.4, -27)]), (-14, -33, 14, -27), 6.8, 0.7, sw=1.0)
    m += trefoil(-1, -40, 7.2) + rect(-7.6, -21, 13.4, 9, INK, r=1, sw=0, sh=0, hl=0) + "".join(glow_line(f"M{x},-18.6 V-14.4", NUKE, 1.9) for x in (-5, -1, 3))
    front += emblem(0, 9.5, 9.4)
    front += pipe(-30, 17, -1, -1) + klaxon(27, 6, 1.05)
    l1, g1 = lamp(-22.5, -8, 3.2)
    l2, g2 = lamp(22.5, -8, 3.2)
    front += l1 + l2
    return {"layers": [layer("base", back, 0), layer("mast", mast, 0.5), layer("beacon", g0, 0.6, (-25, -59), glow=0.1, glow_speed=5),
                       layer("door_l", dl, 1, (-15, -12), fire_move=(-4, 1)), layer("door_r", dr, 1.1, (15, -12), fire_move=(4, 1)),
                       layer("fume_b", wisp(16.5, -18, 34, 3.6, 1), 1.5, (14, -18), bob=2.2, bob_speed=1.7, glow=0.45, glow_speed=1.3),
                       layer("missile", m, 2, (0, -12), reload=(0, 29)), layer("front", front, 3),
                       layer("fog", fog(13.5, -4.5, 1, 0.95), 3.5, (13, -2), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9),
                       layer("lamp_l", g1, 4, (-22.5, -10), glow=0.15, glow_speed=3.4), layer("lamp_r", g2, 4, (22.5, -10), glow=0.15, glow_speed=4.6),
                       layer("steam", puffs([(-38, -6, 3.4), (-41, -11, 4.4), (-36.5, -15, 3)], "grey"), 5, (-36, -4), bob=1.8, bob_speed=2.6, pulse=0.1, pulse_speed=2.6, fire_scale=1.4)],
            "muzzles": [[0, -58]]}


# ---------------------------------------------------------------- MIRV

def cell(cx, y, r, yb, lid=1):
    """One launch tube: (back with raised lid, front wall)."""
    q = 0.46
    b = ell(cx + 2.2 * lid, y - 11.5, r + 1.6, r + 0.6, "gunmetal", sh=1.8, hl=1.2, hatch=False)
    ring = ell_d(cx + 2.2 * lid, y - 11.5, r - 0.6, r - 1.4)
    b += stripes(ring, (cx - r, y - 23, cx + r + 4, y), 6.6, 0.55, sw=0.8) + flat(ell_d(cx + 2.2 * lid, y - 11.5, r - 3.6, r - 4.2), INK)
    b += ell(cx, y, r, r * q, "iron", sh=0, hl=1.2) + flat(ell_d(cx, y, r - 2.4, (r - 2.4) * q), INK)
    b += glow_line(poly_d(arc(cx, y, r - 3, (r - 3) * q, 190, 350))[:-2], NUKE, 1.2)
    f = shape(wall_d(y, r, yb, r + 0.6, q, cx), "gunmetal", sh=1.8, hl=1.2, hatch=False)
    f += flat(poly_d(arc(cx, yb, r + 0.6, (r + 0.6) * q, 50, 0, 8) + arc(cx, y, r, r * q, 0, 42, 8)), INK)
    f += stripes(wall_d(y + 5, r + 0.4, y + 9.4, r + 0.5, q, cx), (cx - r, y + 5, cx + r, y + 9.4 + r * q), 6.2, 0.4, sw=1.0)
    f += shape(poly_d(arc(cx, y + 2.6, r + 1, (r + 1) * q, 180, 0) + arc(cx, y, r - 2.4, (r - 2.4) * q, 0, 180)), "gold", sw=1.4, sh=0.7, hl=0.9, hatch=False)
    return b, f


def slim(cx, y, r, yn, w):
    """Slim MIRV missile standing in the tube (cx, y, r)."""
    h = y - yn
    ys = yn + h * 0.42
    m = warhead(cx, y + r * 0.46 - 1, yn, ys, w, w * 0.78, "steel", "nuke", neck=ys + w * 0.45, tip="crimson", sh=1.8)
    m += rect(cx - w * 0.52, ys - 0.8, w * 1.04, 2.8, INK, sw=0, sh=0, hl=0) + rect(cx - w * 0.5, ys + 0.1, w * 0.86, 1.2, "#ff3a1e", sw=0, sh=0, hl=0)
    m += trefoil(cx - 0.4, ys - w * 0.52, w * 0.32)
    return m + glow_line(f"M{cx - 1},{ys + w * 0.8:.1f} V{y - 1}", NUKE, 1.7)


def crown(y, k=1.0):
    """Warlord crown with a radiation jewel; y is its lower edge."""
    s = poly([(-13, y), (-17, y - 13), (-8.5, y - 6.5), (-5, y - 17), (0, y - 8), (5, y - 17), (8.5, y - 6.5), (17, y - 13), (13, y), (0, y + 2.4)], "gold", sh=1.8)
    s += "".join(circ(x, y - b, 1.7, "crimson", sw=1, sh=0.4, hatch=False) for x, b in ((-17, 13.6), (-5, 17.6), (5, 17.6), (17, 13.6)))
    s += line(f"M-13,{y - 2.4} Q0,{y + 0.4} 13,{y - 2.4}", 1.0) + sign(0, y - 3.6, 3.6)
    return group(s, scale=k, about=(0, y))


def aura(rx, ry, cy=5, color=NUKE):
    s = line(ell_d(0, cy, rx, ry), 4.6, color, opacity=0.25) + line(ell_d(0, cy, rx, ry), 1.6, color)
    for a in range(0, 360, 30):  # dose marks
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += line(f"M{rx * c:.1f},{cy + ry * n:.1f} L{(rx + 4) * c:.1f},{cy + (ry + 2.4) * n:.1f}", 1.7, color)
    return s


def electrons(y):
    """Three glowing particles circling the base; at rest they sit together as a jewel on the front rim."""
    e = circ(0, y, 3.9, INK, sw=0.6, sh=0, hl=0) + glow(0, y, 3.2, NUKE, halo=2.0)
    return [layer(f"electron{i}", e, 25, (0, y), orbit=(45, 20), orbit_speed=1.9, orbit_phase=i * 2.0944) for i in range(3)]


def mirv(prime):
    r0 = 34 if not prime else 35
    back = ell(0, 9, 36, 16.5, "bone" if prime else "stone", sh=1) + ell(0, 1, r0, r0 * 0.46, "gold" if prime else "iron", sh=1, hl=1.6, hatch=False)
    front = drum(9, 35.4, 13, 36, "bone" if prime else "stone", sh=0.8) + drum(1, r0, 9, r0 + 0.6, "gunmetal")
    if not prime:
        cells = [(0, -22, 11.5, -2, -58, 15, 1), (-20, -9, 11, 6, -42, 14, -1), (20, -9, 11, 6, -44, 14, 1)]
    else:
        cells = [(0, -30, 11, -8, -66, 15, 1), (-22.5, -19, 10.5, 0, -54, 14, -1), (22.5, -19, 10.5, 0, -53, 14, 1),
                 (-11.5, -5, 10, 7, -36, 13, -1), (11.5, -5, 10, 7, -38, 13, 1)]
    layers = []
    for i, (cx, y, r, yb, yn, w, lid) in enumerate(cells):
        b, f = cell(cx, y, r, yb, lid)
        rank = 0 if i == 0 else 1 if (i < 3 or not prime) else 2
        layers.append(layer(f"lid{i}", b, 1 + rank * 3, (cx, y), fire_move=(0, -2.5)))
        layers.append(layer(f"missile{i}", slim(cx, y, r, yn, w), 2 + rank * 3, (cx, y), reload=(0, min(34, 21 - y - r * 0.46))))
        layers.append(layer(f"tube{i}", f, 3 + rank * 3, (cx, y)))
    if not prime:
        front += poly([(-8, -4), (8, -4), (10, 14), (0, 19), (-10, 14)], "iron", sh=1.6)
        front += emblem(0, 8, 9.8)
        front += pipe(-31, 17, 5, -1) + klaxon(28, 12, 1.0)
        layers.append(layer("steam", puffs([(-38, 0, 3), (-41, -4.5, 4), (-37, -8, 2.6)], "grey"), 15, (-36, 2), bob=1.8, bob_speed=2.6, pulse=0.1, pulse_speed=2.6, fire_scale=1.4))
        lx, ly = 15.5, 15
        layers.append(layer("fog", fog(30.5, -8, 1, 0.85), 14, (30, -4), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9))
        top = [layer("fume", wisp(9, -21, 26, 3.4, 1), 1.2, (9, -21), bob=2.2, bob_speed=1.7, glow=0.45, glow_speed=1.3)]
    else:
        for f in (-1, 1):  # horned skull between the front tubes
            front += shape(smooth_d([(5 * f, 13), (13 * f, 13.5), (19 * f, 6), (20 * f, 13), (15 * f, 19.5), (6 * f, 19)]), "bone", sw=1.6, sh=1.2, hl=1)
        front += emblem(0, 16, 9.4)
        lx, ly = 31.5, 9.5
        top = [layer("crown", crown(-77, 0.95), 30, (0, -84), bob=1.8, bob_speed=2.2),
               layer("aura", aura(43, 20, 7), -2, (0, 7), glow=0.35, glow_speed=2.6),
               layer("fog", fog(-31, -11, -1, 0.85), 14, (-31, -8), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9)]
        top += electrons(2.5)
    for i, f in enumerate((-1, 1)):
        un, lit = lamp(lx * f, ly, 3.0, RED if prime else NUKE)
        front += un
        top.append(layer(f"lamp{i}", lit, 21, (lx * f, ly), glow=0.15, glow_speed=3.4 + i * 1.3))
    return {"layers": [layer("base", back, 0)] + layers + [layer("front", front, 13)] + top, "muzzles": [[c[0], c[4] - 4] for c in cells]}


# ---------------------------------------------------------------- Tsar Bomb

def tsar(w, yb, yn, ys, prime):
    """The bomb. Shark nose art first, a bolted-on skull mask as the final form."""
    h = w / 2
    m = warhead(0, yb, yn, ys, w, w * 0.86, "steel" if not prime else "gunmetal", "steel" if not prime else "gunmetal", neck=yb - 6, tip="crimson", sh=4.2)
    cap = yn + (ys - yn) * 0.42      # yellow detonator cap
    hw = h * 0.80
    d = (f"M{-hw},{cap} C{-hw * 0.72},{yn + (cap - yn) * 0.38} {-w * 0.17},{yn + 1.6} 0,{yn} C{w * 0.17},{yn + 1.6} {hw * 0.72},{yn + (cap - yn) * 0.38} {hw},{cap} "
         f"Q0,{cap + 7} {-hw},{cap} Z")
    m += shape(d, "nuke", sw=1.4, sh=1.3, hl=1.6, hatch=False) + trefoil(-0.8, cap - 3.6, w * 0.18)
    m += poly([(-3.4, yn + 4), (-1.6, yn - 4), (1.6, yn - 4), (3.4, yn + 4)], "crimson", sw=1.5, sh=0.9, hatch=False)
    if not prime:
        y = ys + 6
        for f in (-1, 1):
            m += eye(8.4 * f, y - 5.5, 3.3, NUKE, 0.42 * f) + brush([(2.6 * f, y - 5.6), (9 * f, y - 10.6), (15.6 * f, y - 12.6)], 3.4)
        # snarl: the lip is pulled up in the middle, the corners hang
        def top(t): return y + 0.6 + 8.4 * t * t
        def bot(t): return y + 17.6 + 1.6 * t * t
        ts = [i / 6 - 1 for i in range(13)]
        k = h - 1.0
        m += flat(poly_d([(t * h, top(t) - 2.6) for t in ts] + [(t * h, bot(t) + 2.4) for t in ts[::-1]]), INK)
        m += flat(poly_d([(t * k, top(t) - 1) for t in ts] + [(t * k, bot(t) + 0.9) for t in ts[::-1]]), "#a8161c")
        m += flat(poly_d([(t * k * 0.92, top(t) + 1.6) for t in ts] + [(t * k * 0.92, bot(t) - 1.6) for t in ts[::-1]]), INK)
        n = 7
        for i in range(n):
            t0, t1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            c = (t0 + t1) / 2
            for edge, tip in ((top, 9.4 - 4.4 * abs(c)), (bot, 3.4 * abs(c) - 7.4)):
                m += poly([(t0 * k * 0.97, edge(t0)), (t1 * k * 0.97, edge(t1)), (c * k * 0.97, edge(c) + tip)], "bone", sw=0.8, sh=0.5, hl=0.6, hatch=False)
    else:
        y = ys + 5
        k = h / 21
        mask = [(-17, -8), (-10, -14), (0, -11.5), (10, -14), (17, -8), (18.6, 3), (15, 10), (11.5, 12), (11, 22), (4, 25), (-4, 25), (-11, 22), (-11.5, 12), (-15, 10), (-18.6, 3)]
        m += blob([(a * k, y + b * k) for a, b in mask], "bone", tension=0.6, sh=3.2, hl=1.8)
        for f in (-1, 1):
            sock = [(3.2 * f, 2.6), (6 * f, -3.4), (14.6 * f, -6), (15.6 * f, 2), (11 * f, 7), (5 * f, 6.4)]
            m += flat(smooth_d([(a * k, y + b * k) for a, b in sock]), INK) + glow(9.6 * f * k, y + 0.8 * k, 2.9, NUKE, halo=2.0)
            m += brush([(1.6 * f * k, y - 1.4 * k), (8 * f * k, y - 8.4 * k), (17.5 * f * k, y - 10.6 * k)], 3.4)
            m += rivets([(16 * f * k, y + 6.4 * k), (13.6 * f * k, y - 9 * k)], 1.3, "iron")
        m += poly_s([(0, y + 5 * k), (-3 * k, y + 11.4 * k), (-0.6 * k, y + 10.4 * k), (0.6 * k, y + 10.4 * k), (3 * k, y + 11.4 * k)], INK)
        m += flat(smooth_d([(-10.6 * k, y + 14 * k), (0, y + 15.6 * k), (10.6 * k, y + 14 * k), (9.4 * k, y + 21 * k), (0, y + 23.4 * k), (-9.4 * k, y + 21 * k)]), INK)
        for i in range(-3, 4):
            m += rect(i * 2.8 * k - 1.2 * k, y + (14.6 - 0.12 * i * i) * k, 2.4 * k, 4 * k, "bone", r=0.7, sw=0.5, sh=0.3, hl=0.5, hatch=False)
            m += rect(i * 2.8 * k - 1.2 * k, y + (19.2 - 0.18 * i * i) * k, 2.4 * k, 3.6 * k, "bone", r=0.7, sw=0.5, sh=0.3, hl=0.5, hatch=False)
        m += line(f"M{5 * k},{y - 13 * k} l{2 * k},{4 * k} l{-3 * k},{2 * k} l{2 * k},{3 * k}", 1.1)
    return m


def crane(x, yb, yt, reach, mat, trim):
    """Gallows crane: lattice mast behind the hatch and a jib over the bomb."""
    s = lattice(x, yb, yt, 9, mat, 6)
    s += line(f"M{x + 4},{yt + 15} L{x + 20},{yt + 2}", 5) + line(f"M{x + 4},{yt + 15} L{x + 20},{yt + 2}", 2, tones(mat)[1])
    d = ""
    n = 6
    for i in range(n):
        a, b = x + (reach - x) * i / n, x + (reach - x) * (i + 1) / n
        d += f"M{a:.1f},{yt + (0 if i % 2 else 6)} L{b:.1f},{yt + (6 if i % 2 else 0)} "
    s += line(d, 3.2) + line(d, 1.2, tones(mat)[0])
    s += rect(x - 9, yt - 2.4, reach - x + 9, 3.6, mat, sw=1.5, sh=1, hatch=False) + rect(x - 3, yt + 5, reach - x + 1, 2.8, mat, sw=1.4, sh=0.8, hatch=False)
    s += rect(x - 14, yt - 3, 9, 12, trim, sh=1.8)          # counterweight
    return s


def tsar_bomb(prime):
    hy, hr = -13, 24
    back, front = bunker(5 if prime else 4, hy, hr)
    if not prime:
        w, yn, ys, jib, reach = 38, -60, -34, -73, 27
    else:
        w, yn, ys, jib, reach = 44, -72, -40, -96, 12
    bomb = tsar(w, -3, yn, ys, prime)
    mast = crane(-31, -6, jib, reach, "iron", "rust" if not prime else "gold")
    un, beacon = lamp(-31, jib - 2.6, 3.4, RED)
    mast += un
    front += pipe(-31, 18, 1, -1) + klaxon(28.5, 6, 1.05)
    front += emblem(0, 12.5, 9)
    layers = [layer("base", back, 0), layer("mast", mast, 0.5), layer("beacon", beacon, 0.6, (-31, jib - 5), glow=0.1, glow_speed=5),
              layer("bomb", bomb, 2, (0, -10), reload=(0, 27)), layer("front", front, 3),
              layer("fog_l", fog(-19, -5, -1, 0.95), 3.5, (-19, 0), pulse=0.1, pulse_speed=1.9, bob=0.8, bob_speed=1.9),
              layer("steam", puffs([(-39, -4, 3.4), (-42, -9, 4.4), (-37.5, -13, 3)], "grey"), 5, (-37, -2), bob=1.8, bob_speed=2.6, pulse=0.1, pulse_speed=2.6, fire_scale=1.4)]
    for i, f in enumerate((-1, 1)):
        un, lit = lamp(26.5 * f, -5.5, 3.2)
        layers[4]["svg"] += un
        layers.append(layer(f"lamp{i}", lit, 4, (26.5 * f, -8), glow=0.15, glow_speed=3.4 + i * 1.3))
    if not prime:
        hook = chain(24, jib + 6, 24, -42) + circ(24, -41, 2.2, "iron", sw=1.2, sh=0.6, hatch=False)
        hook += tube("M24,-40 V-35 Q24,-29 29,-30 Q33,-31 32,-35", 2.6, "gold", sw=1.4)
        layers.append(layer("hook", hook, 0.8, (24, jib + 6), sway=0.09, sway_speed=1.6))
        layers.append(layer("fume", wisp(23, -16, 24, 3.4, 1), 0.7, (22, -16), bob=2.2, bob_speed=1.7, glow=0.45, glow_speed=1.3))
    else:
        layers.append(layer("crown", chain(0, jib + 7, 0, -90) + crown(-76, 0.95), 6, (0, jib + 6), sway=0.07, sway_speed=1.7))
        layers.append(layer("aura", aura(44, 20, 7), -2, (0, 7), glow=0.35, glow_speed=2.6))
        layers += electrons(1.5)
        for i, f in enumerate((-1, 1)):      # rib claws that hold the bomb down
            claw = ""
            for dy, ln in ((0, 1.0), (15, 0.86)):
                p = [(33 * f, 0 - dy), (41 * f * ln, -12 - dy), (38 * f * ln, -25 - dy), (24 * f * ln, -31 - dy), (33 * f * ln, -22 - dy), (34.5 * f * ln, -12 - dy), (27 * f, 0 - dy)]
                claw += blob(p, "bone", tension=0.8, sh=1.6, hl=1.4)
            layers.append(layer(f"claw{i}", claw, 2.5, (30 * f, 0), sway=0.03, sway_speed=1.9, sway_phase=i * 3.14, fire_move=(5 * f, 0)))
    return {"layers": layers, "muzzles": [[0, yn - 4]]}


STATES = {"1": lambda: fit(silo1(), 0.86), "2": lambda: fit(silo2(), 0.86), "3": lambda: fit(silo3(), 0.86),
          "4a": lambda: fit(mirv(False), 0.90), "5a": lambda: fit(mirv(True), 0.90),
          "4b": lambda: fit(tsar_bomb(False), 0.87), "5b": lambda: fit(tsar_bomb(True), 0.87)}
