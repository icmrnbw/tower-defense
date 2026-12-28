"""Sandwyrm (boss, world 3): an armoured furnace with a body behind it. The head opens in four jaws."""
import math

from build_monsters import part, shadow
from ink import INK, brush, ell_d, eye, flat, glow, group, shape
from monsters.wraith import cut_d

PLATE = ("#e0a868", "#8f5c34", "#3f2415")
PLATE_FAR = ("#9a6c42", "#5c3a22", "#28170e")
MEAT = ("#c0604a", "#6e2a24", "#2c0f10")
BONE_FAR = ("#b3a382", "#85775a", "#423926")
EMBER = "#ff7a14"
RIM = "#ff8a2a"


def spike(x, y, tx, ty, w, mat="bone", bend=0.25, broken=False):
    """Bone spike from (x, y) to the tip (tx, ty), curved, w wide at the root."""
    L = math.hypot(tx - x, ty - y)
    nx, ny = -(ty - y) / L, (tx - x) / L
    mx, my = (x + tx) / 2 + nx * L * bend, (y + ty) / 2 + ny * L * bend
    if broken:
        tip = [(mx + nx * w * 0.36, my + ny * w * 0.36, 1), (mx + (tx - x) * 0.12, my + (ty - y) * 0.12, 1), (mx, my, 1), (mx - nx * w * 0.2 + (tx - x) * 0.1, my - ny * w * 0.2 + (ty - y) * 0.1, 1),
               (mx - nx * w * 0.36, my - ny * w * 0.36, 1)]
    else:
        tip = [(mx + nx * w * 0.3, my + ny * w * 0.3), (tx, ty, 1), (mx - nx * w * 0.3, my - ny * w * 0.3)]
    return shape(cut_d([(x + nx * w / 2, y + ny * w / 2, 1), *tip, (x - nx * w / 2, y - ny * w / 2, 1)]), mat, sh=w * 0.16, sw=1.9, hl=1.3, hatch=w > 11)


def fangs(pts, mat="paper"):
    """Teeth given as (x, y, dx, dy, w)."""
    return "".join(shape(cut_d([(x - w * abs(dy) / 9, y - w * 0.2 * dx / 9, 1), (x + dx * 0.55 - w * 0.2, y + dy * 0.5), (x + dx, y + dy, 1), (x + dx * 0.4 + w * 0.4, y + dy * 0.45),
                                (x + w * abs(dy) / 9, y + w * 0.2 * dx / 9, 1)]), mat, sw=1.4, sh=0.7, hl=0.5, hatch=False) for x, y, dx, dy, w in pts)


def jaw_top(plate, meat, bone, near):
    out = shape(cut_d([(10, -40, 1), (14, -56), (32, -66), (54, -70), (76, -62), (60, -58), (46, -50), (36, -38, 1)]), meat, sh=2.2, sw=1.6)
    out += fangs([(40, -48, 5, 11, 4.2), (49, -54, 6, 13, 4.6), (59, -59, 6, 12, 4.4), (69, -62, 6, 10, 4)], bone)
    out += shape(cut_d([(0, -44, 1), (0, -64), (14, -80), (38, -90), (62, -88), (80, -76), (91, -54, 1), (78, -64), (62, -69), (44, -66), (30, -57), (20, -42, 1)]), plate, sh=4.0, hl=2.0, rim=RIM)
    if near:
        out += brush([(14, -78), (22, -66), (18, -52)], 2.8) + brush([(32, -87), (40, -78), (38, -68)], 2.6) + brush([(52, -88), (60, -80), (58, -71)], 2.2) + brush([(68, -83), (74, -76), (72, -69)], 1.8)
    return out


