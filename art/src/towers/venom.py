"""Acid Vat: leaking poison barrel -> riveted vat -> bone-clawed glass tank ->
4a/5a Plague Vat (a hunched plague doctor whose belly is a cluster of infected tanks)
4b/5b Acid Geyser (a bursting boiler with a fanged lamprey pipe and a crown of erupting acid).

Every state is base (static) + pool bubbles + an aiming "turret" that spits. Acid is drawn as solid slime
with an ink outline; only small things (bubbles, eyes, vials) use the glow helpers.
"""
import math

import ink
from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, hazard, limb, line, mix, poly, poly_d, poly_s, rect,
                 rivets, shape, skull, smooth_d, spots, tones, tube)

ACID = "#a6e01e"
PALE = "#e9ff8c"
DEEP = "#4d7a08"
MURK = "#1f3006"                                   # acid seen in the dark
GLASS = ("#d5ee9a", "#628a20", "#2b420c")          # dirty glass with acid behind it
VERD = ("#9fc0a0", "#55705c", "#25332b")           # corroded copper
BOIL = ("#d8b4c8", "#7d4a72", "#331a35")           # infected flesh


# ---------------------------------------------------------------- helpers

def arc(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def drum(cx, y0, y1, r0, r1, ry0, ry1, mat, bulge=0.0, **kw):
    """Standing barrel or tank seen from slightly above; the top ellipse is drawn separately."""
    side = [(r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t), y0 + (y1 - y0) * t) for t in (0.17, 0.33, 0.5, 0.67, 0.83)]
    pts = arc(cx, y0, r0, ry0, 180, 360) + [(cx + r, y) for r, y in side] + arc(cx, y1, r1, ry1, 0, 180) + [(cx - r, y) for r, y in side[::-1]]
    return shape(poly_d(pts), mat, **kw)


def band(cx, y, rx, ry, h, mat, a0=180, a1=0, **kw):
    """Hoop around the front of a drum."""
    top = arc(cx, y, rx, ry, a0, a1, 22)
    kw = {"sw": 1.3, "sh": 0.9, "hl": 0.7, "hatch": False, **kw}
    return shape(poly_d(top + [(x, yy + h) for x, yy in top[::-1]]), mat, **kw)


def clip(d, inner):
    cid = ink._id("v")
    return f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>'


def bubble(x, y, r, pop=False):
    s = f'<circle cx="{x}" cy="{y}" r="{r * 1.9:.2f}" fill="{ACID}" opacity="0.2"/>' if pop else ""
    s += f'<circle cx="{x}" cy="{y}" r="{r + 0.9:.2f}" fill="{INK}"/><circle cx="{x}" cy="{y}" r="{r:.2f}" fill="{ACID}"/>'
    s += f'<path d="M{x - r * .6:.2f},{y + r * .1:.2f} A{r * .62:.2f},{r * .62:.2f} 0 0 1 {x + r * .1:.2f},{y - r * .6:.2f}" fill="none" stroke="#ffffff" stroke-width="{max(.6, r * .34):.2f}" stroke-linecap="round"/>'
    return s


def pool(cx, cy, rx, ry, depth=2.4, swirl=True):
    """Open top of a vat: dark hole, acid level a little below the rim."""
    d = ell_d(cx, cy, rx, ry)
    s = flat(ell_d(cx, cy + depth, rx, ry), DEEP) + flat(ell_d(cx - rx * .03, cy + depth * .9, rx * .9, ry * .84), ACID)
    if swirl:
        s += line(smooth_d(arc(cx - rx * .1, cy + depth, rx * .66, ry * .55, 150, 290), False), max(1.0, ry * .16), PALE)
        s += line(smooth_d(arc(cx + rx * .1, cy + depth, rx * .5, ry * .45, -20, 95), False), max(.9, ry * .13), DEEP)
    return flat(ell_d(cx, cy, rx + 1, ry + 1), INK) + clip(d, flat(d, MURK) + s)


def slime(cx, cy, rx, ry, x0, x1, drips, up=1.2, base=2.6, **kw):
    """Acid running over the front rim of an ellipse from x0 to x1. drips: (x, length, width), left to right,
    x is relative to cx; keep neighbours at least two widths apart."""
    rim = lambda x: cy + ry * math.sqrt(max(0.0, 1 - (x / rx) ** 2))
    top = [(cx + x0 + (x1 - x0) * i / 8, rim(x0 + (x1 - x0) * i / 8) - up) for i in range(9)]
    low, shine = [], ""
    for x, L, w in drips:
        y, X = rim(x), cx + x
        low += [(X - w, y + base * .7), (X - w * .46, y + base + (L - base) * .4), (X - w * .52, y + L - w * .55), (X, y + L),
                (X + w * .52, y + L - w * .55), (X + w * .46, y + base + (L - base) * .4), (X + w, y + base * .7)]
        if w > 2:
            shine += f'<ellipse cx="{X - w * .16:.2f}" cy="{y + L - w * .8:.2f}" rx="{w * .13:.2f}" ry="{w * .28:.2f}" fill="#ffffff"/>'
    kw = {"sw": 1.3, "sh": 0.8, "hl": 0.8, "hatch": False, **kw}
    return shape(smooth_d(top + low[::-1], True, .8), "toxic", **kw) + shine


def puddle(pts, bubbles=()):
    """Acid on the ground: halo, slime with ink edge, pale swirl."""
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    big = [(cx + (x - cx) * 1.1, cy + (y - cy) * 1.22) for x, y in pts]
    s = flat(smooth_d(big), ACID, 0.2) + blob(pts, "toxic", sw=1.4, sh=1.1, hl=0.9, hatch=False)
    return s + "".join(bubble(*b) for b in bubbles)


def fang(x, y, L, w, ang, mat="bone", hook=0.25, **kw):
    """Curved tooth rooted at (x, y), pointing along ang (degrees); hook bends the tip."""
    a = math.radians(ang)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    P = lambda t, o: (x + ux * L * t + nx * o, y + uy * L * t + ny * o)
    kw = {"sw": 1.0, "sh": 0.6, "hl": 0.6, "hatch": False, **kw}
    h = hook * L
    return shape(smooth_d([P(-.12, -w / 2), P(.45, -w * .42 + h * .3), P(1, h), P(.45, w * .34 + h * .3), P(-.12, w / 2)], True, .7), mat, **kw)


def bones(cx, cy, s):
    """Crossed bones for behind a skull."""
    out = ""
    for k in (-1, 1):
        a, b = (cx - s * 1.45 * k, cy - s * .8), (cx + s * 1.45 * k, cy + s * .9)
        for w, c in ((s * .62 + 1.5, INK), (s * .34, tones("bone")[1])):
            out += line(f"M{a[0]:.2f},{a[1]:.2f} L{b[0]:.2f},{b[1]:.2f}", w, c)
            out += "".join(f'<circle cx="{x + o:.2f}" cy="{y + q:.2f}" r="{w * .62:.2f}" fill="{c}"/>' for x, y in (a, b) for o, q in ((-s * .13, s * .1), (s * .13, -s * .1)))
    return out


