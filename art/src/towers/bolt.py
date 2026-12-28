"""Bolt Turret: scrap crossbow on a gallows-wood platform -> skull gatling / dread ballista.

The bow limbs and string are drawn by the game from the "bow" block, so the string can be pulled
back and snap; the loaded bolts are a layer with nock=True that rides on the string.
"""
from build_towers import layer
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, glow_line, group, limb, line, poly, poly_s, rect, rivets,
                 skull, spots, tones, tube)

VOLT = "#ffd21f"


def platform(level):
    """Static base in three-quarter view. Returns (svg, y of the turret mount)."""
    if level == 1:
        s = ell(0, 5, 27, 14, "wood", sh=3) + "".join(limb((x, 6), (x * 0.72, -13), 6, 5, "wood") for x in (-20, 20, 0))
        s += line("M-19,2 L10,-9 M19,2 L-10,-9", 4.6) + line("M-19,2 L10,-9 M19,2 L-10,-9", 2.2, tones("wood")[0])
        s += ell(0, -14, 20, 10, "wood", sh=2.4) + line("M-17,-17 H15 M-20,-13 H20 M-16,-9 H16", 0.9)
        s += skull(-15, 6, 5) + tube("M-8,-6 Q0,-1 9,-6", 1.8, "bone", sw=0.9)
        return s, -17
    if level == 2:
        s = ell(0, 6, 30, 16, "iron", sh=3.4)
        s += blob([(-24, 6), (-20, -14), (20, -14), (24, 6), (12, 14), (-12, 14)], "gunmetal", tension=0.4, sh=4)
        s += "".join(poly([(x - 5, 11 - abs(x) * 0.15), (x - 4, -6), (x + 4, -6), (x + 5, 11 - abs(x) * 0.15)], "rust", sh=1.6) for x in (-13, 0, 13))
        s += rivets([(-13, -2), (0, -2), (13, -2), (-13, 5), (0, 6), (13, 5)], 1.2)
        s += ell(0, -15, 22, 10.5, "iron", sh=2.6) + line(ell_d(0, -15.5, 16, 7), 1.1) + skull(0, 5, 5.4)
        return s, -18
    s = ell(0, 7, 34, 17, "obsidian", sh=3.6)
    for x in (-29, -17, 17, 29):
        s += poly([(x - 4, 10 - abs(x) * 0.12), (x + (3 if x > 0 else -3) * 1.6, -9 - abs(x) * 0.1), (x + 4, 10 - abs(x) * 0.12)], "bone", sh=1.3)
    s += blob([(-26, 7), (-21, -17), (21, -17), (26, 7), (13, 16), (-13, 16)], "gunmetal", tension=0.4, sh=4.4)
    s += "".join(poly([(x - 6, 13 - abs(x) * 0.2), (x - 5, -7), (x, -12), (x + 5, -7), (x + 6, 13 - abs(x) * 0.2)], "gold" if x == 0 else "iron", sh=1.8) for x in (-15, 15, 0))
    s += skull(0, 3, 7) + rivets([(-15, 7), (15, 7), (-15, -4), (15, -4)], 1.3)
    s += ell(0, -18, 24, 11.5, "steel", sh=2.8) + line(ell_d(0, -18.5, 18, 8), 1.2)
    for x in (-12, 12):
        s += glow(x, -13, 1.6, VOLT, "#ffffff", 2.2)
    return s, -21


