"""Zone: hindfoot_L - metatarsus from the hock to the ball, 3 long toes + 1 short back toe,
knuckles, scales, dark ground pads and heavy black talons whose tips touch z 0."""
import math
from mathutils import Vector
from shared import *

HOCK = Vector(HIND_L["hock"])
UP = Vector((0, 0, 1))
SC = ["primary", "scale2", "scale3"]


def _toe(ctx, base, a_deg, segs, radii, claw_len, claw_r, tag, nrow=3):
    a = math.radians(a_deg)
    d = Vector((math.sin(a), -math.cos(a), 0))
    side = Vector((math.cos(a), math.sin(a), 0))
    rng = ctx.rng
    cum = [0.0]
    for s in segs:
        cum.append(cum[-1] + s)
    P = [Vector((base[0], base[1], 0)) + d * c + UP * (radii[k] + 0.016) for k, c in enumerate(cum)]
    n = len(segs)
    for k in range(n + 1):                                   # knuckle spheres
        ctx.sphere(tuple(P[k]), radii[k] * 1.14, mat="scale2", name=tag + "_knuckle")
    for k in range(n):
        A, B = P[k], P[k + 1]
        ctx.between(A, B, radii[k], mat="primary", r2=radii[k + 1], name=tag + "_seg")
        c = (A + B) / 2
        pad = ctx.sphere((c.x, c.y, 0.032), 1.0, mat="dark", rot=(0, 0, a_deg), name=tag + "_pad")
        pad.scale = (radii[k] * 0.9, segs[k] * 0.55, 0.037)
        rr = (radii[k] + radii[k + 1]) / 2
        for row in range(nrow):                              # scales on top and flanks
            t = (row + 0.5) / nrow
            ctr = A + (B - A) * t
            rl = radii[k] + (radii[k + 1] - radii[k]) * t
            for phi in (-52, 0, 52):
                if row % 2 and phi == 0:
                    continue
                ph = math.radians(phi)
                nn = UP * math.cos(ph) + side * math.sin(ph)
                scale(ctx, ctr + nn * rl * 0.93, nn, d, segs[k] * 0.62 + rl * 0.25,
                      mat=SC[rng.randrange(3)], lift=0.3, name=tag + "_scale")
        if k > 0:                                            # small bone spike on each knuckle
            spike(ctx, tuple(P[k] + UP * radii[k] * 1.0), (0, 0, 1), 0.07, 0.016, mat="bone_dark",
                  bend=0.5, back=tuple(d), segments=3, name=tag + "_knuckle_spike")
    # talon: tip lands on the ground
    tip_c = P[-1] + d * 0.01
    L = claw_len
    base_z = tip_c.z
    dz = max(0.1, min(0.8, (0.014 - base_z + 0.6 * L) / L))
    dirv = d * math.sqrt(1 - dz * dz) + UP * dz
    claw(ctx, tuple(tip_c), tuple(dirv), L, claw_r, name=tag + "_claw")
    ctx.between(P[-1] - d * 0.01, P[-1] + d * 0.05 + UP * 0.004, radii[-1] * 1.05, mat="bone_dark",
                r2=claw_r * 1.15, name=tag + "_sheath")


