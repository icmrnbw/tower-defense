"""Amplifier: a rune obelisk that howls through siren horns -> War Totem / Treasury Beacon.

The obelisk, its floating hoop, the candles and the gold runes stay in every state. 4a nails a horned skull,
blades, banners and drums to it; 4b lets a greedy idol swallow it.
"""
import math

from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, flat, glow, group, limb, line, mix, poly, poly_d, poly_s, rect, rivets, shape,
                 skull, tones, tube)
from towers.prism import burst, chain, crystal, halo, horn, orbiter

GOLD = "#ffe27a"
WAR = "#ff5a1e"
GEM = "#2fe6c0"
GEM_TONES = dict(tl="#b8ffe9", tm="#ffffff", tr="#1fa88c", ml="#6ff5d4", mm="#c4fff0", mr="#0f6e5e", bl="#22b496", bm="#7cf7da", br="#063a33")
GLYPHS = ("M0,-1 V1 M0,-1 L.8,-.3 L0,.2", "M-.6,-1 V1 M.6,-1 V1 M-.6,-.3 L.6,.4", "M0,1 V-1 M-.7,-.3 L0,-1 L.7,-.3", "M-.5,-1 L.6,0 L-.5,1",
          "M0,-1 V1 M-.7,-.6 L.7,.3", "M-.7,1 L0,-1 L.7,1 M-.4,.3 H.4")


