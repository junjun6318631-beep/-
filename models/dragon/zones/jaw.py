"""Zone: jaw - lower jaw, teeth, tongue, throat plates."""
import math
from mathutils import Vector
from shared import scale, spike

# jaw centre-line rows: (y, z, rx, rz)
ROWS = [(-4.30, 2.50, 0.10, 0.10), (-4.10, 2.48, 0.20, 0.14), (-3.85, 2.50, 0.30, 0.18),
        (-3.60, 2.56, 0.37, 0.22), (-3.45, 2.62, 0.40, 0.24), (-3.20, 2.58, 0.37, 0.22),
        (-3.05, 2.55, 0.32, 0.20)]


def row(y):
    y = max(min(y, ROWS[-1][0]), ROWS[0][0])
    for a, b in zip(ROWS, ROWS[1:]):
        if y <= b[0]:
            f = (y - a[0]) / (b[0] - a[0])
            f = f * f * (3 - 2 * f)
            return [a[i] + (b[i] - a[i]) * f for i in range(1, 4)]
    return list(ROWS[-1][1:])


def surf(y, ang, out=0.0):
    """Point and normal on the jaw surface; ang in degrees (0 = left side, 90 = top)."""
    z, rx, rz = row(y)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    n = Vector((c / rx, 0, s / rz)).normalized()
    return Vector((rx * c, y, z + rz * s)) + n * out, n


