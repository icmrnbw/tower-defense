"""Skyhunter: firework rack on a cable spool -> hawk-skull rocket mount -> Swarm Battery / Thunderhead.

The mount ("turret") aims; every rocket is a child layer that vanishes when fired and slides back onto its rail.
The radar dish stands on the static base and rocks around its mast.
"""
import math

from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, flat, glow, group, limb, line, poly, poly_d, poly_s, rect, rivets,
                 shape, skull, smooth_d, tones, tube)
from towers.silo import drum, fit, lamp, on_wall, stripes, wall_d

RED = "#ff3a1e"
PALE = "#ffd9c8"
PIG_IRON = ("#c3cad2", "#7c858f", "#3a4048")   # lighter than "iron", so the level 2 skull stands out


# ---------------------------------------------------------------- rockets

def rocket(x1, y, L, w, body="steel", nose="crimson", fins="blood", band=True, fin=1.0):
    """Rocket pointing right, nose tip at x1."""
    x0, nl = x1 - L, w * 1.25
    s = rect(x0 - 3.4, y - w * 0.3, 5, w * 0.6, "gunmetal", sw=1.3, sh=0.7, hatch=False)
    for f in (-1, 1):
        s += poly([(x0 + w * 1.25, y + f * w * 0.42), (x0 + w * 0.1, y + f * w * (0.55 + 0.6 * fin)), (x0 - w * 0.42, y + f * w * (0.55 + 0.6 * fin)), (x0 + 0.5, y + f * w * 0.36)], fins, sw=1.5, sh=0.9, hatch=False)
    s += rect(x0, y - w / 2, L - nl + 1, w, body, sw=1.6, sh=w * 0.2, hl=1.1, hatch=w > 9)
    d = f"M{x1 - nl},{y - w / 2} C{x1 - nl * 0.45},{y - w / 2} {x1 - nl * 0.12},{y - w * 0.18} {x1},{y} C{x1 - nl * 0.12},{y + w * 0.18} {x1 - nl * 0.45},{y + w / 2} {x1 - nl},{y + w / 2} Z"
    s += shape(d, nose, sw=1.6, sh=w * 0.17, hl=1.2, hatch=False)
    if band:
        s += rect(x1 - nl - w * 0.42, y - w / 2, w * 0.3, w, INK, sw=0, sh=0, hl=0)
    return s


# ---------------------------------------------------------------- hawk

