"""Zone: neck_lower - thick lower neck, graded scales, belly plates, dorsal spikes, base muscle bulges."""
from shared import T, body_segment, body_point, tangent, scale, belly_plates, dorsal_spikes, spike, radius


def build(ctx):
    t0, t1 = T["neck_lower"]
    # 1. primary: body tube
    body_segment(ctx, t0, t1, mat="primary", name="neck_lower_body")

    # muscle bulges at the base (smooth masses under the scales, both sides + trapezius hump)
    for sgn, a in ((1, 20), (-1, 160)):
        p, n = body_point(t1 - 0.03, a, out=-0.05)
        ctx.sphere(tuple(p), 0.17, mat="primary", name="neck_muscle")
        p, n = body_point(t1 - 0.065, a, out=-0.06)
        ctx.sphere(tuple(p), 0.14, mat="primary", name="neck_muscle")
    p, n = body_point(t1 - 0.03, 90, out=-0.08)
    ctx.sphere(tuple(p), 0.17, mat="primary", name="neck_hump")

    # 2. belly plates (cream)
    belly_plates(ctx, t0, t1, 8, width=0.95)

    # dorsal spikes, graded 0.2 -> 0.3 m
    dorsal_spikes(ctx, t0 + 0.012, t1 - 0.012, 7, 0.2, 0.29)

    # scales: three bands graded 0.16 -> 0.22 across the neck, mixed reds
    rows_total = 9
    span = t1 - t0
    rng = ctx.rng
    per_row = 15
    for i in range(rows_total):
        t = t0 + span * (i + 0.5) / rows_total
        size = 0.17 + 0.05 * (i + 0.5) / rows_total
        off = 0.5 if i % 2 else 0.0
        tg = tangent(t)
        for j in range(per_row):
            fa = (j + off + 0.5) / per_row
            if fa > 1.0:
                continue
            a = -32 + 244 * fa + rng.uniform(-3, 3)
            tt = t + rng.uniform(-0.15, 0.15) * span / rows_total
            p, n = body_point(tt, a, 0.0)
            m = ("scale2", "primary", "scale3", "scale2")[(i + j) % 4]
            scale(ctx, p, n, tg, size * rng.uniform(0.9, 1.1), mat=m)

    # side ridge: medium bone knobs along the flanks (a=0 and 180)
    for a in (8, 172):
        for k in range(5):
            t = t0 + span * (k + 0.5) / 5
            p, n = body_point(t, a, 0.0)
            h = 0.12 + 0.04 * k / 4
            spike(ctx, tuple(p), tuple(n), h, h * 0.3, mat="bone", bend=0.3, back=tuple(tangent(t)), name="flank_spike")

    # collar scale ring at the neck_base seam (large scales hiding the join)
    for j in range(10):
        a = -30 + 240 * (j + 0.5) / 10
        p, n = body_point(t1 - 0.004, a, 0.0)
        scale(ctx, p, n, tangent(t1), 0.24, mat=("scale3", "scale2")[j % 2])

    # small detail: little scales flanking the dorsal row and studs along the belly edges
    for k in range(8):
        t = t0 + span * (k + 0.5) / 8
        for a in (68, 112):
            p, n = body_point(t, a, 0.0)
            scale(ctx, p, n, tangent(t), 0.09 + 0.02 * k / 7, mat="scale3", lift=0.5, name="crest_scale")
        for a in (225, 315):
            p, n = body_point(t, a, 0.0)
            ctx.sphere(tuple(p), 0.03, mat="bone", dir=tuple(n), hemi=True, name="belly_stud")
