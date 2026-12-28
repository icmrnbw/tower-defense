"""Iron Scarab (boss, world 1): a beetle the size of a tank, welded into black plate. The skull on its shell is not paint."""
import math

from build_monsters import part, shadow
from ink import INK, _outside, brush, circ, ell_d, eye, flat, group, limb, poly, poly_s, rivets, shape, tones
from monsters.wraith import clip, cut_d

SHELL = ("#8b97ab", "#3f4859", "#1a1e28")
PLATE = ("#9aa4b2", "#525b69", "#252a34")
FAR = ("#59616e", "#30353f", "#15181e")
RED = "#ff2f2f"
RIM = "#ff4d3a"


def painted(d, mat, paint, sh, **kw):
    """An inked form with markings that sit under its shading."""
    deep = tones(mat)[2]
    shade = f'<g opacity="0.75">{_outside(d, -sh * 2.1, -sh * 2.1, deep)}</g>' + _outside(d, -sh * 3, -sh * 3, "url(#hatch45)") + _outside(d, -sh, -sh, INK)
    rim = _outside(d, -1.3, -1.3, kw["rim"]) if kw.get("rim") else ""
    return shape(d, mat, sh=sh, **kw) + clip(d, paint + shade + rim)


def leg(p, name, hip, knee, foot, z, phase, near):
    """Hydraulic leg: thigh swings on a ball joint, a piston drives the spiked shin."""
    a, b, rod = (PLATE, SHELL, "steel") if near else (FAR, FAR, FAR)
    w = 1.0 if near else 0.88
    s = 1 if foot[0] >= hip[0] else -1
    thigh = limb(hip, knee, 13 * w, 10 * w, a, sw=1.9) + circ(*hip, 6.6 * w, "rust" if near else FAR, sw=1.8)
    mx, my = knee[0] + (foot[0] - knee[0]) * 0.55, knee[1] + (foot[1] - knee[1]) * 0.55
    hx, hy = (hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2
    kx, ky = knee
    fx, fy = foot
    shin = shape(cut_d([(kx - 6.6 * w * s, ky + 4, 1), (kx - 3 * s, ky - 11 * w, 1), (kx + 7 * w * s, ky, 1), (fx * 0.55 + kx * 0.45 + 6.5 * w * s, fy * 0.55 + ky * 0.45),
                         (fx + 3.5 * s, fy - 11), (fx + 11 * s, fy - 6, 1), (fx + 8 * s, fy - 1), (fx + 0.5 * s, fy + 2, 1), (fx - 3 * s, fy - 10),
                         (fx * 0.55 + kx * 0.45 - 4 * w * s, fy * 0.55 + ky * 0.45)]), b, sh=1.9, sw=1.8, rim=RIM if near else None)
    shin += "".join(poly([(mx + (4.5 - q) * s, my - 6 + q * 9), (mx + (11 - q) * s, my - 7 + q * 9), (mx + (4 - q) * s, my + 1 + q * 9)], a, sw=1.4, sh=0.7) for q in (0, 1))
    shin += limb((hx - s, hy + 6), (mx - s * 2, my + 1), 3.2, 3.2, rod, sw=1.4, hatch=False)
    shin += limb((hx * 0.45 + mx * 0.55, hy * 0.45 + my * 0.55 + 3), (mx - s * 2, my + 1), 5.6, 5.0, "brass" if near else FAR, sw=1.4, hatch=False)
    if near:
        shin += circ(kx, ky + 3, 3.4, "brass", sw=1.4)
    p.append(part("thigh_" + name, thigh, hip, z + 0.1, None if near else None, swing=0.16, phase=phase, base=0))
    p.append(part("shin_" + name, shin, knee, z, "thigh_" + name, swing=0.12, phase=phase + 0.9))


def monster():
    p = [shadow(150, 30)]
    for i, (hip, knee, foot) in enumerate((((-26, -34), (-42, -50), (-46, -3)), ((8, -34), (18, -52), (26, -3)), ((38, -34), (56, -48), (70, -3)))):
        leg(p, f"b{i}", hip, knee, foot, 0, math.pi * (i % 2) + math.pi, False)
    # belly and exhausts
    body = "".join(limb((x, y), (x - 15, y - 17), 9, 10, "rust", sw=1.8) + flat(ell_d(x - 16.5, y - 19, 4.2, 2.6, -40), "#7a0a14")
                   + flat(ell_d(x - 16.5, y - 19, 2.4, 1.4, -40), RED) for x, y in ((-44, -70), (-55, -57)))
    body += shape(cut_d([(-60, -40, 1), (-40, -24), (0, -19), (40, -23), (56, -38, 1)]), "leather", sh=2.6)
    body += "".join(brush([(x, -38), (x + 3, -28), (x + 1, -20)], 2.2) for x in (-36, -16, 4, 24))
    shell_d = cut_d([(-68, -37, 1), (-67, -58), (-52, -80), (-24, -92), (6, -90), (30, -74), (40, -46), (41, -35, 1), (12, -29), (-34, -29)])
    # the death's head on the shell
    paint = flat(cut_d([(-55, -58, 1), (-52, -73), (-40, -84), (-24, -88), (-6, -86), (8, -78), (15, -62, 1), (12, -53), (16, -47, 1), (4, -43, 1), (1, -28, 1), (-40, -28, 1),
                        (-42, -42, 1), (-55, -46, 1), (-50, -53)]), "#cdbf9b")
    paint += flat(cut_d([(-49, -65, 1), (-34, -65), (-22, -57.5, 1), (-26, -49), (-38, -46.5), (-46, -51)]), INK)
    paint += flat(cut_d([(12, -67, 1), (-4, -65.5), (-15, -57.5, 1), (-12, -49), (-1, -47), (8, -52)]), INK)
    paint += poly_s([(-19, -55), (-25, -43), (-20, -45.5), (-14, -43)], INK) + brush([(-43, -43), (-34, -39.5), (-20, -38.5), (-6, -39.5), (6, -43)], 3.0)
    paint += "".join(brush([(x, -45), (x + 0.5, -37), (x, -29)], 3.0) for x in (-36, -28, -20, -12, -4))
    paint += brush([(-20, -90), (-25, -80), (-20, -74), (-24, -66)], 2.4) + brush([(-22, -77), (-15, -73)], 1.5)
    paint += brush([(-34, -86), (-37, -78), (-33, -72)], 1.6) + brush([(-50, -50), (-44, -45), (-40, -36)], 2.0) + brush([(10, -50), (4, -46), (1, -37)], 2.0)
    paint += "".join(flat(cut_d(q), "#3f4859") for q in ([(-46, -78, 1), (-38, -80), (-34, -76, 1), (-41, -74)], [(2, -81, 1), (0, -76), (9, -71, 1), (8, -78)], [(-30, -36, 1), (-24, -34), (-29, -30, 1)]))
    paint += flat(cut_d([(-10, -90, 1), (-6, -90, 1), (-8, -72, 1)]), "#8f4a26") + flat(cut_d([(-42, -47, 1), (-39, -47, 1), (-40.5, -33, 1)]), "#8f4a26")
    paint += brush([(17, -90), (25, -66), (22, -34)], 2.6) + rivets([(27, -72), (30, -58), (30, -44), (-58, -72), (-62, -58), (-61, -47)], 1.8)
    body += painted(shell_d, SHELL, paint, 4.4, hl=2.2, rim=RIM)
    body += eye(-35, -55.5, 4.2, RED, 0.3) + f'<g transform="translate(-4,0) scale(-1,1)">{eye(0, -55.5, 4.2, RED, 0.3)}</g>'
    body += shape(cut_d([(-70, -34, 1), (-70, -44, 1), (-30, -35), (12, -35), (43, -43, 1), (43, -33, 1), (12, -25), (-30, -25)]), PLATE, sh=2.2, sw=1.8)
    body += rivets([(-62, -37.5), (-46, -33.5), (-29, -31), (-10, -30), (10, -30.5), (29, -34)], 1.9)
    body += "".join(shape(cut_d([(x - 6, y + 4, 1), (x + dx, y - 13, 1), (x + 6, y + 3, 1)]), PLATE, sh=1.4, sw=1.8, hatch=False) for x, y, dx in ((-47, -83, -9), (-27, -92, -7), (-5, -93, -5)))
    p.append(part("body", body, (0, -40), 2, swing=0.018, freq=2))
    # throat plate, head, horn
    neck = shape(cut_d([(28, -36, 1), (22, -60), (27, -85, 1), (41, -86), (55, -76), (62, -56), (62, -38, 1), (48, -30)]), PLATE, sh=3.6, rim=RIM)
    neck += brush([(33, -80), (39, -60), (37, -38)], 2.4) + rivets([(47, -74), (54, -60), (55, -46), (32, -70)], 1.9)
    neck += "".join(shape(cut_d([(x - 5, y + 4, 1), (x + 1, y - 12, 1), (x + 6, y + 5, 1)]), "bone", sh=1.3, sw=1.7, hatch=False) for x, y in ((34, -86), (48, -82)))
    p.append(part("neck", neck, (34, -46), 3, "body", swing=0.03, freq=2, phase=0.5))
    fang = shape(cut_d([(72, -36, 1), (84, -40), (97, -34), (102, -20, 1), (94, -25), (92, -20, 1), (87, -26), (84, -22, 1), (80, -28), (71, -27, 1)]), PLATE, sh=2.0, sw=1.8)
    p.append(part("fang_b", group(fang, 5, -5), (78, -38), 3.5, "head", drift=0.16, speed=4.0, phase=0.4))
    head = shape(cut_d([(52, -34), (50, -52), (60, -63), (75, -61), (87, -49), (90, -37), (80, -28), (62, -26)]), SHELL, sh=3.2, rim=RIM)
    head += flat(cut_d([(66, -36, 1), (88, -39, 1), (84, -30), (72, -29)]), "#7a0a14") + "".join(limb((x, -35), (x + 1, -30), 2.6, 2.2, "steel", sw=1.2, sh=0, hatch=False) for x in (72, 78, 84))
    head += eye(76, -48, 4.6, RED, 0.34) + eye(63, -47, 2.4, RED, 0.3) + eye(62, -38, 1.8, RED, 0.1)
    head += shape(cut_d([(56, -56, 1), (63, -61), (76, -57), (86, -47, 1), (90, -54), (80, -66), (64, -68), (55, -63)]), PLATE, sh=1.8, sw=1.8)
    p.append(part("head", head, (56, -44), 4, "neck", swing=0.05, freq=2, phase=1.0, cast=0.22))
    horn = shape(cut_d([(57, -58, 1), (61, -73), (72, -84), (79, -90), (76, -112, 1), (85, -100), (91, -93, 1), (95, -94, 1), (96, -101), (105, -106, 1), (105, -112),
                        (102, -129, 1), (114, -114), (115, -96), (105, -78), (92, -66), (84, -56, 1), (70, -52)]), ("#ccd2d8", "#77808b", "#343a44"), sh=3.0, hl=1.8, rim=RIM)
    horn += brush([(66, -62), (75, -61), (86, -66)], 2.6) + brush([(68, -73), (78, -72), (92, -78)], 2.4) + brush([(80, -84), (89, -83), (101, -88)], 2.2) + brush([(100, -98), (106, -97), (112, -101)], 1.8)
    horn += flat(cut_d([(105, -112), (102, -129, 1), (114, -114), (111, -110.5), (108, -113)]), "#8a1218")
    horn += shape(cut_d([(52, -58, 1), (57, -65, 1), (72, -61), (88, -63, 1), (90, -55, 1), (72, -51)]), "rust", sh=1.6, sw=1.8) + rivets([(60, -60), (72, -56.5), (84, -58.5)], 1.7)
    p.append(part("horn", horn, (68, -58), 5, "head"))
    p.append(part("fang_f", fang, (74, -32), 5.5, "head", drift=0.18, speed=4.0))
    for i, (hip, knee, foot) in enumerate((((-40, -32), (-58, -50), (-66, 0)), ((-6, -29), (2, -47), (6, 0)), ((26, -32), (42, -49), (52, 0)))):
        leg(p, f"f{i}", hip, knee, foot, 7, math.pi * (i % 2), True)
    dx = -20
    for q in p[1:]:
        q["svg"], q["pivot"][0] = group(q["svg"], dx), q["pivot"][0] + dx
    return dict(id="beetle", style="quad", height=120, r=26, fit=3.077, canvas=(290, 190), sheet_zoom=2.1,
                motion={"bob": 1.6, "stride": 46}, parts=p)