def build(ctx):
    rng = ctx.rng
    hock = HOCK
    B = Vector((1.05, 0.83, 0.17))                          # end of the metatarsus tube
    R = [0.17, 0.185, 0.165, 0.14]
    mid = [hock + (B - hock) * t for t in (0, 0.33, 0.66, 1.0)]
    limb(ctx, mid, R, mat="primary", name="metatarsus")
    e = (B - hock).normalized()
    o = Vector((1, 0, 0))
    f = (Vector((0, -1, 0)) - e * e.dot(Vector((0, -1, 0)))).normalized()

    def rad(t):
        return 0.17 + (0.14 - 0.17) * t + 0.015 * math.sin(math.pi * min(1, t * 1.2))

    def surf(t, phi, k=0.97):
        dv = o * math.cos(math.radians(phi)) + f * math.sin(math.radians(phi))
        return hock + (B - hock) * t + dv * rad(t) * k, dv

    # sinew masses on the metatarsus
    muscle(ctx, surf(0.05, 0, 0.5)[0], surf(0.7, 0, 0.5)[0], 0.065, mat="scale2", name="mt_tendon_out")
    muscle(ctx, surf(0.05, 180, 0.5)[0], surf(0.7, 180, 0.5)[0], 0.065, mat="scale2", name="mt_tendon_in")
    muscle(ctx, surf(0.1, 270, 0.6)[0], surf(0.8, 270, 0.6)[0], 0.07, mat="primary", name="mt_back_cord")
    # ankle knobs
    for sx in (1, -1):
        ctx.sphere(tuple(hock + Vector((sx * 0.12, -0.05, -0.1))), 0.06, mat="bone_dark", name="ankle_knob")
    # scale rows around the shaft
    rows = 7
    for i in range(rows):
        t = 0.07 + 0.8 * i / (rows - 1)
        for kk in range(8):
            phi = kk * 45 + (22 if i % 2 else 0) + rng.uniform(-5, 5)
            if abs(((phi - 90 + 180) % 360) - 180) < 24:
                continue
            p, nn = surf(t, phi, 0.95)
            scale(ctx, p, nn, e, rng.uniform(0.105, 0.14), mat=SC[rng.randrange(3)], lift=0.3, name="mt_scale")
    # scutes down the front
    for i in range(8):
        t = 0.06 + 0.82 * i / 7
        p, nn = surf(t, 90, 0.98)
        scale(ctx, p, nn, e, 0.15 - 0.008 * i, mat="scale3" if i % 2 else "bone_dark", lift=0.5, name="scute")
    # sinew bands wrapped round the shaft
    for t in (0.22, 0.45, 0.68):
        c = hock + (B - hock) * t
        ctx.torus(tuple(c), rad(t) * 0.98, 0.014, mat="bone_dark", dir=tuple(e), minor=6, name="mt_band")
    # heel spur on the back
    p, nn = surf(0.55, 270, 0.9)
    spike(ctx, tuple(p), (0, 0.6, -0.5), 0.14, 0.04, mat="bone", bend=0.3, back=(0, 0, -1), name="heel_spur")
    # ball of the foot and the fleshy fan the toes grow from
    ball = ctx.sphere((1.05, 0.77, 0.115), 1.0, mat="primary", name="ball")
    ball.scale = (0.16, 0.17, 0.115)
    ball_pad = ctx.sphere((1.05, 0.70, 0.045), 1.0, mat="dark", name="ball_pad")
    ball_pad.scale = (0.17, 0.2, 0.05)
    web = ctx.sphere((1.05, 0.58, 0.05), 1.0, mat="belly", name="toe_web")
    web.scale = (0.25, 0.14, 0.05)
    for sx, nm in ((-0.12, "in"), (0.0, "mid"), (0.12, "out")):
        bp = ctx.sphere((1.05 + sx * 1.1, 0.66 - (0.02 if nm == "mid" else 0.0), 0.06), 1.0, mat="dark",
                        name="toe_base_pad_" + nm)
        bp.scale = (0.075, 0.07, 0.05)
        for q in (-1, 1):
            scale(ctx, (1.05 + sx * 1.1 + q * 0.04, 0.80, 0.19), (q * 0.4, 0.2, 0.9), (0, -1, 0), 0.1,
                  mat=SC[rng.randrange(3)], lift=0.3, name="ball_scale")
    # toes
    _toe(ctx, (0.93, 0.66), -28, [0.17, 0.14, 0.11], [0.065, 0.056, 0.048, 0.042], 0.26, 0.04, "toe_in", nrow=3)
    _toe(ctx, (1.05, 0.63), 0, [0.19, 0.16, 0.13], [0.072, 0.062, 0.052, 0.045], 0.28, 0.044, "toe_mid", nrow=3)
    _toe(ctx, (1.18, 0.66), 30, [0.17, 0.14, 0.11], [0.066, 0.057, 0.048, 0.042], 0.26, 0.04, "toe_out", nrow=3)
    _toe(ctx, (1.04, 0.82), 188, [0.09, 0.08], [0.055, 0.047, 0.04], 0.2, 0.034, "toe_back", nrow=3)
