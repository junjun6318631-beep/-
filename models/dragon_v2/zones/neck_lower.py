"""Zone: neck_lower (s 1.4-2.8). Thick arched neck thickening into the chest: heavy scales,
throat plates, dorsal crest, side spikes, neck muscle masses."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["neck_lower"]
SC = 0.20
CH_REF = 0.85


ROWS, PER = 13, 22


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


def _band(ctx, s0, s1, a0, a1, rows, per_row, size, avoid, name="scale", jitter=0.18):
    rng = ctx.rng
    r_ref = CH_REF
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


def build(ctx):
    rng = ctx.rng
    avoid = []
    body_segment(ctx, S0, S1, mat="primary", sides=24, step=0.1, name="neck_body")

    # neck muscle masses, both sides, thickening towards the chest
    for sd in ctx.sides():
        a0 = 0 if sd > 0 else 180
        _mass(ctx, 2.45, a0 + (14 if sd > 0 else -14), 0.40, 0.26, 0.30, 0.12, "primary", 0.17, avoid, "neck_muscle")
        _mass(ctx, 1.95, a0 + (32 if sd > 0 else -32), 0.30, 0.2, 0.26, 0.10, "scale2", 0.15, avoid, "neck_muscle2")
        _mass(ctx, 2.6, a0 + (-30 if sd > 0 else 30), 0.26, 0.2, 0.26, 0.09, "scale2", 0.16, avoid, "neck_sternomastoid")

    # throat plates
    NB = 9
    belly_plates(ctx, S0 + 0.02, S1 - 0.02, NB, width=1.0, name="throat")
    for i in range(NB):
        s = S0 + 0.02 + (S1 - S0 - 0.04) * (i + 0.5) / NB
        path = [tuple(body_point(s + 0.02, 270 - 46 + 92 * k / 8, out=0.045)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="throat_ridge")

    # crest (blade height 0.37-0.45 per shared.crest_height) and ridge scutes
    dorsal_crest(ctx, S0, S1, spacing=0.32, mat="bone", name="crest")
    for a in (74, 106):
        for i in range(8):
            s = S0 + 0.15 + (S1 - S0 - 0.3) * (i + 0.5) / 8
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            scale(ctx, p, nn, tangent(s), 0.28 * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5, name="ridge_scute")

    # body scales
    _band(ctx, S0 + 0.02, S1 - 0.02, -30, 210, ROWS, PER, SC, avoid)
    scale_band(ctx, S0 + 0.1, S1 - 0.02, 318, 360, 4, 4, SC * 0.7, name="scale_flank")
    scale_band(ctx, S0 + 0.1, S1 - 0.02, 180, 222, 4, 4, SC * 0.7, name="scale_flank")

    # side spike rows
    for a in (-8, 188):
        for i in range(5):
            s = S0 + 0.15 + (S1 - S0 - 0.3) * i / 4
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            spike(ctx, tuple(q), tuple(nn), 0.13, 0.028, mat="bone_dark", bend=0.5, back=tuple(tangent(s)), flat=0.7, segments=3, name="side_spine")

    # battle damage: gash with chipped scales, broken crest blade
    for (s, a, w) in [(2.2, 60, 0.13), (1.8, 150, 0.11)]:
        p, n = body_point(s, a, 0.012)
        ctx.sphere(tuple(p), w, mat="belly", dir=tuple(n), hemi=True, name="wound").scale = (1.0, 0.9, 0.12)
        for k in range(2):
            q, nn = body_point(s + rng.uniform(-0.1, 0.1), a + rng.uniform(-9, 9), 0.015)
            ctx.box(tuple(q), (0.1, 0.012, 0.012), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
    p, n = body_point(2.1, 90)
    ctx.cyl(tuple(p + n * 0.07), 0.04, 0.16, mat="bone_dark", dir=tuple(n), r2=0.028, name="broken_crest")
    ctx.prism(tuple(p + n * 0.17), [(-0.04, 0), (0.0, 0.06), (0.04, 0.01), (0.02, -0.02)], 0.03, mat="bone_dark", dir=tuple(n), name="crest_splinter")
    for k in range(4):
        q, nn = body_point(2.2 + rng.uniform(-0.12, 0.12), 60 + rng.uniform(-12, 12), 0.02)
        scale(ctx, q, nn, tangent(2.2), SC * 0.5, mat="scale3", lift=0.9, name="chipped_scale")
