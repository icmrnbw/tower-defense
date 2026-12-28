"""Dark-comic ink kit: every tower, monster and prop in the game is drawn with these shapes.

One call to shape()/ell()/poly()/blob()/limb() gives a finished "inked" form:
  thick black outline, flat colour, a hatched half-tone band and a solid black shadow on the
  lower right, a hard light edge on the upper left and (optional) a coloured rim light.
Light always comes from the upper left. Style rules are in docs/comic-style.md.

Drawing units are game pixels at 1280x720, y points down, so "up" is negative y.
"""
import json
import math
import os
import random
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ART = os.path.join(HERE, "..", "..", "game", "art")
INK = "#0b0a0e"

# name: (light edge, flat colour, deep shade)
PAL = {
    # metals and stone
    "iron":    ("#a3abb6", "#5d6570", "#2c3038"),
    "steel":   ("#d8dde0", "#8f979d", "#474d54"),
    "gunmetal": ("#8694a3", "#465061", "#20252e"),
    "rust":    ("#d98a4e", "#8f4a26", "#47200f"),
    "brass":   ("#f0cf7a", "#b0813a", "#573a16"),
    "gold":    ("#ffeaa0", "#d9a521", "#6e480c"),
    "bronze":  ("#d9a066", "#8a5a30", "#402611"),
    "copper":  ("#ffb07a", "#b8602f", "#571f10"),
    "stone":   ("#b9b3a6", "#7a756b", "#3b3833"),
    "concrete": ("#a8a69e", "#6c6b66", "#343331"),
    "marble":  ("#fffbf0", "#cfc8b8", "#78705f"),
    "obsidian": ("#6d6280", "#322b3f", "#15111c"),
    # organic
    "wood":    ("#c08a55", "#6f4524", "#331c0d"),
    "leather": ("#a8744a", "#5e3a22", "#2b180d"),
    "bone":    ("#fff6dc", "#d3c39a", "#7c6c47"),
    "cloth":   ("#8d8577", "#4f4a42", "#25221e"),
    "blood":   ("#ff5a4a", "#a8161c", "#4a070c"),
    "crimson": ("#ff7a5a", "#c9281e", "#5a0b0c"),
    "flesh":   ("#e8a08a", "#a3524a", "#4c1d20"),
    "sick":    ("#d3dc8a", "#87984a", "#3c4620"),   # goblin / zombie skin
    "bruise":  ("#b9a0c8", "#6c5482", "#2f2140"),
    "grey":    ("#c4c4b8", "#80827a", "#3c3e3a"),   # dead skin
    "fur":     ("#a89a84", "#574b3e", "#261f19"),
    "ice":     ("#ffffff", "#9fcfe0", "#3f6f8c"),
    "frost":   ("#e8fbff", "#5fa8c4", "#1f4a63"),
    "void":    ("#b07ae8", "#4b2480", "#1b0a33"),
    "sand":    ("#f0d090", "#b48a4a", "#5c4020"),
    # signature glows (use with glow() too)
    "toxic":   ("#f0ff9a", "#a6e01e", "#4d7a08"),
    "nuke":    ("#fff3a0", "#f2b90f", "#8a4a04"),
    "ember":   ("#ffe08a", "#ff7a14", "#a02806"),
    "volt":    ("#e0f0ff", "#7a9cff", "#2f3aa0"),
    "laser":   ("#ffb0a0", "#ff2f2f", "#7a0a14"),
    "violet":  ("#f0c8ff", "#b04ef0", "#4a1480"),
    "paper":   ("#fffaf0", "#e8dcc0", "#a08e68"),
}

_uid = [0]


def _id(prefix="u"):
    _uid[0] += 1
    return f"{prefix}{_uid[0]}"


def tones(mat):
    """(light, flat, deep) for a palette name, a '#rrggbb' or a 3-tuple."""
    if isinstance(mat, (tuple, list)):
        return tuple(mat)
    if mat in PAL:
        return PAL[mat]
    return (mix(mat, "#ffffff", 0.45), mat, mix(mat, INK, 0.6))


def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# ---------------------------------------------------------------- path builders (return "d" strings)

def poly_d(pts):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def smooth_d(pts, closed=True, tension=1.0):
    """Catmull-Rom spline through pts. tension 0 = straight, 1 = round."""
    n = len(pts)
    if n < 3:
        return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    for i in (range(n) if closed else range(n - 1)):
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        k = tension / 6
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        d += f" C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    return d + (" Z" if closed else "")


def ell_d(cx, cy, rx, ry, rot=0):
    n = 28
    a = math.radians(rot)
    pts = []
    for i in range(n):
        t = math.tau * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return smooth_d(pts)


