"""Zone: tail_tip - tapering tail with small scales, spikes, belly plates and a spade fin."""
import math
from mathutils import Vector
from shared import (T, body_segment, body_point, tangent, scale_band, belly_plates, dorsal_spikes, spike,
                    spine, radius)


def build(ctx):
    t0, t1 = T["tail_tip"]
    body_segment(ctx, t0, t1, mat="primary", name="tail_tip_body")
    belly_plates(ctx, t0, t1, 12, width=0.9)
    dorsal_spikes(ctx, t0 + 0.01, t1 - 0.02, 14, 0.16, 0.06)

    # scales: 5 stretches, shrinking, fewer per row
    segs = [(0.76, 0.82, 8, 0.12), (0.82, 0.88, 7, 0.10), (0.88, 0.93, 6, 0.085),
            (0.93, 0.97, 5, 0.065), (0.97, 1.0, 4, 0.05)]
    mats = ["primary", "scale2", "scale3"]
    for a, b, per, size in segs:
        scale_band(ctx, a, b, -15, 195, 4 if size > 0.07 else 3, per, size, mats=mats)
    # lateral accent scales on the flanks
    for a, b, per, size in segs[:3]:
        scale_band(ctx, a, b, 195, 225, 2, 2, size, mat="scale3")

    # flank muscle ridges: chunky lofts (medium parts) along each side
    prof = [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)) for k in range(8)]
    for a_deg in (15, 165, 205, 335):
        for (ta, tb) in ((0.77, 0.84), (0.84, 0.91), (0.91, 0.97)):
            path, sc = [], []
            for i in range(5):
                t = ta + (tb - ta) * i / 4
                pp, nn = body_point(t, a_deg, out=0.0)
                rr = radius(t)[0] * 0.14 * math.sin(math.pi * (i + 0.5) / 5.0) + 0.012
                path.append(tuple(pp)); sc.append((rr * 1.3, rr))
            ctx.loft(path, prof, sc, mat="scale3" if a_deg in (205, 335) else "scale2", up=(0, 0, 1),
                     samples=3, name="tail_ridge")
    # dorsal pad plates between spikes (bigger cream-red bumps)
    for i in range(9):
        t = 0.78 + 0.2 * i / 8
        pp, nn = body_point(t, 90, out=0.0)
        r = radius(t)[1] * 0.22 + 0.01
        ctx.sphere(tuple(pp), r, mat="scale2", dir=tuple(nn), hemi=True, name="dorsal_pad")

    # side knobs (bone) near the base
    for s in (1, -1):
        for i in range(4):
            t = 0.78 + 0.05 * i
            p, n = body_point(t, 0 if s > 0 else 180, out=0.0)
            spike(ctx, tuple(p), tuple(n), 0.08 - 0.012 * i, 0.03 - 0.004 * i, mat="bone", bend=0.3,
                  back=tuple(tangent(t)), name="tail_side_spike")

    # --- spade fin
    tip = spine(1.0)
    d = tangent(1.0)
    d = Vector((d.x, d.y, 0)).normalized()
    ang = math.degrees(math.atan2(-d.x, d.y))
    # outline in local (x = width, y = length from the tail tip)
    def outline(k):
        return [(-0.06 * k, 0.0), (-0.07 * k, 0.1 * k), (-0.17 * k, 0.2 * k), (-0.25 * k, 0.33 * k),
                (-0.19 * k, 0.46 * k), (0.0, 0.6 * k), (0.19 * k, 0.46 * k), (0.25 * k, 0.33 * k),
                (0.17 * k, 0.2 * k), (0.07 * k, 0.1 * k), (0.06 * k, 0.0)]
    z = tip.z
    ctx.prism((tip.x, tip.y, z), outline(1.0), 0.035, mat="bone", smooth=4, rot=(0, 0, ang), name="fin_rim")
    ctx.prism((tip.x, tip.y, z + 0.012), [(x * 0.86, y * 0.86 + 0.045) for x, y in outline(1.0)], 0.05,
              mat="membrane", smooth=4, rot=(0, 0, ang), name="fin_membrane")
    side = Vector((d.y, -d.x, 0))

    def at(x, y, dz=0.0):
        return tip + d * y + side * x + Vector((0, 0, dz))

    # ribs radiating over the membrane
    for k in range(-3, 4):
        end = at(0.2 * k / 3 * 1.0 * (1 - abs(k) * 0.05), 0.5 - 0.1 * abs(k) / 3 - (0.1 if abs(k) == 3 else 0), 0.045)
        end = at(0.22 * k / 3, 0.48 - 0.12 * (abs(k) / 3) ** 2, 0.045)
        ctx.between(at(0, 0.04, 0.045), end, 0.011, mat="bone")
    # rim ridges
    for s in (1, -1):
        ctx.between(at(0.07 * s, 0.05, 0.035), at(0.2 * s, 0.25, 0.035), 0.016, mat="bone")
        ctx.between(at(0.2 * s, 0.25, 0.035), at(0.21 * s, 0.4, 0.035), 0.016, mat="bone")
        ctx.between(at(0.21 * s, 0.4, 0.035), at(0.0, 0.57, 0.035), 0.016, mat="bone")
        # barbs on the fin edge
        for y, x in ((0.2, 0.17), (0.33, 0.25), (0.45, 0.19)):
            spike(ctx, tuple(at(x * s, y, 0.0)), tuple(side * s * 0.9 + d * 0.4), 0.07, 0.02, mat="bone",
                  bend=0.3, back=tuple(d), name="fin_barb")
    spike(ctx, tuple(at(0, 0.58, 0.0)), tuple(d), 0.09, 0.022, mat="bone", bend=0.1, back=(0, 0, 1),
          name="fin_point")
    ctx.sphere(tuple(tip), 0.07, mat="scale3", name="fin_root")
