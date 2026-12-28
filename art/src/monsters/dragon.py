"""Iron Dragon: a bomber that used to be a dragon. The army kept the wings, the hunger and the pilot."""
import math

from build_monsters import part, shadow
from ink import (INK, blob, brush, circ, ell, ell_d, eye, flat, glow, group, limb, line, poly, poly_d, poly_s, rect, rivets,
                 shape, skull, smooth_d, tones, trefoil)

HIDE = ("#9aa3b0", "#4d5663", "#1d2229")
HIDE_B = ("#626b78", "#303742", "#12161b")
SKINW = ("#d0705c", "#7c2a25", "#330f10")
SKINW_B = ("#8a4038", "#4c1a19", "#1f0a0b")
EMB = "#ff7a14"
RIM = "#ff8a2a"
YEL = "#e8ad12"


def inlay(d, mat, inner, **kw):
    """shape() with extra artwork painted on the flat colour, under the light edge and the shadow."""
    s = shape(d, mat, **kw)
    base = f'<path d="{d}" fill="{tones(mat)[1]}"/>'
    return s.replace(base, base + inner, 1)


def area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))


def membrane(pts, holes, mat, **kw):
    """Wing skin with real holes. The holes run against the direction of the outline and get an ink edge but no shadow."""
    way, d = area(pts) > 0, poly_d(pts)
    cut = d + " " + " ".join(poly_d(h if (area(h) > 0) != way else h[::-1]) for h in holes)
    return shape(d, mat, **kw).replace(d, cut, 2)      # outline and clip get the holes, the shading does not


def scallop(a, b, depth, n=7, tears=()):
    """Sagging membrane edge from finger tip a to finger tip b, with optional rips at the given positions."""
    out = []
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L
    for i in range(1, n):
        t = i / n
        q = depth * math.sin(math.pi * t) ** 0.8
        if i in tears:
            q += depth * 1.1
        out.append((a[0] + dx * t + nx * q, a[1] + dy * t + ny * q))
    return out


def chain(x, y, n, ang=90, step=6.2, bend=0.0):
    out, a = "", math.radians(ang)
    for i in range(n):
        d = math.degrees(a)
        rx, ry = (4.3, 2.9) if i % 2 == 0 else (4.3, 1.1)
        o = ell_d(x, y, rx, ry, d)
        out += line(o, 4.2) + line(o, 1.7, "#a3abb6")
        x, y, a = x + math.cos(a) * step, y + math.sin(a) * step, a + bend
    return out


def wing(skin, bone, near):
    """(inner, outer) halves of a raised wing. Shoulder (6,-94), wrist (2,-166)."""
    S, E, W = (6, -94), (-30, -128), (2, -168)
    F1, F2, F3, F4, A = (-66, -206), (-116, -176), (-124, -128), (-96, -92), (-40, -80)
    inner = [S, E, W, (-58, -172), (-92, -155), (-107, -141), F3] + scallop(F3, F4, -11, tears=(3,)) + [F4] + scallop(F4, A, -12, tears=(4,)) + [A]
    holes = [[(-62, -122), (-52, -128), (-44, -113), (-50, -116), (-54, -109)], [(-94, -122), (-84, -130), (-82, -114), (-88, -118)], [(-60, -146), (-52, -148), (-55, -138)]]
    i = membrane(inner, holes, skin, sh=4, hl=1.4, rim=RIM if near else None)
    i += brush([(-28, -126), (-62, -112), (F4[0], F4[1])], 5.5, INK, taper=(1, 0.2)) + brush([W, (-60, -150), F3], 4, INK, taper=(1, 0.2))
    if near:                                           # field repairs
        i += poly([(-46, -104), (-30, -110), (-24, -96), (-40, -90)], "rust", sw=1.4, sh=1.6, hl=0.9, hatch=False) + rivets([(-42, -102), (-32, -105.5), (-28, -97.5), (-38, -94)], 1.2)
        i += line("M-78,-104 L-72,-114 M-74,-101 L-68,-111", 1.6) + brush([(-80, -102), (-74, -108), (-68, -116)], 1.8)
    i += limb(S, E, 13, 10, bone, rim=RIM if near else None) + limb(E, W, 10, 8, bone, rim=RIM if near else None) + circ(E[0], E[1], 7.5, "brass" if near else "bronze", sw=1.7)
    i += limb((-14, -112), (-15, -146), 4, 4, "steel", sw=1.4) + limb((-14, -112), (-14.6, -130), 6.5, 6.5, "rust", sw=1.4)
    i += poly([(E[0] - 5, E[1] + 5), (E[0] - 22, E[1] + 10), (E[0] - 4, E[1] - 6)], "bone", sw=1.6, sh=1, hatch=False)
    outer = [W, F1] + scallop(F1, F2, -14, tears=(4,)) + [F2] + scallop(F2, F3, -12, tears=(2,)) + [F3, (-58, -146)]
    holes = [[(-70, -178), (-59, -186), (-50, -171), (-57, -174), (-62, -167)], [(-98, -158), (-86, -165), (-84, -149), (-90, -153)], [(-86, -178), (-78, -182), (-80, -173)]]
    o = membrane(outer, holes, skin, sh=3.6, hl=1.4, rim=RIM if near else None)
    for f, w in ((F2, 5), (F3, 5)):
        o += brush([W, ((W[0] + f[0]) / 2 + 2, (W[1] + f[1]) / 2 - 5), f], w + 2, INK, taper=(1, 0.3))
        o += brush([W, ((W[0] + f[0]) / 2 + 2, (W[1] + f[1]) / 2 - 5), f], w - 2.6, tones(bone)[0], taper=(1, 0.3))
    o += limb(W, (-34, -194), 8, 6, bone) + limb((-32, -193), F1, 6, 2.4, bone)
    o += poly([(-4, -172), (14, -194), (10, -166)], "bone", sw=1.7, sh=1.6) + circ(W[0], W[1], 6.5, "brass" if near else "bronze", sw=1.7)
    return i, o