def sick_skull(x, y, s, angry=0.0, moss=True):
    """Diseased skull: green eyes, slime on the crown, crack."""
    out = skull(x, y, s, ("#eef0c0", "#b9ba7c", "#5f6334"))
    for k in (-1, 1):
        out += (f'<circle cx="{x + k * s * .36:.2f}" cy="{y - s * .04:.2f}" r="{s * .34:.2f}" fill="{ACID}" opacity=".3"/>'
                f'<circle cx="{x + k * s * .36:.2f}" cy="{y - s * .02:.2f}" r="{s * .17:.2f}" fill="{ACID}"/>'
                f'<circle cx="{x + k * s * .36:.2f}" cy="{y - s * .02:.2f}" r="{s * .08:.2f}" fill="#ffffff"/>')
    if moss:
        out += slime(x + s * .06, y - s * .98, s * .7, s * .2, -s * .6, s * .62, [(-s * .42, s * .5, s * .17), (s * .02, s * .3, s * .14), (s * .46, s * .8, s * .16)], up=s * .16, base=s * .16, sw=max(.7, s * .1), sh=.4, hl=.5)
    return out


# ---------------------------------------------------------------- level 1: leaking barrel, leather-bag spitter

def level1():
    m = -22
    s = puddle([(-31, 13), (-22, 8), (-4, 11), (14, 9), (30, 12), (27, 17), (12, 18), (4, 21.5), (-10, 19), (-24, 19)])
    s += limb((-22, 10), (24, 8), 8.5, 7.5, "wood") + ell(25, 8, 3, 4, "wood", sw=1.1) + line(ell_d(25, 8, 1.2, 1.8), .7)
    s += drum(0, -13, 8, 19, 17, 7.5, 6.5, "wood", bulge=4.5, sh=2.3)
    for a in (150, 122, 96, 62, 36):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += brush([(19 * c, -13 + 7.5 * q), (22.6 * c, -2 + 7 * q), (17 * c, 8 + 6.5 * q)], 1.3, taper=(.6, .6))
    s += band(0, -10, 20.4, 7.6, 3.4, "rust") + band(0, 4, 20.2, 7, 3.4, "rust") + rivets([(-13, -2.8), (13, -2.6)], .9)
    s += bones(-.5, 1.6, 4.8) + skull(-.5, .6, 5.6)
    # acid has eaten through the staves
    s += flat(smooth_d([(9, 1), (13, -2), (17, 1), (16, 6), (11, 7)]), INK) + flat(smooth_d([(10.5, 2), (13, 0), (15.8, 2), (15, 5.4), (11.6, 5.8)]), DEEP)
    s += blob([(11, 3), (13.4, 2.2), (15.6, 3.2), (15.2, 10), (17, 15), (10, 15.4), (12, 9)], "toxic", sw=1.1, sh=.6, hl=.6, hatch=False)
    s += ell(0, -13, 20.4, 8.4, "rust", sw=1.6, sh=0, hl=1) + pool(0, -13, 17, 6.4)
    s += slime(0, -13, 19.4, 7.6, -19, -3, [(-16.4, 15, 2.9), (-10.6, 8, 2.3), (-5, 4, 1.8)])
    s += limb((0, -10), (0, m + 1), 6.5, 5.5, "iron", sh=1.2)
    gun = _bag(-11, m, 1.0)
    pipe = limb((-3, m), (19, m), 7.4, 6.4, "rust", sh=1.5) + rect(4, m - 4.8, 3.6, 9.6, "iron", sh=.9)
    pipe += line(f"M11,{m - 3.4} q2,3 0,6.6 M13,{m - 3.4} q2,3 0,6.6", 1.5, tones("cloth")[0])
    pipe += _spout(17, 31, m, 3.6, 8, "iron", 3)
    pipe += circ(0, m, 5, "iron", sh=1.3) + circ(0, m, 1.6, "rust", sw=.8, sh=.4)
    return {"layers": [layer("base", s, 0), layer("bub1", bubble(-11, -13, 2.6, True), 1, (-11, -13), bob=1.8, bob_speed=2.6),
                       layer("bub2", bubble(10, -11.5, 2, True) + bubble(13.6, -13, 1.1), 1, (10, -11), bob=1.5, bob_speed=3.4, bob_phase=2),
                       layer("turret", pipe, 3, (0, m), aim=True, recoil=3), layer("bag", gun, 2.5, (-3, m), "turret", pulse=.07, pulse_speed=2.4, fire_scale=.72)],
            "muzzles": [[33, m]]}


def _bag(x, m, k):
    """Stitched leather bladder that is squeezed at every shot."""
    s = blob([(x + 9 * k, m - 3 * k), (x + 2 * k, m - 9 * k), (x - 8 * k, m - 8.6 * k), (x - 13 * k, m), (x - 8 * k, m + 8 * k), (x + 2 * k, m + 8.6 * k), (x + 9 * k, m + 3 * k)],
             "leather", sh=2.4 * k)
    s += line(f"M{x - 10 * k},{m - 3 * k} Q{x - 2 * k},{m + 1} {x + 5 * k},{m - 2 * k}", .9)
    s += "".join(line(f"M{x + q * k},{m - 4 * k + abs(q + 3) * .1} l1,4.4", 1.0, "#c9b48a") for q in (-7, -3.4, .2, 3.6))
    return s


def _spout(x0, x1, m, r0, r1, mat, tears=0):
    """Flared nozzle: funnel, lip and glowing throat, seen a little from the front."""
    s = blob([(x0, m - r0), (x0 + (x1 - x0) * .55, m - r0 - (r1 - r0) * .35), (x1, m - r1), (x1 + 1.5, m), (x1, m + r1), (x0 + (x1 - x0) * .55, m + r0 + (r1 - r0) * .35), (x0, m + r0)],
             mat, tension=.5, sh=1.8)
    s += ell(x1, m, r1 * .42, r1 + .6, mat, sw=1.5, sh=.6, hl=.9, hatch=False) + flat(ell_d(x1 + .3, m, r1 * .29, r1 * .8), INK)
    s += flat(ell_d(x1 + .2, m + r1 * .14, r1 * .22, r1 * .56), ACID) + flat(ell_d(x1 - .2, m, r1 * .1, r1 * .26), "#ffffff")
    if tears:
        s += slime(x1 - .3, m + r1 * .62, tears, 1, -tears * .8, tears * .8, [(0, 6.5, tears * .8)], up=2.4, base=1.2, sw=1)
    return s


# ---------------------------------------------------------------- level 2: riveted vat with a porthole

def _gauge(x, y, r, a=-50):
    a = math.radians(a)
    return (circ(x, y, r, "brass", sh=r * .25, hatch=False) + circ(x, y, r * .68, "paper", sw=.5, sh=0, hl=0, hatch=False)
            + line(f"M{x},{y} L{x + r * .6 * math.cos(a):.2f},{y + r * .6 * math.sin(a):.2f}", max(.8, r * .2), "#a8161c"))


def _wheel(x, y, r, mat="crimson"):
    """Hand wheel of a valve; spins."""
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="4.6"/>'
    sp = "".join(f"M{x},{y} L{x + r * math.cos(k):.2f},{y + r * math.sin(k):.2f} " for k in (0, 1.257, 2.513, 3.77, 5.027))
    s += line(sp, 3.6) + line(sp, 1.4, tones(mat)[1])
    s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{tones(mat)[1]}" stroke-width="2.2"/>'
    return s + line(smooth_d(arc(x, y, r + .4, r + .4, 180, 280), False), .8, tones(mat)[0]) + circ(x, y, r * .28, "iron", sw=.9, sh=.4)