def build(ctx):
    rng = ctx.rng
    # ---------------------------------------------------------------- primary
    ys = [-4.30 + 1.25 * i / 14 for i in range(15)]
    path = [(0, y, row(y)[0]) for y in ys]
    sc = [(row(y)[1], row(y)[2]) for y in ys]
    prof = [(math.cos(2 * math.pi * k / 16), math.sin(2 * math.pi * k / 16)) for k in range(16)]
    ctx.loft(path, prof, sc, mat="primary", up=(0, 0, 1), cap=True, name="jaw_bone")
    ctx.sphere((0, -4.27, 2.50), 0.115, mat="scale2", name="chin")
    for s in ctx.sides():
        ctx.sphere((0.32 * s, -3.45, 2.85), 0.07, mat="bone", name="hinge")
        ctx.sphere((0.34 * s, -3.45, 2.72), 0.11, mat="scale2", name="jaw_knuckle")
    # mouth floor and gums
    fl = [(0, y, row(y)[0] + row(y)[2] * 0.62) for y in ys[:12]]
    ctx.loft(fl, [(math.cos(2 * math.pi * k / 12), 0.5 * math.sin(2 * math.pi * k / 12)) for k in range(12)],
             [(row(y)[1] * 0.78, 0.08) for y in ys[:12]], mat="tongue", cap=True, name="mouth_floor")
    gy = [-4.22 + 0.7 * i / 7 for i in range(8)]
    for s in ctx.sides():
        gp = [tuple(Vector((s * surf(y, 52)[0].x, y, surf(y, 52)[0].z))) for y in gy]
        ctx.loft(gp, [(math.cos(2 * math.pi * k / 8) * 0.03, math.sin(2 * math.pi * k / 8) * 0.03) for k in range(8)],
                 [(1, 1)] * len(gp), mat="secondary", cap=True, name="gum")
    # tongue (curved, forked)
    tp = [(0, -3.5, 2.78), (0, -3.8, 2.80), (0, -4.05, 2.80), (0, -4.2, 2.77)]
    tw = [0.11, 0.095, 0.075, 0.05]
    ctx.loft(tp, [(math.cos(2 * math.pi * k / 10), 0.35 * math.sin(2 * math.pi * k / 10)) for k in range(10)],
             [(w * 1.3, w * 1.3) for w in tw], mat="tongue", samples=3, cap=True, name="tongue")
    for s in ctx.sides():
        ctx.loft([(0, -4.2, 2.77), (0.03 * s, -4.3, 2.76), (0.07 * s, -4.40, 2.77)],
                 [(math.cos(2 * math.pi * k / 8), 0.4 * math.sin(2 * math.pi * k / 8)) for k in range(8)],
                 [(0.035, 0.035), (0.028, 0.028), (0.008, 0.008)], mat="tongue", samples=3, name="tongue_fork")
    # ---------------------------------------------------------------- teeth
    for s in ctx.sides():
        for i in range(11):
            y = -4.15 + 0.68 * i / 10
            p, n = surf(y, 52, 0.0)
            p.x *= s
            n.x *= s
            h = 0.075 + 0.02 * math.sin(i * 1.3)
            r = 0.026
            d = (Vector((0, 0.15, 1)) + Vector((n.x, 0, 0)) * 0.5).normalized()
            ctx.cyl(tuple(p + d * h * 0.4), r, h, r2=0.004, mat="bone", dir=tuple(d), verts=8, name="tooth")
            ctx.sphere(tuple(p - Vector((0, 0, 0.01))), r * 1.5, mat="secondary", hemi=True, dir=(0, 0, 1), name="tooth_base")
        # fang
        p, n = surf(-4.20, 50)
        p.x *= s
        spike(ctx, tuple(p - Vector((0, 0, 0.03))), (0.12 * s, -0.1, 1), 0.24, 0.05, mat="bone", bend=0.3,
              back=(0, 1, 0.3), name="fang")
    # ---------------------------------------------------------------- scales and plates on the sides
    rows = 6
    for s in ctx.sides():
        for i in range(rows):
            y = -4.05 + 0.75 * (i + 0.5) / rows
            for j in range(3):
                a = -70 + 35 * j + (17 if i % 2 else 0) + rng.uniform(-4, 4)
                p, n = surf(y + rng.uniform(-0.02, 0.02), a)
                p.x *= s
                n.x *= s
                scale(ctx, p, n, (0, 1, -0.1), 0.15 * rng.uniform(0.9, 1.1), mat=("scale2", "primary", "scale3")[(i + j) % 3])
        # big bone plates on the jaw flank
        for k, y in enumerate((-4.0, -3.8, -3.62, -3.45)):
            p, n = surf(y, -10, 0.0)
            p.x *= s
            n.x *= s
            scale(ctx, p, n, (0, 1, 0), 0.13 + 0.02 * k, mat="bone", lift=0.5, name="jaw_plate")
        # cheek spikes at the jaw angle
        for k in range(2):
            p, n = surf(-3.38 + 0.12 * k, -25 - 10 * k)
            p.x *= s
            n.x *= s
            spike(ctx, tuple(p), tuple(Vector((n.x, 0.35, n.z * 0.5 - 0.1)).normalized()), 0.2 - 0.04 * k, 0.045,
                  mat="bone", bend=0.4, back=(0, 1, -0.2), name="cheek_spike")
    # ---------------------------------------------------------------- chin barbels
    for k in range(4):
        y = -4.2 + 0.2 * k
        p, n = surf(y, -90)
        spike(ctx, tuple(p + Vector((0, 0, 0.02))), (0, -0.15, -1), 0.12 - 0.015 * k, 0.03, mat="bone", bend=0.5,
              back=(0, 1, -0.1), name="chin_spike")
    for s in ctx.sides():
        for k in range(3):
            p, n = surf(-4.0 + 0.25 * k, -75)
            p.x *= s
            spike(ctx, tuple(p), (0.2 * s, -0.1, -1), 0.09, 0.025, mat="bone", bend=0.5, back=(0, 1, -0.1), name="barbel")
    # ---------------------------------------------------------------- throat plates
    nplate = 9
    for i in range(nplate):
        y = -4.05 + 0.95 * (i + 0.5) / nplate
        seg = 0.95 / nplate
        pth = []
        for k in range(7):
            a = -150 + 120 * k / 6
            p, n = surf(y, a, 0.012)
            pth.append(tuple(p))
        ctx.loft(pth, [(-seg * 0.62, -0.012), (seg * 0.62, -0.012), (seg * 0.55, 0.03), (-seg * 0.55, 0.03)],
                 [(1, 1)] * 7, mat="secondary", up=tuple(surf(y, -90)[1]), samples=2, name="throat_plate")
    # ---------------------------------------------------------------- extra detail
    for s in ctx.sides():
        # lip scales along the upper edge
        for i in range(8):
            y = -4.15 + 0.75 * (i + 0.5) / 8
            p, n = surf(y, 22)
            p.x *= s
            n.x *= s
            scale(ctx, p, n, (0, 1, 0), 0.1, mat="scale3", name="lip_scale")
        # jaw-base frill spikes
        for k in range(3):
            p, n = surf(-3.2 + 0.05 * k, 30 - 25 * k)
            p.x *= s
            n.x *= s
            spike(ctx, tuple(p), (0.7 * s, 0.5, 0.2 - 0.3 * k), 0.12, 0.03, mat="bone", bend=0.3, back=(0, 1, 0), name="frill")
    # throat scale rows
    for i in range(6):
        y = -3.95 + 0.8 * (i + 0.5) / 6
        for j in range(5):
            a = -150 + 30 * j + (7 if i % 2 else 0)
            p, n = surf(y, a, 0.02)
            scale(ctx, p, n, (0, 1, 0), 0.1, mat="scale3", name="throat_scale")
    # tongue ridge bumps
    for k in range(5):
        y = -3.6 - 0.12 * k
        ctx.sphere((0, y, 2.815), 0.035, mat="accent", name="tongue_bump")
