"""War wagon (splitter): a corpse cart armoured with coffin lids, a horned skull for a ram and goblins for cargo."""
import math

from build_monsters import part, shadow
from ink import INK, blob, brush, circ, eye, flat, group, limb, line, poly, poly_s, rivets, skull, smooth_d

WOOD = ("#c9925c", "#7a4e2b", "#36200f")
DARK = ("#7d5a3a", "#452c19", "#1f130a")
COFFIN = ("#a89a86", "#6b5d4e", "#2e2720")
GLOW = "#ff7a14"


def pt(cx, cy, r, a):
    return cx + r * math.cos(a), cy + r * math.sin(a)


def wheel(cx, cy, r, far=False):
    """Shaded evenly all round because it spins."""
    iron, wood, tip = ("#3c424b", "#3a2616", "#6d747b") if far else ("#7c858f", "#8a5a30", "#c9ced2")
    out = ""
    for k in range(9):
        a = math.tau * k / 9 + 0.2
        q = [pt(cx, cy, r - 1, a - 0.17), pt(cx, cy, r + 7.5, a), pt(cx, cy, r - 1, a + 0.17)]
        out += line("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in q) + " Z", 3.2) + poly_s(q, tip)
    c = lambda rad, col: f'<circle cx="{cx}" cy="{cy}" r="{rad:.2f}" fill="{col}"/>'
    out += c(r + 1.8, INK) + c(r, iron) + c(r - 2.6, INK) + c(r - 3.6, wood) + c(r - 6.6, INK)
    for k in range(6):
        a = math.tau * k / 6
        rr = r - 4 if k != 2 else r - 9      # one spoke is snapped
        (x0, y0), (x1, y1) = pt(cx, cy, 2, a), pt(cx, cy, rr, a)
        out += line(f"M{x0:.2f},{y0:.2f} L{x1:.2f},{y1:.2f}", 5.2) + line(f"M{x0:.2f},{y0:.2f} L{x1:.2f},{y1:.2f}", 2.6, wood)
    out += "".join(c2 for c2 in (f'<circle cx="{pt(cx, cy, r - 5, math.tau * (k + 0.5) / 6)[0]:.2f}" cy="{pt(cx, cy, r - 5, math.tau * (k + 0.5) / 6)[1]:.2f}" r="0.9" fill="{INK}"/>' for k in range(6)))
    if not far:
        x0, y0, x1, y1 = *pt(cx, cy, r - 0.8, 2.2), *pt(cx, cy, r - 0.8, 3.3)
        out += line(f"M{x0:.2f},{y0:.2f} A{r - 0.8},{r - 0.8} 0 0 1 {x1:.2f},{y1:.2f}", 2.4, "#a8161c", cap="butt")
    return out + c(6, INK) + c(4.4, iron) + c(1.9, INK)


def goblin_head(kind):
    """Neck at (0, 0), looking right. kind: hood or pot."""
    g = blob([(-3, -9), (-17, -17), (-14, -9), (-5, -3)], "sick", sh=1.4, sw=1.7)
    g += blob([(-7, 2), (-8, -9), (-2, -17), (8, -17), (14, -11), (15, -4), (9, 1), (0, 3)], "sick", sh=2)
    g += blob([(11, -11), (24, -5), (21, -1.4), (12, -3)], "sick", sh=1.1, sw=1.7)
    g += poly_s([(3, -1.8), (16, -2.6), (13, 2.4), (5, 2.6)], INK) + "".join(poly_s([(x, -2.2), (x + 2.8, -2.3), (x + 1.4, 1.2)], "#efe2bd") for x in (4.4, 8, 11.6))
    g += eye(9.6, -8, 2.5, "#ffd21f", 0.2) + brush([(3, -13.4), (9, -11), (15.6, -9.6)], 2.6)
    if kind == "hood":
        g += blob([(-9, 3), (-11, -9), (-4, -20), (7, -20), (12, -13.4), (3, -14), (-3, -8), (-3, 2)], "blood", sh=2)
    else:
        g += blob([(-9, -10), (-7, -20), (2, -24), (11, -20), (14, -12.4), (2, -13)], "iron", tension=0.7, sh=2, hl=1.4)
        g += limb((-11, -10.6), (16, -12.6), 3, 3, "iron", sh=0.7, sw=1.6) + line("M-9,-13 L-18,-17", 5) + line("M-9,-13 L-18,-17", 2.2, "#8f979d")
    return g


def monster():
    p = [shadow(108, 17)]
    p.append(part("wheel_bb", wheel(-15, -19, 13, True), (-15, -19), 0, spin=1.0))
    p.append(part("wheel_bf", wheel(35, -19, 13, True), (35, -19), 0, spin=1.0))
    # flag on a crooked pole
    pole = line("M-38,-40 C-40,-62 -38,-80 -43,-101", 5.6) + line("M-38,-40 C-40,-62 -38,-80 -43,-101", 2.4, "#8a5a30") + limb((-49, -93), (-33, -95), 3, 3, "wood", sw=1.5, sh=0.6)
    p.append(part("pole", pole + skull(-43.6, -103, 5.6), (-38, -44), 0.5, "body", drift=0.03, speed=5))
    flag = blob([(-41, -92), (-28, -95), (-15, -90), (-2, -94), (4, -91), (-5, -86), (2, -81), (-9, -80), (-3, -73), (-17, -75), (-22, -70), (-27, -76), (-39, -72)],
                ("#8f8480", "#4a4144", "#1f1a1d"), tension=0.45, sh=2.2, hl=1.4)
    flag += flat(smooth_d([(-31.6, -84), (-29, -89.6), (-22, -90), (-17.6, -85.6), (-19, -81.6), (-21, -80), (-21.4, -76.4), (-28, -76.4), (-28.6, -80.4)]), "#d9281e")
    flag += circ(-27, -84, 1.9, INK, sw=0, sh=0, hl=0) + circ(-21.8, -84, 1.7, INK, sw=0, sh=0, hl=0) + "".join(line(f"M{x},-79.4 v3", 0.9) for x in (-26.4, -24)) + poly_s([(-12, -86), (-7, -84), (-11, -81.6)], INK)
    p.append(part("flag", flag, (-41, -82), 0.6, "pole", drift=0.13, speed=7))
    # cargo
    for i, (x, y, kind, ph) in enumerate(((-20, -51, "hood", 0.0), (10, -51.5, "pot", 2.2))):
        p.append(part(f"goblin{i}", group(goblin_head(kind), x, y, 1.0), (x, y), 1, "body", bob=2.6, freq=2, phase=ph))
    # a dead passenger's arm trails out of the back
    bone = "#e2d3a8"
    arm = line("M-44,-40 L-57,-31", 5.6) + line("M-44,-40 L-57,-31", 2.5, bone) + line("M-57,-31 L-60,-17", 5.2) + line("M-57,-31 L-60,-17", 2.2, bone) + circ(-57, -31, 2.6, "bone", sw=1.5, sh=0.6, hl=0.4)
    arm += "".join(line(f"M-60,-17 L{x},{y}", 3.8) for x, y in ((-65, -10), (-61.4, -8), (-57.4, -9))) + "".join(line(f"M-60,-17 L{x},{y}", 1.5, bone) for x, y in ((-65, -10), (-61.4, -8), (-57.4, -9)))
    p.append(part("dead_arm", arm, (-45, -40), 1.5, "body", drift=0.22, speed=5))
    # hull: planks, stakes and a coffin lid nailed on as armour
    stakes = "".join(poly([(x - 3.4, -40), (x - 3.6 + lean, -40 - h), (x + 0.4 + lean * 1.2, -46 - h), (x + 3.6 + lean, -40 - h), (x + 3.4, -40)], WOOD if i % 2 else DARK, sh=1.6, sw=1.7)
                     for i, (x, h, lean) in enumerate(((-45, 13, -4), (-37.6, 8, -2), (-2, 7, 1), (31, 7, 3), (38.6, 13, 6))))
    hull = blob([(-50, -47), (-20, -45), (12, -44.4), (45, -47), (50, -34), (44, -20), (0, -18), (-42, -20), (-49, -32)], WOOD, tension=0.25, sh=3.6, hl=1.8, rim=GLOW)
    hull += brush([(-48, -36), (-10, -34), (47, -36)], 2) + brush([(-46, -27.6), (0, -26), (46, -28)], 2) + brush([(30, -45), (31.6, -36)], 1.6) + brush([(-43, -35), (-41, -27)], 1.6)
    lid = blob([(-36, -40), (-25, -47.6), (13, -43.6), (21, -38), (20, -29), (12, -24.6), (-26, -23.6), (-36, -30.6)], COFFIN, tension=0.08, sh=2.8, hl=1.8)
    lid += line("M-24,-43.6 L11,-40.4 L16.6,-36.6 L16,-30.6 L10.6,-28 L-24,-27.4 L-32,-32 L-32,-38.4 Z", 1.2)
    lid += line("M-20,-41 L-8,-30.6 M-8,-41 L-20,-30.4", 3.2, "#b3161c") + line("M-19,-34 v4", 1.6, "#b3161c") + brush([(12, -43), (5, -37), (9, -33), (4, -27)], 2)
    lid += rivets([(-29, -41), (-29, -28.6), (15.6, -39.8), (15, -28)], 1.5)
    hull += lid + "".join(line(f"M{x},-28.4 L{x + 1.4},-22.4", 3.6) + line(f"M{x},-28.4 L{x + 1.4},-22.4", 1.5, bone) for x in (-4, -0.6, 2.8))
    hull += poly([(29, -47.5), (36, -48), (37, -19), (30, -18.6)], "rust", sh=1.6) + rivets([(33, -43), (33.4, -33), (33.6, -23)], 1.5)
    p.append(part("body", stakes + hull, (0, -26), 2, swing=0.025, freq=2, phase=0.7))
    # horned skull ram
    ram = limb((42, -36), (52, -36), 11, 10, "iron", sh=2)
    ram += blob([(50, -46), (46, -58), (54, -70), (66, -73), (60, -65), (59, -57), (62, -48)], ("#e8dcc0", "#9d8c68", "#4a3d28"), tension=0.8, sh=1.8, sw=1.8)
    ram += blob([(45, -46), (52, -53), (63, -51), (70, -43), (78, -33), (81, -24), (76, -19), (69, -22), (60, -27), (54, -27), (46, -34)], "bone", tension=0.8, sh=2.6, hl=1.8, rim=GLOW)
    ram += blob([(50, -47), (39, -52), (35, -63), (41, -76), (52, -80), (47, -70), (48, -60), (58, -51)], ("#fff6dc", "#c9b98e", "#6e5f3e"), tension=0.8, sh=2, sw=1.9)
    ram += "".join(brush([(x, y), (x + a, y + b)], 1.5) for x, y, a, b in ((36.6, -62, 9, 1), (38, -69, 8, 2.4), (40, -55, 9, -2.6)))
    ram += poly_s([(73, -31), (78.6, -28), (77, -23.6), (73.4, -26)], INK) + brush([(63, -49), (62, -43), (66, -38)], 1.6)
    ram += "".join(poly([(x - 2, y), (x + 2, y + 0.8), (x + 0.6, y + 7)], "bone", sw=0.9, sh=0, hl=0) for x, y in ((60, -28), (65.4, -25.4), (71, -22.4)))
    socket = smooth_d([(54, -43), (62, -42.6), (68, -37), (63, -33), (56, -34.6)])
    ram += flat(socket, INK) + eye(61.6, -38, 3.4, GLOW, 0.35)
    p.append(part("ram", ram, (46, -36), 3, "body", swing=0.05, freq=2, phase=2.0, cast=-0.2))
    chain = "".join(f'<g transform="translate({x},{y}) rotate({r})"><ellipse rx="3.6" ry="2.2" fill="none" stroke="{INK}" stroke-width="4"/>'
                    f'<ellipse rx="3.6" ry="2.2" fill="none" stroke="#a9b0b4" stroke-width="1.7"/></g>' for x, y, r in ((0, -17, 85), (-0.6, -11.4, 70), (-2, -6, 95)))
    p.append(part("chain", chain, (0, -20), 1.8, "body", drift=0.3, speed=6))
    for nm, x, turn in (("wheel_fb", -28, 0), ("wheel_ff", 24, 130)):
        p.append(part(nm, group(wheel(x, -16, 15), rot=turn, about=(x, -16)), (x, -16), 4, spin=1.0))
    return dict(id="wagon", style="cart", height=88, r=14, fit=3.88, motion={"bob": 1.6, "stride": 100}, sheet_zoom=2.15, parts=p)
