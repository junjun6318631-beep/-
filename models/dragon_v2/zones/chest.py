"""Zone: chest (s 2.8-4.6). Barrel chest, shoulders, wing roots, armour scales, belly plates, crest."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["chest"]
# scale language for the whole body: size 0.20 m (at chest radius), rows every ~0.14 m (7 rows/m)
SC = 0.20


def _on_sphere(ctx, c, r, d, size, mat, along, name="scale"):
    d = Vector(d).normalized()
    return scale(ctx, c + d * r, d, along, size, mat=mat, name=name)


def _band(ctx, s0, s1, a0, a1, rows, per_row, size, avoid, name="scale", jitter=0.18):
    rng = ctx.rng
    r_ref = max(radius((s0 + s1) / 2))
    n = 0
    for i in range(rows):
        s = s0 + (s1 - s0) * (i + 0.5) / rows
        off = 0.5 if i % 2 else 0.0
        tg = tangent(s)
        k = max(radius(s)) / r_ref
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = a0 + (a1 - a0) * fa + rng.uniform(-jitter, jitter) * (a1 - a0) / per_row
            ss = s + rng.uniform(-jitter, jitter) * (s1 - s0) / rows
            p, nn = body_point(ss, a, 0.0)
            if any((p - c).length < r + 0.02 for c, r in avoid):
                continue
            scale(ctx, p, nn, tg, size * k * rng.uniform(0.9, 1.1), mat=SCALE_MATS[rng.randrange(3)], name=name)
            n += 1
    return n


def _find_s(y):
    best, bs = 9, S0
    for i in range(0, 181):
        s = S0 + (S1 - S0) * i / 180
        d = abs(spine(s).y - y)
        if d < best:
            best, bs = d, s
    return bs


def _surf(P):
    """(s, angle_deg, surface point, normal, depth of P under the surface) for world point P."""
    s = _find_s(P.y)
    tg, side, up = frame(s)
    d = P - spine(s)
    rx, rz = radius(s)
    a = math.degrees(math.atan2(d.dot(up) / rz, d.dot(side) / rx))
    p, n = body_point(s, a)
    return s, a, p, n, max((p - P).length, 0.0)


def _mass(ctx, s, a, ax_t, ax_u, T, protrude, mat, scale_size, avoid, name, depth=None, cover=True,
          mats=None, step=None):
    """Flattened ellipsoid sunk into the body at (s, a): half sizes ax_t (along the body), ax_u (across),
    T (along the normal), protruding `protrude` m. Covered with scales that sit on the bulge."""
    rng = ctx.rng
    p, n = body_point(s, a)
    tg = tangent(s)
    t = (tg - n * tg.dot(n)).normalized()
    u = n.cross(t).normalized()
    c = p + n * protrude - n * T
    from hmlib.ctx import Frame
    ob = ctx.sphere(tuple(c), 1.0, mat=mat, orient=Frame(c, u, t, n, 1.0, 1.0), name=name)
    ob.scale = (ax_u, ax_t, T)          # local x = u, y = t, z = n  (sphere dir keeps x/y arbitrary; checked in render)
    parts = [ob]
    zc = (T - protrude) / T
    step = step or scale_size * 0.78
    mats = mats or SCALE_MATS
    avoid.append((p, math.sqrt(max(1 - zc * zc, 0)) * min(ax_t, ax_u) + 0.02))
    if cover:
        nu = int(2 * ax_u / step) + 1
        nv = int(2 * ax_t / step) + 1
        for i in range(nv):
            for j in range(nu):
                v = (-ax_t + step * (i + 0.5 + (0.5 if j % 2 else 0.0)) ) / ax_t
                w = (-ax_u + step * (j + 0.5)) / ax_u
                r2 = v * v + w * w
                if r2 >= 1:
                    continue
                z = math.sqrt(1 - r2)
                if z < zc + 0.04:
                    continue
                q = c + t * (v * ax_t) + u * (w * ax_u) + n * (z * T)
                nn = (t * (v / ax_t) + u * (w / ax_u) + n * (z / T)).normalized()
                scale(ctx, q, nn, tg, scale_size * rng.uniform(0.92, 1.08), mat=mats[rng.randrange(len(mats))],
                      lift=0.3, name=name + "_scale")
    return parts


def build(ctx):
    rng = ctx.rng
    avoid = []
    body_segment(ctx, S0, S1, mat="primary", sides=28, step=0.1, name="chest_body")

    # ------------------------------------------------ masses: flat ellipsoids sunk into the body
    for sd in ctx.sides():
        sh = Vector(FORE_L["shoulder"]); sh.x *= sd
        wr = Vector(WING_L["root"]); wr.x *= sd
        s, a, p, n, dep = _surf(sh)
        _mass(ctx, s, a, 0.46, 0.42, dep + 0.13 + 0.06, 0.13, "primary", 0.26, avoid, "shoulder")
        s2, a2, p2, n2, dep2 = _surf(wr)
        _mass(ctx, s2, a2, 0.34, 0.30, dep2 + 0.12 + 0.05, 0.12, "primary", SC, avoid, "wingroot")
        sm = (s + s2) / 2
        am = (a + a2) / 2
        _mass(ctx, sm - 0.05, am + (8 if sd > 0 else -8), 0.5, 0.2, 0.3, 0.1, "scale2", SC, avoid, "scapula")
        _mass(ctx, S0 + 0.35, (-62 if sd > 0 else 242), 0.4, 0.26, 0.34, 0.13, "primary", SC, avoid, "pectoral")
        _mass(ctx, S0 + 1.15, (-12 if sd > 0 else 192), 0.45, 0.3, 0.32, 0.1, "scale2", SC, avoid, "flank")
        for k in range(3):
            q, nn = body_point(s + 0.30 + 0.05 * k, a + (6 + 14 * k if sd > 0 else -6 - 14 * k), 0.12)
            spike(ctx, tuple(q), tuple((nn * 0.7 + Vector((0, 0.7, 0.1))).normalized()), 0.17 - 0.03 * k, 0.035,
                  mat="bone", bend=0.4, back=(0, 1, 0.2), flat=0.6, name="shoulder_spur")

    keel_p = [tuple(body_point(s, 270, 0.0)[0]) for s in (2.95, 3.4, 3.9, 4.4)]
    ctx.loft(keel_p, [(0.12, 0.0), (0.07, -0.06), (0.0, -0.08), (-0.07, -0.06), (-0.12, 0.0), (-0.0, 0.05)],
             [(1, 1)] * 4, mat="bone_dark", up=(0, 0, 1), samples=3, name="keel")

    # ------------------------------------------------ belly plates, each with a raised ridge
    NB = 11
    belly_plates(ctx, S0 + 0.05, S1 - 0.05, NB, width=1.0, name="belly")
    for i in range(NB):
        s = S0 + 0.05 + (S1 - S0 - 0.1) * (i + 0.5) / NB
        path = [tuple(body_point(s + 0.02, 270 - 48 + 96 * k / 8, out=0.045)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="belly_ridge")

    # ------------------------------------------------ crest, side scutes
    dorsal_crest(ctx, S0, S1, spacing=0.32, mat="bone", name="crest")
    for a in (74, 106):
        n_sc = 6
        for i in range(n_sc):
            s = S0 + 0.15 + (S1 - S0 - 0.3) * (i + 0.5) / n_sc
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            scale(ctx, p, nn, tangent(s), 0.30 * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5, name="ridge_scute")

    # ------------------------------------------------ body scales
    _band(ctx, S0 + 0.05, S1 - 0.05, -30, 210, 16, 22, SC, avoid)
    scale_band(ctx, S0 + 0.3, S1 - 0.05, 318, 360, 9, 6, SC * 0.7, out=0.0, name="scale_flank")
    scale_band(ctx, S0 + 0.3, S1 - 0.05, 180, 222, 9, 6, SC * 0.7, out=0.0, name="scale_flank")

    # small dermal spines in a row low on each flank
    for a in (-8, 188):
        for i in range(9):
            s = S0 + 0.2 + (S1 - S0 - 0.4) * i / 8
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            spike(ctx, tuple(q), tuple(nn), 0.09, 0.02, mat="bone_dark", bend=0.5, back=tuple(tangent(s)), flat=0.7, segments=3, name="flank_spine")

    # ------------------------------------------------ battle damage
    for (s, a, w) in [(3.4, 55, 0.2), (4.05, 140, 0.17), (3.9, 15, 0.14), (4.3, 100, 0.15), (3.05, 130, 0.13)]:
        p, n = body_point(s, a, 0.012)
        ctx.sphere(tuple(p), w, mat="belly", dir=tuple(n), hemi=True, name="wound").scale = (1.0, 0.9, 0.12)
        for k in range(3):
            q, nn = body_point(s + rng.uniform(-0.1, 0.1), a + rng.uniform(-9, 9), 0.015)
            ctx.box(tuple(q), (0.1, 0.012, 0.012), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
        for k in range(3):
            ang = 2 * math.pi * k / 3 + rng.uniform(0, 1)
            q, nn = body_point(s + math.cos(ang) * w * 1.1, a + math.sin(ang) * w * 55, 0.02)
            scale(ctx, q, nn, tangent(s), SC * 0.55, mat="scale3", lift=0.9, name="chipped_scale")
    p, n = body_point(3.7, 90)
    ctx.cyl(tuple(p + n * 0.06), 0.045, 0.14, mat="bone_dark", dir=tuple(n), r2=0.03, name="broken_crest")
    ctx.prism(tuple(p + n * 0.15), [(-0.04, 0), (0.0, 0.06), (0.04, 0.01), (0.02, -0.02)], 0.03, mat="bone_dark", dir=tuple(n), name="crest_splinter")