def stock(level, m):
    """Crossbow body from above, pointing right, without bow, string and bolts."""
    y = m
    if level == 1:
        s = limb((-16, y), (26, y), 9, 6.5, "wood") + line(f"M-8,{y - 1} H27", 2.0) + line(f"M-8,{y - 1.6} H27", 0.7, "#e8c48a")
        s += poly([(-24, y - 6), (-12, y - 5), (-10, y), (-12, y + 5), (-24, y + 7)], "wood", sh=1.8)
        s += rect(2, y - 6, 4, 12, "iron", sh=1.2) + rect(16, y - 5, 3.4, 10, "iron", sh=1) + circ(-9, y, 4.2, "brass", sh=1.2)
        return s
    if level == 2:
        s = "".join(limb((-14, y + o), (32, y + o), 6, 5, "iron") + line(f"M-6,{y + o - 0.6} H32", 1.4) for o in (-5, 5))
        s += blob([(-26, y - 8), (-6, y - 10), (6, y - 8), (6, y + 8), (-6, y + 10), (-26, y + 9)], "rust", tension=0.5, sh=2.8)
        s += rivets([(-20, y - 4), (-20, y + 5), (0, y - 5), (0, y + 5)], 1.2) + circ(-10, y, 5.6, "gunmetal", sh=1.5) + glow(-10, y, 2.8, VOLT)
        return s + rect(14, y - 9, 4, 18, "iron", sh=1.4)
    s = "".join(limb((-14, y + o), (39, y + o), 6.5, 5, "steel") + glow_line(f"M0,{y + o} H37", VOLT, 1.3) for o in (-6, 6))
    s += blob([(-30, y - 7), (-18, y - 12), (6, y - 11), (11, y), (6, y + 11), (-18, y + 12), (-30, y + 8)], "gunmetal", tension=0.6, sh=3.2)
    s += poly([(-30, y - 6), (-42, y - 13), (-32, y + 1)], "gold", sh=1.2) + poly([(-30, y + 7), (-42, y + 14), (-32, y)], "gold", sh=1.2)
    s += rect(16, y - 11, 4.4, 22, "gold", sh=1.6) + group(skull(-9, y, 7.6), rot=-90, about=(-9, y))
    return s + glow(-11.8, y - 2.6, 1.5, VOLT) + glow(-11.8, y + 2.6, 1.5, VOLT)


def bolts(ys, m, tip, length, head):
    s = ""
    for o in ys:
        y = m + o
        s += line(f"M{tip - length},{y} H{tip - 4}", 3.6) + line(f"M{tip - length},{y} H{tip - 4}", 1.7, "#d3c39a")
        s += poly([(tip - 6, y - 3), (tip + 2, y), (tip - 6, y + 3), (tip - 4, y)], head, sw=1.1, sh=0.8, hl=0.6)
        s += poly_s([(tip - length - 1, y - 2.6), (tip - length + 6, y - 0.6), (tip - length + 6, y + 0.6), (tip - length - 1, y + 2.6)], "#a8161c")
    return s


def crossbow(level):
    base, m = platform(level)
    cfg = {1: dict(x=20, span=22, sweep=9, w=4.2, mat="wood", ys=[0], head="iron", rest=11, drawn=-9, length=30),
           2: dict(x=25, span=25, sweep=10, w=4.8, mat="steel", ys=[-5, 5], head="steel", rest=15, drawn=-8, length=33),
           3: dict(x=30, span=29, sweep=12, w=5.4, mat="steel", ys=[-6, 6], head="gold", rest=18, drawn=-7, length=38)}[level]
    turret = stock(level, m)
    layers = [layer("base", base, 0), layer("turret", turret, 2, (0, m), aim=True, recoil=2.0),
              layer("bolts", bolts(cfg["ys"], m, cfg["drawn"] + cfg["length"], cfg["length"], cfg["head"]), 4, (0, m), "turret", nock=True)]
    if level >= 2:
        flag = tube("M-22,-2 L-25,-36", 1.8, "iron", sw=1) + blob([(-25, -36), (-36, -34), (-46, -37), (-43, -30), (-47, -23), (-36, -25), (-25, -23)], "crimson", tension=0.5, sh=2)
        layers.append(layer("flag", flag, -1, (-22, -2), sway=0.05, sway_speed=2.2))
    bow = {k: cfg[k] for k in ("x", "span", "sweep", "w", "rest", "drawn")}
    bow["colors"] = list(tones(cfg["mat"]))
    return {"layers": layers, "muzzles": [[cfg["drawn"] + cfg["length"], m]], "bow": bow}


