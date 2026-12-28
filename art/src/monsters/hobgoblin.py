"""Hobgoblin shieldbearer: gas-masked riot trooper behind a scrap-metal door with a skull painted on it."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, ell, flat, group, limb, line, poly, poly_s, rivets, smooth_d, tube

COAT = ("#a2adb8", "#5f6c7b", "#252d37")
FAR = ("#5f6a76", "#353e4a", "#161b22")
SKIN = ("#e0a878", "#9c6440", "#4a2a18")
RUBBER = ("#8b8c80", "#4a4c46", "#1e201d")
GLOW = "#46c8ff"
PAINT = "#e4dcc4"


def boot(x, mat):
    s = blob([(x - 7, 0.6), (x - 7, -12), (x + 5, -12), (x + 6.4, -7), (x + 13, -4.4), (x + 13.6, 0.6)], mat, tension=0.5, sh=2)
    return s + brush([(x - 6.4, -7.6), (x, -6.4), (x + 6, -7.4)], 1.7)


def lens(x, y, r, slope):
    """Goggle glass; a slanted black lid keeps it mean."""
    s = circ(x, y, r + 2.2, ("#d8dde0", "#7f8890", "#2c3038"), sw=1.7, sh=1.2, hl=1.1) + circ(x, y, r, GLOW, sw=1, sh=0, hl=0)
    s += f'<circle cx="{x}" cy="{y}" r="{r * 2.1}" fill="{GLOW}" opacity="0.18"/>'
    s += flat(smooth_d([(x - r * 0.75, y + r * 0.35), (x, y + r * 0.1), (x + r * 0.6, y + r * 0.45), (x, y + r * 0.7)]), "#eafaff")
    return s + poly_s([(x - r - 1.4, y - r * 0.85), (x - r * 0.6, y - r - 1.4), (x + r * 0.7, y - r - 1.2), (x + r + 1.4, y - r * 0.5), (x + r + 1, y - r * (0.5 - slope)), (x - r - 1, y - r * (0.5 + slope))], INK)


def monster():
    p = [shadow(64, 16)]
    # spear in the far hand, levelled over the shield
    spear = line("M-40,-46 L56,-88", 6.6) + line("M-40,-46 L56,-88", 3, "#8a5a30") + line("M-40,-47 L52,-87", 0.9, "#c08a55")
    spear += poly([(50, -91), (60, -97), (84, -100), (66, -84), (55, -80)], "steel", sh=1.8, hl=1.5, sw=1.8) + line("M54,-86 L74,-95", 1.2)
    spear += limb((46, -84), (54, -87.4), 7, 7, "rust", sh=1.2)
    spear += blob([(45, -82), (51, -81), (52, -72), (48, -66), (47, -73), (42, -69), (43, -76)], "blood", tension=0.4, sh=1.2, sw=1.4)
    p.append(part("spear", spear, (6, -66), 0, "arm_b", drift=0.03, speed=3))
    p.append(part("arm_b", limb((4, -54), (-2, -62), 10, 9, FAR) + circ(-2, -62.4, 5, RUBBER), (4, -54), 0.2, "torso", swing=0.06, phase=0.6, base=0.05, cast=-0.3))
    for side, x, z, mat, ph in (("b", 4, 1, FAR, math.pi), ("f", -7, 4, COAT, 0.0)):
        p.append(part("thigh_" + side, limb((x, -28), (x + 1.5, -15), 13, 11, mat), (x, -27), z, swing=0.5, phase=ph))
        sh = limb((x + 1.5, -15), (x, -7), 10, 9.4, mat) + boot(x, "leather" if side == "f" else ("#7a5538", "#452b1a", "#211209"))
        if side == "f":
            sh += blob([(x - 4.6, -20), (x + 6, -20.6), (x + 7.6, -13), (x + 1.6, -9.6), (x - 4, -13)], "iron", sh=1.6)
        p.append(part("shin_" + side, sh, (x + 1.5, -15), z + 0.1, "thigh_" + side, knee=0.6, phase=ph))
    # air tank on the back
    tank = limb((-20, -56), (-22, -36), 13, 13, "steel", sh=3, sw=1.9) + line("M-27.6,-49 L-14,-47.6", 2) + line("M-28.4,-42 L-15,-40.6", 2) + limb((-20, -64.6), (-20, -62), 5, 5, "brass", sh=0.8, sw=1.4)
    torso = tank + blob([(-14, -24), (-17, -42), (-13, -56), (2, -60), (14, -54), (15, -38), (12, -22), (-1, -19)], COAT, sh=3.4, rim=GLOW)
    torso += poly([(-15, -28), (-19, -15), (-12, -17), (-8, -11), (-2, -17), (4, -11), (9, -17), (14, -13), (13, -27)], COAT, sh=2)
    torso += brush([(-15, -27.6), (0, -24.4), (14, -27.6)], 5) + brush([(-14, -27.8), (0, -24.8), (13, -27.8)], 2.2, "#7a5434")
    torso += brush([(-12, -53), (-4, -42), (2, -28)], 4.6) + brush([(-12, -52), (-4, -42), (1.6, -29)], 2.2, "#7a5434")
    torso += ell(-7, -21.6, 4.2, 5.4, "sick", sh=1.4, sw=1.6) + limb((-7, -28), (-4.6, -28.4), 2.6, 2.6, "steel", sw=1.2, sh=0, hl=0)
    p.append(part("torso", torso, (0, -26), 2, swing=0.04, freq=2, base=0.05))
    scarf = ("#7fb4d8", "#2f6288", "#142c40")
    tail = blob([(-10, -62), (-22, -60), (-33, -52), (-46, -53), (-40, -48), (-47, -42), (-34, -44), (-22, -51), (-9, -55)], scarf, tension=0.6, sh=1.8, sw=1.8)
    p.append(part("scarf", tail + brush([(-14, -58), (-26, -53), (-36, -48)], 1.6), (-10, -58), 2.5, "torso", drift=0.16, speed=6))
    p.append(part("wrap", blob([(-14, -62), (0, -66), (14, -62), (12, -55), (0, -51), (-13, -55)], scarf, sh=2.2) + brush([(-12, -58), (0, -55.4), (11, -58)], 1.8), (0, -58), 4.7, "torso"))
    # head: pot helmet, gas mask, one long ear sticking out behind
    head = blob([(-5, -72), (-18, -78), (-30, -88), (-26, -76), (-20, -68), (-8, -64)], SKIN, tension=0.6, sh=1.8, sw=1.8) + brush([(-10, -70.4), (-18, -74), (-25, -81)], 1.8)
    head += blob([(-11, -58), (-13, -72), (-4, -84), (9, -84), (17, -75), (17, -64), (10, -56), (-1, -54)], RUBBER, sh=2.6, rim=GLOW)
    head += line("M-11,-66 L2,-63", 3) + line("M-11,-66 L2,-63", 1.2, "#8b8c80")
    can = limb((12, -60), (20, -55), 11, 11, "iron", sh=1.8, sw=1.9) + ell(21.4, -54.2, 3.4, 5.6, ("#a3abb6", "#7a838e", "#2c3038"), rot=32, sh=0.8, sw=1.4) + "".join(circ(x, y, 0.9, INK, sw=0, sh=0, hl=0) for x, y in ((20.4, -56), (22.6, -54.6), (20.8, -52.4)))
    head += lens(4, -68, 5, 0.4) + lens(15.4, -69, 3.4, -0.1) + can
    helm = blob([(-16, -72), (-14, -84), (-5, -92), (7, -92.6), (17, -86), (20, -77), (8, -78), (-4, -75)], ("#a9b6c4", "#5b6878", "#252b35"), tension=0.75, sh=2.4, hl=2.2)
    helm += blob([(-18, -73), (-4, -77.6), (10, -80), (22, -78), (22, -74.6), (10, -76), (-4, -73.4), (-17, -69)], "iron", tension=0.7, sh=1.1, sw=1.6)
    helm += poly([(-2, -91), (3, -103), (6, -91.6)], "steel", sw=1.7, sh=1.3) + brush([(-9, -88), (-5, -83.6), (-8, -80)], 1.8) + rivets([(-11, -78.4), (13, -82)], 1.3)
    p.append(part("head", group(head + helm, -5, -7), (-4, -62), 5, "torso", swing=0.05, freq=2, phase=1.0))
    p.append(part("hose", tube("M12,-62 C16,-44 -6,-40 -17,-47", 4.4, RUBBER, sw=1.7) + "".join(line(f"M{x},{y - 2.2} l{dx},4.6", 1.1) for x, y, dx in ((11, -52, 3), (5, -47, 1.6), (-2, -45, 0.4), (-9, -45, -0.6))), (4, -52), 4.8, "torso", drift=0.05, speed=4))
    # the door
    d = [(18, -71), (48, -65.6), (50, -11), (20, -3)]
    door = poly(d, "iron", sh=3.6, hl=2.4, sw=2.4, rim=GLOW, rim_w=1.4)
    door += poly([(17, -72.4), (49, -66.6), (49.2, -61.4), (17.4, -66.4)], "rust", sh=1.2, sw=1.7) + poly([(19.4, -11), (50, -17.6), (50.4, -11), (19.8, -3)], "rust", sh=1.6, sw=1.7)
    door += poly([(17.6, -52), (24.6, -51), (24.8, -44.6), (17.8, -45)], "steel", sw=1.4, sh=1) + poly([(18.6, -28), (25.4, -28.4), (25.6, -22), (18.8, -21)], "steel", sw=1.4, sh=1)
    door += rivets([(22, -68.6), (33, -66.6), (44.6, -64.4), (24, -8.4), (35, -11), (46, -13.6)], 1.4)
    # skull painted on in one go, with runs
    sk = smooth_d([(23.6, -46), (26, -56), (35, -60.4), (44, -56), (46.6, -45), (43.6, -38.6), (41.4, -37), (41, -29), (29.6, -27.4), (29, -36), (25.6, -38.6)], True, 0.8)
    door += flat(sk, PAINT) + brush([(31, -29), (31.4, -24), (31, -18.6)], 2.2, PAINT, taper=(0.9, 0.4)) + brush([(39.4, -30), (39.6, -26), (39.4, -22.4)], 1.8, PAINT, taper=(0.9, 0.4))
    door += flat(smooth_d([(26, -47), (30, -49.6), (34, -46), (32, -41), (27.6, -41)]), INK) + flat(smooth_d([(37.4, -46.4), (41.6, -50), (45, -47), (43.6, -41.6), (39, -41.4)]), INK)
    door += poly_s([(35.4, -42), (33.8, -37.6), (37.4, -38)], INK) + "".join(line(f"M{x},{y} v5.6", 1.4) for x, y in ((32.6, -34), (35.6, -34.6), (38.6, -35)))
    door += brush([(41, -61), (37.4, -55.6), (40, -51)], 1.8) + "".join(circ(x, y, 1.7, INK, sw=0.6, sh=0, hl=0) + line(f"M{x - 1.6},{y - 2} l-1.6,-1.6", 0.9, "#a3abb6") for x, y in ((45.4, -32), (27.4, -34)))
    p.append(part("shield", group(door, 3, 1), (20, -40), 7, "arm_f", drift=0.025, speed=3, phase=1))
    arm = limb((-6, -50), (4, -40), 12, 11, COAT, rim=GLOW) + limb((4, -40), (20, -41), 10.4, 9, COAT) + circ(21, -41, 5.4, RUBBER)
    arm += blob([(-15, -45), (-15, -53), (-6, -57), (3, -52.6), (3, -46), (-6, -43)], "iron", sh=2, hl=1.6) + rivets([(-10, -49), (-1.6, -49)], 1.2)
    p.append(part("arm_f", arm, (-5, -52), 6, "torso", swing=0.05, freq=2, phase=2, cast=-0.22))
    return dict(id="hobgoblin", style="biped", height=100, r=13, fit=4.4, motion={"bob": 2.4, "stride": 48}, parts=p)