def bomb(x, y, s, big=False):
    out = poly([(x - 5 * s, y + 3), (x - 9 * s, y - 2), (x - 9 * s, y + 9 * s), (x + 9 * s, y + 9 * s), (x + 9 * s, y - 2), (x + 5 * s, y + 3)], "iron", sw=1.5, sh=1.4, hl=0.8, hatch=False)
    d = smooth_d([(x - 4 * s, y + 5 * s), (x - 8 * s, y + 14 * s), (x - 7.4 * s, y + 25 * s), (x, y + 34 * s), (x + 7.4 * s, y + 25 * s), (x + 8 * s, y + 14 * s), (x + 4 * s, y + 5 * s)])
    out += inlay(d, "rust" if not big else ("#a8b088", "#5c6644", "#2a301c"), poly_s([(x - 12 * s, y + 24 * s), (x + 12 * s, y + 24 * s), (x + 12 * s, y + 40 * s), (x - 12 * s, y + 40 * s)], YEL), sw=1.6, sh=2.4 * s)
    return out + line(f"M{x - 7.4 * s},{y + 23.5 * s} H{x + 7.4 * s}", 1.6)


def monster():
    p = [shadow(120, 22)]
    # ---- wings
    i, o = wing(SKINW_B, HIDE_B, False)
    far = lambda svg: group(svg, 34, 4, 0.9, 24, (6, -94))
    rot = lambda x, y: (6 + 34 + 0.9 * (math.cos(math.radians(24)) * (x - 6) - math.sin(math.radians(24)) * (y + 94)),
                        -94 + 4 + 0.9 * (math.sin(math.radians(24)) * (x - 6) + math.cos(math.radians(24)) * (y + 94)))
    p.append(part("wing_b", far(i), rot(6, -94), 0, "torso", flap=0.3, phase=0.35, base=0.02))
    p.append(part("tip_b", far(o), rot(2, -168), 0.1, "wing_b", flap=0.14, phase=-0.65))
    i, o = wing(SKINW, HIDE, True)
    p.append(part("wing_f", i, (6, -94), 6, "torso", flap=0.34, phase=0.0, base=-0.04))
    p.append(part("tip_f", o, (2, -168), 6.1, "wing_f", flap=0.15, phase=-1.0))

    # ---- tail: plated, ends in the fin of a crashed bomber
    t2 = limb((-96, -62), (-128, -58), 15, 11, HIDE) + limb((-124, -58), (-158, -66), 11, 6, HIDE)
    t2 += poly([(-146, -66), (-166, -98), (-184, -100), (-176, -70), (-190, -52), (-172, -46), (-150, -57)], "rust", sh=3, rim=RIM) + line("M-150,-62 L-178,-72", 2)
    t2 += rivets([(-164, -86), (-170, -90), (-172, -56)], 1.4) + poly([(-112, -65), (-122, -82), (-103, -68)], "steel", sw=1.6, sh=1, hatch=False) + poly([(-132, -62), (-142, -76), (-123, -64)], "steel", sw=1.6, sh=1, hatch=False)
    p.append(part("tail_b", t2, (-98, -62), 1.9, "tail_a", drift=0.16, speed=2.2, phase=-1.0))
    t1 = limb((-50, -76), (-98, -62), 32, 17, HIDE, rim=RIM) + "".join(brush([(x - 2, y - q), (x - 6, y), (x + 1, y + q)], 2.6) for x, y, q in ((-68, -71, 13), (-82, -67, 10)))
    t1 += poly([(-66, -84), (-82, -104), (-54, -88)], "steel", sw=1.8, sh=1.4) + poly([(-86, -72), (-100, -90), (-76, -76)], "steel", sw=1.8, sh=1.2)
    p.append(part("tail_a", t1, (-52, -76), 2, "torso", drift=0.09, speed=2.2))

    # ---- bombs in the rack, and the big one it never lets go of
    for k, (x, ph) in enumerate(((36, 0.0), (17, 1.4), (-2, 2.8))):
        p.append(part(f"bomb{k}", line(f"M{x},-54 V-40", 3.4) + bomb(x, -47, 0.86), (x, -52), 1.6 + k * 0.05, "torso", drift=0.12, speed=2.8, phase=ph))
    foot_b = limb((-24, -56), (-34, -36), 13, 9, HIDE_B)
    p.append(part("leg_b", foot_b, (-22, -58), 1.5, "torso", drift=0.06, speed=2.0))

    # ---- fuselage
    hull = [(-60, -88), (-40, -103), (0, -111), (36, -107), (60, -94), (62, -74), (46, -58), (12, -48), (-30, -48), (-56, -60)]
    paint = flat(smooth_d([(-80, -60), (-40, -66), (0, -66), (40, -72), (80, -86), (80, -30), (-80, -30)]), "#7a4128")
    d = smooth_d(hull, tension=0.85)
    body = "".join(poly([(x - 8, y + 4), (x - 12 - q * 0.3, y - q), (x + 9, y + 3)], "steel", sw=1.8, sh=1.5, hatch=False) for x, y, q in ((-44, -100, 17), (-22, -106, 20)))
    body += inlay(d, HIDE, paint, sh=4.4, hl=1.8, rim=RIM, rim_w=1.5)
    body += brush([(-54, -62), (-20, -66), (20, -68), (58, -80)], 2.4) + "".join(brush([(x, y), (x + 3, y + 8), (x + 1, y + 16)], 2.4) for x, y in ((-34, -65), (-14, -66), (6, -67), (26, -69), (44, -74)))
    body += rivets([(-48, -80), (46, -96), (52, -86)], 1.6)
    body += rect(-14, -55, 62, 7, "gunmetal", r=1, sh=1.6, hatch=False)
    p.append(part("torso", body, (0, -78), 3, bob=2.2, freq=1))
    # the pilot
    canopy = blob([(14, -106), (16, -120), (28, -127), (42, -121), (46, -106)], ("#c8d4d0", "#5f7f86", "#263a40"), sh=2, hl=1.4, hatch=False)
    canopy += group(skull(31, -113.4, 6.9, ("#fffaf0", "#e2d6b4", "#8a7a55")), 0, 0, 1.28, 0, (31, -113.4)) + blob([(21.4, -115), (22.4, -122), (31, -125.6), (39.4, -122), (40.6, -115.6), (31, -119.4)], "leather", sw=1.3, sh=1.2, hatch=False) + circ(27.9, -113.6, 1.15, EMB, sw=0, sh=0, hl=0) + circ(34.1, -113.6, 1.15, EMB, sw=0, sh=0, hl=0)
    canopy += line("M15,-107 Q15,-124 29,-127 Q44,-125 46,-107", 2.4) + line("M19,-116 Q22,-122 27,-123.6", 1.5, "#f0fbf8") + rect(11, -108, 38, 5, "rust", r=1, sh=1, hatch=False)
    p.append(part("pilot", group(canopy, -4, -5, 1.12, -6, (30, -106)), (30, -106), 3.05, "torso"))

    # ---- jet engine slung under the wing root
    fx = -52
    fl = blob([(fx + 4, -92), (fx - 12, -95), (fx - 34, -90), (fx - 22, -85), (fx - 52, -80), (fx - 22, -75), (fx - 30, -69), (fx - 10, -67), (fx + 4, -69)], "ember", tension=0.7, sw=1.6, sh=1.6, hatch=False)
    fl += flat(smooth_d([(fx + 4, -87), (fx - 12, -87), (fx - 32, -80), (fx - 12, -74), (fx + 4, -74)]), "#fff0b0")
    p.append(part("jet", fl, (fx + 4, -80), 3.1, "torso", drift=0.07, speed=13))
    eng = limb((-34, -81), (4, -79), 30, 34, "iron", rim=RIM, sh=5) + rect(-56, -93, 14, 24, "rust", r=2, sh=3) + ell(12, -79, 9, 18, "steel", sh=2, hl=1.6, hatch=False) + flat(ell_d(13, -79, 6, 14), INK)
    eng += "".join(line(f"M13,-79 L{13 + 5.4 * math.cos(t):.1f},{-79 + 13 * math.sin(t):.1f}", 1.7, "#8f979d") for t in [math.tau * i / 7 for i in range(7)]) + circ(13, -79, 2.6, EMB, sw=1)
    eng += line("M-14,-96 V-64", 2) + "".join(line(f"M{-36 + i * 4.6},-88 V-80.5", 2.0, "#fffaf0") for i in range(4)) + line("M-39,-81.5 L-18.6,-87", 1.8, "#fffaf0")
    p.append(part("engine", eng, (0, -80), 3.2, "torso"))

    # ---- hind leg clutching the big one
    big = group(bomb(0, 0, 1.5, True), -32, -47) + trefoil(-32, -23, 6.6, INK, YEL)
    p.append(part("nuke", big, (-30, -52), 3.3, "leg_f"))
    leg = blob([(-48, -62), (-34, -72), (-14, -66), (-10, -52), (-22, -44), (-42, -46)], HIDE, sh=3.2, rim=RIM) + limb((-20, -50), (-14, -34), 11, 9, HIDE)
    leg += "".join(poly(t, "bone", sw=1.6, sh=1, hatch=False) for t in ([(-10, -36), (-20, -39), (-34, -30)], [(-10, -32), (-20, -34), (-31, -20)], [(-8, -29), (-17, -30), (-22, -12)]))
    leg += circ(-14, -34, 6, HIDE, sw=1.6)
    p.append(part("leg_f", leg + group(chain(-46, -52, 6, 100, bend=0.12), 0, 0), (-30, -60), 3.4, "torso", drift=0.06, speed=2.0, phase=0.8))

    # ---- neck, collar and broken chain
    neck = limb((46, -86), (74, -104), 40, 32, HIDE, rim=RIM, sh=4.6) + limb((72, -103), (94, -118), 32, 28, HIDE, rim=RIM, sh=4)
    neck += "".join(poly([(x - 7, y + 4), (x - 15, y - 14), (x + 8, y - 2)], "steel", sw=1.7, sh=1.3, hatch=False) for x, y in ((62, -114), (77, -124)))
    neck += "".join(brush(c, 2.8) for c in ([(59, -109), (69, -96), (68, -78)], [(75, -122), (87, -110), (86, -95)]))
    neck += poly([(24, -98), (44, -109), (57, -98), (59, -78), (46, -64), (28, -68), (20, -82)], "rust", sw=2, sh=3.6, hl=1.6, rim=RIM)     # breastplate over the neck joint
    neck += line("M24,-84 L58,-88", 2) + rivets([(30, -93), (45, -102), (52, -94), (52, -78), (31, -74)], 1.6)
    p.append(part("neck", neck, (48, -88), 4, "torso", drift=0.05, speed=1.6))
    thr = "".join(brush(c, 9.5, INK, taper=(0.5, 0.5)) + brush(c, 6, EMB, taper=(0.5, 0.5)) + brush(c, 2.4, "#fff0b0", taper=(0.5, 0.5))
                  for c in ([(67, -71), (77, -82), (81, -95)], [(79, -80), (89, -90), (92, -103)], [(91, -89), (101, -99), (102, -111)]))
    p.append(part("throat", thr, (80, -90), 4.1, "neck", glow=0.5, speed=2.4))
    col = line("M50,-108 Q66,-92 64,-66", 11) + line("M50,-108 Q66,-92 64,-66", 7, "#8f4a26") + line("M49,-107 Q64,-92 62,-68", 1.6, "#d98a4e") + rivets([(55.5, -101), (62, -89), (64.4, -76)], 1.5)
    p.append(part("collar", col, (58, -90), 4.2, "neck"))
    p.append(part("chain", chain(64, -66, 8, 92, bend=-0.05), (64, -68), 4.15, "neck", drift=0.22, speed=2.0))

    # ---- head
    jaw = blob([(92, -112), (100, -100), (118, -93), (140, -96), (150, -104), (140, -106), (122, -106), (108, -113)], "iron", tension=0.7, sh=2.8, rim=RIM)
    jaw += "".join(poly([(x, y), (x + 6, y), (x + 3.6, y - h)], "bone", sw=1.4, sh=0.6, hl=0.6, hatch=False) for x, y, h in ((113, -105, 8), (122, -104, 9), (131, -104, 8), (141, -104.5, 12)))
    p.append(part("jaw", group(jaw, 0, 0, 1, 14, (98, -112)), (98, -112), 4.8, "head", drift=0.08, speed=2.2, cast=0.42))
    p.append(part("mouth", flat(smooth_d([(98, -122), (124, -121), (146, -116), (138, -100), (116, -95), (98, -104)]), "#2a0805"), (110, -112), 4.6, "head"))
    p.append(part("fire", glow(116, -109, 8.2, EMB, "#fff0b0", halo=1.8), (112, -110), 4.7, "head", glow=0.6, speed=4))
    horns = "".join(blob(b, "bone", sh=2.4, tension=0.8) for b in ([(92, -134), (76, -146), (54, -150), (34, -144), (52, -141), (70, -134), (84, -122)], [(98, -138), (88, -154), (70, -164), (52, -163), (68, -157), (80, -146), (88, -132)]))
    head = horns + blob([(84, -116), (86, -134), (100, -143), (116, -140), (130, -132), (148, -130), (158, -122), (156, -113), (144, -112), (126, -115), (110, -114), (98, -106)], HIDE, tension=0.7, sh=3, rim=RIM)
    head += blob([(118, -140), (132, -133), (149, -131.5), (159, -122), (157, -112.5), (144, -112), (128, -116), (118, -124)], "rust", tension=0.5, sh=2.6, rim=RIM)
    head += rivets([(124, -133), (124, -122), (138, -128)], 1.5) + poly_s([(149, -127), (155, -123), (149, -122.5)], INK)
    head += poly([(140, -131), (150, -146), (150, -130)], "steel", sw=1.6, sh=1.2, hatch=False)
    head += "".join(poly([(x, y), (x + 6.4, y + 0.4), (x + 2.6, y + h)], "bone", sw=1.4, sh=0.6, hl=0.6, hatch=False) for x, y, h in ((116, -116, 8), (124.5, -115.4, 10), (133, -114, 9), (142, -113.4, 14), (150, -113.6, 9)))
    head += eye(109, -127, 4.6, EMB, 0.3) + poly([(94, -138), (110, -140), (122, -127), (118, -124.6), (106, -132), (96, -131)], HIDE, sw=1.5, sh=0.8, hl=1.2, hatch=False)
    p.append(part("head", head, (92, -118), 5, "neck", drift=0.05, speed=1.6, phase=1.0, cast=-0.14))
    for q in p[1:]:                                    # air under the bombs
        q["svg"], q["pivot"] = group(q["svg"], 0, -20), [q["pivot"][0], q["pivot"][1] - 20]
    return dict(id="dragon", style="flyer", height=200, r=36, fit=3.67, motion={"hover": 4.0, "hover_speed": 2.2, "flap_speed": 5.5, "stride": 100},
                canvas=(640, 420), sheet_zoom=2.3, parts=p)
