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
    ob = ctx.sphere(tuple(c), 1.0, mat=mat, dir=tuple(n), name=name)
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


