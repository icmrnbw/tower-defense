"""Glacier Titan: a walking glacier that never gave back the armies it swallowed. Also used as half and quarter size shards."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell_d, flat, glow, glow_line, group, line, poly, poly_d, poly_s, shape, smooth_d, tones

ICE = ("#f4fdff", "#86bcd2", "#2f5f7c")
ICE_B = ("#a4cfdf", "#4f8199", "#1d3b4e")
LITE, MID, DARK, DEEP = "#c4e8f2", "#a3d3e3", "#5c97b3", "#3b6f8c"
SNOW = ("#ffffff", "#e6f2f5", "#9dbfcc")
CORE = "#1fb0ff"
RIM = "#38c4ff"
GHOST = "#1f4259"


def inlay(d, mat, inner, **kw):
    """shape() with extra artwork painted on the flat colour, under the light edge and the shadow."""
    s = shape(d, mat, **kw)
    base = f'<path d="{d}" fill="{tones(mat)[1]}"/>'
    return s.replace(base, base + inner, 1)


def berg(pts, facets, mat=ICE, cracks=(), **kw):
    """Angular block of ice. facets: [(points, colour)], cracks: [points]."""
    inner = "".join(poly_s(f, c) for f, c in facets)
    kw.setdefault("hatch", True)
    return inlay(poly_d(pts), mat, inner, **kw) + "".join(brush(c, w) for c, w in cracks)


def leg(x, mat, near):
    th = berg([(x - 15, -46), (x + 14, -46), (x + 15, -20), (x - 14, -18)], [([(x - 15, -46), (x - 2, -46), (x - 6, -18), (x - 14, -18)], LITE if near else "#6fa2b8")], mat, sh=3.6)
    foot = berg([(x - 13, -26), (x + 11, -27), (x + 15, -13), (x + 25, -7), (x + 26, 1), (x - 17, 1), (x - 18, -10)],
                [([(x - 13, -26), (x + 1, -27), (x - 4, -11), (x - 18, -10)], LITE if near else "#6fa2b8"), ([(x - 4, -11), (x + 8, -12), (x + 12, 1), (x - 5, 1)], DARK if near else "#3a6880")],
                mat, sh=3.4, rim=RIM if near else None, cracks=[([(x + 1, -27), (x - 4, -12), (x - 6, 1)], 1.8)])
    foot += "".join(poly([(x + a, -4), (x + a + 5, -4), (x + a + 4, 2.5)], SNOW, sw=1.2, sh=0, hl=0, hatch=False) for a in (8, 15, 21))
    return th, foot


def blade(x, y, ang, length, w=5.0, mat="steel"):
    """Broken sword frozen into the back, hilt outwards."""
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x + c * u - s * v, y + s * u + c * v)
    g = length * 0.68
    out = poly([q(0, -w / 2), q(g, -w / 2), q(g, w / 2), q(0, w / 2)], mat, sw=1.6, sh=w * 0.25, hl=0.9, hatch=False)
    out += line("M%.1f,%.1f L%.1f,%.1f" % (*q(g, 0), *q(length, 0)), 6.4) + line("M%.1f,%.1f L%.1f,%.1f" % (*q(g, 0), *q(length, 0)), 3.0, "#8f4a26")
    out += line("M%.1f,%.1f L%.1f,%.1f" % (*q(g, -w * 1.5), *q(g, w * 1.5)), 6.0) + line("M%.1f,%.1f L%.1f,%.1f" % (*q(g, -w * 1.5), *q(g, w * 1.5)), 2.8, "#b0813a")
    return out + circ(*q(length + 1, 0), 2.6, "brass", sw=1.4)


def monster():
    p = [shadow(118, 26)]
    # ---- far arm and legs
    arm_b = berg([(26, -104), (50, -98), (58, -78), (54, -58), (36, -56), (28, -72)], [([(26, -104), (42, -100), (40, -58), (28, -72)], "#6fa2b8")], ICE_B, sh=4)
    p.append(part("arm_b", arm_b, (38, -92), 0, "torso", swing=0.26, phase=0, cast=-2.2))
    fist_b = berg([(36, -64), (56, -66), (66, -46), (70, -26), (62, -14), (42, -13), (34, -26), (36, -44)],
                  [([(36, -64), (48, -65), (50, -40), (34, -26), (36, -44)], "#6fa2b8"), ([(50, -40), (60, -42), (62, -14), (48, -13)], "#3a6880")], ICE_B, sh=4.4, rim=RIM,
                  cracks=[([(48, -64), (50, -40), (47, -14)], 2.2)])
    fist_b += brush([(47, -28), (47.5, -20), (47, -13)], 2.2) + brush([(57, -28), (57.5, -20), (57, -13)], 2.2)
    p.append(part("fist_b", fist_b, (46, -62), 0.1, "arm_b", drift=0.06, speed=1.4, cast=0.3))
    for side, x, z, ph, mat in (("b", 19, 1, math.pi, ICE_B), ("f", -14, 4, 0.0, ICE)):
        th, ft = leg(x, mat, side == "f")
        p.append(part("thigh_" + side, th, (x, -44), z, swing=0.32, phase=ph))
        p.append(part("shin_" + side, ft, (x, -23), z + 0.1, "thigh_" + side, knee=0.4, phase=ph))

    # ---- graveyard on the back
    junk = line("M-34,-104 L-70,-156", 5.6) + line("M-34,-104 L-70,-156", 2.6, "#6f4524")
    junk += poly([(-66, -150), (-77, -153), (-77, -171), (-65, -159)], "iron", sw=1.6, sh=1.2, hl=0.8, hatch=False)
    junk += line("M10,-108 L30,-146", 4.4) + line("M10,-108 L30,-146", 1.8, "#8a7a5c")       # arrows
    junk += line("M18,-104 L43,-136", 4.4) + line("M18,-104 L43,-136", 1.8, "#8a7a5c")
    junk += poly([(26, -138), (24, -146), (32, -155), (37, -151), (34, -141)], "blood", sw=1.4, sh=1, hl=0.6, hatch=False)
    junk += poly([(37, -129), (37, -138), (47, -145), (51, -140), (46, -131)], "blood", sw=1.4, sh=1, hl=0.6, hatch=False)
    p.append(part("flag", blob([(-62, -146), (-77, -141), (-90, -146), (-101, -137), (-90, -133), (-97, -123), (-83, -127), (-86, -110), (-74, -121), (-68, -111), (-53, -131)],
                               "blood", tension=0.4, sh=2.8) + brush([(-64, -141), (-78, -135), (-91, -139)], 1.8),
                  (-58, -138), 2.0, "torso", drift=0.13, speed=2.6))
    p.append(part("junk", junk + blade(-2, -112, -84, 42, 4.6, "iron"), (0, -50), 2.1, "torso"))

    # ---- the glacier
    body = [(-56, -74), (-62, -96), (-54, -104), (-58, -128), (-43, -116), (-34, -150), (-20, -124), (-10, -140), (2, -120), (12, -128), (22, -110),
            (40, -106), (52, -88), (46, -66), (36, -48), (22, -36), (-28, -36), (-46, -52)]
    fac = [([(-62, -96), (-54, -104), (-58, -128), (-43, -116), (-34, -92), (-56, -74)], LITE),
           ([(-43, -116), (-34, -150), (-30, -120), (-34, -92)], LITE), ([(-34, -150), (-20, -124), (-14, -98), (-34, -92), (-30, -120)], DARK),
           ([(-20, -124), (-10, -140), (-4, -98), (-14, -98)], LITE), ([(-10, -140), (2, -120), (10, -98), (-4, -98)], DARK),
           ([(2, -120), (12, -128), (22, -110), (40, -106), (20, -98), (10, -98)], LITE),
           ([(20, -98), (40, -106), (52, -88), (46, -66), (32, -78)], DARK),
           ([(-34, -92), (-14, -98), (10, -98), (0, -60), (-30, -60)], MID),
           ([(-30, -60), (-46, -52), (-28, -36), (-8, -36), (-12, -54)], DARK),
           ([(-12, -54), (-8, -36), (22, -36), (36, -48), (20, -50)], DEEP)]
    dead = ""
    torso = inlay(poly_d(body), ICE, "".join(poly_s(f, c) for f, c in fac) + dead, sh=5, hl=1.8, rim=RIM, rim_w=1.5)
    torso += "".join(brush(c, w) for c, w in (([(-34, -92), (-10, -98), (20, -98), (32, -78)], 2.4), ([(-34, -146), (-30, -120), (-34, -92), (-30, -60), (-12, -54), (-8, -38)], 2.6), ([(-10, -138), (-5, -112), (-4, -98)], 2), ([(20, -50), (36, -48)], 1.8)))
    p.append(part("torso", torso, (0, -44), 3, swing=0.045, freq=1))

    # ---- core: a hole in the chest with a star inside
    hole = [(4, -90), (18, -97), (33, -88), (38, -72), (28, -57), (11, -56), (1, -70)]
    veins = [[(27, -88), (37, -101), (43, -101)], [(11, -60), (2, -50), (5, -43), (0, -38)], [(6, -74), (-6, -79), (-12, -74), (-22, -78)], [(33, -66), (42, -60), (43, -54)],
             [(10, -90), (4, -101), (8, -108), (3, -116)]]
    core = "".join(brush(c, 6.4, INK, tension=0.2, taper=(1, 0)) for c in veins)
    core += "".join(brush(c, 3.4, CORE, tension=0.2, taper=(1, 0)) + brush(c, 1.3, "#ffffff", tension=0.2, taper=(1, 0)) for c in veins)
    core += poly(hole, (LITE, "#123048", "#0c1c2c"), sw=2.2, sh=0, hl=0, hatch=False)
    p.append(part("core", core, (18, -75), 3.1, "torso"))
    burst = [(19 + math.cos(i * math.pi / 8 + 0.2) * r, -75 + math.sin(i * math.pi / 8 + 0.2) * r) for i, r in enumerate((14, 6.5, 11, 6, 15, 6.5, 10, 6, 13, 6, 12, 7, 15.5, 6.5, 10.5, 6))]
    p.append(part("star", glow(19, -75, 8.6, CORE, halo=1.9) + poly_s(burst, CORE) + poly_s([(19 + (x - 19) * 0.62, -75 + (y + 75) * 0.62) for x, y in burst], "#eafaff"),
                  (19, -75), 3.2, "torso", glow=0.6, speed=2.2))
    teeth = "".join(poly(t, ICE, sw=1.5, sh=1, hl=1, hatch=False) for t in ([(5, -91), (13, -96), (12, -82)], [(23, -95), (31, -90), (24, -84)], [(28, -58), (20, -56), (25, -66)], [(12, -55), (5, -62), (13, -66)]))
    p.append(part("fangs", teeth, (18, -75), 3.3, "torso"))

    # ---- head: small, low and furious; a brow like a cliff, a jaw full of icicles
    head = "".join(poly(t, ICE, sw=1.8, sh=1.8, hl=1.2, hatch=False) for t in ([(27, -116), (22, -146), (39, -124)], [(38, -122), (42, -151), (52, -122)], [(51, -121), (62, -141), (62, -116)]))
    head += berg([(28, -96), (34, -80), (50, -75), (64, -82), (66, -96), (48, -92)], [([(28, -96), (34, -80), (42, -78), (40, -94)], MID)], ICE, sh=2.6, rim=RIM)
    head += poly_s([(33, -101), (67, -101), (65, -88), (40, -86)], INK)
    head += "".join(poly([(x, -83 + abs(x - 50) * 0.05), (x + 5.4, -83), (x + 3.4, -83 - l)], SNOW, sw=1.2, sh=0.6, hl=0, hatch=False) for x, l in ((40, 8), (47, 10), (54, 9), (60, 11)))
    head += berg([(22, -108), (27, -122), (42, -128), (58, -123), (72, -107), (66, -98), (50, -99), (34, -95), (24, -99)],
                 [([(22, -108), (27, -122), (42, -128), (40, -108), (34, -95), (24, -99)], LITE), ([(42, -128), (58, -123), (72, -107), (52, -110)], MID), ([(52, -110), (72, -107), (66, -98), (50, -99)], DARK)], sh=2.2, rim=RIM)
    head += "".join(poly([(x, -99), (x + 5.4, -99.4), (x + 2.4, -99 + l)], SNOW, sw=1.2, sh=0.6, hl=0, hatch=False) for x, l in ((36, 10), (43, 7), (50, 9), (57, 7)))
    head += poly_s([(33, -112), (52, -106), (51, -98.6), (37, -100.5)], INK) + poly_s([(55, -106), (70, -111), (68, -100), (56, -98.6)], INK)
    head += glow_line("M38.5,-105.8 L49,-101.6", CORE, 4) + glow_line("M57.4,-101.6 L66,-104.6", CORE, 3.8)
    head += poly([(26, -121), (42, -120), (54, -111), (53, -105), (40, -111.5), (28, -113)], ICE, sw=1.4, sh=0, hl=1.4, hatch=False)
    head += poly([(54, -111), (62, -117), (73, -115), (74, -109), (64, -109.5), (55, -105)], ICE, sw=1.4, sh=0, hl=1.2, hatch=False)
    p.append(part("head", head, (34, -98), 5, "torso", swing=0.05, freq=2, phase=1))

    # ---- near arm: a boulder on a boulder, with a man still inside
    arm = poly([(-54, -96), (-73, -122), (-44, -108)], ICE, sh=2.6, hatch=False) + poly([(-44, -106), (-49, -136), (-24, -112)], ICE, sh=3, hatch=False)
    arm += berg([(-58, -86), (-52, -108), (-28, -117), (-8, -106), (-5, -84), (-16, -62), (-40, -58), (-55, -68)],
                [([(-58, -86), (-52, -108), (-28, -117), (-34, -88)], "#e9f8fb"), ([(-28, -117), (-8, -106), (-5, -84), (-34, -88)], MID), ([(-34, -88), (-5, -84), (-16, -62), (-28, -60)], DARK)], sh=4.2,
                cracks=[([(-28, -116), (-34, -88), (-28, -61)], 2.4), ([(-34, -88), (-7, -84)], 2)])
    p.append(part("arm_f", arm, (-32, -90), 6, "torso", swing=0.26, phase=math.pi, cast=-2.5))
    fist = [(-48, -70), (-18, -72), (-5, -50), (-4, -26), (-10, -8), (-20, -5), (-23, -14), (-27, -3), (-39, -2), (-42, -13), (-47, -4), (-58, -9), (-63, -28), (-59, -50)]
    man = poly_s([(-53, -60), (-30, -69), (-10, -58), (-7, -32), (-16, -18), (-50, -18), (-58, -38)], "#6aa9c4")
    man += poly_s([(-52, -18), (-53, -30), (-44, -36), (-37, -38), (-26, -38), (-18, -34), (-11, -18)], GHOST)          # shoulders
    man += flat(smooth_d([(-46, -55), (-42, -62), (-31, -63), (-24, -57), (-24, -50), (-26, -46), (-26, -37), (-30, -33), (-36, -34), (-39, -43), (-45, -47)]), "#d3e8ea")
    man += poly_s([(-51, -53), (-45, -64), (-35, -69), (-25, -65), (-18, -56), (-26, -57.5), (-37, -58)], GHOST) + line("M-35,-68 L-31,-58", 1.6, "#6aa9c4")   # kettle helmet
    man += flat(ell_d(-39.5, -51.5, 3.3, 3.5), INK) + flat(ell_d(-29.4, -51.5, 2.8, 3.5), INK) + poly_s([(-34, -47.6), (-36, -44.8), (-32.6, -44.8)], INK)
    man += flat(ell_d(-32, -39.5, 3.9, 3.8), INK) + "".join(poly_s([(x, -43.6), (x + 1.7, -43.6), (x + 0.9, -41.2)], "#ffffff") for x in (-35.4, -33.0, -30.6))
    man += "".join(brush(f, 2.7, "#d3e8ea", taper=(0.7, 0.5)) for f in ([(-15, -31), (-18, -38), (-19, -44)], [(-14, -32), (-15, -40), (-15, -47)], [(-13, -32), (-11.6, -40), (-10.6, -45)], [(-14, -30), (-19, -33), (-22, -36)]))
    man += flat(ell_d(-14, -29.5, 3.4, 3.8), "#d3e8ea") + poly_s([(-16, -28), (-11.6, -28), (-10, -14), (-20, -14)], GHOST)                    # a hand on the inside of the ice
    man += poly_s([(-62, -48), (-49, -70), (-44, -70), (-60, -26)], "#e9f8fb") + poly_s([(-39, -70), (-35, -70), (-54, -20), (-57, -24)], LITE)
    f = inlay(poly_d(fist), ICE, man, sh=4.2, hl=1.8, rim=RIM, rim_w=1.4)
    f += brush([(-23, -26), (-22.5, -18), (-23, -11)], 2.4) + brush([(-42, -24), (-41.5, -17), (-42, -11)], 2.4)
    p.append(part("fist_f", f, (-33, -66), 6.1, "arm_f", drift=0.06, speed=1.4, phase=1.5, cast=0.25))
    for q in p:                                        # daylight between the arms and the body
        dx, dy = {"arm_f": (-9, 0), "fist_f": (-9, 0), "arm_b": (9, 0), "fist_b": (9, 0), "head": (6, 5)}.get(q["name"], (0, 0))
        q["svg"], q["pivot"] = group(q["svg"], dx, dy), [q["pivot"][0] + dx, q["pivot"][1] + dy]
    return dict(id="ice_golem", style="biped", height=150, r=34, fit=3.71, motion={"bob": 3.0, "stride": 78}, parts=p)