def limb_d(p1, p2, w1, w2):
    (x1, y1), (x2, y2) = p1, p2
    a = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for (x, y), r, base in ((p2, w2 / 2, a - math.pi / 2), (p1, w1 / 2, a + math.pi / 2)):
        for i in range(9):
            t = base + math.pi * i / 8
            pts.append((x + r * math.cos(t), y + r * math.sin(t)))
    return poly_d(pts)


def rect_d(x, y, w, h, r=0.0):
    if r <= 0:
        return poly_d([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    return (f"M{x + r},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} V{y + h - r} Q{x + w},{y + h} {x + w - r},{y + h} "
            f"H{x + r} Q{x},{y + h} {x},{y + h - r} V{y + r} Q{x},{y} {x + r},{y} Z")


# ---------------------------------------------------------------- inked shapes

_BIG = "M-4000,-4000 H4000 V4000 H-4000 Z "


def shape(d, mat, sw=1.8, sh=3.0, hl=1.3, hatch=True, rim=None, rim_w=1.1, angle=45):
    """One inked form.

    sw   outline width outside the shape          sh   width of the solid black shadow (0 = none)
    hl   width of the hard light edge (0 = none)  rim  colour of a back light on the shadow side
    hatch=False drops the hatched band (use on tiny details)
    """
    light, flat, deep = tones(mat)
    out = [f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{2 * sw:.2f}" stroke-linejoin="round"/>']
    cid = _id("c")
    out.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">')
    out.append(f'<path d="{d}" fill="{flat}"/>')
    if hl > 0:
        out.append(_outside(d, hl, hl, light))
    if sh > 0:
        out.append(_outside(d, -sh * 2.1, -sh * 2.1, deep))
        if hatch:
            out.append(_outside(d, -sh * 3.0, -sh * 3.0, f"url(#hatch{angle})"))
        out.append(_outside(d, -sh, -sh, INK))
    if rim:
        out.append(_outside(d, -rim_w, -rim_w, rim))
    out.append("</g>")
    return "".join(out)


def _outside(d, dx, dy, fill):
    """Everything outside the shape once it is shifted by (dx, dy): a crescent inside the clip."""
    return f'<path d="{_BIG}{d}" fill-rule="evenodd" transform="translate({dx:.2f},{dy:.2f})" fill="{fill}"/>'


def ell(cx, cy, rx, ry, mat, rot=0, **kw):
    kw.setdefault("sh", max(0.8, min(4.5, min(rx, ry) * 0.32)))
    kw.setdefault("hl", max(0.5, min(1.8, min(rx, ry) * 0.14)))
    kw.setdefault("hatch", min(rx, ry) > 4)
    return shape(ell_d(cx, cy, rx, ry, rot), mat, **kw)


def circ(cx, cy, r, mat, **kw):
    return ell(cx, cy, r, r, mat, **kw)


def poly(pts, mat, **kw):
    return shape(poly_d(pts), mat, **_auto(pts, kw))


def blob(pts, mat, tension=1.0, **kw):
    return shape(smooth_d(pts, True, tension), mat, **_auto(pts, kw))


def rect(x, y, w, h, mat, r=0.0, **kw):
    return shape(rect_d(x, y, w, h, r), mat, **_auto([(x, y), (x + w, y + h)], kw))


def limb(p1, p2, w1, w2, mat, **kw):
    """Tapered capsule from p1 (width w1) to p2 (width w2)."""
    m = min(w1, w2)
    kw.setdefault("sh", max(0.7, m * 0.24))
    kw.setdefault("hl", max(0.5, m * 0.12))
    kw.setdefault("hatch", m > 6)
    return shape(limb_d(p1, p2, w1, w2), mat, **kw)


def _auto(pts, kw):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    m = min(max(xs) - min(xs), max(ys) - min(ys))
    kw.setdefault("sh", max(0.6, min(5.0, m * 0.15)))
    kw.setdefault("hl", max(0.4, min(1.8, m * 0.07)))
    kw.setdefault("hatch", m > 8)
    return kw


# ---------------------------------------------------------------- ink details

def brush(pts, w, color=INK, tension=1.0, taper=(0.0, 0.0)):
    """Brush line through pts: thick in the middle, tapering to taper*w at each end."""
    fine = _sample(pts, tension)
    n = len(fine)
    left, right = [], []
    for i, (x, y) in enumerate(fine):
        x0, y0 = fine[max(0, i - 1)]
        x1, y1 = fine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        t = i / (n - 1)
        a, b = taper
        r = w / 2 * max(math.sin(math.pi * t) ** 0.6, a * (1 - t) if t < 0.5 else b * t)
        left.append((x + nx * r, y + ny * r))
        right.append((x - nx * r, y - ny * r))
    return f'<path d="{poly_d(left + right[::-1])}" fill="{color}" stroke="{color}" stroke-width="0.3"/>'


def _sample(pts, tension=1.0, per=8):
    if len(pts) == 2:
        (x0, y0), (x1, y1) = pts
        return [(x0 + (x1 - x0) * i / 12, y0 + (y1 - y0) * i / 12) for i in range(13)]
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2 = pts[max(0, i - 1)], pts[i], pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        for j in range(per):
            t = j / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t * tension
                                    + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    return out + [pts[-1]]


def line(d, w=1.6, color=INK, cap="round", opacity=1.0):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}" '
            f'stroke-linejoin="round" opacity="{opacity}"/>')


def tube(d, w, mat, sw=1.6):
    """Pipe, cable, tail or vine along an SVG path: outline, flat colour, shade and light line."""
    light, flat, deep = tones(mat)
    return (line(d, w + 2 * sw, INK) + line(d, w, flat)
            + f'<g transform="translate({w * 0.18:.2f},{w * 0.18:.2f})">' + line(d, w * 0.5, deep) + "</g>"
            + f'<g transform="translate({-w * 0.2:.2f},{-w * 0.2:.2f})">' + line(d, max(0.6, w * 0.22), light) + "</g>")


def flat(d, color, opacity=1.0):
    """Plain fill, no ink. For markings painted on top of a shape."""
    return f'<path d="{d}" fill="{color}" opacity="{opacity}"/>'


def spots(cx, cy, r, n, size, color=INK, seed=1):
    """Random splatter dots inside a circle (dirt, pores, blood)."""
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        a, q = rnd.random() * math.tau, math.sqrt(rnd.random()) * r
        s = size * rnd.uniform(0.4, 1.2)
        out += f'<circle cx="{cx + q * math.cos(a):.2f}" cy="{cy + q * math.sin(a):.2f}" r="{s:.2f}" fill="{color}"/>'
    return out


def rivets(pts, r=1.1, mat="steel"):
    return "".join(circ(x, y, r, mat, sw=0.8, sh=0.5, hl=0.4, hatch=False) for x, y in pts)


def glow(cx, cy, r, color, core="#ffffff", halo=2.4):
    """Glowing dot: hard-edged flat halo steps (comic glow, no soft blur)."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * halo:.2f}" fill="{color}" opacity="0.16"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * (1 + halo) / 2:.2f}" fill="{color}" opacity="0.28"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r:.2f}" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.5:.2f}" fill="{core}"/>')


def glow_line(d, color, w, core="#ffffff"):
    return line(d, w * 2.6, color, opacity=0.22) + line(d, w, color) + line(d, w * 0.4, core)


def eye(cx, cy, r, color, angry=0.0):
    """Glowing eye slit in a black socket. angry tilts the brow (radians)."""
    a = math.degrees(angry)
    return (f'<g transform="rotate({a:.1f} {cx} {cy})">'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 1.9:.2f}" ry="{r * 1.5:.2f}" fill="{INK}"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 2.5:.2f}" ry="{r * 2.0:.2f}" fill="{color}" opacity="0.22"/>'
            f'<path d="M{cx - r * 1.4:.2f},{cy - r * 0.5:.2f} L{cx + r * 1.4:.2f},{cy - r * 0.15:.2f} '
            f'Q{cx + r:.2f},{cy + r:.2f} {cx - r * 0.4:.2f},{cy + r * 0.8:.2f} Z" fill="{color}"/>'
            f'<circle cx="{cx + r * 0.2:.2f}" cy="{cy + r * 0.05:.2f}" r="{r * 0.36:.2f}" fill="#ffffff"/></g>')


def group(svg, dx=0, dy=0, scale=1.0, rot=0.0, about=(0, 0)):
    ax, ay = about
    return (f'<g transform="translate({dx + ax:.2f},{dy + ay:.2f}) rotate({rot}) scale({scale}) '
            f'translate({-ax:.2f},{-ay:.2f})">{svg}</g>')


def hazard(x, y, w, h, n=4, mat="nuke"):
    """Black and yellow warning stripes inside a rectangle."""
    cid = _id("h")
    step = w / n
    stripes = "".join(poly_s([(x + i * step, y + h), (x + (i + 0.5) * step, y + h),
                              (x + (i + 1.0) * step, y), (x + (i + 0.5) * step, y)], INK) for i in range(-1, n + 1))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{INK}" stroke="{INK}" stroke-width="2"/>'
            f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{tones(mat)[1]}"/>{stripes}</g>')


def poly_s(pts, color):
    return f'<path d="{poly_d(pts)}" fill="{color}"/>'


def trefoil(cx, cy, r, color=INK, bg=None):
    """Radiation sign."""
    out = f'<circle cx="{cx}" cy="{cy}" r="{r * 1.25:.2f}" fill="{bg}" stroke="{INK}" stroke-width="1.2"/>' if bg else ""
    for k in range(3):
        a0 = math.radians(-90 + 120 * k - 30)
        a1 = a0 + math.radians(60)
        r0, r1 = r * 0.32, r
        p = [(cx + q * math.cos(a), cy + q * math.sin(a)) for q, a in ((r0, a0), (r1, a0))]
        s = [(cx + q * math.cos(a), cy + q * math.sin(a)) for q, a in ((r1, a1), (r0, a1))]
        out += (f'<path d="M{p[0][0]:.2f},{p[0][1]:.2f} L{p[1][0]:.2f},{p[1][1]:.2f} A{r1:.2f},{r1:.2f} 0 0 1 '
                f'{s[0][0]:.2f},{s[0][1]:.2f} L{s[1][0]:.2f},{s[1][1]:.2f} A{r0:.2f},{r0:.2f} 0 0 0 '
                f'{p[0][0]:.2f},{p[0][1]:.2f} Z" fill="{color}"/>')
    return out + f'<circle cx="{cx}" cy="{cy}" r="{r * 0.2:.2f}" fill="{color}"/>'


def skull(cx, cy, s, mat="bone"):
    """Small front-facing skull, about 2*s tall."""
    head = blob([(cx - s * 0.85, cy - s * 0.1), (cx - s * 0.6, cy - s * 0.85), (cx, cy - s * 1.05), (cx + s * 0.6, cy - s * 0.85),
                 (cx + s * 0.85, cy - s * 0.1), (cx + s * 0.55, cy + s * 0.35), (cx + s * 0.42, cy + s * 0.85),
                 (cx - s * 0.42, cy + s * 0.85), (cx - s * 0.55, cy + s * 0.35)], mat, hatch=s > 7, sw=max(0.8, s * 0.16))
    holes = (flat(ell_d(cx - s * 0.36, cy - s * 0.05, s * 0.24, s * 0.28), INK)
             + flat(ell_d(cx + s * 0.36, cy - s * 0.05, s * 0.24, s * 0.28), INK)
             + poly_s([(cx, cy + s * 0.2), (cx - s * 0.12, cy + s * 0.45), (cx + s * 0.12, cy + s * 0.45)], INK)
             + "".join(line(f"M{cx + k * s * 0.18:.2f},{cy + s * 0.6:.2f} V{cy + s * 0.88:.2f}", max(0.5, s * 0.08)) for k in (-1, 0, 1)))
    return head + holes


# ---------------------------------------------------------------- svg document and rendering

def defs():
    pat = ""
    for a in (45, -45, 0, 90):
        pat += (f'<pattern id="hatch{a}" width="2.6" height="2.6" patternUnits="userSpaceOnUse" '
                f'patternTransform="rotate({a})"><rect width="1.05" height="2.6" fill="{INK}"/></pattern>')
    pat += (f'<pattern id="dots" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">'
            f'<circle cx="1.5" cy="1.5" r="0.85" fill="{INK}"/></pattern>')
    return f"<defs>{pat}</defs>"


def document(content, vb, px_w, px_h):
    x0, y0, w, h = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px_w}" height="{px_h}" '
            f'viewBox="{x0} {y0} {w} {h}">{defs()}{content}</svg>')


def render_many(items, scale, wobble=0.45, grain=0.10, seed=7, supersample=2):
    """items: [(svg_content, (x, y, w, h) view box in units)] -> list of RGBA images at `scale` px per unit.

    Renders big, bends the lines a little (hand-inked wobble), adds dry-brush grain, then downsamples.
    """
    tmp = tempfile.mkdtemp()
    jobs = []
    k = scale * supersample
    for i, (content, vb) in enumerate(items):
        w, h = int(math.ceil(vb[2] * k)), int(math.ceil(vb[3] * k))
        svg = os.path.join(tmp, f"{i}.svg")
        with open(svg, "w") as f:
            f.write(document(content, vb, w, h))
        jobs.append({"svg": svg, "png": os.path.join(tmp, f"{i}.png"), "w": w, "h": h})
    with open(os.path.join(tmp, "jobs.json"), "w") as f:
        json.dump(jobs, f)
    env = dict(os.environ)
    env.setdefault("PLAYWRIGHT_MODULE", os.path.join(env.get("NODE_PATH", ""), "playwright"))
    subprocess.run(["node", os.path.join(HERE, "render_parts.mjs"), os.path.join(tmp, "jobs.json")],
                   check=True, cwd=HERE, env=env)
    out = []
    for i, j in enumerate(jobs):
        im = Image.open(j["png"]).convert("RGBA")
        size = (im.width // supersample, im.height // supersample)
        full = Image.new("RGBA", size, (0, 0, 0, 0))
        bb = im.getbbox()
        if bb:  # only process the drawn area, on whole supersample steps
            m, q = int(4 * k), supersample
            x0, y0 = max(0, bb[0] - m) // q * q, max(0, bb[1] - m) // q * q
            x1, y1 = min(size[0] * q, bb[2] + m), min(size[1] * q, bb[3] + m)
            full.paste(finish(im.crop((x0, y0, x1, y1)), k, q, wobble, grain, seed + i), (x0 // q, y0 // q))
        out.append(full)
    return out


def finish(im, px_per_unit, supersample, wobble, grain, seed):
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    a[..., :3] *= a[..., 3:]  # premultiply
    if wobble > 0:
        n1, n2 = noise(w, h, 7.0 * px_per_unit, seed), noise(w, h, 7.0 * px_per_unit, seed + 50)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        amp = wobble * px_per_unit * 2
        coords = [yy + (n1 - 0.5) * amp, xx + (n2 - 0.5) * amp]
        a = np.stack([ndimage.map_coordinates(a[..., c], coords, order=1, mode="constant") for c in range(4)], -1)
    if grain > 0:
        g = noise(w, h, 1.3 * px_per_unit, seed + 9) * 0.6 + noise(w, h, 5.0 * px_per_unit, seed + 19) * 0.4
        lum = a[..., :3].max(-1, keepdims=True)
        # only coloured areas get worn, blacks stay black
        a[..., :3] *= 1.0 - grain * 2.0 * np.clip(g[..., None] - 0.42, 0, 1) * (lum > 0.12)
    if supersample > 1:
        s = supersample
        hh, ww = h // s * s, w // s * s
        a = a[:hh, :ww].reshape(hh // s, s, ww // s, s, 4).mean((1, 3))
    al = a[..., 3:]
    a[..., :3] = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


_noise_cache = {}


def noise(w, h, cell, seed):
    """Smooth value noise 0..1."""
    key = (w, h, round(cell, 2), seed)
    if key in _noise_cache:
        return _noise_cache[key]
    rnd = np.random.default_rng(seed)
    gh, gw = int(h / cell) + 4, int(w / cell) + 4
    g = rnd.random((gh, gw)).astype(np.float32)
    yy = np.arange(h, dtype=np.float32) / cell + 1
    xx = np.arange(w, dtype=np.float32) / cell + 1
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
    n = a * (1 - fy)[:, None] + b * fy[:, None]
    if len(_noise_cache) > 40:
        _noise_cache.clear()
    _noise_cache[key] = n
    return n


def fbm(w, h, cell, seed, octaves=4):
    out, amp, total = 0, 1.0, 0.0
    for o in range(octaves):
        out = out + noise(w, h, max(cell / 2 ** o, 1.5), seed + o * 13) * amp
        total += amp
        amp *= 0.5
    return out / total


def pack(images, max_w=1024, pad=2):
    """Shelf-pack RGBA images. Returns (atlas, [(x, y), ...])."""
    order = sorted(range(len(images)), key=lambda i: -images[i].height)
    width = 128
    while True:
        pos, x, y, row = {}, pad, pad, 0
        ok = True
        for i in order:
            im = images[i]
            if im.width + 2 * pad > width:
                ok = False
                break
            if x + im.width + pad > width:
                x, y, row = pad, y + row + pad, 0
            pos[i] = (x, y)
            x += im.width + pad
            row = max(row, im.height)
        total = y + row + pad
        if ok and (total <= width * 1.3 or width >= max_w * 2):
            break
        width *= 2 if width < max_w else 2
    atlas = Image.new("RGBA", (width, (total + 3) // 4 * 4), (0, 0, 0, 0))
    for i in range(len(images)):
        atlas.paste(images[i], pos[i])
    return atlas, [pos[i] for i in range(len(images))]


def trim(im, margin=1):
    bb = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
    if bb is None:
        return None, None
    bb = (max(bb[0] - margin, 0), max(bb[1] - margin, 0), min(bb[2] + margin, im.width), min(bb[3] + margin, im.height))
    return im.crop(bb), bb
