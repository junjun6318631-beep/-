"""Zone: neck_upper (s 0-1.4). Tube behind the skull, scaled back and flanks, throat plates,
dorsal crest, side spike rows, muscle masses, one old gash."""
import math
from mathutils import Vector
from hmlib import detail as D
from hmlib.ctx import Frame
from shared import *

S0, S1 = S_RANGE["neck_upper"]
SC = 0.20
CH_REF = 0.85
ROWS, PER = 13, 22


def _mass(ctx, s, a, ax_t, ax_u, T, protrude, mat, size, avoid, name):
    rng = ctx.rng
    p, n = body_point(s, a)
    tg = tangent(s)
    t = (tg - n * tg.dot(n)).normalized()
    u = n.cross(t).normalized()
    c = p + n * protrude - n * T
    ob = ctx.sphere(tuple(c), 1.0, mat=mat, orient=Frame(c, u, t, n, 1.0, 1.0), name=name)
    ob.scale = (ax_u, ax_t, T)
    zc = (T - protrude) / T
    avoid.append((p, math.sqrt(max(1 - zc * zc, 0)) * min(ax_t, ax_u) + 0.02))
    step = size * 0.9
    nu, nv = int(2 * ax_u / step) + 1, int(2 * ax_t / step) + 1
    for i in range(nv):
        for j in range(nu):
            v = (-ax_t + step * (i + 0.5 + (0.5 if j % 2 else 0.0))) / ax_t
            w = (-ax_u + step * (j + 0.5)) / ax_u
            r2 = v * v + w * w
            if r2 >= 1:
                continue
            z = math.sqrt(1 - r2)
            if z < zc + 0.04:
                continue
            q = c + t * (v * ax_t) + u * (w * ax_u) + n * (z * T)
            nn = (t * (v / ax_t) + u * (w / ax_u) + n * (z / T)).normalized()
            scale(ctx, q, nn, tg, size * rng.uniform(0.92, 1.08), mat=SCALE_MATS[rng.randrange(3)], lift=0.3,
                  name=name + "_scale")


def _band(ctx, s0, s1, a0, a1, rows, per_row, size, avoid, gaps=(), name="scale", jitter=0.18):
    rng = ctx.rng
    for i in range(rows):
        s = s0 + (s1 - s0) * (i + 0.5) / rows
        off = 0.5 if i % 2 else 0.0
        tg = tangent(s)
        k = max(radius(s)) / CH_REF
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = a0 + (a1 - a0) * fa + rng.uniform(-jitter, jitter) * (a1 - a0) / per_row
            ss = s + rng.uniform(-jitter, jitter) * (s1 - s0) / rows
            p, nn = body_point(ss, a, 0.0)
            if any((p - c).length < r + 0.02 for c, r in avoid):
                continue
            if any((p - c).length < r for c, r in gaps):
                continue
            scale(ctx, p, nn, tg, size * k * rng.uniform(0.9, 1.1), mat=SCALE_MATS[rng.randrange(3)], name=name)


def build(ctx):
    rng = ctx.rng
    avoid = []
    body_segment(ctx, S0, S1, mat="primary", sides=24, step=0.1, name="neck_body")

    # wound: gash on the left side, a few scales missing
    ws, wa = 0.8, 25
    wp, wn = body_point(ws, wa, 0.008)
    gaps = [(wp, 0.11)]
    g = ctx.sphere(tuple(wp), 0.1, mat="belly", dir=tuple(wn), hemi=True, name="wound")
    g.scale = (0.7, 1.0, 0.12)
    for k in range(3):
        q, nn = body_point(ws + rng.uniform(-0.1, 0.1), wa + rng.uniform(-12, 12), 0.014)
        ctx.box(tuple(q), (0.11, 0.012, 0.012), mat="bone_dark", rot=(0, 0, rng.uniform(30, 150)), name="scar")

    # muscle masses (3 per side), sunk in, <= 0.13 protrusion
    for sd in ctx.sides():
        a0 = 0 if sd > 0 else 180
        sg = 1 if sd > 0 else -1
        _mass(ctx, 1.05, a0 + 14 * sg, 0.26, 0.18, 0.22, 0.09, "primary", 0.11, avoid, "neck_muscle")
        _mass(ctx, 0.62, a0 + 32 * sg, 0.2, 0.15, 0.2, 0.07, "scale2", 0.1, avoid, "neck_muscle2")
        _mass(ctx, 1.2, a0 - 30 * sg, 0.2, 0.15, 0.18, 0.06, "scale2", 0.1, avoid, "neck_sternomastoid")

    # throat plates behind s 0.15
    t0, t1 = 0.17, S1 - 0.02
    NB = 8
    belly_plates(ctx, t0, t1, NB, width=1.0, name="throat")
    for i in range(NB):
        s = t0 + (t1 - t0) * (i + 0.5) / NB
        path = [tuple(body_point(s + 0.02, 270 - 46 + 92 * k / 8, out=0.045)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="throat_ridge")

    # crest from s 0.35, ridge scutes
    dorsal_crest(ctx, 0.35, S1, spacing=0.32, mat="bone", name="crest")
    for a in (74, 106):
        for i in range(5):
            s = 0.3 + (S1 - 0.35) * (i + 0.5) / 5
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            scale(ctx, p, nn, tangent(s), 0.2 * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5, name="ridge_scute")

    # body scales
    _band(ctx, S0 + 0.02, S1 - 0.02, -30, 210, ROWS, PER, SC, avoid, gaps)
    scale_band(ctx, S0 + 0.1, S1 - 0.02, 318, 360, 3, 4, SC * 0.7, name="scale_flank")
    scale_band(ctx, S0 + 0.1, S1 - 0.02, 180, 222, 3, 4, SC * 0.7, name="scale_flank")

    # side spike rows (3 rows per side)
    for base in (0, 180):
        sg = 1 if base == 0 else -1
        for da in (-14, 4, 22):
            for i in range(4):
                s = 0.3 + 1.0 * i / 3 + 0.05 * (da // 18)
                q, nn = body_point(s, base + sg * da + rng.uniform(-3, 3), 0.01)
                spike(ctx, tuple(q), tuple(nn), 0.11, 0.024, mat="bone_dark", bend=0.5, back=tuple(tangent(s)),
                      flat=0.7, segments=3, name="side_spine")

    # more muscle: a trapezius mass either side of the crest
    for a in (62, 118):
        _mass(ctx, 0.95, a, 0.24, 0.14, 0.18, 0.07, "scale2", 0.1, [], "neck_trapezius")

    # battle damage: broken crest blade and chipped, lifted scales around the gash
    p, n = body_point(0.9, 90)
    ctx.cyl(tuple(p + n * 0.07), 0.035, 0.14, mat="bone_dark", dir=tuple(n), r2=0.024, name="broken_crest")
    ctx.prism(tuple(p + n * 0.15), [(-0.035, 0), (0.0, 0.05), (0.035, 0.01), (0.02, -0.02)], 0.025,
              mat="bone_dark", dir=tuple(n), name="crest_splinter")
    for k in range(5):
        q, nn = body_point(ws + rng.uniform(-0.15, 0.15), wa + rng.uniform(-18, 18), 0.02)
        scale(ctx, q, nn, tangent(ws), SC * 0.4, mat="scale3", lift=0.9, name="chipped_scale")