def level2():
    m = -29
    s = puddle([(-35, 13), (-26, 7), (0, 10), (22, 8), (35, 11), (33, 18), (20, 20), (13, 25.5), (4, 23.5), (-10, 25), (-26, 21)], [(29, 13.6, 1.6), (-28.6, 13.6, 1.3)])
    s += ell(0, 8.4, 28, 10.6, "rust", sh=.9, hatch=False) + rivets([(x, 8.4 + 8.8 * math.sqrt(1 - (x / 28) ** 2)) for x in (-22, -14, -5, 5, 14, 22)], 1)
    s += tube("M-20,9 C-37,8 -36,-17 -19,-15", 6, VERD) + rect(-34.5, -7, 8.6, 4, "iron", sh=.8) + rect(-34, 2, 8.4, 3.6, "iron", sh=.8)
    s += drum(0, -18, 6, 22.5, 23.5, 8.5, 9, "iron", bulge=1.4, sh=2.2)
    s += poly([(9, -8.6), (22.4, -14), (23, -1), (10, 5.6)], "rust", sh=1.4) + rivets([(11.4, -6.6), (20.4, -10.4), (12, 2.4), (20.6, -2)], 1)
    s += poly([(-22, -13.4), (-14.6, -9.8), (-15.6, .2), (-23.2, -4)], "rust", sh=1) + rivets([(-20.6, -10.8), (-17, -8.8), (-21.4, -5.4), (-17.4, -3)], .9)
    s += band(0, 2, 24.4, 9, 3.6, "gunmetal") + rivets([(x, 3.8 + 9 * math.sqrt(1 - (x / 24.4) ** 2)) for x in (-20, -12, -3, 6, 14, 21)], .9)
    # porthole with a drowned skull
    px, py = -3.4, -1
    s += circ(px, py, 10.4, "brass", sh=1.8, hatch=False) + circ(px, py, 7.6, GLASS, sw=1.1, sh=0, hl=0)
    s += clip(ell_d(px, py, 7.6, 7.6), flat(f"M{px - 9},{py - 2.6} q4.5,-2.4 9,0 t9,0 V{py + 9} H{px - 9} Z", ACID) + skull(px + 1, py + 1.6, 5, ("#f4f8c0", "#c6cf86", "#5f7a20"))
              + line(f"M{px - 9},{py - 2.6} q4.5,-2.4 9,0 t9,0", 1, PALE))
    s += line(smooth_d(arc(px, py, 5.8, 5.8, 185, 250), False), 1.5, "#ffffff")
    s += rivets([(px + 9 * math.cos(k * 1.047 + .5), py + 9 * math.sin(k * 1.047 + .5)) for k in range(6)], .8, "iron")
    s += ell(0, -18, 24, 9.6, "rust", sw=1.6, sh=0, hl=1.1) + pool(0, -18, 20.4, 7.4)
    s += slime(0, -18, 22.6, 8.6, 2, 21.5, [(5.4, 6, 2.6), (12, 17, 3.4), (18.6, 9, 2.6)])
    s += limb((0, -14), (0, m + 1), 8, 7, "gunmetal", sh=1.5)
    gun = limb((-17, m - 9), (-17, m + 9), 11.5, 11.5, "rust", sh=2) + rect(-23.4, m - 5.4, 12.8, 2.8, "iron", sh=.6) + rect(-23.4, m + 3.4, 12.8, 2.8, "iron", sh=.6)
    gun += tube(f"M-17,{m - 14} C-14,{m - 22} 8,{m - 21} 12,{m - 6}", 3.2, VERD, sw=1.3)
    gun += limb((-10, m), (20, m), 11, 9, "iron", sh=2)
    gun += _spout(18, 36, m, 5, 10.6, "brass", 4) + rect(16, m - 7.6, 4, 15.2, "gunmetal", sh=1)
    gun += circ(-1, m, 6.4, "gunmetal", sh=1.4) + _gauge(-1, m, 4.4)
    glass = rect(6, m - 4.6, 9, 9.2, "toxic", r=1.5, sw=1.2, sh=1, hl=0, hatch=False) + line(f"M7.8,{m - 2.8} H12.6", 1.3, "#ffffff")
    return {"layers": [layer("base", s, 0), layer("bub1", bubble(-13, -17.4, 3, True) + bubble(-8.6, -14.4, 1.4), 1, (-13, -17), bob=2, bob_speed=2.5),
                       layer("bub2", bubble(12, -17, 2.3, True), 1, (12, -17), bob=1.8, bob_speed=3.3, bob_phase=2),
                       layer("valve", _wheel(-30, -2.4, 5.4), 1.5, (-30, -2.4), spin=.5, spin_fire=14),
                       layer("turret", gun, 3, (0, m), aim=True, recoil=3), layer("chamber", glass, 3.5, (10.5, m), "turret", glow=.5, glow_speed=4, fire_scale=1.3)],
            "muzzles": [[38, m]]}


# ---------------------------------------------------------------- level 3: glass tank in bone claws

def _corpse(x, y, k):
    """Half-dissolved skeleton floating in a tank: skull, spine, ribs, one raised arm."""
    c, d = "#d9e08a", "#56701a"
    o = lambda p, w: line(p, (w + 1.5) * k, "#1a2806")
    f = lambda p, w: line(p, w * k, c)
    P = lambda *v: " ".join(f"{x + a * k:.2f},{y + b * k:.2f}" for a, b in v)
    spine = f"M{P((0, 4))} Q{P((2.6, 11), (-.6, 19))}"
    ribs = "".join(f"M{P((1, 7.4 + i * 3.1))} Q{P((s * (7.6 - i), 6.6 + i * 3.1), (s * (6.6 - i * .9), 11.4 + i * 3.1))} " for i in range(3) for s in (-1, 1))
    arm = f"M{P((-1, 6))} L{P((-9, 8.6), (-13.4, .4))} M{P((-13.4, .4))} L{P((-16.6, -3))} M{P((-13.4, .4))} L{P((-14, -4.6))} M{P((-13.4, .4))} L{P((-11.4, -3.6))}"
    s = o(spine, 2) + o(ribs, 1.3) + o(arm, 1.5) + f(spine, 2) + f(ribs, 1.3) + f(arm, 1.5)
    return s + group(skull(x, y, 6.2 * k, ("#f8fbc8", c, d)), rot=-9, about=(x, y))


def _claw(x0, y0, x1, y1, w, side):
    """Bone rib clasping a tank from its foot."""
    mx, my = x0 + side * w * .75, (y0 + y1) / 2
    return shape(smooth_d([(x0 - w * .6, y0), (mx - w * .5, my), (x1, y1), (mx + w * .55, my + 1), (x0 + w * .6, y0 + 1)], True, .9), "bone", sw=1.3, sh=1, hl=.8, hatch=False)


