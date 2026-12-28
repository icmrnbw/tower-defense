"""The Void Sovereign, final boss: an emperor who swallowed the sun and kept the throne."""
import math

from build_monsters import part, shadow
from ink import INK, _sample, blob, brush, circ, eye, flat, glow_line, limb, line, poly, poly_d, poly_s, shape, skull, smooth_d

VOID = ("#9b6be0", "#45237a", "#180a2e")
VOID_B = ("#5e3f94", "#2a1650", "#10071f")
ROBE = ("#b8507c", "#61203f", "#260b1a")
ROBE_B = ("#7a3354", "#3c1428", "#180710")
STONE = ("#a99cc6", "#51476a", "#211b30")
BONE = ("#fff8e4", "#cfc3a4", "#6f6248")
BONE_B = ("#b5a98c", "#7c715a", "#3a3427")
GOLD = ("#ffe9a0", "#c9931f", "#5e3a0a")
VIO = "#c24dff"
HOT = "#f6d9ff"
RIM = "#b95cff"


def tendril(pts, w0, w1, mat, suckers=0, side=1, **kw):
    """Tentacle along pts, w0 thick at the root; suckers line one edge."""
    fine = _sample(pts, 1.0, 8)
    n = len(fine) - 1
    left, right, dots = [], [], ""
    for i, (x, y) in enumerate(fine):
        a, b = fine[max(0, i - 1)], fine[min(n, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        w = (w0 + (w1 - w0) * (i / n) ** 0.85) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
        if suckers and i % suckers == suckers // 2 and w > 1.9:
            q = w * 0.45 * side
            dots += circ(x + nx * q, y + ny * q, w * 0.36, ("#ffffff", "#d58cff", "#6a2aa8"), sw=0.9, sh=0, hl=0, hatch=False)
    kw.setdefault("sh", min(3.4, w0 * 0.2))
    kw.setdefault("hl", 1.2)
    return shape(poly_d(left + right[::-1]), mat, **kw) + dots


def spire(ang, r0, r1, w, cx=2, cy=-86):
    """Blade of the throne's black halo: ang in degrees from straight up, negative = behind him."""
    a = math.radians(ang)
    q = lambda r, off: (cx + math.sin(a) * r + math.cos(a) * off, cy - math.cos(a) * r + math.sin(a) * off)
    rk = r0 + (r1 - r0) * 0.6
    out = poly([q(r0, -w), q(rk, -w * 0.9), q(rk + 5, -w * 1.5), q(r1, 0), q(rk + 5, w * 1.5), q(rk, w * 0.9), q(r0, w)], STONE, sh=2.0, hl=1.6)
    out += brush([q(r0 + 6, 0), q(rk, 0), q(r1 - 9, 0)], 2.4)
    return out + poly([q(rk - 5, -w * 1.35), q(rk + 1, -w * 1.35), q(rk + 1, w * 1.35), q(rk - 5, w * 1.35)], GOLD, sw=1.5, sh=1, hl=0.8, hatch=False)


def bone_hand(x, y, angs, mat, ln=13, w=3.6, claw=True):
    out = ""
    for k, a in enumerate(angs):
        r = math.radians(a)
        x1, y1 = x + math.cos(r) * ln * 0.55, y + math.sin(r) * ln * 0.55
        r2 = r + 0.5
        x2, y2 = x1 + math.cos(r2) * ln * 0.55, y1 + math.sin(r2) * ln * 0.55
        r3 = r2 + 0.45
        out += limb((x, y), (x1, y1), w, w, mat, sw=1.5) + poly([(x1 + math.sin(r2) * w * 0.55, y1 - math.cos(r2) * w * 0.55), (x2, y2), (x2 + math.cos(r3) * ln * 0.5, y2 + math.sin(r3) * ln * 0.5),
                                                                (x1 - math.sin(r2) * w * 0.55, y1 + math.cos(r2) * w * 0.55)], mat, sw=1.5, sh=0.8, hl=0.6, hatch=False)
    return out + circ(x, y, w * 1.25, mat, sw=1.5)


def monster():
    p = [shadow(130, 24)]
    # ---- the cloak: living tentacles behind the throne
    back = (("a", [(-30, -92), (-62, -104), (-84, -92), (-104, -104), (-126, -92), (-130, -76)], 24, VOID_B, 0.10, 1.5, 0.0, 1),
            ("b", [(-34, -70), (-66, -70), (-84, -48), (-110, -46), (-124, -26), (-112, -14)], 26, VOID, 0.10, 1.9, 1.3, -1),
            ("c", [(-24, -50), (-46, -36), (-58, -14), (-82, -8), (-96, -16)], 25, VOID_B, 0.12, 1.7, 2.6, -1),
            ("d", [(34, -56), (60, -44), (74, -20), (96, -14), (108, -26)], 23, VOID_B, 0.11, 1.8, 3.9, 1))
    for name, pts, w, mat, amp, sp, ph, side in back:
        p.append(part("cloak_" + name, tendril(pts, w, 2, mat, 5 if mat is VOID else 0, side, rim=RIM), pts[0], -3 if mat is VOID_B else -2, "throne", drift=amp, speed=sp, phase=ph))

    # ---- throne: a halo of black blades
    th = "".join(spire(a, 40, r, 6.6) for a, r in ((-78, 96), (-46, 122), (26, 112), (-14, 128), (-62, 112), (-30, 128)))
    th += poly([(-62, -46), (-70, -84), (-62, -112), (-44, -134), (-18, -146), (28, -140), (30, -46)], STONE, sh=4, hl=1.8, rim=RIM)
    th += poly([(-54, -50), (-60, -84), (-53, -106), (-38, -124), (-14, -134), (-14, -50)], ROBE_B, sw=1.6, sh=3) + line("M-65,-86 L-57,-110 L-41,-129 L-16,-140", 2.2, GOLD[1])
    p.append(part("throne", th, (0, -50), -1, swing=0.0))
    seat = poly([(-70, -58), (-64, -66), (58, -64), (64, -56), (58, -44), (40, -34), (-44, -34), (-64, -44)], STONE, sh=4, hl=1.6, rim=RIM)
    seat += line("M-65,-54 L60,-53", 3.8) + line("M-65,-54.4 L60,-53.4", 1.8, GOLD[1])
    seat += "".join(skull(x, -43.5, s, BONE_B) for x, s in ((-50, 7), (-35, 7.6), (-19, 7.2)))
    p.append(part("seat", seat, (0, -50), 0.6, "throne"))

    # ---- far arm on the arm of the throne
    rest = poly([(20, -80), (66, -76), (70, -70), (66, -58), (20, -60)], STONE, sh=3, rim=RIM) + line("M30,-75 L67,-71", 1.8, GOLD[1])
    p.append(part("rest", rest, (0, -50), 0.65, "throne"))
    p.append(part("arm_b", limb((26, -122), (44, -98), 8, 7, BONE_B) + limb((44, -98), (58, -84), 7, 6, BONE_B) + bone_hand(59, -83, (0, 30, 60), BONE_B, 15, 4), (26, -122), 0.8, "torso", drift=0.025, speed=1.8))
    p.append(part("sleeve_b", blob([(14, -130), (34, -128), (46, -108), (54, -92), (46, -90), (48, -72), (38, -84), (32, -66), (22, -86)], ROBE_B, tension=0.5, sh=3), (26, -122), 0.9, "torso", drift=0.05, speed=1.8, phase=1))

    # ---- front tentacles pour out from under the robe
    front = (("e", [(-18, -40), (-33, -22), (-30, -4), (-46, 6), (-64, 2), (-68, -10)], 20, 0.10, 2.1, 0.5, -1),
             ("f", [(4, -36), (2, -16), (18, -2), (8, 10), (-8, 10)], 21, 0.12, 2.3, 2.0, 1),
             ("g", [(34, -40), (40, -18), (58, -4), (80, -2), (88, -12), (80, -20)], 24, 0.09, 1.9, 3.4, 1))
    for name, pts, w, amp, sp, ph, side in front:
        p.append(part("cloak_" + name, tendril(pts, w, 2, VOID, 5, side, rim=RIM), pts[0], 1.5, "throne", drift=amp, speed=sp, phase=ph))

    # ---- robe over the knees
    lap = blob([(-28, -76), (-4, -82), (24, -82), (50, -74), (62, -62), (62, -46), (66, -26), (56, -32), (52, -14), (43, -30), (34, -12), (26, -30), (14, -16), (8, -32), (-6, -20), (-10, -36), (-24, -28), (-28, -48)],
               ROBE, tension=0.6, sh=4.6, rim=RIM, rim_w=1.4)
    lap += brush([(44, -74), (54, -58), (54, -34)], 2.8) + brush([(24, -78), (38, -58), (38, -32)], 2.8) + brush([(4, -76), (18, -56), (18, -34)], 2.6) + brush([(-14, -74), (-2, -54), (-4, -36)], 2.4)
    lap += poly([(-4, -84), (20, -84), (28, -40), (22, -26), (16, -34), (10, -24), (4, -38)], ROBE_B, sw=1.7, sh=2.6) + line("M-1,-82 L7.4,-38", 1.8, GOLD[1]) + line("M17,-82 L24.6,-40", 1.8, GOLD[1]) + seal(13, -50)
    p.append(part("lap", lap, (0, -76), 2, "throne", swing=0.02, freq=1))

    # ---- ribcage with the black sun in it
    tor = blob([(-32, -132), (-36, -108), (-27, -86), (-20, -70), (28, -70), (36, -86), (43, -108), (38, -132), (4, -142)], ROBE_B, tension=0.6, sh=3.4, rim=RIM)
    tor += flat(smooth_d([(-25, -127), (-29, -106), (-19, -84), (4, -76), (28, -84), (37, -106), (33, -127), (4, -136)]), INK)
    p.append(part("torso", tor, (0, -72), 3, "throne", swing=0.03, freq=1))
    sx, sy = 8, -104
    ray = [(sx + math.cos(i * math.pi / 12) * r, sy + math.sin(i * math.pi / 12) * r) for i, r in enumerate((29, 19, 24, 18, 27, 19, 23, 18, 30, 19, 24, 18, 28, 19, 23, 18, 27, 19, 24, 18, 30, 19, 23, 18))]
    p.append(part("corona", f'<circle cx="{sx}" cy="{sy}" r="29" fill="{VIO}" opacity="0.32"/>' + poly_s(ray, VIO), (sx, sy), 3.1, "torso", glow=0.5, speed=2.0))
    p.append(part("sun", f'<circle cx="{sx}" cy="{sy}" r="17.6" fill="{HOT}"/><circle cx="{sx + 1}" cy="{sy + 1}" r="15" fill="{INK}"/>'
                  + brush([(sx - 9, sy - 3), (sx - 5.5, sy - 8), (sx, sy - 10)], 1.6, "#6a35a8"), (sx, sy), 3.2, "torso"))
    ribs = ""
    for w, c in ((8, INK), (4.8, BONE[1])):
        for i in range(4):
            y = -124 + i * 11
            q = (0, 1.5, 4, 8)[i]
            ribs += brush([(-30 + q, y - 3), (-26 + q, y + 5), (-15 + q * 0.8, y + 7), (-8 + q * 0.7, y + 2)], w, c, taper=(0.9, 0.0))
            ribs += brush([(39 - q, y - 3), (35 - q, y + 5), (27 - q * 0.8, y + 7), (22 - q * 0.7, y + 3)], w, c, taper=(0.9, 0.0))
    ribs += limb((17, -146), (9, -129), 9, 11, BONE_B, sw=1.7) + "".join(line(f"M{12 - i * 2.2:.1f},{-140 + i * 5} l9,3", 1.7) for i in range(3))
    ribs += blob([(-24, -76), (4, -70), (33, -76), (31, -63), (4, -57), (-22, -63)], GOLD, tension=0.7, sh=2, hatch=False) + skull(6, -62, 8.4)
    p.append(part("ribs", ribs, (0, -72), 3.3, "torso"))

    # ---- high collar and head
    col = poly([(-24, -128), (-42, -158), (-31, -157), (-26, -182), (-8, -164), (28, -166), (46, -184), (49, -160), (60, -160), (44, -126), (26, -132), (6, -127), (-10, -132)], ROBE, sh=3.4, rim=RIM)
    col += line("M-22,-133 L-37,-154.5 L-29,-153 L-24,-173 L-10,-160", 1.8, GOLD[1]) + line("M42,-131 L55,-156.5 L46.5,-156 L43,-175 L30,-161", 1.8, GOLD[1])
    p.append(part("collar", col, (8, -130), 2.95, "torso", swing=0.015, freq=2))
    teeth = lambda y0, y1, xs: "".join(poly_s([(x, y0), (x + 3.3, y0), (x + 2.9, y1), (x + 0.5, y1)], BONE[0]) for x in xs)
    jaw = blob([(0, -150), (3, -137), (9, -127), (16, -122), (27, -122), (33, -128), (36, -138), (37, -148), (30, -138), (12, -138)], BONE, tension=0.6, sh=2.0, rim=RIM)
    jaw += poly_s([(8, -141), (35, -141), (33, -134), (11, -133)], INK) + teeth(-134.4, -139.6, (11.5, 15.5, 19.5, 23.5, 27.5)) + brush([(12, -130), (20, -128), (28, -131)], 1.4)
    p.append(part("jaw", jaw, (4, -148), 4.9, "head", drift=0.05, speed=2.4, base=0.04, cast=0.3))
    crown = "".join(poly(t, GOLD, sw=1.8, sh=2.2, hl=1.3, hatch=False) for t in (
        [(-15, -180), (-36, -208), (-23, -204), (-3, -184)], [(38, -184), (62, -210), (57, -198), (51, -178)],
        [(-10, -183), (-18, -226), (-7, -214), (6, -186)], [(29, -186), (43, -230), (45, -214), (44, -182)],
        [(3, -186), (8, -228), (19, -254), (28, -229), (34, -186)]))
    crown += poly_s([(11.5, -188), (15, -224), (19, -238), (22.5, -224), (25.5, -188)], INK) + glow_line("M18.8,-226 V-193", VIO, 2.8)
    crown += blob([(-17, -183), (-1, -189), (18, -191), (37, -189), (53, -182), (51, -170), (35, -176), (18, -178), (0, -176), (-15, -169)], GOLD, tension=0.7, sh=2.2, rim=RIM)
    crown += "".join(circ(x, y, 2.6, "#7a2aa8", sw=1.2, sh=0.6, hl=0.6, hatch=False) for x, y in ((-8, -178.5), (4, -182), (33, -182.2), (44, -178.4))) + circ(18.5, -184.4, 4.6, VIO, sw=1.5, sh=0.8, hl=1.1, hatch=False)
    hd = blob([(-12, -164), (-9, -176), (14, -181), (38, -177), (47, -165), (46, -155), (40, -151), (38, -140), (24, -140), (9, -141), (3, -148), (-7, -151)], BONE, tension=0.7, sh=2.4, rim=RIM)
    hd += poly_s([(-3, -152), (7, -151), (13, -141), (9, -140), (3, -147)], INK) + poly_s([(45, -153), (37.5, -152), (36.6, -141), (39, -141), (40.5, -149)], INK)       # hollow cheeks
    hd += poly_s([(27, -157), (32, -156), (34, -147.6), (23.6, -148.6)], INK)
    hd += poly_s([(-3, -171), (22, -161), (21, -152), (4, -152.5), (-3, -159)], INK) + poly_s([(47, -169.5), (28.6, -161), (29, -153), (42, -152.6), (46, -158)], INK)     # sockets
    hd += eye(10.6, -159.4, 4.9, VIO, 0.36) + eye(37.2, -159.2, 4.3, VIO, -0.3)
    hd += poly([(-10, -170), (-2, -177), (16, -170), (26, -160.5), (21, -159), (6, -166.5)], BONE, sw=1.5, sh=0, hl=1.2, hatch=False) + poly([(48, -171), (41, -176), (31, -169), (26, -160.5), (30, -159.4), (40, -166)], BONE, sw=1.5, sh=0, hl=1.0, hatch=False)
    hd += poly_s([(9, -146), (37, -146), (37, -140.4), (11, -140.4)], INK) + teeth(-146.6, -140.6, (11.5, 15.6, 19.7, 23.8, 27.9, 32)) + brush([(12, -178), (9, -173), (12, -170)], 1.3)
    p.append(part("head", hd + crown, (10, -146), 5, "torso", swing=0.035, freq=2, phase=1, cast=-0.08))

    # ---- scythe and the hand that holds it
    st = line("M80.6,-8 L73,-200", 7.6) + line("M80.6,-8 L73,-200", 4.4, STONE[1]) + line("M79.6,-8 L72,-200", 1.2, STONE[0])
    st += poly([(76, -11), (85.2, -11), (81.4, 8)], GOLD, sw=1.6, sh=1.2, hatch=False) + "".join(line(f"M{x - 4},{y} L{x + 4},{y - 0.6}", 5.4) + line(f"M{x - 4},{y} L{x + 4},{y - 0.6}", 2.6, GOLD[1]) for x, y in ((79.4, -34), (76.4, -112), (74.6, -160)))
    bl = [(68, -200), (84, -213), (110, -213), (136, -197), (150, -172), (154, -144), (139, -166), (120, -181), (99, -187), (80, -184), (68, -186)]
    st += shape(smooth_d(bl[:6], False, 0.9) + " L" + smooth_d(bl[5:], False, 0.9)[1:] + " Z", "steel", sh=3.0, hl=2, rim=RIM, rim_w=1.8)
    st += brush([(92, -205), (116, -202), (134, -186)], 2.2, "#5a626a") + brush([(98, -200), (103, -195), (100, -190)], 1.8)
    st += glow_line(smooth_d([(152, -150), (137, -168), (119, -182), (99, -188.5), (86, -188)], False), VIO, 2.4)
    st += poly([(70, -200), (54, -212), (45, -203), (56, -199), (68, -188)], "steel", sh=1.6, hatch=False) + skull(73, -194, 11, BONE) + eye(69.2, -194.6, 2.2, VIO) + eye(77.2, -194.6, 2.2, VIO)
    p.append(part("scythe", st, (77, -84), 6.2, "fore_f", drift=0.03, speed=1.8, cast=0.9))
    fore = limb((-28, -76), (70, -84), 9.5, 7.4, BONE, rim=RIM) + brush([(4, -78), (30, -79.5), (56, -82)], 1.8)
    p.append(part("fore_f", fore, (-28, -76), 6.1, "arm_f", drift=0.02, speed=1.8, cast=-0.3))
    fist = "".join(limb((71, y), (85, y + 2), 5.2, 4.6, BONE, sw=1.5) for y in (-90, -85, -80)) + circ(70, -84, 6.4, BONE, sw=1.5) + poly([(70, -90), (78, -97), (76, -88)], BONE, sw=1.5, sh=0.8, hatch=False)
    p.append(part("fist", fist, (71, -84), 6.4, "fore_f"))
    slv = blob([(-54, -122), (-36, -130), (-24, -118), (-20, -100), (-12, -90), (0, -92), (3, -76), (-2, -62), (2, -42), (-9, -54), (-14, -34), (-24, -54), (-40, -40), (-42, -66), (-54, -84)], ROBE, tension=0.6, sh=4, rim=RIM)
    slv += brush([(-42, -116), (-36, -88), (-20, -52)], 2.6) + brush([(-32, -112), (-24, -90), (-10, -64)], 2.2) + line("M0,-89 Q3,-76 -2.6,-62", 2, GOLD[1])
    p.append(part("arm_f", slv, (-36, -120), 6.3, "torso", drift=0.025, speed=1.8, cast=-0.25))
    pad = poly([(-56, -130), (-82, -152), (-44, -142)], GOLD, sw=1.8, sh=2, hatch=False) + poly([(-46, -138), (-58, -170), (-30, -144)], GOLD, sw=1.8, sh=2.2, hatch=False)
    pad += blob([(-62, -114), (-60, -132), (-45, -144), (-26, -141), (-15, -127), (-17, -113), (-28, -118), (-39, -110), (-50, -115)], GOLD, tension=0.7, sh=3.4, rim=RIM) + skull(-39, -127, 8.6)
    p.append(part("pad", pad, (-36, -120), 6.5, "arm_f"))

    # ---- skulls that did not kneel in time
    for i, (x, y, rx, ry, ph, s) in enumerate(((-122, -126, 15, 20, 0.0, 11), (134, -92, 15, 22, 2.2, 10), (-112, -34, 18, 10, 4.0, 9))):
        f = lambda *q: [(x + a * s, y + b * s) for a, b in q]
        fl = blob(f((0.8, -0.6), (0.2, -1.5), (-0.8, -2.0), (-2.0, -3.3), (-1.8, -2.0), (-2.6, -1.9), (-4.0, -2.4), (-2.9, -0.9), (-2.0, -0.4), (-2.6, 0.5), (-0.9, 0.7), (0.4, 0.5)), ("#ecc0ff", VIO, "#5a1a90"), tension=0.8, sw=1.5, sh=0, hl=1, hatch=False)
        fl += flat(smooth_d(f((0.3, -0.8), (-0.6, -1.5), (-1.3, -2.1), (-1.4, -1.3), (-2.5, -1.4), (-1.6, -0.5), (-0.7, 0.2))), HOT)
        sk = skull(x, y, s) + eye(x - s * 0.36, y - s * 0.05, s * 0.17, VIO) + eye(x + s * 0.36, y - s * 0.05, s * 0.17, VIO)
        p.append(part(f"skull{i}", fl + sk, (x, y), 7 + i * 0.1, orbit=(rx, ry), speed=1.4, phase=ph))
    return dict(id="lich", style="float", height=240, r=40, fit=3.8, motion={"hover": 5.0, "hover_speed": 1.6, "stride": 90}, canvas=(600, 470), parts=p)


def seal(x, y):
    """Seal of the dynasty: a black sun."""
    return "".join(poly_s([(x + 9 * math.cos(t), y + 9 * math.sin(t)), (x + 5 * math.cos(t + 0.35), y + 5 * math.sin(t + 0.35)), (x + 5 * math.cos(t - 0.35), y + 5 * math.sin(t - 0.35))], GOLD[1])
                   for t in [math.tau * k / 8 for k in range(8)]) + circ(x, y, 4.6, GOLD, sw=1, sh=0, hl=0, hatch=False) + circ(x, y, 2.6, INK, sw=0, sh=0, hl=0, hatch=False)
