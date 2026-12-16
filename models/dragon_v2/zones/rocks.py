"""Zone: rocks - jagged rock outcrop under the dragon's forefeet."""
import math
from mathutils import Vector
from hmlib import detail as D


def poly(rng, r, n, sx=1.0, sy=1.0, jit=0.28, spin=0.0):
    pts = []
    a0 = rng.uniform(0, 6.28)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        rr = r * (1 + rng.uniform(-jit, jit))
        pts.append((math.cos(a) * rr * sx, math.sin(a) * rr * sy))
    cs, sn = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    pts = [(p[0] * cs - p[1] * sn, p[0] * sn + p[1] * cs) for p in pts]
    mx = (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2
    my = (max(p[1] for p in pts) + min(p[1] for p in pts)) / 2
    return [(p[0] - mx, p[1] - my) for p in pts]


def block(ctx, c, r, z0, z1, n=6, mat="stone", sx=1.0, sy=1.0, tilt=(0, 0), spin=0, name="block", jit=0.25, smooth=0):
    pr = poly(ctx.rng, r, n, sx, sy, jit, spin)
    ext = max(math.hypot(*p) for p in pr)
    t = max(abs(tilt[0]), abs(tilt[1]))
    if t:
        z0 = max(z0, ext * math.sin(math.radians(t)) + 0.01)
    h = max(z1 - z0, 0.05)
    return ctx.prism((c[0], c[1], z0 + h / 2), pr, h, mat=mat, rot=(tilt[0], tilt[1], 0), smooth=smooth, name=name)


def build(ctx):
    rng = ctx.rng
    # ---- 1. primary: low core, flat landings, tilted angular blocks
    for c, r, top in [((0, -3.1), 0.9, 0.42), ((0.9, -3.3), 0.7, 0.4), ((-0.9, -3.3), 0.7, 0.4), ((0, -2.3), 0.6, 0.4)]:
        block(ctx, c, r, 0.0, top, 7, "stone_dark", sx=1.2, name="core")
    # flat landing spots under the forefeet (top exactly 0.75)
    for x in (1.08, -1.08):
        block(ctx, (x, -2.85), 0.62, 0.0, 0.75, 7, "stone", jit=0.1, spin=rng.uniform(0, 40), name="landing")
    # (centre, r, sx, sy, top, tilt, mat, displace)
    tilted = [
        ((0.0, -3.2), 0.55, 1.2, 1.0, 0.64, (8, -14), "stone", False),
        ((0.0, -2.3), 0.55, 1.3, 0.8, 0.72, (-12, 10), "stone_dark", False),
        ((0.0, -3.95), 0.55, 1.3, 0.9, 0.85, (15, 5), "stone", False),
        ((1.4, -3.75), 0.5, 1.0, 1.0, 0.74, (12, -22), "stone", True),
        ((-1.4, -3.75), 0.5, 1.0, 1.0, 0.7, (10, 25), "stone_dark", True),
        ((1.4, -2.4), 0.5, 1.0, 1.0, 0.62, (-10, -30), "stone", True),
        ((-1.4, -2.4), 0.5, 1.0, 1.0, 0.76, (-15, 20), "stone", True),
        ((1.6, -3.2), 0.4, 0.8, 1.3, 0.55, (0, -28), "stone_dark", False),
        ((-1.65, -3.15), 0.4, 0.8, 1.3, 0.6, (0, 28), "stone", False),
        ((0.75, -4.2), 0.42, 1.0, 0.9, 0.7, (30, -8), "stone", False),   # leaning over the front edge
        ((-0.75, -4.2), 0.42, 1.0, 0.9, 0.62, (28, 8), "stone_dark", False),
        ((0.0, -4.25), 0.38, 1.3, 0.8, 0.5, (32, 0), "stone", False),
        ((0.9, -2.0), 0.4, 1.2, 0.8, 0.55, (-28, 5), "stone", False),
        ((-0.9, -2.0), 0.4, 1.2, 0.8, 0.5, (-30, -5), "stone_dark", False),
    ]
    for c, r, sx, sy, top, t, m, disp in tilted:
        b = block(ctx, c, r, 0.0, top, rng.choice((5, 6, 7)), m, sx, sy, tilt=t, spin=rng.uniform(0, 180),
                  name="cliff", jit=0.3)
        if disp:
            ctx.displace(b, 0.05, 0.3, kind="musgrave", max_faces=15000)
    # ---- 2. secondary: cracks on the landings, wedge slabs and broken chunks around the rim
    for x in (1.08, -1.08):
        for k in range(3):
            ctx.box((x + rng.uniform(-0.3, 0.3), -2.85 + rng.uniform(-0.3, 0.3), 0.755), (rng.uniform(0.3, 0.55), 0.025, 0.02),
                    mat="dark", rot=(0, 0, rng.uniform(0, 180)), name="crack", bevel=0)
    for k in range(18):
        a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / 18
        c = (math.cos(a) * 1.75, -3.1 + math.sin(a) * 1.2)
        t = rng.uniform(15, 35)
        block(ctx, c, rng.uniform(0.18, 0.3), 0.0, rng.uniform(0.2, 0.5), rng.choice((5, 6)),
              "stone_dark" if k % 3 == 0 else "stone", sx=0.7, sy=1.3,
              tilt=(-math.sin(a) * t, math.cos(a) * t), spin=math.degrees(a) + 90 + rng.uniform(-25, 25), name="broken")
    for k in range(18):   # broken-off lumps lying at the base
        a = rng.uniform(0, 6.28)
        c = (math.cos(a) * rng.uniform(1.8, 2.15), -3.1 + math.sin(a) * rng.uniform(1.2, 1.45))
        c = (max(-2.2, min(2.2, c[0])), max(-4.7, min(-1.7, c[1])))
        s = rng.uniform(0.1, 0.2)
        block(ctx, c, s, 0.0, s * rng.uniform(1.0, 1.6), 6, "stone" if k % 2 else "stone_dark",
              tilt=(rng.uniform(-30, 30), rng.uniform(-30, 30)), spin=rng.uniform(0, 90), name="chunk")
    # ---- 3. tertiary: rubble, bones, skull, grass
    for k in range(40):
        a = rng.uniform(0, 6.28)
        rad = rng.uniform(0.0, 1.0)
        c = (math.cos(a) * (1.9 + rad * 0.35), -3.1 + math.sin(a) * (1.3 + rad * 0.3))
        c = (max(-2.35, min(2.35, c[0])), max(-4.85, min(-1.55, c[1])))
        s = rng.uniform(0.03, 0.08)
        block(ctx, c, s, 0.0, s * rng.uniform(0.9, 1.5), 5, "stone" if k % 3 else "stone_dark",
              tilt=(rng.uniform(-25, 25), rng.uniform(-25, 25)), spin=rng.uniform(0, 90), name="rubble", smooth=2)
    for k in range(7):
        x = rng.uniform(-2.0, 2.0)
        y = rng.uniform(-2.0, -1.7) if k % 2 else rng.uniform(-4.75, -4.55)
        d = Vector((math.cos(rng.uniform(0, 3.14)), math.sin(rng.uniform(0, 3.14)) * 0.3, 0.05)).normalized()
        L = rng.uniform(0.3, 0.5)
        p0 = Vector((x, y, 0.04))
        p1 = p0 + d * L
        p1.y = max(-4.88, min(-1.52, p1.y))
        ctx.between(tuple(p0), tuple(p1), 0.018, mat="bone", name="bone")
        ctx.sphere(tuple(p0), 0.03, mat="bone", name="bone_end")
        ctx.sphere(tuple(p1), 0.03, mat="bone", name="bone_end")
    for k in range(4):
        ctx.torus((2.05, -3.5 + k * 0.14, 0.2), 0.18, 0.016, mat="bone", dir=(0, 1, 0), minor=5, name="rib")
    sk = Vector((-0.4, -4.72, 0.14))
    sph = ctx.sphere(tuple(sk), 0.13, mat="bone", name="skull")
    sph.scale = (1.0, 1.1, 0.85)
    ctx.box(tuple(sk + Vector((0, -0.12, -0.08))), (0.12, 0.14, 0.07), mat="bone", name="skull_jaw")
    for sx_ in (-0.05, 0.05):
        ctx.sphere(tuple(sk + Vector((sx_, -0.11, 0.02))), 0.03, mat="dark", name="eye_socket")
    ctx.cyl(tuple(sk + Vector((0.0, -0.17, -0.03))), 0.02, 0.04, mat="dark", dir=(0, -1, 0), name="nose")
    for i in range(6):
        ctx.box(tuple(sk + Vector((-0.05 + 0.02 * i, -0.19, -0.115))), (0.013, 0.02, 0.03), mat="bone_dark", name="tooth")
    while ctx.remaining > 3:
        a = rng.uniform(0, 6.28)
        c = (math.cos(a) * rng.uniform(1.8, 2.2), -3.1 + math.sin(a) * rng.uniform(1.2, 1.5))
        c = (max(-2.3, min(2.3, c[0])), max(-4.8, min(-1.6, c[1])))
        ctx.leaf((c[0], c[1], 0.02), (c[0] + rng.uniform(-.08, .08), c[1] + rng.uniform(-.08, .08), 0.02 + rng.uniform(0.1, 0.2)),
                 0.02, mat="grass", curl=0.2, droop=0.3, name="grass")