def level3():
    m = -42
    s = puddle([(-37, 13), (-28, 5), (0, 9), (26, 5), (37, 10), (35, 18), (22, 21), (11, 22), (2, 27), (-9, 23.6), (-25, 22)], [(-30, 14, 1.7), (30, 14, 1.4)])
    s += drum(0, 0, 7.4, 28, 30, 10, 10.4, "gunmetal", sh=1.4)
    s += band(0, 1, 29, 10.4, 3, "brass") + skull(0, 14.4, 5.8)
    s += "".join(poly([(x - 3, 13.4 - abs(x) * .16), (x, 19.4 - abs(x) * .2), (x + 3, 13.4 - abs(x) * .16)], "bone", sh=.6, sw=1) for x in (-20, -11.4, 11.4, 20))
    s += drum(0, -28, 0, 22, 23.5, 7, 9, GLASS, bulge=3, sh=2.2, hl=0, hatch=False)
    s += clip(poly_d(arc(0, -28, 22, 7, 180, 360) + arc(0, 0, 25.6, 9, 0, 180)), flat(ell_d(-2, -21, 24, 6), DEEP) + flat(ell_d(-3, -20.4, 21, 4.6), ACID) + line("M-15,-21 q6,-2 11,-1", 1.1, PALE))
    front = line("M-21.4,-17 C-22.6,-10 -22,-4 -19,1", 2.4, "#f4ffd0") + line("M-16.6,-17 C-17.4,-13 -17.4,-10 -17,-8", 1.4, "#f4ffd0")
    front += bubble(14, -10.4, 1.7) + bubble(16.6, -15.4, 1.1)
    for x, side in ((-24, -1), (24, 1)):
        front += _claw(x, 5, x * .7, -25, 7, side)
    front += _claw(-13.6, 8.6, -14.4, -7, 5, -.7) + _claw(13.6, 8.6, 14.4, -7, 5, .7)
    front += tube("M24,2 C37,-2 36,-28 20,-31", 4.4, VERD) + rect(29.4, -16, 7.6, 4, "brass", sh=.8)
    front += drum(0, -33, -27, 21, 25, 7, 9, "gunmetal", sh=1.6) + band(0, -28.6, 25, 9, 3.4, "brass") + rivets([(x, -26.9 + 9 * math.sqrt(1 - (x / 25) ** 2)) for x in (-20, -11, 0, 11, 20)], .9, "iron")
    front += ell(0, -33, 21, 7, "iron", sh=1.4) + slime(0, -28.6, 25, 9.4, -21, -4, [(-17, 11, 2.8), (-9, 6, 2.6)]) + limb((0, -33), (0, m), 10, 9, "gunmetal", sh=1.8)
    gun = ""
    for o in (-1, 1):
        a, b = (-10, m + o * 6), (-25, m + o * 13)
        gun += limb(a, b, 9, 9, "toxic", sh=1.6, hl=0) + line(f"M{a[0] - 4},{a[1] + o * .4 - 2} L{b[0] + 2},{b[1] - 2.6}", 1.5, "#ffffff") + circ(b[0], b[1], 5.2, "brass", sh=1.2)
    gun += limb((0, m), (24, m), 14, 11, "steel", sh=2.4)
    gun += _spout(20, 41, m, 6.4, 13, "brass", 4.6) + rect(18, m - 9.6, 4.6, 19.2, "gold", r=1, sh=1.2)
    gun += blob([(-19, m - 7), (-8, m - 12), (6, m - 11), (13, m - 5), (13, m + 5), (6, m + 11), (-8, m + 12), (-19, m + 7)], "gunmetal", tension=.6, sh=3)
    gun += tube(f"M-12,{m - 9} C-6,{m - 19} 14,{m - 20} 20,{m - 9}", 3, VERD, sw=1.2)
    gun += circ(-1, m, 7.6, "gold", sh=1.3)
    lens = circ(-1, m, 5, "toxic", sw=1, sh=1, hl=0, hatch=False) + line(smooth_d(arc(-1, m, 3.2, 3.2, 180, 270), False), 1.4, "#ffffff")
    return {"layers": [layer("base", s, 0), layer("corpse", _corpse(3.4, -11, 1.0), 1, (3, -4), bob=1.6, bob_speed=1.3, sway=.07, sway_speed=.9),
                       layer("front", front, 2), layer("bub1", bubble(-10, -15, 1.9), 1.5, (-10, -12), bob=4, bob_speed=1.7),
                       layer("turret", gun, 3, (0, m), aim=True, recoil=4), layer("lens", lens, 3.5, (-1, m), "turret", glow=.5, glow_speed=4, fire_scale=1.35)],
            "muzzles": [[43, m]]}


# ---------------------------------------------------------------- 4a / 5a: Plague Vat

ROBE = ("#8d8896", "#47424f", "#1f1c26")
EDGE = "#83b318"                                   # poison light on the shadow side of dark cloth
BEAK = ("#e8c89a", "#9a6f42", "#4a2f1a")


def _beak(m, big):
    """Plague-doctor head, pivot at the neck (0, m), beak to the right. Returns (head, jaw, hinge)."""
    k = 1.24 if big else 1.0
    P = lambda *v: [(x * k, m + y * k) for x, y in v]
    # hood with a torn tail
    s = blob(P((-14, -9), (-5, -15), (7, -13), (13, -6), (13, 6), (7, 12), (-5, 13), (-13, 9), (-20, 14), (-31, 11), (-24, 6), (-34, 1), (-22, -2)), ROBE, tension=.75, sh=2 * k, rim=EDGE)
    s += brush(P((-26, 4), (-15, 2), (-8, 7)), 1.5) + brush(P((-15, -5), (-9, -2), (-6, 4)), 1.4)
    jaw = shape(smooth_d(P((8, 8), (20, 10), (33, 9.6), (41, 12), (32, 15), (20, 16), (8, 14)), True, .8), ("#d9a874", "#8a6040", "#472d18") if not big else ("#efe4be", "#ab9c70", "#5a4e30"), sh=.6 * k, hl=.9, sw=1.6)
    up = P((6, -11), (17, -11.6), (31, -7), (42, 1), (47, 10.6), (39, 7.6), (28, 6), (17, 6.4), (7, 7))
    s += flat(smooth_d(P((8, 3), (22, 5), (41, 9), (37, 14), (22, 13.6), (8, 12))), INK) + flat(smooth_d(P((12, 6), (24, 7), (38, 9.4), (34, 11.4), (22, 11), (12, 10))), ACID)
    s += shape(smooth_d(up, True, .85), BEAK if not big else "bone", sh=2 * k, hl=1.3, sw=1.9)
    s += brush(P((16, -6), (27, -3.4), (38, 3.6)), 1.1)
    s += "".join(line(f"M{x * k:.1f},{m + y * k:.1f} l{1.2 * k:.1f},{4.2 * k:.1f}", 1.2 * k ** .5, INK) for x, y in ((18.6, -7.6), (23, -6.6), (27.4, -5.2), (31.6, -3)))
    s += flat(smooth_d(P((33, .4), (37.4, 2.2), (35.4, 3.6))), INK) + flat(smooth_d(P((28, .2), (31.4, 1.2), (29.4, 2.4))), INK)
    s += shape(poly_d(P((8, -13), (13.4, -12.6), (14.4, -4), (13.6, 8), (8.6, 9), (9.6, -3))), "iron" if not big else "gold", sw=1.3, sh=.8, hl=.7, hatch=False) + rivets(P((11, -9.6), (11.4, 5)), 1)
    s += circ(1.4 * k, m - 2.6 * k, 7.4 * k, "brass" if not big else "gold", sh=1.5) + circ(1.4 * k, m - 2.6 * k, 5 * k, INK, sw=0, sh=0, hl=0, hatch=False)
    return s, jaw, (9 * k, m + 8 * k)


