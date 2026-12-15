"""Zone: neck_upper - skull_base to neck_mid."""
import math
from shared import T, body_segment, body_point, tangent, radius, scale_band, dorsal_spikes, belly_plates, spike


def build(ctx):
    t0, t1 = T["neck_upper"]
    body_segment(ctx, t0, t1, name="neck_upper_body")
    mats = ["primary", "scale2", "scale3", "scale2"]
    # scales grow 0.10 -> 0.16 m: several bands along t
    n_b = 3
    for k in range(n_b):
        a, b = t0 + (t1 - t0) * k / n_b, t0 + (t1 - t0) * (k + 1) / n_b
        sz = 0.10 + 0.06 * (k + 0.5) / n_b
        scale_band(ctx, a, b, 25, 155, 3, 7, sz, mats=mats, out=0.0)          # back
        scale_band(ctx, a, b, -35, 20, 3, 3, sz * 1.05, mats=mats)            # left flank
        scale_band(ctx, a, b, 160, 215, 3, 3, sz * 1.05, mats=mats)           # right flank
    # small bone-like dorsal spikes, growing towards the body
    dorsal_spikes(ctx, t0 + 0.006, t1 - 0.004, 9, 0.12, 0.2)
    # cream throat plates
    belly_plates(ctx, t0 + 0.004, t1 - 0.002, 9, width=0.85)
    # throat skin folds: small ridges across the underside
    for i in range(6):
        t = t0 + (t1 - t0) * (i + 0.5) / 6
        for sgn in (1, -1):
            p, n = body_point(t, 270 + sgn * 62, out=0.02)
            tg = tangent(t)
            ctx.sphere(tuple(p), 0.05 + 0.004 * i, mat="primary", dir=tuple(n), hemi=True, name="throat_fold")
    # jaw-muscle masses on the sides near the skull
    for sgn, a in ((1, 8), (-1, 172)):
        for t in (0.03, 0.075):
            p, n = body_point(t, a, out=-0.03)
            ctx.sphere(tuple(p), 0.13, mat="primary", name="neck_muscle")
    # side frills: small bone spikes on the cheeks of the neck
    for i in range(5):
        t = t0 + (t1 - t0) * (i + 0.5) / 5
        for a in (50, 130):
            p, n = body_point(t, a)
            tg = tangent(t)
            spike(ctx, tuple(p), tuple(n), 0.1 + 0.015 * i, 0.022, bend=0.4, back=tuple(tg), name="neck_frill")
    # small studs along the lower flanks and between scales
    for i in range(10):
        t = t0 + (t1 - t0) * (i + 0.5) / 10
        for a in (-12, 192):
            p, n = body_point(t, a, out=0.01)
            ctx.sphere(tuple(p), 0.03 + 0.002 * i, mat="bone", dir=tuple(n), hemi=True, name="stud")
    # small back ridge studs flanking the dorsal spikes
    for i in range(9):
        t = t0 + (t1 - t0) * (i + 0.9) / 9.5
        for a in (68, 112):
            p, n = body_point(t, a, out=0.01)
            ctx.sphere(tuple(p), 0.03, mat="secondary", dir=tuple(n), hemi=True, name="ridge_stud")