def jaw_low(plate, meat, bone, near):
    out = shape(cut_d([(12, -30, 1), (34, -34, 1), (44, -24), (60, -18), (78, -23), (72, -10), (30, -6), (12, -14)]), meat, sh=2.0, sw=1.6)
    out += fangs([(42, -21, 5, -10, 4.0), (52, -17, 6, -12, 4.4), (63, -16, 6, -11, 4.2), (74, -19, 5, -9, 3.8)], bone)
    out += shape(cut_d([(2, -32, 1), (20, -28, 1), (32, -18), (52, -12), (72, -15), (85, -24), (95, -42, 1), (96, -24), (86, -9), (68, 0), (42, 2.5), (16, 0), (2, -10)]), plate, sh=3.4, hl=1.8, rim=RIM)
    if near:
        out += brush([(20, -27), (24, -14), (20, -1)], 2.6) + brush([(40, -15), (45, -7), (42, 1)], 2.4) + brush([(60, -13), (65, -7), (63, -1)], 2.0)
    return out


def monster():
    p = [shadow(66, 15)]
    # body ring: soft flanks with ember vents, a plate that overlaps the ring behind it
    seg = shape(cut_d([(-29, -8), (-31, -32), (-20, -54), (4, -58), (24, -48), (31, -28), (30, -7), (20, 0), (-20, 0)]), MEAT, sh=4, rim=RIM)
    for x, y in ((-20, -8), (-10, -6), (0, -6)):
        seg += flat(cut_d([(x - 3, y - 9, 1), (x + 2.5, y - 8), (x + 3, y + 2, 1), (x - 2, y + 1)]), INK) + flat(cut_d([(x - 1.6, y - 7, 1), (x + 1.4, y - 6), (x + 1.6, y + 0.5, 1), (x - 0.8, y)]), EMBER)
    seg += spike(-24, -34, -46, -42, 11, bend=-0.12)
    seg += shape(cut_d([(-33, -14, 1), (-37, -24, 1), (-32, -30, 1), (-33, -44), (-21, -61), (2, -66), (22, -60), (33, -40), (34, -18, 1), (22, -24), (8, -17, 1), (0, -23), (-12, -16, 1), (-22, -21)]),
                 PLATE, sh=4.6, hl=2.2)
    seg += brush([(-20, -58), (-13, -42), (-19, -24)], 3.0) + brush([(-29, -44), (-24, -36), (-27, -26)], 1.8) + brush([(-6, -62), (1, -46), (-3, -26)], 2.4)
    seg += spike(-11, -60, -31, -91, 16, bend=-0.16)
    p.append(part("seg", seg, (0, -30), 1))
    tail = shape(cut_d([(26, -54), (4, -52), (-22, -34), (-48, -20), (-66, -20), (-60, -8), (-34, -1), (6, 0), (28, -6)]), MEAT, sh=3.6, rim=RIM)
    tail += shape(cut_d([(28, -58, 1), (6, -58), (-14, -47), (-24, -48, 1), (-20, -36), (-30, -30, 1), (-14, -24), (-4, -16, 1), (10, -24), (28, -18, 1)]), PLATE, sh=3.6, hl=2.0)
    tail += shape(cut_d([(-22, -38, 1), (-38, -36), (-52, -32, 1), (-46, -24), (-56, -14, 1), (-40, -14), (-26, -12, 1)]), PLATE, sh=2.6, hl=1.8) + brush([(4, -56), (9, -42), (5, -26)], 2.6)
    tail += spike(-56, -16, -100, -44, 17, bend=0.2) + spike(-58, -13, -88, -4, 9, bend=-0.16) + spike(-2, -54, -20, -78, 13, bend=-0.16)
    p.append(part("tail", tail, (10, -28), 0))
    # head, from far to near: far jaws, throat, near jaws
    p.append(part("jaw_tb", group(jaw_top(PLATE_FAR, MEAT, BONE_FAR, False), 16, 2, 0.88, 15, about=(10, -48)), (20, -46), 2.0, "head", drift=0.09, speed=2.6, phase=0.7, cast=-0.35))
    p.append(part("jaw_lb", group(jaw_low(PLATE_FAR, MEAT, BONE_FAR, False), 20, -9, 0.8, -7, about=(10, -24)), (22, -30), 2.1, "head", drift=0.08, speed=2.6, phase=2.6, cast=0.25))
    head = shape(cut_d([(-32, -8), (-34, -34), (-24, -58), (0, -68), (24, -62), (38, -44), (38, -20), (24, -2), (-18, 0)]), MEAT, sh=4, rim=RIM)
    head += flat(ell_d(30, -35, 15, 25), INK) + flat(ell_d(32, -35, 12, 20), "#7a1c06")
    head += fangs([(24, -54, 6, 9, 3.6), (32, -57, 3, 9, 3.6), (40, -53, -1, 9, 3.4), (24, -16, 6, -8, 3.6), (32, -13, 3, -9, 3.6), (40, -17, -1, -8, 3.4)], BONE_FAR)
    p.append(part("head", head, (0, -32), 3, swing=0.05, phase=0.6, cast=-0.12))
    fire = glow(35, -35, 9.5, EMBER, "#fff0b0", halo=2.0)
    p.append(part("fire", fire, (35, -35), 3.1, "head", glow=0.65, speed=5.0))
    lick = flat(cut_d([(26, -36), (38, -46), (52, -44), (66, -49, 1), (59, -40), (76, -39, 1), (60, -33), (68, -26, 1), (52, -28), (38, -26)]), EMBER)
    lick += flat(cut_d([(28, -36), (40, -41), (54, -39), (64, -37.5, 1), (54, -33), (40, -30)]), "#ffe9a0")
    p.append(part("lick", lick, (30, -36), 3.2, "head", drift=0.1, speed=9.0))
    p.append(part("jaw_lf", group(jaw_low(PLATE, MEAT, "paper", True), -2, 0, 1.0, 14, about=(10, -20)), (8, -20), 4.0, "head", drift=0.1, speed=2.6, phase=3.14, cast=0.3))
    p.append(part("jaw_tf", group(jaw_top(PLATE, MEAT, "paper", True), 0, 0, 1.0, -21, about=(10, -50)), (10, -50), 4.1, "head", drift=0.1, speed=2.6, phase=0.0, cast=-0.4))
    # collar plate with the crown of spikes and a row of small burning eyes
    crown = spike(-26, -40, -52, -48, 13, bend=-0.12) + spike(2, -70, -10, -103, 14, bend=-0.14, broken=True)
    crown += shape(cut_d([(-36, -10, 1), (-40, -22, 1), (-35, -30), (-34, -50), (-20, -68), (2, -75), (18, -70, 1), (10, -58), (14, -44, 1), (8, -32), (12, -18, 1), (2, -8), (-6, -12, 1), (-16, -6), (-24, -13, 1)]),
                   PLATE, sh=5.0, hl=2.4, rim=RIM)
    crown += brush([(-22, -64), (-15, -44), (-21, -20)], 3.0) + brush([(-31, -46), (-27, -36), (-30, -24)], 2.0) + brush([(8, -70), (3, -62), (6, -54)], 2.2)
    crown += eye(-4, -46, 3.8, "#ffb02a", 0.3) + eye(0, -33, 2.7, "#ffb02a", 0.12) + eye(-6, -22, 2.0, "#ffb02a", 0.0)
    crown += spike(-14, -68, -38, -100, 18, bend=-0.16)
    p.append(part("crown", crown, (-6, -34), 5, "head"))
    for q in p:   # the head rears up a little
        if q["name"] not in ("shadow", "seg", "tail"):
            q["svg"], q["pivot"][1] = group(q["svg"], 0, -8), q["pivot"][1] - 8
    return dict(id="sandwyrm", style="worm", height=108, r=26, fit=2.769, canvas=(270, 210),
                motion={"stride": 90}, extra={"segments": 6, "spacing": 28, "wave": 8.0, "taper": 0.055}, parts=p)