def _goggle(m, big):
    k = 1.24 if big else 1.0
    x, y = 1.4 * k, m - 2.6 * k
    s = f'<circle cx="{x}" cy="{y}" r="{10 * k:.2f}" fill="none" stroke="{ACID}" stroke-width="{2.6 * k:.2f}" opacity=".3"/>' + circ(x, y, 4.3 * k, "toxic", sw=.6, sh=1.2, hl=0, hatch=False)
    s += poly_s([(x - 5.4 * k, y - 5.2 * k), (x + 5.6 * k, y - 4.4 * k), (x + 5 * k, y - .9 * k), (x - 5 * k, y - 3.2 * k)], INK)  # scowling lid
    return s + f'<circle cx="{x + 1.3 * k:.2f}" cy="{y + .6 * k:.2f}" r="{1.5 * k:.2f}" fill="#ffffff"/>'


def _hat(m, big):
    """Wide ragged brim, worn low; rides on the aiming head."""
    k = 1.24 if big else 1.0
    P = lambda *v: [(x * k, m + y * k) for x, y in v]
    s = blob(P((-9, -12), (-7, -24), (-1, -27.6), (8, -25), (10, -12)), ROBE, tension=.7, sh=1.6 * k)
    s += shape(poly_d(P((-8.8, -19), (9.8, -19), (10.4, -13), (-9.4, -13))), "toxic", sw=1.2, sh=.8, hl=.5, hatch=False) if not big else ""
    if big:
        s += "".join(fang(x * k, m - 17 * k, 12.6 * k, 5 * k, a, "gold", hook=h) for x, a, h in ((-8, -112, -.15), (0.6, -90, 0), (9, -68, .15)))
        s += shape(poly_d(P((-10.6, -20.6), (11.2, -20.4), (11.4, -13), (-10.6, -13))), "gold", sw=1.4, sh=1, hl=.8, hatch=False) + skull(.4 * k, m - 19.4 * k, 4.8 * k)
    s += blob(P((-25, -7.4), (-14, -13), (0, -15), (12, -14), (24, -9.6), (13, -9.4), (6, -10.4), (-2, -9), (-9, -8.6), (-13, -5.6), (-17, -7.4)), ROBE, tension=.8, sh=.8 * k, hl=1.1, rim=EDGE)
    return s


def bulb(x, y, r, fill=.35, cap=True, boils=()):
    """Glass boil: round tank with infected acid, iron cap, shine. fill = air part of the height."""
    ly = y - r + 2 * r * fill
    w = math.sqrt(max(.1, r * r - (ly - y) ** 2))
    s = circ(x, y, r, GLASS, sw=1.8, sh=r * .16, hl=0, hatch=False)
    s += clip(ell_d(x, y, r, r), flat(f"M{x - r},{ly} H{x + r} V{y + r} H{x - r} Z", mix(ACID, DEEP, .62)) + flat(ell_d(x, ly, w, r * .2), ACID) + line(smooth_d(arc(x, ly, w * .7, r * .12, 170, 280), False), 1, PALE)
              + flat(ink._BIG + ell_d(x - r * .16, y - r * .16, r * 1.02, r * 1.02), "#1a2806").replace("<path", '<path fill-rule="evenodd"'))
    s += line(smooth_d(arc(x, y, r * .74, r * .74, 168, 232), False), max(1.3, r * .16), "#f6ffd8") + line(smooth_d(arc(x, y, r * .74, r * .74, 246, 256), False), max(1.3, r * .16), "#f6ffd8")
    for bx, by, br in boils:
        s += circ(x + bx * r, y + by * r, br, BOIL, sw=1, sh=.7, hl=.6, hatch=False) + f'<circle cx="{x + bx * r - br * .1:.2f}" cy="{y + by * r - br * .1:.2f}" r="{br * .42:.2f}" fill="{PALE}"/>'
    if cap:
        s += rect(x - r * .52, y - r * 1.2, r * 1.04, r * .36, "iron", r=1, sh=.9) + rivets([(x - r * .3, y - r * 1.03), (x + r * .3, y - r * 1.03)], .8)
    return s


def flesh(pts, boils, seed=1):
    """Infected growth creeping over the metal."""
    s = blob(pts, BOIL, sh=1.6, sw=1.6)
    for x, y, r in boils:
        s += circ(x, y, r, BOIL, sw=1, sh=.8, hl=.7, hatch=False) + f'<circle cx="{x - r * .1:.2f}" cy="{y - r * .15:.2f}" r="{r * .45:.2f}" fill="{ACID}"/><circle cx="{x - r * .2:.2f}" cy="{y - r * .25:.2f}" r="{r * .18:.2f}" fill="#ffffff"/>'
    return s


def _spore(r):
    return (f'<circle r="{r * 2.2:.2f}" fill="{ACID}" opacity=".18"/><circle r="{r + .8:.2f}" fill="{INK}"/>'
            + "".join(f'<circle cx="{r * 1.2 * math.cos(a):.2f}" cy="{r * 1.2 * math.sin(a):.2f}" r="{r * .34:.2f}" fill="{INK}"/>' for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24))
            + f'<circle r="{r:.2f}" fill="{ACID}"/><circle cx="{-r * .3:.2f}" cy="{-r * .3:.2f}" r="{r * .35:.2f}" fill="#ffffff"/>')


def spore(x, y, r):
    return f'<g transform="translate({x},{y})">{_spore(r)}</g>'


def ring(rx, ry, cy, color, ticks=0):
    s = line(ell_d(0, cy, rx, ry), 5, color, opacity=.25) + line(ell_d(0, cy, rx, ry), 3.2) + line(ell_d(0, cy, rx, ry), 1.5, color)
    for i in range(ticks):
        a = math.tau * i / ticks + .3
        s += bubble(round(rx * math.cos(a), 2), round(cy + ry * math.sin(a), 2), 1.9 if i % 2 else 1.3)
    return s


