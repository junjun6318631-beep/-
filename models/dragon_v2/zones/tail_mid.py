"""Zone: tail_mid (s 8.6-10.5). Tail lying near the ground, curving left: scaled tube, crest 0.28 -> 0.14, belly plates, side spikes."""
import math
from mathutils import Vector
from hmlib import detail as D
from shared import *

S0, S1 = S_RANGE["tail_mid"]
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

    # body scales: staggered rings
    ROWS, PER = 10, 15
    for i in range(ROWS):
        s = S0 + 0.06 + (S1 - S0 - 0.12) * (i + 0.5) / ROWS
        off = 0.5 if i % 2 else 0.0
        for j in range(PER):
            fa = (j + off + 0.5) / PER
            if fa > 1.0:
                continue
            a = -30 + 240 * fa + rng.uniform(-0.15, 0.15) * 240 / PER
            ss = s + rng.uniform(-0.15, 0.15) * (S1 - S0) / ROWS
            _scale_at(ctx, ss, a, SC * 1.15)

    # lower flank bands
    for a0, a1 in ((318, 360), (180, 222)):
        for i in range(4):
            s = S0 + 0.15 + (S1 - S0 - 0.3) * (i + 0.5) / 4
            for j in range(3):
                a = a0 + (a1 - a0) * ((j + (0.5 if i % 2 else 0.0) + 0.5) / 3)
                _scale_at(ctx, s, min(a, a1), 0.14 * 1.2, name="scale_flank")

    # belly plates with raised ridge (lifted 0.022 like tail_base)
    NB = 12
    for i in range(NB):
        s = S0 + 0.05 + (S1 - S0 - 0.1) * (i + 0.5) / NB
        seg = (S1 - S0 - 0.1) / NB
        path = [tuple(body_point(s, 270 + 55 - 110 * k / 8, out=0.022)[0]) for k in range(9)]
        prof = [(-seg * 0.62, -0.012), (-seg * 0.55, 0.035), (seg * 0.55, 0.035), (seg * 0.62, -0.012)]
        ctx.loft(path, prof, [(1.0, 1.0)] * 9, mat="belly", up=tuple(body_point(s, 270)[1]), samples=2, name="belly")
    for i in range(NB):
        s = S0 + 0.05 + (S1 - S0 - 0.1) * (i + 0.5) / NB
        path = [tuple(body_point(s + 0.02, 270 - 48 + 96 * k / 8, out=0.05)[0]) for k in range(9)]
        rr = [(1.0, 1.0)] * 9
        rr[0] = rr[8] = (0.5, 0.5)
        ctx.loft(path, [(-0.02, -0.01), (0.02, -0.01), (0.012, 0.02), (-0.012, 0.02)], rr, mat="scale3",
                 up=tuple(body_point(s, 270)[1]), samples=2, name="belly_ridge")

    # dorsal crest 0.28 -> 0.14 with side blades
    dorsal_crest(ctx, S0, S1, spacing=0.26, mat="bone", name="crest")

    # ridge scutes either side of the crest
    for a in (74, 106):
        for i in range(10):
            s = S0 + 0.1 + (S1 - S0 - 0.2) * (i + 0.5) / 10
            p, nn = body_point(s, a + rng.uniform(-3, 3), 0.015)
            k = max(radius(s)) / R_REF
            scale(ctx, p, nn, tangent(s), 0.30 * max(k, 0.5) * rng.uniform(0.95, 1.08), mat="scale3", lift=0.5,
                  name="ridge_scute")

    # side spikes
    for a in (-6, 186):
        for i in range(8):
            s = S0 + 0.12 + (S1 - S0 - 0.3) * i / 7
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            L = 0.10 - 0.005 * i
            spike(ctx, tuple(q), tuple(nn), L, 0.022, mat="bone_dark", bend=0.5, back=tuple(tangent(s)),
                  flat=0.7, segments=3, name="side_spike")

    # lower spur row
    for a in (-38, 218):
        for i in range(6):
            s = S0 + 0.25 + (S1 - S0 - 0.5) * i / 5
            q, nn = body_point(s, a + rng.uniform(-3, 3), 0.01)
            L = 0.07 - 0.005 * i
            spike(ctx, tuple(q), tuple(nn), L, 0.017, mat="bone_dark", bend=0.5, back=tuple(tangent(s)),
                  flat=0.7, segments=3, name="lower_spur")

    # scars and chipped scales
    for k in range(3):
        q, nn = body_point(9.5 + rng.uniform(-0.1, 0.1), 60 + rng.uniform(-8, 8), 0.015)
        ctx.box(tuple(q), (0.07, 0.01, 0.01), mat="bone_dark", rot=(0, 0, rng.uniform(0, 180)), name="scar")
    for k in range(5):
        q, nn = body_point(9.5 + rng.uniform(-0.25, 0.25), 55 + rng.uniform(-25, 25), 0.02)
        scale(ctx, q, nn, tangent(9.5), SC * 0.3, mat="scale3", lift=0.9, name="chipped_scale")
