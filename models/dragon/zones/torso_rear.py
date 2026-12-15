"""Zone: torso_rear - hips/belly body, haunch muscle masses, wing-attachment skin folds, scales, spikes."""
import math
from mathutils import Vector
from shared import (T, body_segment, body_point, tangent, scale, belly_plates, dorsal_spikes, spike,
                    radius, spine)


def build(ctx):
    t0, t1 = T["torso_rear"]
    span = t1 - t0
    rng = ctx.rng
    # 1. primary body tube
    body_segment(ctx, t0, t1, mat="primary", name="torso_rear_body")

    # belly plates and dorsal spikes (0.35 -> 0.28 m)
    belly_plates(ctx, t0, t1, 9, width=0.95)
    dorsal_spikes(ctx, t0 + 0.01, t1 - 0.01, 8, 0.35, 0.28)

    # 2. haunches and wing folds, both sides
    for s in ctx.sides():
        hip = Vector(ctx.anchor("hip_L" if s > 0 else "hip_R"))
        # big rounded haunch muscle the thigh grows out of
        ctx.sphere(tuple(hip + Vector((0.12 * s, 0.0, 0.0))), 0.44, mat="primary", name="haunch")
        ctx.sphere(tuple(hip + Vector((0.2 * s, -0.12, 0.12))), 0.3, mat="scale2", name="haunch_top")
        ctx.sphere(tuple(hip + Vector((0.14 * s, 0.2, -0.12))), 0.3, mat="primary", name="haunch_rear")
        ctx.sphere(tuple(hip + Vector((0.1 * s, -0.22, -0.18))), 0.24, mat="primary", name="haunch_front")
        ctx.sphere(tuple(hip + Vector((0.3 * s, 0.0, 0.0))), 0.15, mat="scale3", name="hip_socket")
        # scales over the haunch
        for k in range(22):
            az = 2 * math.pi * k / 22 + 0.3
            el = (-0.2 + 0.9 * ((k * 7) % 5) / 4) * 1.0
            d = Vector((s * (0.5 + 0.5 * abs(math.cos(az))) * 0.9, math.sin(az) * 0.8, math.sin(el) + 0.1))
            d.normalize()
            if d.x * s < 0.15:
                continue
            r = 0.44
            p = hip + Vector((0.12 * s, 0, 0)) + d * (r * 0.95)
            scale(ctx, tuple(p), tuple(d), (0, 0.3, -1), 0.2 * rng.uniform(0.9, 1.1),
                  mat=("scale2", "primary", "scale3")[k % 3])
        # wing membrane attachment ridge: a skin fold along the flank at a ~ 50 deg
        a = 50 if s > 0 else 130
        path, sc = [], []
        for i in range(7):
            t = t0 + span * (0.05 + 0.5 * i / 6)
            p, n = body_point(t, a, out=0.02)
            path.append(tuple(p))
            f = math.sin(math.pi * (i + 0.6) / 7.6)
            sc.append((0.07 + 0.05 * f, 0.05 + 0.07 * f))
        ctx.loft(path, [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)) for k in range(8)],
                 sc, mat="scale3", up=(0, 0, 1), samples=3, name="wing_fold")
        # stiffening ribs / bone knobs along the fold
        for i in range(5):
            t = t0 + span * (0.1 + 0.4 * i / 4)
            p, n = body_point(t, a, out=0.05)
            spike(ctx, tuple(p), tuple(n), 0.13, 0.04, mat="bone", bend=0.3, back=tuple(tangent(t)),
                  name="fold_knob")
        # anchor joint
        ctx.sphere(tuple(Vector(ctx.anchor("wing_membrane_body_L" if s > 0 else "wing_membrane_body_R"))), 0.09,
                   mat="scale3", name="membrane_root")
        # flank knobs
        for k in range(4):
            t = t0 + span * (0.15 + 0.7 * k / 3)
            p, n = body_point(t, 12 if s > 0 else 168, out=-0.01)
            spike(ctx, tuple(p), tuple(n), 0.14, 0.04, mat="bone", bend=0.3, back=tuple(tangent(t)),
                  name="flank_spike")

    # 3. scale bands, graded 0.24 -> 0.18
    rows = 9
    per_row = 20
    for i in range(rows):
        t = t0 + span * (i + 0.5) / rows
        size = 0.24 - 0.06 * (i + 0.5) / rows
        off = 0.5 if i % 2 else 0.0
        tg = tangent(t)
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = -35 + 250 * fa + rng.uniform(-3, 3)
            tt = t + rng.uniform(-0.15, 0.15) * span / rows
            p, n = body_point(tt, a, 0.0)
            scale(ctx, p, n, tg, size * rng.uniform(0.9, 1.1), mat=("scale2", "primary", "scale3", "scale2")[(i + j) % 4])
    # tail-root collar scales hiding the seam
    for j in range(12):
        a = -35 + 250 * (j + 0.5) / 12
        p, n = body_point(t1 - 0.004, a, 0.0)
        scale(ctx, p, n, tangent(t1), 0.2, mat=("scale3", "scale2")[j % 2])

    # 4. small detail: belly-edge studs, little scales flanking the dorsal row and the wing fold
    for s in ctx.sides():
        for k in range(10):
            t = t0 + span * (k + 0.5) / 10
            p, n = body_point(t, -40 if s > 0 else 220, out=0.0)
            ctx.sphere(tuple(p), 0.032, mat="bone", name="belly_stud")
        for k in range(12):
            t = t0 + span * (k + 0.5) / 12
            p, n = body_point(t, 74 if s > 0 else 106, out=0.0)
            scale(ctx, p, n, tangent(t), 0.1, mat=("scale3", "scale2")[k % 2], name="crest_scale")
        for k in range(14):
            t = t0 + span * (k + 0.5) / 14
            a = (32 if s > 0 else 148) + (k % 2) * 6
            p, n = body_point(t, a, out=0.0)
            scale(ctx, p, n, tangent(t), 0.09, mat=("scale2", "scale3")[k % 2], name="fold_scale")