def plague(prime):
    m = -46 if not prime else -58
    s = puddle([(-37, 13), (-28, 5), (0, 9), (26, 5), (37, 10), (35, 18), (22, 21), (11, 22), (2, 27), (-9, 23.6), (-25, 22)], [(-31, 14, 1.7), (31, 14, 1.4)])
    s += drum(0, 1, 7.4, 29, 31, 10, 10.4, "gunmetal", sh=1.4) + band(0, 2, 30, 10.4, 3, "brass")
    back, layers = "", []
    if prime:  # ragged cloak behind the tanks
        cloak = blob([(-11, -57), (11, -57), (26, -51), (33, -36), (37, -16), (45, 6), (37, 3), (35, 13), (27, 5), (0, 6), (-24, 5), (-31, 14), (-35, 3), (-46, 9), (-39, -14), (-35, -36), (-27, -51)], ROBE, tension=.5, sh=2.4, hl=1.6, rim=EDGE)
        cloak += "".join(brush(q, 2) for q in ([(-25, -44), (-32, -20), (-37, 1)], [(-20, -44), (-27, -24), (-30, 4)], [(23, -42), (30, -18), (36, 0)], [(19, -40), (25, -20), (28, 2)]))
        cloak += blob([(28, -24), (36, -26), (37.6, -15), (30, -13)], "leather", tension=.2, sh=.8, sw=1) + line("M29,-26 l-2,3 M33,-27.6 l-.6,3.4 M39,-21 l-3.6,.6 M34,-11.6 l-.6,-3.4", 1, "#c9b48a")
        layers.append(layer("cloak", cloak, -.5, (0, -52), sway=.025, sway_speed=1.6))
        layers.append(layer("aura", ring(45, 20, 6, ACID, 8), -2, (0, 6), glow=.45, glow_speed=2.6))
    s += limb((0, 2), (0, m + 8), 15, 11, "gunmetal", sh=2) + rect(-7.4, m + 12, 14.8, 4, "brass", sh=.8)
    s += tube(f"M-6,{m + 17} C-20,{m + 14} -22,{m + 18} -21,-24", 4, VERD) + tube(f"M6,{m + 18} C18,{m + 15} 21,{m + 20} 20,-22", 4, VERD)
    # shoulders: torn collar under the head
    y = m + 9
    collar = blob([(-10, y - 6), (10, y - 6), (19, y + 2), (22, y + 10), (15, y + 7.4), (12, y + 12), (6, y + 7.6), (1, y + 14), (-5, y + 8), (-11, y + 13), (-14, y + 7.6), (-22, y + 11), (-19, y + 2)], ROBE, tension=.5, sh=1.1, rim=EDGE)
    collar += "".join(fang(x, y + 1, 7, 4.4, a, "bone", hook=h) for x, a, h in ((-15, -140, .2), (15, -40, -.2))) if prime else ""
    big = 1.0 if not prime else 1.1
    B = [("tankL", -18.6, -12, 14.4 * big, .3, ((-.62, .5, 2.7), (-.3, .8, 1.9), (.72, .3, 2)), .035, 0), ("tankR", 18.4, -9.6, 13 * big, .42, ((.74, .36, 2.6), (.5, .72, 1.8)), .04, 2)]
    for n, x, yy, r, f, bo, pu, ph in B:
        sk = sick_skull(x + (1.4 if n == "tankL" else -.6), yy + 1.6, r * .47, moss=False)
        layers.append(layer(n, bulb(x, yy, r, f, True, bo), 1, (x, yy + r), pulse=pu, pulse_speed=2.2, pulse_phase=ph))
        layers.append(layer(n + "_skull", sk, 1.2, (x, yy), bob=1.6, bob_speed=1.6, bob_phase=ph, sway=.09, sway_speed=1.1))
    s2 = flesh([(-31, 8), (-26, 2), (-14, 3.6), (0, 6), (13, 3), (25, 2), (31, 7), (24, 13), (13, 13), (8, 18), (0, 14), (-10, 18.6), (-20, 13)], [(-25, 7, 2.8), (-15, 11, 2.2), (13.6, 9.4, 2.6), (24, 7, 1.9)])
    layers.append(layer("flesh", s2, 1.5, (0, 14), pulse=.03, pulse_speed=2.2))
    layers.append(layer("tankF", bulb(-.6, 4.6, 9.4 * big, .3, True, ((.7, .5, 2.2), (-.8, .3, 1.7))) + bubble(-3, 6, 1.4) + bubble(1.6, 9, 1.9) + bubble(3.6, 5, 1.1), 2, (0, 14), pulse=.05, pulse_speed=2.8, fire_scale=.88))
    layers.append(layer("collar", collar, 2.5, (0, y - 4), sway=.03, sway_speed=1.8))
    head, jaw, hinge = _beak(m, prime)
    k = 1.24 if prime else 1.0
    tip = (40 * k, m + 8.6 * k)
    head2 = head + _hat(m, prime)
    spit = slime(tip[0] - 9 * k, tip[1] - .4 * k, 7 * k, 1, -5 * k, 5 * k, [(-2.4 * k, 5 * k, 1.6 * k), (2.4 * k, 9 * k, 1.9 * k)], up=1.4, base=1.2, sw=1.1)
    layers += [layer("base", s, 0), layer("jaw", jaw + spit, 2.9, hinge, "turret", sway=.05, sway_speed=2.3, fire_move=(-2, 4.5)),
               layer("turret", head2, 3, (0, m), aim=True, recoil=4), layer("goggle", _goggle(m, prime), 3.5, (1.4 * k, m - 2.6 * k), "turret", glow=.55, glow_speed=3, fire_scale=1.35)]
    if prime:
        # orbiters share one rest point, so the shop icon shows a single amulet on the chest
        for i in range(5):
            layers.append(layer(f"spore{i}", spore(0, -28, 1.7 + i % 2 * .7), 5.5, (0, -28), orbit=(40 + i * 3, 13 + i), orbit_speed=-1.2 - .15 * i, orbit_phase=i * 1.2566, glow=.5, glow_speed=3 + i))
        for i in range(3):
            layers.append(layer(f"skull{i}", sick_skull(0, -28, 7.4), 6, (0, -28), orbit=(53, 16), orbit_speed=.9, orbit_phase=.4 + i * 2.094))
        for i, (x, yy, r) in enumerate(((-38, -66, 2.2), (52, -31, 2), (-49, -52, 1.5))):
            layers.append(layer(f"mote{i}", spore(x, yy, r), 5, (x, yy), bob=3, bob_speed=1.4 + i * .4, bob_phase=i * 2, glow=.5, glow_speed=2.5))
        # bone hand swinging a censer
        arm = limb((-20, -46), (-33, -38), 12, 10, ROBE, sh=1.4, rim=EDGE) + ell(-35, -37, 3.4, 5.4, ROBE, rot=28, sh=.8)
        arm += "".join(limb((-37, -36.6), (-41.4 + i * .5, -39 + i * 2.6), 2.4, 1.7, "bone", sw=.9) for i in range(4))
        chain = "M-41,-36 L-42,-22"
        cens = line(chain, 3.6) + line(chain, 1.6, tones("gold")[1]).replace("/>", ' stroke-dasharray="2.4 1.8"/>')
        cens += drum(-42, -20, -14, 5.6, 4.4, 2.2, 2.2, "gold", bulge=1.6, sh=1, hatch=False) + ell(-42, -20.6, 5.8, 2.6, "gold", sw=1.1, sh=0) + glow(-42, -15.6, 1.8, ACID)
        layers.append(layer("arm", arm, 2.7, (-20, -46), sway=.05, sway_speed=1.6))
        layers.append(layer("censer", cens, 2.6, (-41, -37), sway=.2, sway_speed=1.9))
    else:
        for i, (x, yy, r) in enumerate(((-31, -34, 2), (37, -20, 1.6), (-24, -60, 1.3))):
            layers.append(layer(f"spore{i}", spore(x, yy, r), 5, (x, yy), bob=3, bob_speed=1.4 + i * .4, bob_phase=i * 2, glow=.5, glow_speed=2.5))
    return {"layers": layers, "muzzles": [[44 * k, m + 9.6 * k]]}


# ---------------------------------------------------------------- 4b / 5b: Acid Geyser

DIM = ("#c4ea50", "#79a814", "#365406")            # far wall of a splash


