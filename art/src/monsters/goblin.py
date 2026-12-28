"""Goblin (scuttler): hooded cutthroat with a cleaver. The basic lane walker."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, eye, limb, line, poly, poly_s, skull

SKIN = "sick"
RIM = "#a6e01e"


def boot(x, y):
    return blob([(x - 5, y), (x - 4.5, y - 7), (x + 2.5, y - 7), (x + 8, y - 3), (x + 8, y + 0.6)], "leather")


def monster():
    p = [shadow(40)]
    p.append(part("arm_b", limb((-7, -30), (-13, -17), 7.5, 6.5, SKIN) + circ(-13.5, -15.5, 4, SKIN), (-7, -30), 0, "torso", swing=0.5))
    for side, x, z, ph in (("b", -4, 1, math.pi), ("f", 5, 4, 0.0)):
        p.append(part("thigh_" + side, limb((x, -16), (x + 1, -8), 8, 7, "cloth"), (x, -16), z, swing=0.6, phase=ph))
        p.append(part("shin_" + side, limb((x + 1, -8), (x, -3), 6.5, 6, "cloth") + boot(x, 0), (x + 1, -8), z + 0.1, "thigh_" + side, knee=0.7, phase=ph))
    torso = blob([(-11, -13), (-13, -26), (-7, -36), (6, -37), (13, -28), (11, -12), (0, -9)], "leather", rim=RIM)
    torso += brush([(-9, -31), (1, -22), (11, -20)], 2.2) + brush([(-11, -17), (0, -13.5), (11, -16)], 3.4)
    torso += skull(2, -15, 3.8)
    p.append(part("torso", torso, (0, -14), 3, swing=0.05, freq=2, base=0.08))
    head = blob([(-2, -46), (-25, -57), (-20, -46), (-6, -38)], SKIN)
    head += blob([(-9, -36), (-11, -50), (-3, -61), (11, -62), (21, -54), (23, -43), (14, -34), (0, -32)], SKIN, rim=RIM)
    head += blob([(17, -53), (34, -44), (30, -39), (18, -41)], SKIN)
    head += poly_s([(5, -39), (25, -40), (20, -33), (8, -32)], INK)
    head += "".join(poly([(x, -39.5), (x + 1.6, -35), (x + 3.2, -39.5)], "bone", sw=0.5, sh=0, hl=0) for x in (7.5, 12, 16.5, 20.5))
    head += eye(15, -48, 3.2, "#ffd21f", 0.15) + brush([(6, -56), (14, -52.5), (23, -50.5)], 3.6)
    head += blob([(-12, -38), (-15, -54), (-4, -68), (12, -67), (19, -58), (6, -58), (-2, -50), (-4, -39)], "blood", sh=3.2)
    p.append(part("head", head, (2, -36), 5, "torso", swing=0.07, freq=2, phase=1))
    cleaver = line("M20,-20 L17,-13", 5) + poly([(19, -22), (22, -42), (36, -45), (39, -26), (26, -20)], "steel", sh=2.6)
    cleaver += circ(33, -39, 1.8, INK, sh=0, hl=0, sw=0) + brush([(25, -22), (31, -24), (38, -28)], 3, "#a8161c")
    p.append(part("weapon", cleaver, (18, -17), 6, "arm_f", drift=0.12, speed=6))
    p.append(part("arm_f", limb((7, -29), (17, -18), 8, 7, SKIN, rim=RIM) + circ(18, -17, 4.8, SKIN), (7, -29), 7, "torso", swing=0.4, phase=math.pi, cast=-1.6))
    return dict(id="goblin", style="biped", height=70, r=11, fit=4.3, motion={"bob": 2.6, "stride": 38}, parts=p)