def local(ox, oy, deg):
    """Map (along, across) to the drawing, so that turned pieces are still lit from the upper left."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda x, y: (ox + x * c - y * s, oy + x * s + y * c)


# ------------------------------------------------------------------ pieces

def obelisk(cx, yb, yt, wb, wt, cap, mat, trim=None, e=0.28):
    """Two lit faces and a pointed cap. wb, wt are half widths at the bottom and top."""
    light, mid, deep = tones(mat)
    A, B, C = (cx - wb, yb - 2), (cx + e * wb, yb + 2.4), (cx + wb, yb - 2.4)
    D, E, F = (cx - wt, yt), (cx + e * wt, yt + 1.6), (cx + wt, yt - 0.4)
    T = (cx + 0.1 * wt, yt - cap)
    s = f'<path d="{poly_d([A, B, C, F, T, D])}" fill="{INK}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
    s += poly_s([A, B, E, D], mid) + poly_s([B, C, F, E], mix(mid, deep, 0.62)) + flat(poly_d([B, C, F, E]), "url(#hatch45)", 0.6)
    s += poly_s([C, F, (F[0] - wt * 0.2, F[1]), (C[0] - wb * 0.24, C[1] + 0.6)], INK)
    s += poly_s([D, E, T], light) + poly_s([E, F, T], mix(mid, deep, 0.4))
    s += poly_s([A, D, (D[0] + 1.4, D[1]), (A[0] + 1.7, A[1] + 0.4)], light)
    edge = f"M{B[0]:.2f},{B[1]:.2f} L{E[0]:.2f},{E[1]:.2f} L{T[0]:.2f},{T[1]:.2f} M{D[0]:.2f},{D[1]:.2f} L{E[0]:.2f},{E[1]:.2f} L{F[0]:.2f},{F[1]:.2f}"
    if trim:
        s += line(edge, 3.4) + line(edge, 1.7, tones(trim)[1]) + line(f"M{D[0]:.2f},{D[1]:.2f} L{E[0]:.2f},{E[1]:.2f}", 0.8, tones(trim)[0])
    else:
        s += line(edge, 1.1)
    return s


def strap(cx, y, w, h, mat, e=0.28):
    """Metal band folded round the obelisk."""
    return shape(poly_d([(cx - w, y), (cx + e * w, y + 3), (cx + w, y - 0.4), (cx + w, y + h - 0.4), (cx + e * w, y + h + 3), (cx - w, y + h)]), mat, sh=1, hl=0.8, hatch=False, sw=1.4)


def runes(cx, ys, size, color, w=1.7, first=0):
    s = ""
    for i, y in enumerate(ys):
        g = GLYPHS[(i + first) % len(GLYPHS)]
        s += (f'<g transform="translate({cx},{y}) skewY(9) scale({size * 0.92},{size})">' + line(g, w * 3.6 / size, color, opacity=0.25) + line(g, (w + 1.6) / size, INK)
              + line(g, w / size, color) + line(g, w * 0.4 / size, "#ffffff") + "</g>")
    return s


def carved(cx, ys, size, w=1.7, first=0):
    """The same runes cut into the stone, unlit: they stay when the glow fades."""
    return "".join(f'<g transform="translate({cx},{y}) skewY(9) scale({size * 0.92},{size})">' + line(GLYPHS[(i + first) % len(GLYPHS)], (w + 1.6) / size, INK) + "</g>"
                   for i, y in enumerate(ys))


def siren(x, y, deg, length, r, mat, sound=GOLD):
    """Siren horn blaring along deg. The mouth is turned a little to the viewer."""
    q = local(x, y, deg)
    up = [q(0, -2.2), q(length * 0.45, -r * 0.34), q(length * 0.8, -r * 0.62), q(length, -r)]
    dn = [q(length, r), q(length * 0.8, r * 0.62), q(length * 0.45, r * 0.34), q(0, 2.2)]
    s = blob(up + dn, mat, tension=0.55, sh=1.3, hl=1.1, hatch=False)
    m = q(length, 0)
    s += ell(m[0], m[1], r * 0.5, r * 1.06, mat, rot=deg, sh=0.7, hl=0.9, hatch=False) + flat(ell_d(m[0], m[1], r * 0.32, r * 0.8, deg), INK)
    b = q(length - 0.6, 0)
    s += flat(ell_d(b[0], b[1], r * 0.2, r * 0.48, deg), sound) + flat(ell_d(b[0], b[1], r * 0.1, r * 0.24, deg), "#ffffff")
    c = q(length * 0.3, 0)
    return s + circ(c[0], c[1], 1.3, "iron", sw=0.9, sh=0.4, hl=0.4, hatch=False)


def waves(x, y, deg, r, n, color=GOLD):
    """Howl: comic sound arcs in front of a horn."""
    q, s = local(x, y, deg), ""
    for i in range(n):
        d, h = 4.6 * (i + 1), r * (0.62 + 0.3 * i)
        pts = [q(d - 1.8, -h), q(d + 0.9, -h * 0.5), q(d + 1.7, 0), q(d + 0.9, h * 0.5), q(d - 1.8, h)]
        s += brush(pts, 3.6) + brush(pts, 1.9, color)
    return s


def hoop(cx, cy, rx, ry, h, mat, front, rot=0, marks=None):
    """Half of a flat floating band. The rear half shows its dark inside."""
    if front:
        d = f"M{cx - rx},{cy} A{rx},{ry} 0 0 0 {cx + rx},{cy} V{cy + h} A{rx},{ry} 0 0 1 {cx - rx},{cy + h} Z"
        s = shape(d, mat, sh=0.9, hl=0.9, hatch=False, sw=1.5)
        for i, a in enumerate((150, 122, 90, 58, 30) if marks else ()):
            x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + h / 2
            s += (f'<g transform="translate({x:.2f},{y:.2f}) scale({h * 0.32 * (0.5 + 0.5 * math.sin(math.radians(a))):.2f},{h * 0.32:.2f})">'
                  + line(GLYPHS[i], 1.0, INK) + line(GLYPHS[i], 0.5, marks) + "</g>")
    else:
        light, mid, deep = tones(mat)
        d = f"M{cx - rx},{cy} A{rx},{ry} 0 0 1 {cx + rx},{cy} V{cy + h} A{rx},{ry} 0 0 0 {cx - rx},{cy + h} Z"
        s = shape(d, (mid, deep, deep), sh=0, hl=0.7, hatch=False, sw=1.5)
    return group(s, rot=rot, about=(cx, cy))


def candle(x, y, h, w=4.6):
    s = rect(x - w / 2, y - h, w, h, "bone", r=1, sh=0.9, hl=0.8, hatch=False, sw=1.3) + blob([(x - w * 0.8, y - 0.6), (x, y - 1.8), (x + w * 0.8, y - 0.6), (x, y + 1.4)], "bone", sh=0.5, hatch=False, sw=1.1)
    return s + line(f"M{x - w * 0.2},{y - h + 0.6} V{y - h * 0.45}", 1.5, "#fff6dc") + line(f"M{x},{y - h - 2} V{y - h}", 1.1)


def flame(x, y, s, outer="#ff9a1e", inner="#fff0a0"):
    """Hard comic flame standing on (x, y)."""
    out = f'<circle cx="{x}" cy="{y - s * 0.9}" r="{min(s * 2.1, 9 + s * 0.4):.2f}" fill="{outer}" opacity="0.2"/>'
    out += blob([(x, y), (x - s * 0.72, y - s * 0.6), (x - s * 0.4, y - s * 1.4), (x + s * 0.12, y - s * 2.5), (x + s * 0.3, y - s * 1.6), (x + s * 0.74, y - s * 0.7)], outer, sh=0, hl=0, sw=1.1, hatch=False)
    return out + flat(f"M{x},{y - s * 0.1} Q{x - s * 0.62},{y - s * 0.7} {x + s * 0.02},{y - s * 1.6} Q{x + s * 0.55},{y - s * 0.7} {x},{y - s * 0.1} Z", inner)


def hanging(x, y, n, s, step=3.7):
    """Skull on a chain, hanging from (x, y)."""
    pts = [(x + 0.5 * (-1) ** i, y + step * i) for i in range(n + 1)]
    return chain(pts, 1.6) + skull(x, y + step * n + s * 0.85, s)


# ------------------------------------------------------------------ bases

def base(level):
    if level == 1:  # coffin lid sawn to fit the pad, with the stone wedged into it
        s = blob([(-29, 5), (-22, -3), (-6, -6), (14, -5), (27, 0), (30, 8), (21, 16), (4, 20), (-16, 18), (-27, 12)], ("#c89560", "#7d5030", "#3a2010"), tension=0.5, sh=1.7)
        s += line("M-28,6 Q0,9 29,6 M-24,12.6 Q0,16 26,12.4", 1.3) + brush([(-22, 9), (-13, 10), (-6, 9.6)], 1.1) + brush([(8, 12), (16, 11), (22, 11.4)], 1.1)
        s += rivets([(-24, 8.6), (25, 8.4), (-4, 18), (8, 18)], 1, "iron")
        return s + ell(0, 5, 14, 5.4, ("#4a3524", "#241710", "#120b07"), sh=0.8, hl=0.6, hatch=False, sw=1.2)
    if level == 2:
        s = ell(0, 8, 30, 13, "iron", sh=2)
        s += blob([(-23, 7), (-19, -4), (19, -4), (23, 7), (12, 14), (-12, 14)], "stone", tension=0.4, sh=2.2)
        s += brush([(6, 3), (9, 7), (7, 12)], 1.4) + line("M-22,3 Q0,12 22,3", 1.0)
        s += tube("M-24.5,7 Q-12,15.5 0,15.5 Q12,15.5 24.5,7", 2.8, "rust", sw=1.3) + rivets([(-15, 13), (-5, 15.6), (6, 15.6), (16, 12.6)], 1.1)
        return s + ell(0, -4, 20, 7.6, "stone", sh=1.6)
    s = ell(0, 9, 35, 15, "obsidian", sh=1.9)
    s += blob([(-28, 7), (-24, -6), (24, -6), (28, 7), (14, 16), (-14, 16)], "iron", tension=0.4, sh=2)
    for x in (-19, 19):
        s += poly([(x - 5.5, 11.5), (x - 4.6, -3), (x + 4.6, -3), (x + 5.5, 11.5)], "steel", sh=1.1)
    s += tube("M-28,8 Q-14,18 0,18 Q14,18 28,8", 2.6, "gold", sw=1.3)
    return s + ell(0, -6, 25, 9.4, "obsidian", sh=1.8) + line(ell_d(0, -6.2, 20, 6.8), 2.8) + line(ell_d(0, -6.2, 20, 6.8), 1.5, tones("gold")[1])


def ring_pair(name, cx, cy, rx, ry, h, mat, rot, z, bob, speed, phase, marks=None):
    kw = dict(bob=bob, bob_speed=speed, bob_phase=phase)
    return [layer(name + "_back", hoop(cx, cy, rx, ry, h, mat, False, rot), -1 + z * 0.01, (cx, cy), **kw),
            layer(name + "_front", hoop(cx, cy, rx, ry, h, mat, True, rot, marks), 4 + z * 0.01, (cx, cy), **kw)]


# ------------------------------------------------------------------ levels 1 to 3

def flames(lights, z=5, **kw):
    """Animated candle flames for lights = [(x, y, candle height, flame size)]."""
    return [layer(f"flame{i}", flame(x, y - h - 0.6, f, **kw), z + i * 0.1, (x, y - h), pulse=0.14, pulse_speed=9 + i, sway=0.12, sway_speed=5 + i * 0.4)
            for i, (x, y, h, f) in enumerate(lights)]


def candles(lights):
    return "".join(candle(x, y, h) for x, y, h, _ in lights)


def level1():
    stone = group(obelisk(0, 5, -23, 11, 8, 9.5, "stone") + brush([(-9, -20), (-5, -18), (-6, -14)], 1.2) + brush([(6, -21), (4, -15), (7, -10)], 1.2), rot=-4, about=(0, 5))
    d = "M-11,-0.6 L3.6,3.4 L11.4,-1 M-10.8,2.4 L3.8,6.4 L11.6,2"
    tip = (-2.2, -33.5)
    lights = ((-20, 8, 8.5, 2.8), (-13.5, 13, 5.5, 2.3))
    layers = [layer("horn", siren(5, -18, -28, 19, 7.6, "rust"), -2, (5, -18), sway=0.05, sway_speed=9),
              layer("wave", waves(22.6, -27.5, -28, 7, 2), -1.5, (22, -27), glow=0.15, glow_speed=5, pulse=0.12, pulse_speed=5),
              layer("base", base(1) + stone + line(d, 3.4) + line(d, 1.7, "#d3b27a") + carved(-5.2, (-15.5,), 5, 2.2) + candles(lights) + skull(18, 9, 5), 0),
              layer("runes", runes(-5.2, (-15.5,), 5, GOLD, 2.2), 2, (-5, -15), glow=0.45, glow_speed=2.4),
              layer("tip", halo(*tip, 9, 9, GOLD) + glow(*tip, 2.8, GOLD), 3, tip, pulse=0.14, pulse_speed=3)]
    layers += flames(lights) + ring_pair("hoop", 0, -8, 18.5, 5.4, 4, "iron", -9, 0, 1.6, 1.8, 0)
    return {"layers": layers, "muzzles": [list(tip)]}


def level2():
    body = obelisk(0, 0, -33, 12, 8.6, 10.5, "stone") + strap(0, -31, 9.2, 4, "rust") + strap(0, -6, 11.6, 4.4, "rust")
    body += rivets([(-6, -28.2), (-1, -26.8), (-7, -3), (-1, -1.2)], 0.9) + brush([(8, -26), (5, -19), (8.4, -13)], 1.2)
    tip = (0.9, -43.5)
    lights = ((-22, 2, 9.5, 3), (-15.5, 7, 6, 2.5))
    layers = [layer("horn_r", siren(5, -24, -30, 22, 8.8, "rust"), -2, (5, -24), sway=0.05, sway_speed=9),
              layer("horn_l", siren(-5, -21, 207, 20, 7.6, "iron"), -2.1, (-5, -21), sway=0.05, sway_speed=9, sway_phase=1.5),
              layer("wave_r", waves(25, -35.6, -30, 8, 2), -1.5, (24, -35), glow=0.15, glow_speed=5, pulse=0.12, pulse_speed=5),
              layer("wave_l", waves(-23.6, -30.4, 207, 7, 1), -1.6, (-23, -30), glow=0.15, glow_speed=5, pulse=0.12, pulse_speed=5),
              layer("base", base(2) + body + carved(-4.8, (-18.6,), 5.2, 2.2, 2) + carved(-7, (7.4,), 3, 1.5, 4) + carved(0.6, (8.4,), 3, 1.5, 1) + carved(8, (7.6,), 3, 1.5, 3) + candles(lights), 0),
              layer("runes", runes(-4.8, (-18.6,), 5.2, GOLD, 2.2, 2) + runes(-7, (7.4,), 3, GOLD, 1.5, 4) + runes(0.6, (8.4,), 3, GOLD, 1.5, 1) + runes(8, (7.6,), 3, GOLD, 1.5, 3), 2, (-4, -14), glow=0.45, glow_speed=2.4),
              layer("tip", halo(*tip, 11, 11, GOLD) + glow(*tip, 3.2, GOLD), 3, tip, pulse=0.14, pulse_speed=3)]
    layers += flames(lights) + ring_pair("hoop", 0, -13, 21, 6.2, 4.8, "iron", 8, 0, 1.8, 1.8, 0, GOLD)
    layers += [layer("skull", hanging(18.6, -6, 2, 5.4), 4.5, (18.6, -6), "hoop_front", sway=0.18, sway_speed=2.2)]
    return {"layers": layers, "muzzles": [list(tip)]}


def level3():
    body = obelisk(0, -2, -43, 13.6, 9.4, 12.5, "obsidian", "gold")
    tip = (0.9, -56)
    lights = ((-27, 0, 9.5, 3), (-20.5, 5.5, 6.5, 2.6), (26, 2, 8.5, 2.9), (19.5, 7, 5, 2.3))
    layers = [layer("rays", halo(*tip, 15, 15, GOLD) + burst(*tip, 5, 21, 10, (GOLD, "#ffffff", "#ffb02e"), 0.2, 15), -4, tip, spin=0.4, glow=0.5, glow_speed=2.4)]
    for name, x, y, deg, z in (("horn_r", 5, -31, -33, -2), ("horn_l", -5, -30, 211, -2.1)):
        layers.append(layer(name, siren(x, y, deg, 26, 10, "brass"), z, (x, y), sway=0.04, sway_speed=9, sway_phase=z))
    for name, x, y, deg in (("wave_r", 27.6, -45.8, -33), ("wave_l", -28, -44, 211)):
        layers.append(layer(name, waves(x, y, deg, 9.6, 2), -1.5, (x, y), glow=0.15, glow_speed=5, pulse=0.12, pulse_speed=5))
    layers += [layer("base", base(3) + body + carved(-5.4, (-34.6, -22.4), 5.2, 2.2) + candles(lights) + skull(0, 8, 7), 0),
               layer("runes", runes(-5.4, (-34.6, -22.4), 5.2, GOLD, 2.2), 2, (-4, -28), glow=0.45, glow_speed=2.4),
               layer("tip", glow(*tip, 3.8, GOLD), 3, tip, pulse=0.14, pulse_speed=3),
               layer("skull_l", hanging(-22, -33, 1, 5), -0.5, (-22, -33), "horn_l", sway=0.18, sway_speed=2.2),
               layer("skull_r", hanging(22.5, -34, 2, 5), -0.5, (22.5, -34), "horn_r", sway=0.18, sway_speed=2.0, sway_phase=1.2)]
    layers += flames(lights) + ring_pair("hoop", 0, -13, 24.5, 6.6, 5.6, "gold", -6, 0, 2.0, 1.7, 0, INK)
    return {"layers": layers, "muzzles": [list(tip)]}


# ------------------------------------------------------------------ 4a / 5a: War Totem

def sword(x, y, deg, length, w, mat="steel"):
    """Broad notched war blade from its grip at (x, y)."""
    q = local(x, y, deg)
    s = line("M%.2f,%.2f L%.2f,%.2f" % (*q(-9, 0), *q(6, 0)), 5.6) + line("M%.2f,%.2f L%.2f,%.2f" % (*q(-9, 0), *q(6, 0)), 2.6, "#5e3a22")
    e = [q(4, -w * 0.36), q(length * 0.6, -w * 0.46), q(length * 0.7, -w * 0.62), q(length, 0), q(length * 0.7, w * 0.62), q(length * 0.6, w * 0.46), q(length * 0.56, w * 0.44), q(length * 0.545, w * 0.16), q(length * 0.52, w * 0.43), q(4, w * 0.36)]
    s += poly(e, mat, sh=0.9, hl=0.9, hatch=False) + line("M%.2f,%.2f L%.2f,%.2f" % (*q(8, 0), *q(length * 0.86, 0)), 1.9, tones(mat)[2])
    s += poly([q(2, -w * 0.95), q(5.4, -w * 0.8), q(5.4, w * 0.8), q(2, w * 0.95)], "gold", sh=0.8, hatch=False, sw=1.4)
    return s + circ(*q(-9.5, 0), 2.3, "gold", sh=0.6, hatch=False, sw=1.2)


def banner(x, y, w, h, side, mark=True):
    """Torn war banner hanging from (x, y)."""
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w * 0.54, y + h * 0.5), (x + w * 0.46, y + h * 0.92), (x + w * 0.22, y + h * 0.78), (x + w * 0.06, y + h * 1.06),
           (x - w * 0.16, y + h * 0.82), (x - w * 0.44, y + h), (x - w * 0.52, y + h * 0.5)]
    s = blob(pts, "crimson", tension=0.25, sh=1.6, hl=1.0, hatch=True)
    s += brush([(x + side * w * 0.24, y + 2), (x + side * w * 0.3, y + h * 0.4), (x + side * w * 0.2, y + h * 0.7)], 1.4)
    if mark:  # black hand-painted rune
        s += f'<g transform="translate({x},{y + h * 0.42}) scale({w * 0.3})">' + line("M0,-1 V1 M-.8,-.5 L0,-1.1 L.8,-.5 M-.6,.4 L.6,.4", 0.55, INK) + "</g>"
    return s + rect(x - w * 0.62, y - 2, w * 1.24, 3.6, "gold", r=1, sh=0.8, hatch=False, sw=1.4)


def drum(x, y, r, h):
    """War drum with a stretched hide."""
    s = blob([(x - r, y - h), (x + r, y - h), (x + r * 1.04, y - h * 0.4), (x + r * 0.8, y + r * 0.3), (x, y + r * 0.46), (x - r * 0.8, y + r * 0.3), (x - r * 1.04, y - h * 0.4)], "crimson", tension=0.5, sh=1.6)
    z = [(x + r * q, y - h * 0.62 + r * 0.42 * math.sqrt(max(0, 1 - q * q)) + (h * 0.62 if i % 2 else 0)) for i, q in enumerate((-0.94, -0.62, -0.28, 0.08, 0.42, 0.72, 0.95))]
    s += line("M" + " L".join(f"{a:.2f},{b:.2f}" for a, b in z), 2.6) + line("M" + " L".join(f"{a:.2f},{b:.2f}" for a, b in z), 1.2, "#e8dcc0")
    hide = ell(x, y - h, r * 1.06, r * 0.46, "bone", sh=0.8, hl=0.8, hatch=False)
    return s + hide + line(ell_d(x, y - h, r * 1.06, r * 0.46), 1.0, tones("gold")[1]) + flat(ell_d(x + r * 0.1, y - h + 0.4, r * 0.42, r * 0.17), tones("bone")[2])


def war_skull(cx, cy, s, glow_c=WAR):
    """Horned skull that bellows. Returns (skull, jaw); the jaw goes behind."""
    def p(x, y):
        return cx + x * s, cy + y * s
    jaw = blob([p(-0.62, 0.35), p(-0.56, 1.0), p(-0.26, 1.42), p(0.26, 1.42), p(0.56, 1.0), p(0.62, 0.35)], "bone", tension=0.6, sh=s * 0.1, hatch=False)
    jaw += flat(poly_d([p(-0.42, 0.3), p(-0.36, 1.0), p(0.36, 1.0), p(0.42, 0.3)]), INK) + flat(ell_d(cx, cy + s * 0.82, s * 0.3, s * 0.2), glow_c) + flat(ell_d(cx, cy + s * 0.88, s * 0.16, s * 0.1), "#fff0a0")
    jaw += "".join(poly([p(x - 0.09, 1.1), p(x, 1.1 - h), p(x + 0.09, 1.1)], "bone", sh=0, hl=0, sw=0.6, hatch=False) for x, h in ((-0.36, 0.42), (-0.13, 0.2), (0.11, 0.2), (0.34, 0.42)))
    out = ""
    for k in (-1, 1):
        out += horn([p(k * 0.6, -0.62), p(k * 1.5, -0.72), p(k * 2.15, -1.3), p(k * 2.0, -2.25)], s * 0.72, 0.4, ("#8a7c86", "#4a3f4a", "#1d171f"), sh=s * 0.08)
        out += "".join(brush([p(k * a, b), p(k * (a + 0.05), b + 0.5)], 1.3) for a, b in ((1.0, -0.98), (1.35, -1.02), (1.68, -1.2)))
    out += blob([p(-0.92, -0.2), p(-0.74, -0.86), p(0, -1.12), p(0.74, -0.86), p(0.92, -0.2), p(0.78, 0.22), p(0.5, 0.36), p(0.42, 0.72), p(-0.42, 0.72), p(-0.5, 0.36), p(-0.78, 0.22)], "bone", sh=s * 0.12, hl=s * 0.12, hatch=False)
    for k in (-1, 1):
        out += poly_s([p(k * 0.12, -0.02), p(k * 0.72, -0.42), p(k * 0.74, 0.0), p(k * 0.44, 0.22), p(k * 0.16, 0.18)], INK) + glow(*p(k * 0.42, -0.04), s * 0.13, glow_c, "#fff0a0", 2.4)
        out += brush([p(k * 0.08, -0.12), p(k * 0.4, -0.4), p(k * 0.82, -0.56)], s * 0.2)
    out += poly_s([p(0, 0.12), p(-0.14, 0.42), p(0.14, 0.42)], INK)
    out += "".join(line("M%.2f,%.2f L%.2f,%.2f" % (*p(x, 0.5), *p(x, 0.72)), max(0.7, s * 0.07)) for x in (-0.28, -0.09, 0.1, 0.29))
    for k in (-1, 1):
        out += poly([p(k * 0.46, 0.5), p(k * 0.4, 1.02), p(k * 0.28, 0.6)], "bone", sh=0.4, sw=1.0, hatch=False)
    return out, jaw


def totem(prime):
    k = 1.2 if prime else 1.0
    top = -58 if prime else -48
    body = obelisk(0, -2, top, 13.6, 9, 12, "obsidian", "gold") + strap(0, -8 if prime else -7, 13.4, 4.4, "gold")
    face = (0, -40) if prime else (0, -33)
    skl, jaw = war_skull(*face, 12.4 * k)
    bar = -46 if prime else -38
    x = 25 * k
    tip = (0.9, top - 13)
    layers = [layer("sword_r", sword(-17 * k, 0, -54, 92 * k, 11 * k), -3, (0, -26), bob=1.0, bob_speed=1.6),
              layer("sword_l", sword(17 * k, 0, -126, 92 * k, 11 * k), -3.1, (0, -26), bob=1.0, bob_speed=1.6, bob_phase=1.5),
              layer("banner_l", banner(-x, bar, 14 * k, 31 * k, -1), -1, (-x, bar), sway=0.07, sway_speed=2.0),
              layer("banner_r", banner(x, bar + 1, 14 * k, 27 * k, 1), -1.1, (x, bar + 1), sway=0.07, sway_speed=2.0, sway_phase=1.3),
              layer("base", tube(f"M{-x - 5},{bar - 1} Q0,{bar - 5} {x + 5},{bar}", 3.4, "wood", sw=1.5) + base(3) + body + skull(0, 9, 6.4), 0),
              layer("runes", runes(face[0] + 0.4, (face[1] - 9.6 * k,), 3.1 * k, WAR, 1.7, 2), 3.6, face, "skull", glow=0.4, glow_speed=3),
              layer("fire", flame(tip[0], top - 6 - 10 * prime, 6 if not prime else 11.5, WAR, "#ffd84a"), 1.3, (tip[0], top - 6 - 10 * prime), pulse=0.10, pulse_speed=8, sway=0.08, sway_speed=4),
              layer("jaw", jaw, 3, face, bob=1.6, bob_speed=7),
              layer("skull", skl + carved(face[0] + 0.4, (face[1] - 9.6 * k,), 3.1 * k, 1.7, 2), 3.5, face, bob=0.5, bob_speed=7, bob_phase=2.0),
              layer("drum_l", drum(-25, 10, 10 * k, 11 * k), 5, (-25, 10), pulse=0.06, pulse_speed=8),
              layer("drum_r", drum(25, 11, 9 * k, 10 * k), 5.1, (25, 11), pulse=0.06, pulse_speed=6.3)]
    layers += ring_pair("hoop", 0, -13, 23, 6, 5, "gold", -5, 0, 1.6, 1.7, 0, "#7a0a14")
    if prime:
        for sgn in (-1, 1):
            layers.append(layer("torch_l" if sgn < 0 else "torch_r", flame(sgn * (x + 4), bar - 3, 4.6, WAR, "#ffd84a"), 1, (sgn * (x + 4), bar - 3), pulse=0.12, pulse_speed=9 + sgn, sway=0.1, sway_speed=5))
        layers.append(aura(WAR))
        layers.append(layer("crown", blade_crown(-73), 1.4, (0, -73), bob=1.8, bob_speed=2.2))
        for name, sx, deg in (("siren_l", -8, 193), ("siren_r", 8, -11)):  # the old horns, louder
            layers.append(layer(name, siren(sx, -23, deg, 34, 10, "brass", "#ffb02e"), -0.5, (sx, -23), sway=0.05, sway_speed=9, sway_phase=sx))
            q = local(sx, -23, deg)
            layers.append(layer("wave" + name[-2:], waves(*q(38, 0), deg, 10, 2, "#ffb02e"), -0.4, q(38, 0), glow=0.15, glow_speed=6, pulse=0.12, pulse_speed=6))
        for i in range(3):
            layers.append(orbiter(f"wisp{i}", lambda x, y: flame(x, y + 3, 3.4, WAR, GOLD), 7, (0, 6), RING, 1.2, 90 + 120 * i))
    return {"layers": layers, "muzzles": [list(face)]}


RING = (45, 20)


def aura(color):
    return layer("aura", line(ell_d(0, 6, *RING), 5.4, color, opacity=0.28) + line(ell_d(0, 6, *RING), 2, color), -5, (0, 6), glow=0.35, glow_speed=3)


def blade_crown(y):
    """Floating crown made of sword tips."""
    s = ""
    for dx, dy, deg, n, w in ((-11, 0, -116, 11, 5.4), (11, 0, -64, 11, 5.4), (-6, 2, -102, 15, 6), (6, 2, -78, 15, 6), (0, 3, -90, 20, 7.4)):
        q = local(dx, y + dy, deg)
        s += poly([q(0, -w / 2), q(n * 0.7, -w / 2), q(n, 0), q(n * 0.7, w / 2), q(0, w / 2)], "steel", sh=0.9, hatch=False, sw=1.5)
    s += shape(f"M-15,{y} Q0,{y + 8} 15,{y} L14,{y + 6} Q0,{y + 13} -14,{y + 6} Z", "gold", sh=1.1, hatch=False)
    return s + glow(0, y + 7.4, 2.2, WAR, "#fff0a0")


# ------------------------------------------------------------------ 4b / 5b: Treasury Beacon

TARNISH = ("#f3d27c", "#a5772a", "#4c300f")  # old idol gold, so that the coins outshine it


def coin(x, y, r, squash=1.0, rot=0):
    """Fat coin with a skull stamped on it."""
    s = ell(x + r * 0.2, y + r * 0.16, r * squash, r, TARNISH, rot=rot, sh=0.5, hl=0, hatch=False, sw=1.5)
    s += flat(ell_d(x, y, r * squash, r, rot), tones("gold")[0]) + flat(ell_d(x + 0.5, y + 0.5, r * squash - 0.5, r - 0.6, rot), tones("gold")[1])
    m = flat(ell_d(x, y - r * 0.14, r * 0.52 * squash, r * 0.46), INK) + rect(x - r * 0.26 * squash, y + r * 0.1, r * 0.52 * squash, r * 0.42, INK, sh=0, hl=0, sw=0, hatch=False)
    m += "".join(f'<circle cx="{x + k * r * 0.2 * squash:.2f}" cy="{y - r * 0.12:.2f}" r="{r * 0.13:.2f}" fill="{GOLD}"/>' for k in (-1, 1))
    return s + group(m, rot=rot, about=(x, y))


def hoard(x, y, w, h):
    """Heap of coins."""
    s = blob([(x - w, y + h * 0.2), (x - w * 0.72, y - h * 0.42), (x - w * 0.24, y - h * 0.9), (x + w * 0.3, y - h * 0.84), (x + w * 0.76, y - h * 0.36), (x + w, y + h * 0.2), (x + w * 0.45, y + h * 0.5), (x - w * 0.45, y + h * 0.5)],
             ("#e0a832", "#9a6a16", "#4e3106"), tension=0.8, sh=1.2, hatch=False)
    for i, (u, v) in enumerate(((0.28, -0.7), (-0.3, -0.72), (0.02, -0.56), (0.58, -0.36), (-0.58, -0.38), (0.32, -0.28), (-0.26, -0.26), (0.0, -0.04), (0.74, 0.02), (-0.78, 0.0), (0.44, 0.14), (-0.46, 0.16), (0.16, 0.34), (-0.16, 0.36))):
        s += ell(x + u * w, y + v * h, 4.4, 2.7, "gold", rot=(i * 47) % 50 - 25, sh=0.4, hl=0.8, hatch=False, sw=1.0)
    return s


def shoulders(k):
    """Upper arms, behind the jaw."""
    s = ""
    for side in (-1, 1):
        s += limb((side * 17 * k, -13 * k), (side * 33 * k, -3 * k), 13 * k, 10 * k, TARNISH, sh=1.4, hatch=False)
        s += brush([(side * 24 * k, -14 * k), (side * 26.5 * k, -8.6 * k), (side * 24 * k, -4 * k)], 1.5)
    return s


def forearm(k, side):
    """Forearm with a shackle and three clawed fingers in the hoard."""
    def p(x, y):
        return side * x * k, y * k
    s = limb(p(33, -3), p(27, 8), 10 * k, 8.6 * k, TARNISH, sh=1.2, hatch=False) + circ(*p(33, -3), 5.6 * k, TARNISH, sh=1.2, hatch=False)
    a = p(29.6, 3)
    cut = f"M{a[0] - 4.4 * k},{a[1] - side * 2.4 * k} L{a[0] + 4.4 * k},{a[1] + side * 2.4 * k}"
    s += line(cut, 5.6 * k) + line(cut, 3 * k, tones("iron")[1]) + line(cut, 0.9 * k, tones("iron")[0])
    for x, y in ((15.5, 5.0), (14.5, 10.2), (18.0, 15.0)):
        s += limb(p(25, 8.6 + (y - 10) * 0.5), p(x, y), 5.6 * k, 4.6 * k, TARNISH, sh=0.7, hl=0.9, hatch=False, sw=1.4)
        s += horn([p(x + 0.6, y - 0.4), p(x - 3, y), p(x - 5.4, y + 2.4)], 4.2 * k, 0.4, "bone", sw=1.2, hatch=False)
    return s


def headdress(cx, cy, s):
    """Fan of gold plumes behind the head of the final idol."""
    out = ""
    for i, deg in enumerate((-168, -12, -148, -32, -128, -52, -109, -71)):
        q = local(cx, cy - s * 0.35, deg)
        L = s * (1.75, 1.75, 1.95, 1.95, 1.9, 1.9, 1.8, 1.8)[i]
        out += poly([q(s * 0.5, -s * 0.13), q(L * 0.82, -s * 0.24), q(L, 0), q(L * 0.82, s * 0.24), q(s * 0.5, s * 0.13)], "gold" if i % 4 < 2 else "blood", sh=1.1, hatch=False)
        out += line("M%.2f,%.2f L%.2f,%.2f" % (*q(s * 0.8, 0), *q(L * 0.72, 0)), 1.3) + glow(*q(L * 0.8, 0), s * 0.075, GEM, "#ffffff", 2.0)
    return out


def idol_head(cx, cy, s):
    """Greedy golden face. Returns (face, jaw, eyes); the jaw hangs open under the face."""
    def p(x, y):
        return cx + x * s, cy + y * s
    face = ""
    for k in (-1, 1):  # ears with hoops
        face += ell(*p(k * 1.1, 0.0), s * 0.17, s * 0.4, TARNISH, sh=s * 0.05, hatch=False) + line(ell_d(*p(k * 1.14, 0.56), s * 0.15, s * 0.2), 3.6) + line(ell_d(*p(k * 1.14, 0.56), s * 0.15, s * 0.2), 1.6, tones("gold")[1])
    face += blob([p(-0.9, -0.8), p(0, -0.98), p(0.92, -0.78), p(1.04, -0.2), p(0.98, 0.22), p(0.72, 0.46), p(0.66, 0.62), p(-0.64, 0.62), p(-0.7, 0.46), p(-0.96, 0.22), p(-1.02, -0.2)], TARNISH, tension=0.6, sh=s * 0.1, hl=s * 0.08)
    face += poly([p(-0.96, -0.72), p(-0.84, -1.3), p(-0.3, -1.42), p(0.3, -1.42), p(0.86, -1.3), p(0.98, -0.72), p(0.4, -0.86), p(-0.4, -0.86)], "obsidian", sh=s * 0.07, hatch=False)
    face += line("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f L%.2f,%.2f" % (*p(-0.95, -0.72), *p(-0.4, -0.86), *p(0.4, -0.86), *p(0.97, -0.72)), 3.4) + line("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f L%.2f,%.2f" % (*p(-0.95, -0.72), *p(-0.4, -0.86), *p(0.4, -0.86), *p(0.97, -0.72)), 1.7, tones("gold")[1])
    eyes = ""
    for k in (-1, 1):
        face += poly_s([p(k * 0.12, -0.3), p(k * 0.86, -0.56), p(k * 0.94, -0.1), p(k * 0.56, 0.12), p(k * 0.18, 0.02)], INK)
        eyes += (f'<circle cx="{p(k * 0.52, 0)[0]:.2f}" cy="{p(0, -0.16)[1]:.2f}" r="{s * 0.36:.2f}" fill="{GEM}" opacity="0.13"/>'
                 + poly_s([p(k * 0.24, -0.14), p(k * 0.8, -0.32), p(k * 0.8, -0.12), p(k * 0.54, 0.02), p(k * 0.3, -0.02)], GEM) + poly_s([p(k * 0.42, -0.19), p(k * 0.62, -0.25), p(k * 0.54, -0.03)], "#ffffff"))
        face += poly([p(k * 0.04, -0.36), p(k * 0.5, -0.66), p(k * 0.98, -0.74), p(k * 1.02, -0.46), p(k * 0.12, -0.16)], TARNISH, sh=s * 0.05, sw=1.3, hatch=False)
        face += brush([p(k * 0.28, 0.12), p(k * 0.6, 0.24), p(k * 0.7, 0.5)], s * 0.12) + brush([p(k * 0.78, 0.08), p(k * 0.86, 0.22), p(k * 0.78, 0.38)], s * 0.08)
    face += poly([p(-0.1, -0.42), p(0.12, -0.42), p(0.28, 0.1), p(0.02, 0.24), p(-0.26, 0.1)], TARNISH, sh=s * 0.07, sw=1.2, hatch=False) + flat(ell_d(*p(-0.11, 0.12), s * 0.06, s * 0.04), INK) + flat(ell_d(*p(0.13, 0.12), s * 0.06, s * 0.04), INK)
    face += poly_s([p(-0.5, 0.36), p(0.52, 0.36), p(0.62, 0.66), p(-0.6, 0.66)], INK)
    face += "".join(rect(p(x, 0)[0], p(0, 0.34)[1], s * 0.19, s * h, "bone", r=0.6, sh=0.4, hl=0.4, sw=0.8, hatch=False) for x, h in ((-0.5, 0.2), (-0.29, 0.26), (-0.08, 0.2), (0.14, 0.24), (0.34, 0.17)))
    jaw = blob([p(-0.84, 0.3), p(-0.8, 0.96), p(-0.46, 1.36), p(0.48, 1.36), p(0.82, 0.96), p(0.86, 0.3)], TARNISH, tension=0.6, sh=s * 0.1)
    jaw += poly_s([p(-0.6, 0.3), p(0.62, 0.3), p(0.58, 1.0), p(0.3, 1.14), p(-0.3, 1.14), p(-0.56, 1.0)], INK) + flat(ell_d(*p(0, 0.86), s * 0.42, s * 0.22), tones("gold")[2])
    for k in (-1, 1):  # tusks
        jaw += horn([p(k * 0.5, 1.06), p(k * 0.6, 0.72), p(k * 0.52, 0.34)], s * 0.24, 0.4, "bone", sw=1.2, hatch=False)
    return face, jaw, eyes


def treasury(prime):
    k = 1.2 if prime else 1.0
    face = (0, -33) if prime else (0, -27)
    s = 17.4 * k
    top = -60 if prime else -48
    fc, jaw, eyes = idol_head(*face, s)
    back = obelisk(0, -2, top, 14.5 * k, 9.6 * k, 10, "obsidian", "gold")
    my = face[1] + s * 1.02
    spill = "".join(ell(x * k, my + y * k, 4.2 * k, 2.6 * k, "gold", rot=q, sh=0.5, hl=0.7, hatch=False, sw=1.2) for x, y, q in ((-3.4, -2.6, 20), (3.8, -2.2, -18), (-0.4, 0.4, 4), (2.6, 4.2, 24), (-2.2, 5.4, -14)))
    gem_c = (0, -82) if prime else (0, -65)
    gw, gh = (9.4, 13) if prime else (6.2, 8.8)
    layers = [layer("rays", halo(*gem_c, gw * 2.2, gw * 2.2, GEM) + burst(*gem_c, gw, gw * 2.9, 10, (GEM, "#ffffff", GOLD), 0.16, gw * 2.1), -4, gem_c, spin=0.35, glow=0.5, glow_speed=2.4),
              layer("base", base(3) + back + shoulders(k), 0),
              layer("jaw", jaw, 2, face, bob=1.2, bob_speed=3.0),
              layer("spill", spill, 2.5, (0, my), bob=0.8, bob_speed=6),
              layer("face", fc + carved(-0.54 * s, (face[1] - 1.05 * s,), s * 0.16, 1.6, 0) + carved(0, (face[1] - 1.1 * s,), s * 0.17, 1.6, 3) + carved(0.54 * s, (face[1] - 1.05 * s,), s * 0.16, 1.6, 1), 3, face),
              layer("eyes", eyes, 3.2, face, "face", glow=0.55, glow_speed=2.6),
              layer("runes", runes(-0.54 * s, (face[1] - 1.05 * s,), s * 0.16, GOLD, 1.6, 0) + runes(0, (face[1] - 1.1 * s,), s * 0.17, GOLD, 1.6, 3) + runes(0.54 * s, (face[1] - 1.05 * s,), s * 0.16, GOLD, 1.6, 1), 3.3, face, "face", glow=0.45, glow_speed=2.2),
              layer("hoard", hoard(0, 11, 26 * k, 13 * k) + skull(-6.5 * k, 9, 4.6) + group(crystal(8 * k, 8.4, 3.2, 6.4, GEM_TONES, 1.2, spectrum=False), rot=28, about=(8 * k, 8.4)), 4, (0, 11)),
              layer("arm_l", forearm(k, -1), 5, (-33 * k, -3 * k), sway=0.05, sway_speed=1.7),
              layer("arm_r", forearm(k, 1), 5.1, (33 * k, -3 * k), sway=0.05, sway_speed=1.7, sway_phase=2.4),
              layer("gem", crystal(*gem_c, gw, gh, GEM_TONES, 1.8, spectrum=False), 6, gem_c, bob=2.0, bob_speed=2.0)]
    orbit = (43, 17) if not prime else (54, 20)
    centre = (0, face[1] - 5)
    for i, deg in enumerate((24, 152, 206, 328) if not prime else (8, 42, 138, 170, 206, 330)):
        layers.append(orbiter(f"coin{i}", lambda x, y: coin(x, y, 6 if i % 2 else 7, (1, 0.7, 0.86)[i % 3], (12, -16, 8)[i % 3]), 7, centre, orbit, 1.0, deg))
    if prime:
        layers.append(layer("plumes", headdress(*face, s), -1, face, pulse=0.02, pulse_speed=1.8))
        layers.append(aura(GOLD))
    return {"layers": layers, "muzzles": [list(gem_c)]}


STATES = {"1": level1, "2": level2, "3": level3, "4a": lambda: totem(False), "5a": lambda: totem(True),
          "4b": lambda: treasury(False), "5b": lambda: treasury(True)}