def splash(cx, cy, rx, ry, fingers, mat, wall=5, drops=True):
    """Milk-drop crown of acid. fingers: (x at the base, height, lean, width) from left to right."""
    up = []
    for x, h, lean, w in fingers:
        y = cy - wall
        up += [(cx + x - w, y), (cx + x - w * .36 + lean * .45, y - h * .5), (cx + x - w * .5 + lean * .9, y - h + w * .55), (cx + x + lean, y - h),
               (cx + x + w * .5 + lean * .92, y - h + w * .6), (cx + x + w * .36 + lean * .45, y - h * .48), (cx + x + w, y)]
    pts = [(cx - rx, cy)] + up + [(cx + rx, cy)] + arc(cx, cy, rx * .96, ry, 12, 168, 8)
    s = shape(smooth_d(pts, True, .85), mat, sw=1.6, sh=1.3, hl=1.1, hatch=False)
    for x, h, lean, w in fingers:
        X, Y = cx + x + lean, cy - wall - h
        s += f'<ellipse cx="{X - w * .16:.2f}" cy="{Y + w * .55:.2f}" rx="{w * .13:.2f}" ry="{w * .26:.2f}" fill="#ffffff"/>'
        if drops:
            s += bubble(round(X + lean * .22, 2), round(Y - w * 1.05, 2), round(w * .34, 2))
    return s


def _jet(cx, y0, y1, w):
    """Central column of the eruption: boiling, lopsided head with thrown gobs."""
    h = y0 - y1
    P = lambda *v: [(cx + x * w, y0 - y * h) for x, y in v]
    s = blob(P((-1, 0), (-.55, .3), (-.6, .52), (-1.5, .6), (-1.75, .76), (-1.1, .84), (-.9, .97), (-.2, .9), (.3, 1.05), (.95, .9), (1.7, .92), (1.5, .74), (1.9, .62), (1.1, .55), (.62, .5), (.5, .3), (1, 0)),
             "toxic", sw=1.7, sh=1.6, hl=1.3, hatch=False)
    s += brush(P((-.2, .08), (-.1, .35), (-.4, .7)), 1.4, PALE) + brush(P((.3, .04), (.2, .4), (.7, .64)), 1.2, DEEP) + brush(P((-1.4, .7), (-.95, .72), (-.6, .62)), 1.2, DEEP)
    return s + bubble(cx - w * 2.1, y0 - h * .93, w * .3) + bubble(cx + w * .95, y0 - h * .74, w * .26) + bubble(cx - w * .3, y0 - h * .8, w * .17) + bubble(cx + w * .4, y0 - h * 1.2, w * .22)


def _wraith(cx, y0, y1, w):
    """5b: the column boils up into a screaming skull made of acid."""
    h = y0 - y1
    P = lambda *v: [(cx + x * w, y0 - y * h) for x, y in v]
    s = blob(P((-1, 0), (-.7, .2), (-.72, .3), (-1.2, .36), (-1.2, .5), (-1.7, .6), (-1.8, .78), (-1.4, .93), (-1.36, 1.1), (-.8, .99), (-.15, 1.03), (.2, 1.2), (.66, .98), (1.44, 1.04), (1.5, .88), (1.95, .76), (1.6, .58), (1.24, .49), (1.15, .34),
               (.75, .3), (.6, .18), (1, 0)), "toxic", sw=1.8, sh=1.7, hl=1.4, hatch=False)
    s += flat(smooth_d(P((-1.34, .8), (-.8, .74), (-.2, .64), (-.36, .57), (-.9, .555), (-1.3, .64)), True, .8), INK) + flat(smooth_d(P((1.42, .8), (.88, .74), (.28, .64), (.44, .57), (.98, .555), (1.38, .64)), True, .8), INK)
    s += poly_s(P((.04, .57), (-.18, .5), (.0, .515), (.08, .515), (.26, .5)), INK)
    s += flat(smooth_d(P((-.66, .44), (-.3, .47), (.05, .455), (.4, .47), (.76, .44), (.62, .3), (.36, .2), (.05, .18), (-.26, .2), (-.52, .3))), INK)
    for x in (-.42, -.05, .32):  # strings of acid across the scream
        s += line(f"M{cx + x * w:.2f},{y0 - .47 * h:.2f} V{y0 - (.33 + .1 * abs(x)) * h:.2f}", 1.7, ACID) + line(f"M{cx + x * w:.2f},{y0 - .16 * h:.2f} V{y0 - (.25 + .1 * abs(x)) * h:.2f}", 1.7, ACID)
    s += "".join(f'<circle cx="{cx + x * w:.2f}" cy="{y0 - .645 * h:.2f}" r="1.1" fill="#ffffff"/>' for x in (-.72, .8))
    return s + brush(P((-.2, .04), (-.25, .2)), 1.4, PALE) + brush(P((.3, .03), (.3, .22)), 1.2, DEEP) + brush(P((-1.5, .87), (-.9, .85), (-.3, .74)), 1.6, DEEP) + brush(P((1.5, .87), (.95, .85), (.36, .74)), 1.6, DEEP) + bubble(cx - w * 2.2, y0 - h * 1.02, w * .26) + bubble(cx + w * 1.1, y0 - h * 1.18, w * .3)


def _maw(m, big):
    """Fanged lamprey pipe, pivot at the elbow (0, m), mouth to the right. Returns (pipe, throat, teeth, x of the lip, eye)."""
    k = 1.2 if big else 1.0
    P = lambda *v: [(x * k, m + y * k) for x, y in v]
    s = ""
    for x, r in ((6, 9.4), (14, 11), (22, 12.8)):  # swelling segments, drawn far to near
        s += blob(P((x - 5, 1.4 - r), (x, -r), (x + 5, .6 - r), (x + 6, 0), (x + 5, r - .6), (x, r), (x - 5, r - 1.4), (x - 6, 0)), VERD if x != 14 else "rust", tension=.7, sh=1.8 * k)
    s += rivets(P((12, -7.6), (16, -8.2), (14, 7)), 1.1)
    # horns grow back from the brow
    s += fang(23 * k, m - 11 * k, 18 * k, 8 * k, -158, "bone" if not big else "gold", hook=.22, sw=1.5, sh=1)
    if big:
        s += fang(12 * k, m - 9 * k, 9 * k, 5 * k, -146, "gold", hook=.22, sw=1.4, sh=.8)
    s += blob(P((25, -12.6), (32, -16), (38, -17), (40, 0), (38, 17), (32, 16), (25, 12.6), (23, 0)), "gunmetal", tension=.6, sh=2.2 * k)
    s += brush(P((28, 3), (31, 5), (29, 9)), 1.2) + rivets(P((29, 11.4), (29.6, .4)), 1.1)
    x = 38 * k
    s += ell(x, m, 8 * k, 18 * k, BOIL, sw=1.8, sh=.8, hl=1.4, hatch=False) + flat(ell_d(x + .8, m, 5.2 * k, 14 * k), INK)
    s += brush(P((20.6, -12), (29, -11.4), (35.6, -4.6)), 5.2 * k, INK, taper=(.2, .2)) + brush(P((21.4, -12.6), (29, -12.2), (34.6, -6.6)), 2.7 * k, tones("rust" if not big else "gold")[1], taper=(.2, .2))
    throat = flat(ell_d(x + .6, m + k, 3.9 * k, 10.4 * k), DEEP) + flat(ell_d(x + .4, m + 1.4 * k, 3 * k, 8 * k), ACID) + flat(ell_d(x, m + k, 1.4 * k, 4 * k), "#ffffff")
    teeth = ""
    for y, xx, L, a in ((-9.6, -4.2, 6.4, 24), (9.6, -4.2, 6.4, -24), (-3.6, -5.4, 5.4, 6), (4, -5.4, 5.4, -6)):
        teeth += fang(x + xx * k, m + y * k, L * k, 3.8 * k, a, "bone", hook=0, sw=.9)
    for y, xx, L, a, h, w in ((-16.4, 1.4, 17, 14, .24, 6), (16.4, 1.4, 17, -14, -.24, 6), (-9, 6.6, 9.6, 14, .2, 4.6), (9, 6.6, 9.6, -14, -.2, 4.6)):
        teeth += fang(x + xx * k, m + y * k, L * k, w * k, a, "bone", hook=h, sw=1.3, sh=.9, hl=.9)
    return s, throat, teeth, x, (28.6 * k, m - 6.2 * k, 2.5 * k)


