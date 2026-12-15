"""Zone: torso_front - chest/shoulders: keeled chest, shoulder muscle masses, wing collars, scales, dorsal spikes."""
import math
from mathutils import Vector
from shared import (T, body_segment, body_point, tangent, scale, scale_band, belly_plates, dorsal_spikes,
                    spike, horn, WING_L)

REDS = ("primary", "scale2", "scale3", "scale2")


def build(ctx):
    t0, t1 = T["torso_front"]
    span = t1 - t0
    rng = ctx.rng
    # ---- primary: body tube
    body_segment(ctx, t0, t1, mat="primary", name="torso_front_body")

    # chest keel: soft mass along the belly line
    path = [tuple(body_point(t0 + span * k / 5, 270, out=-0.05)[0]) for k in range(6)]
    ctx.loft(path, [(0.0, 0.16), (0.2, 0.05), (0.0, -0.1), (-0.2, 0.05)] , scales=[(0.7, 0.6), (1, 1), (1.2, 1.2), (1.2, 1.2), (1, 1), (0.7, 0.6)],
             mat="primary", samples=4, smooth_profile=3, name="chest_keel")

    # ---- shoulders (smooth masses the foreleg grows from) + wing collars
    for s in ctx.sides():
        sh = Vector(ctx.anchor("shoulder_L")); sh.x *= s
        ctx.sphere(tuple(sh + Vector((0.12 * s, 0.0, -0.02))), 0.42, mat="primary", name="shoulder_mass")
        ctx.sphere(tuple(sh + Vector((0.22 * s, -0.15, 0.2))), 0.27, mat="scale2", name="shoulder_deltoid")
        ctx.sphere(tuple(sh + Vector((0.2 * s, 0.22, -0.05))), 0.26, mat="primary", name="shoulder_rear")
        ctx.sphere(tuple(sh + Vector((0.14 * s, -0.25, -0.22))), 0.22, mat="scale3", name="pectoral")
        # shoulder armour: scales laid over the muscle mass
        mc = sh + Vector((0.12 * s, 0.0, -0.02))
        for k in range(16):
            az = 6.283 * (k % 8 + 0.5 * (k // 8)) / 8
            el_ = 0.25 if k < 8 else 0.85
            dv = Vector((0.7 * s, math.cos(az), math.sin(az) * 0.9 + (0.4 if k >= 8 else 0))).normalized()
            scale(ctx, tuple(mc + dv * 0.42), tuple(dv), (0, 0.3, -1), 0.19 if k < 8 else 0.15, mat=REDS[k % 4],
                  name="shoulder_scale")
        # shoulder spikes
        for k, (dy, dz) in enumerate(((-0.2, 0.28), (0.1, 0.34), (0.35, 0.1))):
            b = sh + Vector((0.45 * s, dy, dz))
            spike(ctx, tuple(b), (0.5 * s, 0.0, 0.8), 0.24 - 0.03 * k, 0.05, mat="bone", bend=0.3, back=(0, 1, 0),
                  name="shoulder_spike")
        # wing collar: bony ring around the wing root, socket and knobs
        wr = Vector(ctx.anchor("wing_root_L")); wr.x *= s
        el = Vector(WING_L["elbow"]); el.x *= s
        d = (el - wr).normalized()
        ctx.sphere(tuple(wr), 0.2, mat="secondary", name="wing_socket")
        ctx.torus(tuple(wr + d * 0.06), 0.2, 0.06, mat="bone", dir=tuple(d), name="wing_collar")
        ctx.torus(tuple(wr + d * 0.16), 0.17, 0.045, mat="bone", dir=tuple(d), name="wing_collar2")
        side = d.cross(Vector((0, 1, 0))).normalized()
        upv = d.cross(side).normalized()
        for k in range(6):
            a = 6.283 * k / 6
            o = (side * math.cos(a) + upv * math.sin(a)) * 0.22
            ctx.sphere(tuple(wr + d * 0.1 + o), 0.05, mat="bone", name="collar_knob")
        for k in range(3):
            a = 0.6 + 1.3 * k
            o = (side * math.cos(a) + upv * math.sin(a)) * 0.2
            spike(ctx, tuple(wr + d * 0.05 + o), tuple((o.normalized() + d * 0.3)), 0.2, 0.045, mat="bone", bend=0.3,
                  back=tuple(d), name="collar_spike")

    # ---- cream belly plates
    belly_plates(ctx, t0, t1, 13, width=1.0)
    for k in range(13):
        t = t0 + span * (k + 0.5) / 13
        for a in (222, 318):
            p, n = body_point(t, a, 0.0)
            ctx.sphere(tuple(p), 0.04, mat="bone", dir=tuple(n), hemi=True, name="belly_stud")

    # ---- dorsal spikes 0.3 -> 0.35 m
    dorsal_spikes(ctx, t0 + 0.008, t1 - 0.05, 9, 0.30, 0.34)

    # ---- scale bands: big on the back, smaller on flanks
    scale_band(ctx, t0, t1, 40, 140, 7, 8, 0.27, mats=REDS)
    scale_band(ctx, t0, t1, -30, 40, 8, 5, 0.21, mats=REDS)
    scale_band(ctx, t0, t1, 140, 210, 8, 5, 0.21, mats=REDS)
    scale_band(ctx, t0, t1, 215, 250, 8, 2, 0.15, mats=("scale3", "scale2"))
    scale_band(ctx, t0, t1, 290, 325, 8, 2, 0.15, mats=("scale3", "scale2"))
    # seam scales hiding joins at both ends
    for j in range(11):
        a = -30 + 240 * (j + 0.5) / 11
        p, n = body_point(t0 + 0.004, a, 0.0)
        scale(ctx, p, n, tangent(t0), 0.24, mat=("scale3", "scale2")[j % 2], name="seam_scale")
        p, n = body_point(t1 - 0.004, a, 0.0)
        scale(ctx, p, n, tangent(t1), 0.28, mat=("scale2", "scale3")[j % 2], name="seam_scale")

    # ---- flank ridge knobs, little crest scales, battle scars
    for a in (8, 172):
        for k in range(5):
            t = t0 + span * (k + 0.5) / 5
            p, n = body_point(t, a, 0.0)
            spike(ctx, tuple(p), tuple(n), 0.14, 0.045, mat="bone", bend=0.3, back=tuple(tangent(t)), name="flank_spike")
    for k in range(9):
        t = t0 + span * (k + 0.5) / 9
        for a in (68, 112):
            p, n = body_point(t, a, 0.0)
            scale(ctx, p, n, tangent(t), 0.1, mat="scale3", lift=0.5, name="crest_scale")
    for (t, a, ang) in ((0.27, 25, 0.5), (0.31, 160, -0.6), (0.34, 60, 0.9)):
        p, n = body_point(t, a, 0.012)
        for q in range(3):
            tg = tangent(t)
            side = n.cross(tg).normalized()
            c = Vector(p) + side * (q - 1) * 0.045
            ctx.box(tuple(c), (0.018, 0.34, 0.02), mat="secondary", dir=tuple(n), spin=ang * 57 + 0, name="scar")
