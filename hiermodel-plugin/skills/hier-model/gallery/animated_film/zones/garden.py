"""Zone: garden - soft rounded grass plot, winding stone path, picket fence + gate, bushes,
flower beds, pond with frog stone, stepping stones. Ground top is z=0.30."""
import math
from mathutils import Vector
from hmlib import detail as D

G = 0.30  # ground top


def squircle(a, b, n=28, e=4.0):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    return pts


def blob(ctx, r, n=8, jit=0.12, sx=1.0, sy=1.0):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = r * (1 + ctx.rng.uniform(-jit, jit))
        pts.append((k * math.cos(t) * sx, k * math.sin(t) * sy))
    return pts


def build(ctx):
    # ---------------- 1. primary forms ----------------
    ctx.prism((0, 0, 0.06), squircle(3.0, 3.0), 0.12, mat="timber", smooth=2, bevel=0.03, name="soil")
    ctx.prism((0, 0, 0.21), squircle(3.07, 3.07), 0.18, mat="grass", smooth=2, bevel=0.05, name="lawn")
    # soft hummocks of lawn in the corners and along the edges
    for (x, y, r) in [(2.45, 2.5, 0.55), (-2.4, 2.45, 0.5), (-2.5, -2.2, 0.38), (2.5, -2.3, 0.4)]:
        ctx.sphere((x, y, G - 0.02), r, mat="grass", hemi=True, verts=18, name="hummock")

    # winding stone path from the gate to the door (door at x=0, y=-1.5)
    path = [(0.92, -2.72, .24), (0.88, -2.55, .27), (0.62, -2.25, .30), (0.22, -2.05, .28),
            (-0.18, -1.92, .31), (-0.38, -1.72, .27), (-0.15, -1.55, .30), (0.12, -1.55, .26)]
    for i, (x, y, r) in enumerate(path):
        ctx.prism((x, y, G + 0.025), blob(ctx, r * 1.25, 9, 0.10, 1.15, 0.9), 0.07, mat="path", smooth=4,
                  spin=ctx.rng.uniform(0, 90), bevel=0.012, name="path_stone")
    # little pebble filler stones between the path stones
    for (x, y) in [(0.62, -2.5), (0.95, -2.72), (0.3, -2.3), (-0.4, -1.95), (0.0, -1.75)]:
        ctx.prism((x, y, G + 0.01), blob(ctx, 0.07, 7, 0.1), 0.035, mat="stone", smooth=3, bevel=0.01,
                  name="pebble")

    # stepping stones across the lawn to the pond
    for (x, y, r) in [(-0.95, -2.0, .17), (-1.45, -1.9, .16), (-1.95, -1.7, .17), (-2.4, -1.25, .16), (-2.55, -0.65, .17)]:
        ctx.prism((x, y, G + 0.03), blob(ctx, r * 1.3, 8, 0.12), 0.08, mat="stone", smooth=4,
                  spin=ctx.rng.uniform(0, 90), bevel=0.015, name="stepping_stone")

    # ---------------- 2. fence ----------------
    FZ = G
    PH = 0.60
    pk = [(-0.11, -0.26), (0.11, -0.26), (0.11, 0.14), (0.0, 0.27), (-0.11, 0.14)]

    def picket(x, y, along_x, h_off=0.0):
        rot = (90, 0, 0) if along_x else (90, 0, 90)
        return ctx.prism((x, y, FZ + 0.26 + h_off), pk, 0.045, mat="wall", rot=rot, bevel=0.02, name="picket")

    def run(x0, y0, x1, y1, step=0.38):
        along_x = abs(x1 - x0) > abs(y1 - y0)
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / step) + 1
        dx, dy = (x1 - x0) / (n - 1), (y1 - y0) / (n - 1)
        with ctx.group() as g:
            picket(x0, y0, along_x)
        ctx.array(g, n, move=(dx, dy, 0))
        # rails behind the pickets
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for z in (0.14, 0.38):
            if along_x:
                ctx.box((mx, my + (0.05 if y0 < 0 else -0.05), FZ + z), (L + 0.1, 0.035, 0.06), mat="timber", name="rail")
            else:
                ctx.box((mx + (0.05 if x0 < 0 else -0.05), my, FZ + z), (0.035, L + 0.1, 0.06), mat="timber", name="rail")

    X = 2.88
    run(-X, -X, 0.3, -X)          # front, left of the gate
    run(1.56, -X, X, -X)           # front, right of the gate
    run(-X, -X + 0.38, -X, X)      # left side
    run(X, -X + 0.38, X, X)        # right side
    run(-X + 0.38, X, X - 0.38, X)  # back

    def post(x, y, h=0.66, cap=True, light=False):
        ctx.box((x, y, FZ + h / 2), (0.11, 0.11, h), mat="timber", name="post")
        if light:
            ctx.sphere((x, y, FZ + h + 0.02), 0.075, mat="glow", name="lantern")
            ctx.kit.joint((x, y, FZ + h - 0.01), axis=(0, 0, 1), r=0.05)
        elif cap:
            ctx.sphere((x, y, FZ + h + 0.01), 0.075, mat="timber", name="post_cap")

    for (x, y) in [(-X, -X), (X, -X), (-X, X), (X, X), (-X, 0), (X, 0), (0, X), (-1.5, -X), (2.2, -X)]:
        post(x, y)

    # gate between two taller posts
    gx0, gx1 = 0.46, 1.38
    post(gx0 - 0.04, -X, 0.85)
    post(gx1 + 0.04, -X, 0.85, light=True)
    for z in (0.13, 0.38):
        ctx.box(((gx0 + gx1) / 2, -X + 0.045, FZ + z), (gx1 - gx0, 0.035, 0.07), mat="timber", name="gate_rail")
    ctx.between((gx0 + 0.02, -X + 0.045, FZ + 0.13), (gx1 - 0.02, -X + 0.045, FZ + 0.38), 0.022,
                mat="timber")
    hs = [0.0, 0.05, 0.12, 0.05, 0.0]
    for i, h in enumerate(hs):
        x = gx0 + 0.12 + i * (gx1 - gx0 - 0.24) / 4
        ctx.prism((x, -X, FZ + 0.26 + h / 2), pk, 0.045, mat="primary", rot=(90, 0, 0), bevel=0.01,
                  name="gate_picket")
    ctx.kit.joint((gx0 + 0.005, -X + 0.075, FZ + 0.13), axis=(0, 1, 0), r=0.03)
    ctx.kit.joint((gx0 + 0.005, -X + 0.075, FZ + 0.38), axis=(0, 1, 0), r=0.03)
    ctx.kit.fastener((gx1 - 0.05, -X - 0.025, FZ + 0.25), (0, -1, 0), size=0.04)

    # ---------------- 3. bushes ----------------
    def bush(x, y, r, bloom=None):
        ctx.sphere((x, y, G + r * 0.78), r, mat="grass", verts=20, name="bush")
        ctx.sphere((x + r * 0.7, y - r * 0.2, G + r * 0.5), r * 0.62, mat="grass", verts=16, name="bush_lobe")
        ctx.sphere((x - r * 0.65, y + r * 0.25, G + r * 0.45), r * 0.58, mat="grass", verts=16,
                   name="bush_lobe")
        if bloom:
            for k in range(4):
                a = 0.9 + k * 1.55
                ctx.sphere((x + r * 0.88 * math.cos(a) * 0.9, y + r * 0.88 * math.sin(a) * 0.9 - r * 0.2,
                            G + r * (0.95 + 0.25 * (k % 2))), r * 0.14, mat=bloom, name="bloom")

    bush(2.4, 2.3, 0.42, "flower")
    bush(-2.4, 2.3, 0.44, "accent")
    bush(-2.45, 1.55, 0.3)
    bush(2.45, -1.0, 0.34, "accent")
    bush(2.45, 1.7, 0.32)
    bush(-1.35, 2.6, 0.3, "flower")
    bush(-0.6, -2.55, 0.3, "accent")
    bush(2.0, -2.3, 0.3, "flower")

    # ---------------- flower beds ----------------
    pal = ["flower", "accent", "secondary", "primary"]

    def tulip(x, y, h, mat):
        ctx.between((x, y, G + 0.08), (x, y, G + h), 0.016, mat="grass", name="stem")
        ctx.lathe((x, y, G + h - 0.01), [(0, 0.0), (0.055, 0.02), (0.08, 0.08), (0.055, 0.15), (0.0, 0.16)],
                  mat=mat, smooth=4, name="tulip")

    def bed(cx, cy, w, l, n, seed):
        ctx.prism((cx, cy, G + 0.03), squircle(w / 2 + 0.07, l / 2 + 0.07, 20, 3.0), 0.07, mat="stone",
                  smooth=2, bevel=0.025, name="bed_curb")
        ctx.prism((cx, cy, G + 0.075), squircle(w / 2, l / 2, 20, 3.0), 0.07, mat="timber", smooth=2,
                  bevel=0.02, name="bed_soil")
        for i in range(n):
            u = (i + 0.5) / n
            x = cx + (0.22 if i % 2 else -0.22) * (w / 0.6) * 0.5
            y = cy - l / 2 + 0.1 + u * (l - 0.2)
            tulip(x, y, 0.26 + 0.08 * ((i * 5) % 3), pal[(i + seed) % 4])

    bed(2.5, 0.35, 0.6, 1.5, 8, 0)
    bed(0.6, 2.6, 1.7, 0.45, 7, 1)
    ctx.leaf((2.4, 0.9, G + 0.1), (2.3, 1.1, G + 0.35), 0.1, mat="grass", name="bed_leaf")

    # ---------------- pond with frog stone ----------------
    px, py = -2.45, 0.75
    ctx.cyl((px, py, G + 0.012), 0.40, 0.03, mat="glass", verts=28, name="water")
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.2
        ctx.prism((px + 0.46 * math.cos(a), py + 0.46 * math.sin(a), G + 0.05),
                  blob(ctx, 0.12, 7, 0.15), 0.1, mat="stone", smooth=4, spin=math.degrees(a),
                  bevel=0.02, name="pond_rock")
    for (dx, dy, r) in [(-0.17, -0.12, 0.10), (0.1, -0.2, 0.08), (-0.22, 0.14, 0.07)]:
        ctx.cyl((px + dx, py + dy, G + 0.03), r, 0.012, mat="grass", verts=16, name="lily_pad")
    ctx.sphere((px - 0.17, py - 0.12, G + 0.05), 0.03, mat="flower", name="lily_bloom")
    ctx.sphere((px + 0.05, py + 0.05, G + 0.03), 0.16, mat="stone", hemi=True, verts=18, name="frog_stone")
    fx, fy, fz = px + 0.05, py + 0.05, G + 0.17
    ctx.sphere((fx, fy, fz + 0.03), 0.065, mat="grass", verts=16, name="frog_body")
    for s in (-1, 1):
        ctx.sphere((fx + s * 0.035, fy - 0.03, fz + 0.1), 0.026, mat="wall", name="frog_eye")
        ctx.sphere((fx + s * 0.035, fy - 0.052, fz + 0.1), 0.012, mat="dark", name="frog_pupil")

    # ---------------- tufts of tall grass ----------------
    for (x, y) in [(-2.65, -2.65), (2.6, -2.6), (-2.7, 2.7), (-0.25, 2.65), (2.0, -1.2), (-1.0, -2.55)]:
        for k in range(3):
            a = k * 2.1
            ctx.leaf((x, y, G), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), G + 0.3 + 0.05 * k), 0.05,
                     mat="grass", droop=0.3, name="tuft")

    # ---------------- daisies dotted on the lawn ----------------
    for i, (x, y) in enumerate([(1.7, -2.0), (1.45, -1.75), (-1.5, -2.6), (-2.1, -2.3), (2.3, -2.1),
                                (-0.9, -2.4), (1.2, -2.4), (-2.6, -1.8), (2.65, -0.35), (-1.7, -1.95)]):
        ctx.cyl((x, y, G + 0.035), 0.075, 0.02, mat="secondary", verts=12, name="daisy")
        ctx.sphere((x, y, G + 0.05), 0.032, mat="window" if i % 2 else "accent", verts=10, name="daisy_eye")
