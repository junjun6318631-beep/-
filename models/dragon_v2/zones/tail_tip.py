"""Zone: tail_tip (s 10.5-end). Scaled tube tapering into a bony knob with a cluster of jagged bone blades."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["tail_tip"]
SC = 0.20
R_REF = 0.85


def _scale_at(ctx, s, a, size, out=0.0, lift=0.25, name="scale", mat=None):
    p, nn = body_point(s, a, out)
    k = max(radius(s)) / R_REF
    m = mat or SCALE_MATS[ctx.rng.randrange(3)]
    return scale(ctx, p, nn, tangent(s), size * k * ctx.rng.uniform(0.9, 1.1), mat=m, lift=lift, name=name)


def build(ctx):
    rng = ctx.rng
    body_segment(ctx, S0, S1, mat="primary", sides=24, step=0.1, name="tail_body")
    span = S1 - S0

    ROWS, PER = 9, 12
    for i in range(ROWS):
        s = S0 + 0.05 + (span - 0.45) * (i + 0.5) / ROWS
        off = 0.5 if i % 2 else 0.0
        for j in range(PER):
            fa = (j + off + 0.5) / PER
            if fa > 1.0:
                continue
            a = -30 + 240 * fa + rng.uniform(-0.15, 0.15) * 240 / PER
            ss = s + rng.uniform(-0.15, 0.15) * span / ROWS
            _scale_at(ctx, ss, a, SC * 1.15)

    for a0, a1 in ((318, 360), (180, 222)):
        for i in range(4):
            s = S0 + 0.12 + (span - 0.6) * (i + 0.5) / 4
            for j in range(3):
                a = a0 + (a1 - a0) * ((j + (0.5 if i % 2 else 0.0) + 0.5) / 3)
                _scale_at(ctx, s, min(a, a1), 0.14 * 1.2, name="scale_flank")

    NB = 10
    sb = S1 - 0.45
    for i in range(NB):
        s = S0 + 0.04 + (sb - S0 - 0.08) * (i + 0.5) / NB
        seg = (sb - S0 - 0.08) / NB
        path = [tuple(body_point(s, 270 + 55 - 110 * k / 8, out=0.022)[0]) for k in range(9)]
        prof = [(-seg * 0.62, -0.012), (-seg * 0.55, 0.035), (seg * 0.55, 0.035), (seg * 0.62, -0.012)]
        ctx.loft(path, prof, [(1.0, 1.0)] * 9, mat="belly", up=tuple(body_point(s, 270)[1]), samples=2, name="belly")
        path = [tuple(body_point(s + 0.02, 270 - 48 + 96 * k / 8, out=0.05)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="belly_ridge")

    dorsal_crest(ctx, S0, S1 - 0.35, spacing=0.2, mat="bone", name="crest")

    for a in (74, 106):
        for i in range(8):
            s = S0 + 0.1 + (span - 0.6) * (i + 0.5) / 8
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            k = max(radius(s)) / R_REF
            scale(ctx, p, nn, tangent(s), 0.30 * max(k, 0.5) * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5,
                  name="ridge_scute")

    for a in (-6, 186):
        for i in range(6):
            s = S0 + 0.12 + (span - 0.7) * i / 5
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            spike(ctx, tuple(q), tuple(nn), 0.06 - 0.003 * i, 0.022 - 0.001 * i, mat="bone_dark", bend=0.5,
                  back=tuple(tangent(s)), flat=0.7, segments=3, name="side_spike")
    for a in (-38, 218):
        for i in range(4):
            s = S0 + 0.25 + (span - 0.8) * i / 3
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            spike(ctx, tuple(q), tuple(nn), 0.04, 0.015, mat="bone_dark", bend=0.5,
                  back=tuple(tangent(s)), flat=0.7, segments=3, name="lower_spur")

    for k in range(3):
        q, nn = body_point(10.9 + rng.uniform(-0.1, 0.1), 60 + rng.uniform(-8, 8), 0.015)
        ctx.box(tuple(q), (0.06, 0.01, 0.01), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
    for k in range(4):
        q, nn = body_point(10.9 + rng.uniform(-0.25, 0.25), 55 + rng.uniform(-25, 25), 0.02)
        scale(ctx, q, nn, tangent(11.0), SC * 0.3, mat="scale3", lift=0.9, name="chipped_scale")

    # ---- the mace tip: bony knob + jagged blades
    tg, side, up = frame(S1 - 0.2)
    base = spine(S1 - 0.28)
    knob_c = spine(S1 - 0.12)
    ctx.sphere(tuple(knob_c), 0.095, mat="bone", name="tip_knob")
    ctx.sphere(tuple(spine(S1 - 0.02)), 0.07, mat="bone_dark", name="tip_knob_end")
    for k in range(3):
        f = 0.12 + 0.07 * k
        p = spine(S1 - 0.38 + f)
        ctx.torus(tuple(p), 0.085 + 0.01 * k, 0.014, mat="bone_dark", dir=tuple(tg), minor=6, name="tip_collar")
    # collar scales gripping the knob
    for j in range(8):
        a = 360 * j / 8
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        n = side * ca + up * sa
        spike(ctx, tuple(spine(S1 - 0.36) + n * 0.07), tuple(n * 0.5 + tg), 0.1, 0.02, mat="bone_dark",
              bend=0.2, back=tuple(tg), flat=0.5, segments=3, name="tip_collar_spike")
    # blades: (dir offsets in tail frame: fwd, side, up), length, broken?
    blades = [
        ((1.0, 0.0, 0.25), 0.45, False),
        ((0.55, 0.85, 0.5), 0.38, False),
        ((0.55, -0.85, 0.5), 0.36, False),
        ((0.3, 0.45, 1.0), 0.42, True),
        ((0.3, -0.5, 1.0), 0.30, True),
        ((0.6, 0.0, 1.0), 0.28, False),
        ((-0.1, 0.95, 0.5), 0.22, False),
    ]
    for i, (d, L, broken) in enumerate(blades):
        dv = (tg * d[0] + side * d[1] + up * d[2]).normalized()
        sp = knob_c + dv * 0.05
        bk = (up * 0.5 + tg * 0.3 + side * (0.4 if d[1] >= 0 else -0.4)).normalized()
        if broken:
            L2 = L * 0.62
            spike(ctx, tuple(sp), tuple(dv), L2, 0.05, mat="bone", bend=0.25, back=tuple(bk), flat=0.35,
                  segments=5, name="tip_blade_broken")
            # jagged break: a short stub shard
            ctx.box(tuple(sp + dv * L2), (0.03, 0.012, 0.02), mat="bone_dark", rot=(0.4 * i, 0.3, 0.6 * i),
                    name="blade_break")
        else:
            spike(ctx, tuple(sp), tuple(dv), L, 0.055, mat="bone", bend=0.25, back=tuple(bk), flat=0.35,
                  segments=6, name="tip_blade")
            # jagged barb on the blade
            bp = sp + dv * (L * 0.45)
            spike(ctx, tuple(bp), tuple((dv + bk * 0.9).normalized()), L * 0.28, 0.022, mat="bone_dark", bend=0.2,
                  back=tuple(dv), flat=0.35, segments=3, name="tip_barb")
        ctx.sphere(tuple(sp), 0.045, mat="bone_dark", name="blade_socket")