def gatling(prime):
    base, m = platform(3)
    k = 1.0 if not prime else 1.14
    n = [-7, -2.4, 2.4, 7] if not prime else [-9, -4.5, 0, 4.5, 9]
    L = 44 if not prime else 52
    b = "".join(limb((6, m + o), (L, m + o), 4.6, 4.0, "steel", sh=1.2) + circ(L, m + o, 2.4, "gunmetal", sh=0.6, hatch=False) for o in n)
    for x in (20, 34) if not prime else (18, 32, 45):
        b += rect(x, m - n[-1] - 4, 4.6, 2 * n[-1] + 8, "gold", r=1, sh=1.6)
    body = blob([(-24 * k, m - 9), (-10, m - 15 * k), (10, m - 14 * k), (17, m - 7), (17, m + 7), (10, m + 14 * k), (-10, m + 15 * k), (-24 * k, m + 10)],
                "gunmetal", tension=0.6, sh=4)
    body += poly([(-22 * k, m - 8), (-37 * k, m - 15), (-27 * k, m)], "gold", sh=1.4) + poly([(-22 * k, m + 9), (-37 * k, m + 16), (-27 * k, m + 1)], "gold", sh=1.4)
    body += group(skull(-3, m, 9 * k), rot=-90, about=(-3, m)) + glow(-6.4, m - 3.2, 1.9, VOLT) + glow(-6.4, m + 3.2, 1.9, VOLT)
    drum = circ(-14, m + 17 * k, 10 * k, "rust", sh=2.6) + "".join(
        circ(-14 + 6.2 * k * __import__("math").cos(a), m + 17 * k + 6.2 * k * __import__("math").sin(a), 1.9, "brass", sw=0.8, sh=0.5, hatch=False) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)) + circ(-14, m + 17 * k, 2.6, INK, sh=0, hl=0, sw=0)
    layers = [layer("base", base, 0), layer("barrels", b, 2, (0, m), "turret", fire_move=(-4, 0)),
              layer("turret", body, 3, (0, m), aim=True, recoil=2.5), layer("drum", drum, 4, (-14, m + 17 * k), "turret", spin=0.4, spin_fire=22)]
    if prime:
        for i in range(5):
            layers.append(layer(f"shell{i}", group(bolts([0], 0, 5, 12, "gold"), rot=-90), 5, (0, -20), None, orbit=(40, 13), orbit_speed=1.5, orbit_phase=i * 1.2566))
        layers.append(layer("crown", _crown(m - 26), 6, (0, m - 26), bob=1.6, bob_speed=2.4))
    return {"layers": layers, "muzzles": [[L + 3, m + n[0]], [L + 3, m + n[-1]], [L + 3, m]]}


def _crown(y):
    s = poly([(-13, y + 5), (-16, y - 8), (-7, y - 1), (0, y - 13), (7, y - 1), (16, y - 8), (13, y + 5)], "gold", sh=1.8)
    return s + glow(0, y - 0.5, 2, "#ff3a1e") + circ(-8, y + 1.6, 1.2, INK, sh=0, hl=0, sw=0) + circ(8, y + 1.6, 1.2, INK, sh=0, hl=0, sw=0)


def piercer(prime):
    base, m = platform(3)
    L = 58 if not prime else 72
    s = limb((-18, m), (L, m), 11, 6, "steel", sh=2.2) + glow_line(f"M2,{m} H{L - 2}", VOLT, 1.8)
    s += poly([(L - 6, m - 5), (L + 9, m), (L - 6, m + 5), (L - 2, m)], "gold", sh=1.4)
    s += blob([(-34, m - 6), (-20, m - 13), (4, m - 12), (13, m - 5), (13, m + 5), (4, m + 12), (-20, m + 13), (-34, m + 7)], "gunmetal", tension=0.6, sh=3.6)
    s += poly([(-8, m - 11), (-26, m - 25), (-22, m - 11)], "gold", sh=1.4) + poly([(-8, m + 11), (-26, m + 25), (-22, m + 12)], "gold", sh=1.4)
    s += group(skull(-10, m, 8.4), rot=-90, about=(-10, m)) + glow(-13, m - 3, 1.8, VOLT) + glow(-13, m + 3, 1.8, VOLT)
    layers = [layer("base", base, 0), layer("turret", s, 2, (0, m), aim=True, recoil=9)]
    for i, x in enumerate((22, 34, 46) if not prime else (22, 35, 48, 61)):
        ring = line(ell_d(x, m, 3.6, 10 - i * 0.7), 5.2) + line(ell_d(x, m, 3.6, 10 - i * 0.7), 2.4, tones("gold")[1]) + line(f"M{x - 3},{m - 4} V{m + 2}", 1.1, "#fff3a0")
        layers.append(layer(f"ring{i}", ring, 3 + i * 0.1, (x, m), "turret", pulse=0.09, pulse_speed=5, fire_scale=1.35))
    if prime:
        layers.append(layer("crown", _crown(m - 28), 6, (0, m - 28), bob=1.6, bob_speed=2.4))
        aura = line(ell_d(0, 4, 42, 19), 4.4, VOLT, opacity=0.25) + line(ell_d(0, 4, 42, 19), 1.5, VOLT)
        layers.append(layer("aura", aura, -2, (0, 4), glow=0.35, glow_speed=3))
    return {"layers": layers, "muzzles": [[L + 8, m]]}


STATES = {"1": lambda: crossbow(1), "2": lambda: crossbow(2), "3": lambda: crossbow(3),
          "4a": lambda: gatling(False), "5a": lambda: gatling(True), "4b": lambda: piercer(False), "5b": lambda: piercer(True)}