def hawk(x, y, k, mat="bone", crest="gold"):
    """Bird-of-prey skull looking right with one burning target lens. (x, y) = middle of the brain case."""
    def P(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    s = ""
    for a, b, c in (((-2, -13), (-31, -25), (-10, -7)), ((-7, -9), (-34, -13), (-12, -2)), ((-9, -4), (-30, -2.5), (-10, 4))) if crest else ():
        s += poly(P([a, b, c]), crest, sw=1.6, sh=1.2 * k, hl=1.3)
    s += blob(P([(-4, 7), (10, 7.4), (23, 7.4), (29.5, 10), (21, 13.4), (6, 14.6), (-5, 12)]), mat, tension=0.8, sh=1.6 * k, hl=1.1)
    s += blob(P([(-13, 3), (-13, -7), (-5, -15), (8, -15.4), (18, -10.4), (29, -8.4), (37.6, -1), (38.6, 10.6), (32.6, 5.6), (24, 4.4), (12, 6), (3, 10.4), (-8, 9.6)]), mat, tension=0.8, sh=2.3 * k, hl=1.7)
    s += brush(P([(16, -4), (25, -3.4), (32, 0)]), 1.6) + flat(ell_d(*P([(26, -5.2)])[0], 2.1 * k, 1.0 * k, 16), INK)
    ex, ey = P([(5.4, -3.6)])[0]
    s += circ(ex, ey, 7.2 * k, "iron", sw=1.6, sh=1.3 * k, hl=1.2, hatch=False) + flat(ell_d(ex, ey, 5.2 * k, 5.2 * k), INK)
    s += glow(ex, ey, 3.3 * k, RED, PALE, 2.1)
    s += brush(P([(-6, -13.4), (6, -13.4), (17, -5.6)]), 3.8 * k)
    s += line("M%.1f,%.1f l%.1f,%.1f l%.1f,%.1f" % (*P([(-9, -7)])[0], 3 * k, 3 * k, -2 * k, 4 * k), 1.1)
    return s


# ---------------------------------------------------------------- static parts

def dish(x, y0, y1, r, mat="steel", level=2, tilt=-32):
    """(mast, dish). The dish looks up to one side and rocks around the mast head (x, y1)."""
    mast = tube(f"M{x + (4 if tilt < 0 else -5)},{y0} L{x},{y1 + 2}", 3.2 if level > 1 else 2.6, "iron" if level > 1 else "wood", sw=1.4)
    d = ell(0, 0, r, r * 0.52, mat, sh=1.0, hl=1.5, hatch=False)
    d += flat(ell_d(0.4, 0.2, r * 0.78, r * 0.36), tones(mat)[2]) + "".join(line(f"M{-r * 0.76},0 Q0,{q * r * 0.34} {r * 0.76},0", 0.9) for q in (-1, 0, 1))
    d += line(f"M0,{-r * 0.42} V{r * 0.42}", 0.9) + line(f"M{-r * 0.7},1 L0,{-r * 0.95} L{r * 0.7},1", 3.0) + line(f"M{-r * 0.7},1 L0,{-r * 0.95} L{r * 0.7},1", 1.1, tones("steel")[1])
    d += circ(0, -r * 0.95, 2.4, "iron", sw=1.2, sh=0.4, hatch=False) + glow(0, -r * 0.95, 1.9, RED, PALE, 2.6)
    back = blob([(-r * 0.8, 1), (0, r * 0.95), (r * 0.8, 1), (0, r * 0.4)], "iron", sh=1.4, tension=0.6)
    return mast, group(back + d, x, y1 - r * 0.55, 1.0, tilt)


def pad(rx, mat, level):
    """Concrete slab with a painted cross-hair."""
    s = ell(0, 8, rx, rx * 0.46, mat, sh=1, hl=1.6) + drum(8, rx, 12, rx + 1, mat, sh=0.8)
    if level > 1:
        s += line(ell_d(0, 8, rx * 0.78, rx * 0.36), 2.0, "#a8161c")
        for a in (0, 90, 180, 270):
            c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
            s += line(f"M{rx * 0.66 * c},{8 + rx * 0.30 * n} L{rx * 0.92 * c},{8 + rx * 0.42 * n}", 2.0, "#a8161c")
    return s


def leg(f, x0, y0, x1, y1, w, mat, foot):
    kx, ky = (x0 + x1) / 2 + 5 * f, min(y0, y1) - 1
    s = limb((x0, y0), (kx, ky), w, w * 0.9, mat, hatch=False) + limb((kx, ky), (x1, y1), w * 0.95, w * 0.7, mat, hatch=False)
    s += circ(kx, ky, w * 0.42, foot, sw=1.2, sh=0.7, hatch=False)
    return s + poly([(x1 - 4, y1 + 2.6), (x1 - 2, y1 - 3), (x1 + 2, y1 - 3), (x1 + 4, y1 + 2.6), (x1 + 6 * f, y1 + 4)], foot, sw=1.4, sh=0.8, hatch=False)


# ---------------------------------------------------------------- level 1 to 3

def sky1():
    m = -23
    b = ell(0, 7, 27, 13, "wood", sh=2) + line(ell_d(0, 6, 21, 9), 1.0) + drum(7, 27, 11, 27, "wood", sh=1)
    b += "".join(line("M%.1f,%.1f L%.1f,%.1f" % (*on_wall(a, 7, 27, 11, 27, 0.1), *on_wall(a, 7, 27, 11, 27, 1)), 1.1) for a in (150, 120, 92, 62, 32))
    b += group(drum(0, 11, 14, 12, "leather", sh=1.6), 0, -10)
    b += "".join(line(f"M{-11.4},{y} q11.4,8.6 22.8,0", 1.3) for y in (-6.5, -3, 0.5))
    b += ell(0, -11, 18, 8.4, "wood", sh=1.4) + drum(-11, 18, -8, 18, "wood", sh=0.8) + circ(0, -13, 4, "iron", sh=1)
    b += skull(-17, 7, 4.4) + rect(11, 5, 13, 9, "crimson", sh=1.2, r=0.8) + line("M11,8 H24 M17.5,5 V14", 1.3) + brush([(18, 5), (20, 0), (24, -1)], 1.8, "#c9b58a", taper=(1, 1))
    mast, d = dish(-20, 2, -40, 11.5, "rust", 1)
    t = rect(-24, m - 3, 42, 6, "wood", sh=1.3) + line(f"M-20,{m} H16", 1.0)
    t += rect(-17, m - 11.5, 4.4, 23, "wood", sh=1) + rect(5, m - 11.5, 4.4, 23, "wood", sh=1) + circ(-19, m, 7, "iron", sh=1.5) + flat(ell_d(-19, m, 4.8, 4.8), INK) + glow(-19, m, 3, RED, PALE, 2.0)
    lay = [layer("mast", mast, 0.4), layer("dish", d, 0.5, (-20, -40), sway=0.22, sway_speed=1.6), layer("base", b, 1),
           layer("turret", t, 2, (0, m), aim=True, recoil=3)]
    for i, o in enumerate((-9, 9)):
        r = line(f"M-36,{m + o * 1.15} H-10", 3.6) + line(f"M-36,{m + o * 1.15} H-10", 1.5, tones("wood")[0])
        r += rocket(27 - 3 * i, m + o, 32 - 3 * i, 11, "crimson", "nuke" if i else "bone", "paper", band=False, fin=0.5)
        x0 = -4
        r += "".join(poly_s([(x, m + o + 5.4), (x + 3, m + o + 5.4), (x + 6, m + o - 5.4), (x + 3, m + o - 5.4)], tones("paper")[1]) for x in (x0, x0 + 8)[: 2 - i])
        r += line(f"M{x0},{m + o - 5.5} H{x0 + 14} M{x0},{m + o + 5.5} H{x0 + 14}", 1.0)
        lay.append(layer(f"rocket{i}", r, 3 + i * 0.1, (0, m), "turret", reload=(-16, 0)))
    straps = "".join(rect(x, m - 15.6, 3.2, 13, "iron", r=1, sw=1.2, sh=0.7, hatch=False) + rect(x, m + 2.6, 3.2, 13, "iron", r=1, sw=1.2, sh=0.7, hatch=False) for x in (-9.6,))
    lay.append(layer("straps", straps, 4, (0, m), "turret"))
    return {"layers": lay, "muzzles": [[29, m - 9], [26, m + 9]]}


def sky2():
    m = -29
    b = pad(30, "concrete", 2)
    b += leg(-1, -8, -4, -23, 9, 6.5, "iron", "rust") + leg(1, 8, -4, 23, 9, 6.5, "iron", "rust")
    b += group(drum(0, 12, 20, 14, "iron", sh=1.8), 0, -10)
    b += stripes(wall_d(3, 13.6, 7, 14.2), (-14, 3, 14, 14), 6.5, 0.4, "crimson", sw=1.1)
    b += ell(0, -12, 18, 8.2, "rust", sh=1.2, hatch=False) + drum(-12, 18, -8, 18.4, "rust", sh=0.8) + rivets([on_wall(a, -12, 18, -8, 18.4, 0.55) for a in (150, 120, 90, 60)], 1.0)
    un, lit = lamp(0, 21, 2.8, RED)
    b += un
    mast, d = dish(-27, 2, -50, 13.5, "steel", 2)
    t = rect(-20, m - 15, 9, 30, "gunmetal", r=1.5, sh=2) + rect(-24, m - 12, 34, 5, "iron", sh=1) + rect(-24, m + 7, 34, 5, "iron", sh=1)
    t += hawk(-4, m - 0.5, 0.80, PIG_IRON, "rust")
    lay = [layer("mast", mast, 0.4), layer("dish", d, 0.5, (-27, -50), sway=0.24, sway_speed=1.6), layer("base", b, 1), layer("lamp", lit, 1.2, (0, 21), glow=0.15, glow_speed=4),
           layer("turret", t, 4, (0, m), aim=True, recoil=4)]
    for i, o in enumerate((-17, 17)):
        lay.append(layer(f"rocket{i}", rocket(31, m + o, 45, 10, "steel"), 3 + i * 0.1, (0, m), "turret", reload=(-18, 0)))
        cl = "".join(rect(x, m + o - 6.4, 4, 12.8, "rust", r=1, sw=1.4, sh=0.8, hatch=False) for x in (-6, 8))
        lay.append(layer(f"clamp{i}", cl, 3.5, (0, m), "turret"))
    return {"layers": lay, "muzzles": [[33, m - 17], [33, m + 17]]}


def mount(level):
    """Claw-footed armoured pedestal of level 3 and up. Returns (svg, lamps svg)."""
    r = {3: 33, 4: 35, 5: 35.5}[level]
    trim = "gold"
    b = pad(r, "stone" if level < 5 else "bone", level)
    b += leg(-1, -9, -6, -27, 6, 8, "gunmetal", trim) + leg(1, 9, -6, 27, 6, 8, "gunmetal", trim)
    b += leg(-1, -8, 0, -16, 16, 7.4, "gunmetal", trim) + leg(1, 8, 0, 16, 16, 7.4, "gunmetal", trim)
    b += group(drum(0, 13, 22, 14, "gunmetal", sh=1.8), 0, -12)
    b += stripes(wall_d(2, 14.4, 6.4, 15), (-15, 2, 15, 14), 6.5, 0.4, "crimson", sw=1.2)
    b += ell(0, -15, 21, 9.6, trim, sh=1.2, hatch=False) + drum(-15, 21, -10, 21.4, "iron", sh=1) + rivets([on_wall(a, -15, 21, -10, 21.4, 0.55) for a in (155, 130, 105, 80, 55)], 1.2)
    un, lit = lamp(0, 24, 2.8, RED)
    b += un
    if level < 5:
        b += skull(0, 5, 6.6)
    return b, lit


def sky3():
    m = -35
    b, lit = mount(3)
    mast, d = dish(-31, 0, -57, 15.5, "steel", 3)
    t = rect(-24, m - 19, 11, 38, "gunmetal", r=2, sh=2.4) + rect(-28, m - 15, 42, 5.4, "iron", sh=1) + rect(-28, m + 10, 42, 5.4, "iron", sh=1)
    t += hawk(-3, m, 0.98, "bone", "gold")
    lay = [layer("mast", mast, 0.4), layer("dish", d, 0.5, (-31, -57), sway=0.24, sway_speed=1.6), layer("base", b, 1), layer("lamp", lit, 1.2, (0, 24), glow=0.15, glow_speed=4),
           layer("turret", t, 4, (0, m), aim=True, recoil=4)]
    for i, (o, x) in enumerate(((-21.5, 39), (21, 34), (-31, 28))):
        big = i < 2
        lay.append(layer(f"rocket{i}", rocket(x, m + o, 54 if big else 40, 11 if big else 8.4, "steel" if big else "iron"), 3 - i * 0.1, (0, m), "turret", reload=(-20, 0)))
    for i, f in enumerate((-1, 1)):
        cl = "".join(rect(x, m - 37 if f < 0 else m + 14, 4.6, 22 if f < 0 else 14, "gold", r=1.2, sw=1.5, sh=1.0, hatch=False) for x in (-9, 8))
        lay.append(layer(f"clamp{i}", cl, 3.5, (0, m), "turret"))
    return {"layers": lay, "muzzles": [[41, m - 21.5], [36, m + 21], [30, m - 31]]}


# ---------------------------------------------------------------- final forms

def feather_crown(y, k=1.0):
    """Crown of steel feathers with a target lens; y is its lower edge."""
    s = ""
    for x, h, a in ((-13, 11, -34), (13, 11, 34), (-8, 15, -18), (8, 15, 18), (0, 19, 0)):
        s += group(shape(smooth_d([(x - 2.6, y), (x - 3.6, y - h * 0.55), (x, y - h), (x + 3.6, y - h * 0.55), (x + 2.6, y)], True, 0.7), "gold", sw=1.5, sh=1.1, hl=1.2, hatch=False)
                   + line(f"M{x},{y} V{y - h * 0.7}", 0.9), rot=a * 0.7, about=(x, y))
    s += poly([(-14, y - 5), (0, y - 2), (14, y - 5), (13, y + 1), (0, y + 4), (-13, y + 1)], "gold", sh=1.0)
    s += circ(0, y - 1.4, 4.4, "iron", sh=0.8, hatch=False) + glow(0, y - 1.4, 2.3, RED, PALE, 1.8)
    return group(s, scale=k, about=(0, y))


def reticle():
    """Aura: a target reticle burning on the ground."""
    s = line(ell_d(0, 9, 43, 20), 4.6, RED, opacity=0.25) + line(ell_d(0, 9, 43, 20), 1.6, RED)
    for a in range(0, 360, 45):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        k = 6 if a % 90 == 0 else 3
        s += line(f"M{(43 - k * 0.4) * c:.1f},{9 + (20 - k * 0.2) * n:.1f} L{(43 + k) * c:.1f},{9 + (20 + k * 0.46) * n:.1f}", 2.4, RED)
    return s


def drones(y):
    """Winged spy eyes circling the mount; at rest they are the seal on the pedestal."""
    e = "".join(poly([(3 * f, y - 2), (11 * f, y - 7), (9 * f, y - 1), (11.5 * f, y + 1.5), (3 * f, y + 3)], "gold", sw=1.4, sh=0.8, hatch=False) for f in (-1, 1))
    e += circ(0, y, 5, "gunmetal", sw=1.6, sh=1, hatch=False) + glow(0, y, 2.7, RED, PALE, 1.7)
    return [layer(f"drone{i}", e, 25, (0, y), orbit=(46, 20), orbit_speed=1.7, orbit_phase=i * 2.0944) for i in range(3)]


def hexagon(x, y, rx, ry):
    return [(x - rx, y), (x - rx * 0.5, y - ry), (x + rx * 0.5, y - ry), (x + rx, y), (x + rx * 0.5, y + ry), (x - rx * 0.5, y + ry)]


def pod(x, y, cols, step=9.6, depth=26, mat="gunmetal", trim="gold"):
    """Honeycomb launcher: a hexagonal prism in three-quarter view, face to the right.
    cols = cells per column. Returns (svg, [[(cell x, cell y), ...] per column])."""
    cw = step * 0.8
    H = max(cols) * step / 2 + 2.6
    e = min(cols) * step / 2 + 3.4      # half height of the face's straight sides
    fw = cw * len(cols) + 3.8
    mid, l = x + fw / 2, x - depth
    s = poly([(l, y - e * 0.9), (l + fw * 0.42, y - H - 1.4), (mid, y - H - 1.4), (mid, y + H + 1.4), (l + fw * 0.42, y + H + 1.4), (l, y + e * 0.9)], mat, sh=2.6, hl=1.8)
    s += line(f"M{l},{y - e * 0.9} L{x},{y - e} M{l},{y + e * 0.9} L{x},{y + e}", 1.5) + line(f"M{l + 1},{y - e * 0.9 + 1.4} L{x},{y - e + 1.4}", 0.9, tones(mat)[0])
    s += flat(poly_d([(l, y + e * 0.9), (x, y + e), (mid, y + H + 1.4), (l + fw * 0.42, y + H + 1.4)]), INK, 0.55)
    n = max(1, int(depth // 9))
    for i in range(n):                  # hexagonal vents on the flank
        for j in (-1, 0, 1):
            hx, hy = l + 6.5 + i * 6.6, y + j * 9 + (4.5 if i % 2 else 0)
            if abs(hy - y) + 5 < e:
                s += flat(poly_d(hexagon(hx, hy, 3.9, 4.4)), INK) + flat(poly_d(hexagon(hx, hy, 2.4, 2.8)), RED if (i + j) % 2 == 0 else "#6a0b0e")
    s += poly([(x, y - e), (mid, y - H - 2), (x + fw, y - e), (x + fw, y + e), (mid, y + H + 2), (x, y + e)], trim, sh=1.6, hl=1.7, hatch=False)
    out = []
    for c, k in enumerate(cols):
        cx = x + 2.0 + cw * (c + 0.5)
        out.append([])
        for r in range(k):
            cy = y + (r - (k - 1) / 2) * step
            s += poly(hexagon(cx, cy, cw * 0.62, step * 0.5), "iron", sw=1.0, sh=0.7, hl=0.9, hatch=False) + flat(poly_d(hexagon(cx, cy, cw * 0.44, step * 0.36)), INK)
            out[-1].append((cx, cy))
    return s, out


def tips(cells, k=1.0):
    """Loaded swarm rockets looking out of their cells."""
    s = ""
    for x, y in cells:
        s += shape(f"M{x - 2 * k},{y - 3 * k} C{x + 3.4 * k},{y - 3 * k} {x + 6.4 * k},{y - 1.4 * k} {x + 8.6 * k},{y} C{x + 6.4 * k},{y + 1.4 * k} {x + 3.4 * k},{y + 3 * k} {x - 2 * k},{y + 3 * k} Z", "crimson", sw=1.2, sh=0.8, hl=0.9, hatch=False)
        s += line(f"M{x + 0.2},{y - 2.6 * k} V{y + 2.6 * k}", 1.5, "#fff6dc")
    return s


def swarm(prime):
    b, lit = mount(5 if prime else 4)
    m = -36
    hx, hy, k = (-3, m + 9, 0.94) if not prime else (-7, m + 7, 1.06)
    box, cols = pod(0, m - 20, (3, 4, 3), 9.6, 25) if not prime else pod(-13, m - 24, (3, 4, 5, 4, 3), 8.8, 21)
    neck = rect(-19, m - 12, 13, 26, "iron", r=2, sh=2)
    dx, dy = (-33, -52) if not prime else (37, -7)
    mast, d = dish(dx, 0 if not prime else 11, dy, 14 if not prime else 10.5, "steel", 3, -32 if not prime else 34)
    lay = [layer("base", b, 1), layer("lamp", lit, 1.2, (0, 24), glow=0.15, glow_speed=4), layer("neck", neck, 2, (0, m), "turret"),
           layer("mast", mast, 0.4 if not prime else 1.3), layer("dish", d, 0.5 if not prime else 1.4, (dx, dy), sway=0.24, sway_speed=1.6),
           layer("pod", box, 2.5, (0, m), "turret", fire_move=(-3, 0))]
    muz = []
    for c, cells in enumerate(cols):
        lay.append(layer(f"swarm{c}", tips(cells, 0.95), 3 + c * 0.05, (0, m), "turret", reload=(-5, 0)))
        muz += [[round(x + 9, 1), round(y, 1)] for x, y in (cells[:: max(1, len(cells) - 1)] if c % 2 else cells[1:2])]
    lay.append(layer("turret", hawk(hx, hy, k, "bone", "gold"), 4, (0, m), aim=True, recoil=3))
    if prime:
        lay += [layer("crown", feather_crown(m - 57, 0.95), 1.8, (0, m - 62), bob=1.8, bob_speed=2.2), layer("aura", reticle(), -2, (0, 9), glow=0.35, glow_speed=3)] + drones(3)
    return {"layers": lay, "muzzles": muz}


def arc_bolt(pts, w=1.6):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return line(d, w * 3.4, RED, opacity=0.25) + line(d, w * 1.5, RED) + line(d, w * 0.6, "#ffffff")


def thunder(prime):
    b, lit = mount(5 if prime else 4)
    m = -40 if not prime else -43
    w = 25 if not prime else 30
    h = w / 2
    x0, x1 = (-36, 20) if not prime else (-42, 22)
    k = 1.06 if not prime else 1.26
    # the missile: a winged body with the hawk skull for a nose
    r = rect(x0 - 5, m - h * 0.62, 8, h * 1.24, "iron", r=1.5, sh=1.6) + flat(ell_d(x0 - 5, m, 2.6, h * 0.42), "#7a0a14") + glow(x0 - 5.5, m, 2.6, RED, PALE, 1.8)
    def wing(f, y0):
        p = [(14, 0), (-6, 13), (-19, 27), (-32, 34), (-28, 25), (-36, 24), (-29, 17), (-35, 13), (-25, 8), (-22, 0)]
        q = [(x * (1.0 if not prime else 1.12) + 2, y0 + f * v * (0.86 if not prime else 1.0)) for x, v in p]
        g = poly(q, "crimson", sh=2, hl=1.6)
        for i in (3, 5, 7):             # feather quills
            (ax, ay), (bx, by) = (q[0][0] - 12 - i, q[0][1] + f * 3), q[i]
            g += line(f"M{ax:.1f},{ay:.1f} L{bx + 2:.1f},{by - f:.1f}", 3.6 if prime else 1.3)
            if prime:
                g += line(f"M{ax:.1f},{ay:.1f} L{bx + 2:.1f},{by - f:.1f}", 1.7, tones("bone")[1])
        return g
    for f in (-1, 1):
        r += poly([(x0 + 11, m + f * h * 0.8), (x0 - 1, m + f * (h + 9)), (x0 - 10, m + f * (h + 9)), (x0 - 1, m + f * h * 0.6)], "blood", sh=1.4, hl=1.2)
    r += wing(-1, m - h * 0.7)
    r += rect(x0, m - h, x1 - x0, w, "steel" if not prime else "gunmetal", r=2, sh=3.6, hl=1.9)
    r += rect(x0 + 4, m - h - 0.6, 4.6, w + 1.2, "gold", sh=1.2, hatch=False)
    r += stripes(poly_d([(-6, m - h), (0, m - h), (0, m + h), (-6, m + h)]), (-6, m - h, 0, m + h), 8, 0.25, "nuke", sw=0.9)
    r += line(f"M{x0 + 11},{m - h + 3} H-8", 0.9) + rivets([(x0 + 14 + i * 6, m - h + 5.4) for i in range(3)], 1.0)
    r += wing(1, m + h * 0.35)
    r += hawk(x1 - 1, m - 0.5, k, "bone", None)
    r += poly([(x1 - 13 * k, m - 9 * k), (x1 - 7 * k, m - 13.4 * k), (x1 - 6 * k, m + 11 * k), (x1 - 12 * k, m + 8 * k)], "gold", sh=1.4, hatch=False)
    # launch cradle
    c = rect(x0 + 2, m + h + 3, 58 if not prime else 66, 6.4, "iron", sh=1.4) + stripes(poly_d([(14, m + h + 4), (24, m + h + 4), (24, m + h + 8.4), (14, m + h + 8.4)]), (14, m + h + 4, 24, m + h + 8.4), 5, 1, "nuke", sw=0.8)
    c += rect(x0 - 13, m - h - 3, 7, w + 14, "gunmetal", r=2, sh=1.8) + stripes(poly_d([(x0 - 12, m - 6), (x0 - 7, m - 6), (x0 - 7, m + 7), (x0 - 12, m + 7)]), (x0 - 12, m - 6, x0 - 7, m + 7), 7, 0.3, "nuke", sw=0.8)
    c += poly([(x0 - 8, m + h + 9), (x0 - 8, m + h - 1), (x0 + 3, m + h + 2.6), (x0 + 3, m + h + 9)], "iron", sh=1)
    c += circ(-5, m + 5, 14, "gunmetal", sh=3) + circ(-5, m + 5, 9, "iron", sh=1.6) + flat(ell_d(-5, m + 5, 6, 6), INK) + glow(-5, m + 5, 3.8, RED, PALE, 1.7)
    claws = ""
    for x in (-19, 10) if not prime else (-22, 12):
        claws += shape(smooth_d([(x - 4, m + h + 9), (x - 4.6, m + h * 0.7), (x - 1.6, m + h * 0.12), (x + 2, m - h * 0.12), (x + 2.8, m + h * 0.5), (x + 5, m + h + 9)], True, 0.7), "gold", sw=1.6, sh=1.3, hl=1.3, hatch=False)
        claws += circ(x, m + h + 6, 3.4, "iron", sw=1.4, sh=0.9, hatch=False)
    y = m + h + 6
    mast, d = dish(37, 11, -7, 10.5, "steel", 3, 34)
    lay = [layer("base", b, 1), layer("lamp", lit, 1.2, (0, 24), glow=0.15, glow_speed=4), layer("turret", c, 2, (0, m), aim=True, recoil=7),
           layer("missile", r, 3, (0, m), "turret", reload=(-26, 0)), layer("claws", claws, 4, (0, m), "turret", fire_move=(0, 4)),
           layer("mast", mast, 1.3), layer("dish", d, 1.4, (37, -7), sway=0.24, sway_speed=1.6)]
    if prime:
        z1 = arc_bolt([(-34, m - h - 2), (-28, m - h - 9), (-24, m - h - 4), (-17, m - h - 12), (-12, m - h - 5), (-5, m - h - 9), (0, m - h - 1)])
        z2 = arc_bolt([(2, m + h + 1), (8, m + h - 6), (13, m + h + 1), (19, m + h - 5), (24, m + h + 4), (31, m + h - 1)])
        lay += [layer("spark_a", z1, 5, (-17, m - h - 4), "turret", glow=0.0, glow_speed=9, reload=(-26, 0)), layer("spark_b", z2, 5.1, (14, m + h), "turret", glow=0.0, glow_speed=7, reload=(-26, 0)),
                layer("crown", feather_crown(m - 47, 0.95), 1.8, (0, m - 52), bob=1.8, bob_speed=2.2), layer("aura", reticle(), -2, (0, 9), glow=0.35, glow_speed=3)] + drones(3)
    return {"layers": lay, "muzzles": [[round(x1 + 40 * k, 1), m]]}


STATES = {"1": lambda: fit(sky1(), 0.82), "2": lambda: fit(sky2(), 0.80), "3": lambda: fit(sky3(), 0.82),
          "4a": lambda: fit(swarm(False), 0.87), "5a": lambda: fit(swarm(True), 0.86),
          "4b": lambda: fit(thunder(False), 0.89), "5b": lambda: fit(thunder(True), 0.88)}