def geyser(prime):
    m = -14 if not prime else -17
    top = -40 if not prime else -50
    R = 21 if not prime else 23
    s = puddle([(-37, 13), (-28, 5), (0, 9), (26, 5), (37, 10), (35, 18), (22, 21), (11, 22), (2, 27), (-9, 23.6), (-25, 22)], [(-31, 14, 1.7), (31, 14, 1.4)])
    s += drum(0, -4, 7.6, 28, 31, 9, 10.4, "iron", sh=.9) + band(0, .4, 30, 10.4, 4, "rust", sh=.5) + rivets([(x, 2.6 + 10.4 * math.sqrt(1 - (x / 30) ** 2)) for x in (-24, -16, -7, 3, 13, 22)], .9)
    # side pipes, left one patched, right one with its own vent
    s += tube(f"M-18,6 C-38,6 -39,{top + 14} -20,{top + 12}", 8, VERD) + rect(-36.6, -16, 11, 4.6, "rust", sh=.8) + rect(-35.4, -4, 10.6, 4, "rust", sh=.8)
    s += tube(f"M18,4 C34,4 32,-14 31,{top + 14}", 8, VERD) + rect(25.4, top + 9.6, 12, 6, "iron", r=1, sh=1)
    s += drum(0, top + 5, -4, R - 1, R + 1.4, 7.6, 9, "gunmetal", bulge=2.4, sh=2.2)
    s += poly([(-19.6, top + 13), (-6, top + 17.6), (-7, top + 32), (-21.4, top + 27)], "rust", sh=1.2) + rivets([(-17, top + 16.4), (-8.6, top + 19.4), (-18.6, top + 25.4), (-9.4, top + 28.6)], 1)
    for y in (top + 8, -9.6):
        s += band(0, y, R + 2.2, 8.4, 4, "iron") + rivets([(x, y + 2 + 8.4 * math.sqrt(1 - (x / (R + 2.2)) ** 2)) for x in (-19, -11, 2, 12, 19)], 1)
    # burst rim: torn plates bent outward
    for x, a, L in ((-20, -146, 11), (-13, -118, 8), (14, -62, 9), (20, -36, 12)):
        s += fang(x, top + 4, L, 8, a, "iron", hook=.12 if x < 0 else -.12, sw=1.4)
    s += ell(0, top + 3, R + .6, 7.8, "iron", sw=1.7, sh=0, hl=1.1) + pool(0, top + 3, R - 3, 6)
    layers = [layer("base", s, 0)]
    rim = slime(0, top + 3, R, 7.6, -18.4, 17, [(-13.6, 21, 3.6), (-5.6, 9, 2.6), (6, 14, 3), (13, 7, 2.6)] if not prime else [(-15, 15, 3.4), (-7, 30, 3.6), (1.6, 11, 2.8), (12, 20, 3.4)], up=0, hl=0)
    # the eruption
    q = 1.0 if not prime else 1.28
    far = [(-12.6 * q, 13 * q, -7 * q, 3.6 * q), (-4.6 * q, 18 * q, -3 * q, 3.6 * q), (4.4 * q, 17 * q, 3 * q, 3.4 * q), (12.4 * q, 14 * q, 7 * q, 3.6 * q)]
    near = [(-13.6 * q, 7 * q, -8 * q, 3.4 * q), (-5.4 * q, 6 * q, -2.4 * q, 3 * q), (3.6 * q, 5 * q, 1.6 * q, 3 * q), (12.6 * q, 8 * q, 7.6 * q, 3.4 * q)]
    c = top + 3
    layers += [layer("splash_far", splash(0, c, 16.6 * q, 5, far, DIM, 4 * q), 1, (0, c + 3), pulse=.06, pulse_speed=3.1, fire_scale=1.2),
               layer("jet", _jet(0, c + 1, c - 31, 5.8) if not prime else _wraith(0, c + 1, c - 41, 9), 1.1, (0, c + 3), pulse=.07, pulse_speed=4.3, fire_scale=1.25),
               layer("splash_near", splash(0, c + 2, 17.6 * q, 5.4, near, "toxic", 3.4 * q, drops=False), 1.2, (0, c + 5), pulse=.05, pulse_speed=3.7, pulse_phase=1.6, fire_scale=1.15),
               layer("rim", rim, 1.3, (0, c))]
    gx, gy = (-15.4, -24.6) if not prime else (-17, -33)
    layers.append(layer("gauge", _gauge(gx, gy, 5.6, -20), 1.5, (gx, gy), sway=.35, sway_speed=9))
    layers.append(layer("vent", splash(31, top + 10, 5.4, 1.8, [(-3, 5, -2.4, 2), (1.6, 9, 1, 2.2)] if not prime else [(-3.4, 8, -3, 2.2), (1.4, 14, 1.4, 2.6)], "toxic", 2), -.2, (31, top + 11), pulse=.12, pulse_speed=6.1))
    pipe, throat, teeth, x, (ex, ey, er) = _maw(m, prime)
    layers += [layer("elbow", circ(0, m, 13 if not prime else 15, "iron", sh=2) + rivets([((10 if not prime else 11.6) * math.cos(a), m + (10 if not prime else 11.6) * math.sin(a)) for a in (1.9, 2.6, 3.4, 4.2)], 1.1), 2.8, (0, m)),
               layer("turret", pipe, 3, (0, m), aim=True, recoil=5), layer("throat", throat, 3.2, (x, m), "turret", glow=.55, glow_speed=5, fire_scale=1.3),
               layer("teeth", teeth + slime(x + 2, m + (13.4 if not prime else 16), 5, 1.4, -3.4, 3.6, [(-1.4, 11, 1.7), (2.4, 6, 1.2)], up=1.6, base=1.4, sw=1), 3.4, (x, m), "turret", pulse=.03, pulse_speed=2.6, fire_scale=1.2),
               layer("eye", eye(ex, ey, er, ACID, .32), 3.5, (ex, ey), "turret", glow=.6, glow_speed=2.2)]
    if prime:
        layers.append(layer("aura", ring(45, 20, 6, ACID, 8), -2, (0, 6), glow=.45, glow_speed=2.6))
        for i in range(5):  # gobs circling the column; one bubble on the splash in the rest pose
            layers.append(layer(f"gob{i}", bubble(0, c - 2, 2 + i % 2 * .9, True), 1.35, (0, c - 2), orbit=(34 + i * 3, 9 + i), orbit_speed=1.5 + .2 * i, orbit_phase=i * 1.2566))
    return {"layers": layers, "muzzles": [[x + (6 if not prime else 8), m]]}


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


STATES = {"1": lambda: fit(level1(), .92), "2": lambda: fit(level2(), .87), "3": lambda: fit(level3(), .87),
          "4a": lambda: fit(plague(False), .85), "5a": lambda: fit(plague(True), .87),
          "4b": lambda: fit(geyser(False), .88), "5b": lambda: fit(geyser(True), .86)}
