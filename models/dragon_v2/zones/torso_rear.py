"""Zone: torso_rear (s 4.6-6.6). Waist, back, hips: hip muscle masses, wing-body folds, scales, belly plates, crest."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["torso_rear"]
# scale language for the whole body: size 0.20 m (at chest radius), rows every ~0.14 m (7 rows/m)
SC = 0.20
ROWS = 19
PER = 22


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
    body_segment(ctx, S0, S1, mat="primary", sides=28, step=0.1, name="rear_body")

    for sd in ctx.sides():
        hip = Vector(HIND_L["hip"]); hip.x *= sd
        wb = Vector(WING_L["body"]); wb.x *= sd
        s, a, p, n, dep = _surf(hip)
        _mass(ctx, s, a, 0.5, 0.42, dep + 0.13 + 0.08, 0.13, "primary", 0.26, avoid, "hip_thigh")
        s2, a2, p2, n2, dep2 = _surf(wb)
        _mass(ctx, s2, a2, 0.3, 0.26, dep2 + 0.1 + 0.05, 0.1, "scale2", 0.2, avoid, "wing_fold_mass")
        # low fold of membrane skin lying along the flank through wing_body, tapering at both ends
        sf = [s2 - 0.2 + 0.1 * k for k in range(7)]
        path = [tuple(body_point(x, a2, 0.085)[0]) for x in sf]
        taper = [0.25, 0.7, 1.0, 1.0, 0.9, 0.6, 0.25]
        ctx.loft(path, [(-0.12, -0.01), (-0.06, 0.025), (0.06, 0.025), (0.12, -0.01), (0, -0.02)],
                 [(k, k) for k in taper], mat="membrane", up=tuple(body_point(s2, a2)[1]), samples=2,
                 name="wing_skin_fold")
        for k in range(3):
            q, nn = body_point(s2 - 0.12 + 0.07 * k, a2 + (3 * (k - 1) if sd > 0 else -3 * (k - 1)), 0.1)
            scale(ctx, q, nn, tangent(s2), 0.12, mat="scale3", lift=0.3, name="fold_scale")
        for k in range(3):
            q, nn = body_point(s2 + 0.3 + 0.06 * k, a2 + (8 + 12 * k if sd > 0 else -8 - 12 * k), 0.06)
            spike(ctx, tuple(q), tuple((nn * 0.15 + tangent(s2)).normalized()), 0.15 - 0.03 * k, 0.03, mat="bone",
                  bend=0.1, back=tuple(tangent(s2)), flat=0.6, name="hip_spur")
        # loin muscle and haunch
        _mass(ctx, S0 + 0.9, (-10 if sd > 0 else 190), 0.4, 0.26, 0.3, 0.1, "scale2", SC, avoid, "flank")
        _mass(ctx, S0 + 0.4, (30 if sd > 0 else 150), 0.4, 0.2, 0.28, 0.09, "primary", SC, avoid, "loin")

    NB = 12
    belly_plates(ctx, S0 + 0.05, S1 - 0.05, NB, width=1.0, name="belly")
    for i in range(NB):
        s = S0 + 0.05 + (S1 - S0 - 0.1) * (i + 0.5) / NB
        path = [tuple(body_point(s + 0.02, 270 - 48 + 96 * k / 8, out=0.045)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="belly_ridge")

    dorsal_crest(ctx, S0, S1, spacing=0.32, mat="bone", name="crest")
    for a in (74, 106):
        n_sc = 6
        for i in range(n_sc):
            s = S0 + 0.15 + (S1 - S0 - 0.3) * (i + 0.5) / n_sc
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            scale(ctx, p, nn, tangent(s), 0.30 * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5, name="ridge_scute")

    _band(ctx, S0 + 0.05, S1 - 0.05, -30, 210, ROWS, PER, SC, avoid)
    scale_band(ctx, S0 + 0.1, S1 - 0.05, 318, 360, 5, 5, SC * 0.7, name="scale_flank")
    scale_band(ctx, S0 + 0.1, S1 - 0.05, 180, 222, 5, 5, SC * 0.7, name="scale_flank")

    for a in (-8, 188):
        for i in range(8):
            s = S0 + 0.2 + (S1 - S0 - 0.4) * i / 7
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            spike(ctx, tuple(q), tuple(nn), 0.09, 0.02, mat="bone_dark", bend=0.5, back=tuple(tangent(s)), flat=0.7, segments=3, name="flank_spine")

    for (s, a, w) in [(5.3, 60, 0.18), (6.1, 150, 0.15)]:
        p, n = body_point(s, a, 0.012)
        ctx.sphere(tuple(p), w, mat="belly", dir=tuple(n), hemi=True, name="wound").scale = (1.0, 0.9, 0.12)
        for k in range(3):
            q, nn = body_point(s + rng.uniform(-0.1, 0.1), a + rng.uniform(-9, 9), 0.015)
            ctx.box(tuple(q), (0.1, 0.012, 0.012), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
        for k in range(3):
            ang = 2 * math.pi * k / 3 + rng.uniform(0, 1)
            q, nn = body_point(s + math.cos(ang) * w * 1.1, a + math.sin(ang) * w * 55, 0.02)
            scale(ctx, q, nn, tangent(s), SC * 0.55, mat="scale3", lift=0.9, name="chipped_scale")
    p, n = body_point(5.8, 90)
    ctx.cyl(tuple(p + n * 0.05), 0.04, 0.12, mat="bone_dark", dir=tuple(n), r2=0.025, name="broken_crest")
