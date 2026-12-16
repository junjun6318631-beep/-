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


def block(ctx, c, r, z0, z1, n=7, mat="stone", sx=1.0, sy=1.0, tilt=(0, 0), spin=0, name="block", jit=0.25, smooth=0):
    pr = poly(ctx.rng, r, n, sx, sy, jit, spin)
    h = z1 - z0
    return ctx.prism((c[0], c[1], z0 + h / 2), pr, h, mat=mat, rot=(tilt[0], tilt[1], 0), smooth=smooth, name=name)


def build(ctx):
    rng = ctx.rng
    big = []
    # ---- 1. primary: plateau blocks, flat tops ~0.75 (feet at x +-1.08, y -2.85)
    plateau = [
        ((1.08, -2.85), 0.80, 0.75, 8, 1.15, 0.95),   # under left forefoot
        ((-1.08, -2.85), 0.80, 0.75, 8, 1.15, 0.95),  # under right forefoot
        ((0.0, -3.35), 0.95, 0.72, 7, 1.2, 1.0),
        ((0.0, -2.45), 0.85, 0.70, 7, 1.3, 0.7),
        ((1.15, -3.85), 0.7, 0.73, 7, 1.0, 0.9),
        ((-1.15, -3.85), 0.7, 0.74, 7, 1.0, 0.9),
        ((0.0, -4.1), 0.8, 0.71, 7, 1.3, 0.75),
    ]
    for i, (c, r, top, n, sx, sy) in enumerate(plateau):
        b = block(ctx, c, r * 0.88, 0.0, top, n, "stone" if i % 3 else "stone_dark", sx, sy,
                  spin=rng.uniform(0, 60), name="plateau", jit=0.38)
        big.append(b)
    # leaning outer slabs / cliff blocks, falling away to the front and sides
    cliffs = [
        ((1.45, -2.25), 0.5, 0.62, (0, -9), 1.0, 1.3),
        ((-1.45, -2.3), 0.5, 0.58, (0, 9), 1.0, 1.3),
        ((1.4, -4.05), 0.45, 0.55, (8, -6), 1.0, 1.0),
        ((-1.4, -4.05), 0.45, 0.5, (8, 6), 1.0, 1.0),
        ((0.9, -2.1), 0.5, 0.5, (-12, 4), 1.2, 0.7),
        ((-0.9, -2.1), 0.5, 0.42, (-14, -4), 1.2, 0.7),
        ((0.0, -4.3), 0.45, 0.45, (10, 0), 1.6, 0.7),
    ]
    for i, (c, r, top, t, sx, sy) in enumerate(cliffs):
        b = block(ctx, c, r, 0.12, top, 6, "stone_dark" if i % 2 else "stone", sx, sy, tilt=t,
                  spin=rng.uniform(0, 90), name="cliff")
        big.append(b)
    # strata ledges: thin tilted slabs stacked on plateau edges
    for k in range(16):
        a = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / 16
        c = (math.cos(a) * 1.62, -3.1 + math.sin(a) * 1.12)
        t = rng.uniform(14, 28)
        top = rng.uniform(0.45, 0.8) if abs(math.sin(a)) > 0.5 else rng.uniform(0.4, 0.62)
        b = block(ctx, c, rng.uniform(0.26, 0.34), 0.2, top, 5, "stone_dark" if k % 3 == 0 else "stone",
                  sx=0.6, sy=1.4, tilt=(-math.sin(a) * t, math.cos(a) * t), spin=math.degrees(a) + 90 + rng.uniform(-20, 20),
                  name="strata", jit=0.2)
        if k % 4 == 1:
            ctx.displace(b, 0.02, 0.25, kind="musgrave")
    # texture the biggest blocks
    for i in (7, 8, 9, 10):
        ctx.displace(big[i], 0.03, 0.35, kind="musgrave")

    # ---- 2. secondary: cracks along the plateau, broken chunks
    for k in range(12):
        x = rng.uniform(-1.6, 1.6)
        y = rng.uniform(-4.0, -2.2)
        L = rng.uniform(0.4, 0.9)
        a = rng.uniform(0, 3.14)
        ctx.box((x, y, 0.745), (L, 0.025, 0.02), mat="dark", rot=(0, 0, math.degrees(a)), name="crack", bevel=0)
    for k in range(34):
        a = rng.uniform(0, 6.28)
        c = (math.cos(a) * rng.uniform(1.2, 1.5), -3.1 + math.sin(a) * rng.uniform(0.9, 1.0))
        s = rng.uniform(0.16, 0.28)
        block(ctx, c, s, s * 0.45, s * rng.uniform(1.0, 1.7), 6, "stone" if k % 2 else "stone_dark",
              tilt=(rng.uniform(-20, 20), rng.uniform(-20, 20)), spin=rng.uniform(0, 90), name="chunk")

    # ---- 3. tertiary: rubble, pebbles, bones, skull, grass
    for k in range(28):
        a = rng.uniform(0, 6.28)
        rad = rng.uniform(0.0, 1.0)
        c = (math.cos(a) * (1.7 + rad * 0.3), -3.1 + math.sin(a) * (1.1 + rad * 0.2))
        s = rng.uniform(0.03, 0.09)
        c = (max(-2.35, min(2.35, c[0])), max(-4.85, min(-1.55, c[1])))
        block(ctx, c, s, s * 0.35, s * rng.uniform(0.9, 1.5), 5, "stone" if k % 3 else "stone_dark",
              tilt=(rng.uniform(-25, 25), rng.uniform(-25, 25)), spin=rng.uniform(0, 90), name="rubble", smooth=2)
    # bones
    for k in range(7):
        x = rng.uniform(-1.9, 1.9)
        y = rng.uniform(-2.0, -1.7) if k % 2 else rng.uniform(-4.7, -4.4)
        z = 0.05
        a = rng.uniform(0, 3.14)
        d = Vector((math.cos(a), math.sin(a), 0.1))
        L = rng.uniform(0.3, 0.55)
        p0 = Vector((x, y, z))
        p1 = p0 + d * L
        ctx.between(tuple(p0), tuple(p1), 0.018, mat="bone", name="bone")
        ctx.sphere(tuple(p0), 0.03, mat="bone", name="bone_end")
        ctx.sphere(tuple(p1), 0.03, mat="bone", name="bone_end")
    # ribs arc on the plateau edge
    for k in range(4):
        x = 1.65
        y = -3.6 + k * 0.14
        ctx.torus((x, y, 0.3), 0.22, 0.016, mat="bone", dir=(0, 1, 0), minor=5, name="rib")
    # broken skull on a ledge at front-left
    sk = Vector((-0.55, -4.68, 0.3))
    ctx.sphere(tuple(sk), 0.15, mat="bone", name="skull", dir=(0, 0, 1)).scale = (1.0, 1.1, 0.85)
    ctx.box(tuple(sk + Vector((0, -0.14, -0.1))), (0.14, 0.16, 0.08), mat="bone", name="skull_jaw")
    ctx.sphere(tuple(sk + Vector((-0.06, -0.12, 0.02))), 0.035, mat="dark", name="eye_socket")
    ctx.sphere(tuple(sk + Vector((0.06, -0.12, 0.02))), 0.035, mat="dark", name="eye_socket")
    ctx.cyl(tuple(sk + Vector((0.0, -0.2, -0.04))), 0.025, 0.04, mat="dark", dir=(0, -1, 0), name="nose")
    for i in range(6):
        ctx.box(tuple(sk + Vector((-0.06 + 0.024 * i, -0.22, -0.13))), (0.015, 0.02, 0.035), mat="bone_dark", name="tooth")
    # dead grass tufts
    while ctx.remaining > 3:
        a = rng.uniform(0, 6.28)
        c = (math.cos(a) * rng.uniform(1.2, 2.2), -3.1 + math.sin(a) * rng.uniform(0.8, 1.4))
        z = 0.74 if abs(c[0]) < 1.5 and -4.2 < c[1] < -2.3 else 0.02
        ctx.leaf((c[0], c[1], z), (c[0] + rng.uniform(-.08, .08), c[1] + rng.uniform(-.08, .08), z + rng.uniform(0.1, 0.2)),
                 0.02, mat="grass", curl=0.2, droop=0.3, name="grass")
    # pebble scatter at the base as one part
    ctx.scatter(big[2], 60, shape="grain", size=(0.04, 0.03), align="tangent", mat="stone_dark",
                where=lambda p, n: n[2] > 0.6 and p[2] > 0.6, name="pebbles") if False else None
