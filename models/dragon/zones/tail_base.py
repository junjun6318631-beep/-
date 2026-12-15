"""Zone: tail_base - thick tail from the hips curving down and to the left: scales, dorsal spikes, belly plates, side ridges."""
import math
from mathutils import Vector
from shared import (T, body_segment, body_point, tangent, scale_band, belly_plates, dorsal_spikes, spike,
                    radius, spine)


def build(ctx):
    t0, t1 = T["tail_base"]
    span = t1 - t0
    rng = ctx.rng
    # primary tube
    body_segment(ctx, t0, t1, mat="primary", name="tail_base_body")

    # cream belly plates underneath
    belly_plates(ctx, t0, t1, 16, width=0.9)

    # dorsal spikes 0.28 -> 0.16 m on domes
    dorsal_spikes(ctx, t0 + 0.01, t1 - 0.01, 14, 0.28, 0.16)

    # scale bands over back and flanks, shrinking tailwards (3 stages x 2 colour sets)
    mats = ["scale2", "primary", "scale3"]
    stages = [(0.0, 0.34, 0.18, 9, 5), (0.34, 0.68, 0.15, 8, 6), (0.68, 1.0, 0.125, 6, 6)]
    for f0, f1, size, per, rows in stages:
        a, b = t0 + span * f0, t0 + span * f1
        # upper half incl. flanks, left and right in one sweep (-25 .. 205 deg), skipping the spike row gap
        scale_band(ctx, a, b, -25, 205, rows, per, size, mats=mats, out=0.0)
        # lower flanks (205..335) smaller, lighter overlap
        scale_band(ctx, a, b, 205, 335, max(rows - 1, 3), max(per // 2, 3), size * 0.9, mats=["primary", "scale2"])

    # side ridges: small spikes along both flanks
    for s_angle in (20, 160):
        n = 11
        for i in range(n):
            f = (i + 0.5) / n
            t = t0 + span * f
            p, nn = body_point(t, s_angle, out=0.0)
            h = 0.16 - 0.06 * f
            spike(ctx, tuple(p), tuple(nn), h, h * 0.3, mat="bone", bend=0.4, back=tuple(tangent(t)),
                  name="side_ridge")
            ctx.sphere(tuple(p), h * 0.3, mat="scale3", dir=tuple(nn), hemi=True, name="ridge_base")

    # collar ring where it meets torso_rear
    p0 = spine(t0 + 0.004)
    rx, rz = radius(t0 + 0.004)
    ctx.torus(tuple(p0), rx * 1.0, 0.05, mat="scale3", dir=tuple(tangent(t0)), minor=6, name="tail_collar")

    # big armour scales along the upper flanks (medium parts)
    from shared import scale
    for s_angle in (55, 125):
        for i in range(7):
            f = (i + 0.5) / 7
            t = t0 + span * f
            p, nn = body_point(t, s_angle, out=0.0)
            scale(ctx, tuple(p), tuple(nn), tuple(tangent(t)), 0.26 - 0.1 * f, mat="scale3", lift=0.45,
                  name="armour_scale")
