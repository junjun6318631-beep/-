"""Zone: forefoot_L - heavy left forefoot gripping the rock: palm, 4 three-segment fingers, talons."""
import math
from mathutils import Vector
from shared import *

WR = Vector(FORE_L["wrist"])
UP = Vector((0, 0, 1))
ROCK = FORE_L["rock_top"]

# palm loft control sections: (centre, half width, half height)
PALM = [((1.05, -2.55, 0.98), 0.19, 0.18), ((1.07, -2.75, 0.91), 0.23, 0.15),
        ((1.08, -2.92, 0.865), 0.24, 0.11), ((1.08, -3.02, 0.85), 0.20, 0.08)]


def palm_at(t):
    """centre, half width, half height of the palm at t (0..1 along it)."""
    k = min(int(t * 3), 2)
    f = t * 3 - k
    (c0, w0, h0), (c1, w1, h1) = PALM[k], PALM[k + 1]
    return Vector(c0).lerp(Vector(c1), f), w0 + (w1 - w0) * f, h0 + (h1 - h0) * f


def top(x, y, default):
    h = ctx_ref[0].surface_top(x, y)
    return h[0][2] if h else default


ctx_ref = [None]


def frame_of(d):
    d = Vector(d).normalized()
    side = d.cross(UP).normalized()
    up = side.cross(d).normalized()
    return side, up


def build(ctx):
    ctx_ref[0] = ctx
    rng = ctx.rng
    mats = SCALE_MATS

    # ---------------- 1. primary forms: palm, wrist, heel and finger masses
    path = [p[0] for p in PALM]
    prof = [(math.cos(2 * math.pi * k / 16), math.sin(2 * math.pi * k / 16)) for k in range(16)]
    ctx.loft(path, prof, [(p[1], p[2]) for p in PALM], mat="primary", up=(0, 0, 1), samples=3, name="palm")
    ctx.sphere(tuple(WR), 0.19, mat="scale2", name="wrist_boss")
    # tendons / muscle on the back of the palm
    for i, x in enumerate((-0.12, -0.04, 0.04, 0.12)):
        a = WR + Vector((x * 0.5, -0.04, 0.12))
        b = Vector((1.08 + x, -3.0, 0.93))
        mid = (a + b) / 2 + Vector((0, 0, 0.03))
        limb(ctx, [a, mid, b], [0.035, 0.04, 0.03], mat="scale2", sides=8, name="tendon")
    # palm pads under the palm, touching the rock
    for (x, y, r, nm) in [(1.08, -2.80, 0.12, "heel_pad"), (0.95, -2.97, 0.075, "pad_in"),
                          (1.08, -3.0, 0.07, "pad_mid"), (1.21, -2.97, 0.075, "pad_out")]:
        z = top(x, y, ROCK) + r * 0.96
        ctx.sphere((x, y, z), r, mat="scale3", hemi=True, dir=(0, 0, -1), name=nm)

    # ---------------- 2. fingers: 3 segments each, knuckles, scales, pads, talons
    yaws = [-4, 5, 14, 24]
    segL = [0.10, 0.085, 0.075]
    radii = [0.06, 0.052, 0.044, 0.035]
    bx = [0.95, 1.035, 1.12, 1.205]
    tips = []
    for fi in range(4):
        yaw = math.radians(yaws[fi])
        d = Vector((math.sin(yaw), -math.cos(yaw), 0))
        start = Vector((bx[fi], -2.97, 0))
        J = []
        p = start.copy()
        zprev = 0.86
        for j in range(4):
            if j > 0:
                p = p + d * segL[j - 1]
            tz = top(p.x, p.y, None)
            z = tz + radii[j] * 1.12 if tz is not None else zprev - 0.05
            if fi < 2 and j >= 2:
                z -= 0.0
            if j == 0:
                z = max(z, 0.86)
            J.append(Vector((p.x, p.y, z)))
            zprev = z
        for j in range(3):
            A, B = J[j], J[j + 1]
            mid = (A + B) / 2
            limb(ctx, [A, mid, B], [radii[j], (radii[j] + radii[j + 1]) / 2 * 0.95, radii[j + 1]],
                 mat="primary" if j != 1 else "scale2", sides=10, name="finger")
            dd = (B - A).normalized()
            side, upv = frame_of(dd)
            # scales on top: 2 rows x 3-4
            rows = 2
            for r_i in range(rows):
                t = (r_i + 0.55) / rows
                C = A + (B - A) * t
                rr = radii[j] + (radii[j + 1] - radii[j]) * t
                nang = 4 if r_i % 2 == 0 else 3
                for k in range(nang):
                    a = math.radians(40 + 100 * (k + (0.5 if nang == 3 else 0)) / (nang - 1 if nang == 4 else 3) * 0 + 0) if False else \
                        math.radians(35 + 110 * (k + 0.5) / nang)
                    n = (side * math.cos(a) + upv * math.sin(a)).normalized()
                    ctx_p = C + n * rr * 0.95
                    scale(ctx, tuple(ctx_p), tuple(n), tuple(dd), 0.062 - 0.006 * j, mat=mats[rng.randrange(3)],
                          lift=0.3, name="fscale")
            if j < 2:                           # armoured flanks of the finger
                for sg in (-1, 1):
                    n = side * sg
                    scale(ctx, tuple(mid + n * radii[j] * 0.95), tuple(n), tuple(dd), 0.05, mat="scale2", lift=0.3,
                          name="flank_scale")
            # belly pad under the segment
            pr = radii[j] * 0.8
            zc = top(mid.x, mid.y, None)
            zb = (zc + pr) if zc is not None else (mid.z - radii[j] * 0.3)
            ctx.sphere((mid.x, mid.y, min(zb, mid.z - 0.003)), pr, mat="scale3", hemi=True, dir=(0, 0, -1),
                       name="toe_pad")
        # knuckle spheres + tip
        for j in range(4):
            ctx.sphere(tuple(J[j]), radii[j] * (1.15 if j < 3 else 1.0), mat="scale2" if j else "primary",
                       name="knuckle")
        # knuckle spike on the first two knuckles
        for j in (0, 1):
            side, upv = frame_of((J[j + 1] - J[j]))
            spike(ctx, tuple(J[j] + upv * radii[j] * 1.1), tuple(upv * 0.8 - (J[j + 1] - J[j]).normalized() * -0.3),
                  0.07 - 0.015 * j, 0.016, mat="bone_dark", bend=0.4, back=tuple(d), segments=4, name="knuckle_spike")
        # talon
        dd = (J[3] - J[2]).normalized()
        cb = J[3] + dd * 0.015
        clen = (0.29, 0.3, 0.29, 0.27)[fi]
        cz = 0.3
        for _ in range(8):                     # arch the talon so its tip just bites the stone surface
            cd = (dd * 0.85 + Vector((0, 0, cz))).normalized()
            tp_ = cb + cd * clen + Vector((0, 0, -0.6 * clen))
            tz = top(tp_.x, tp_.y, None)
            if tz is None:
                cz = -0.25
                break
            cz -= (cb.z - clen * (0.6 - cd.z) - (tz + 0.012)) / clen * 0.8
        cd = (dd * 0.85 + Vector((0, 0, cz))).normalized()
        claw(ctx, tuple(cb), tuple(cd), clen, 0.032, name="talon")
        ctx.sphere(tuple(J[3] + dd * 0.012), 0.043, mat="bone_dark", dir=tuple(cd), name="claw_sheath")
        for k in range(2):
            q = cb + cd * (0.03 + 0.03 * k)
            ctx.torus(tuple(q), 0.03 - 0.005 * k, 0.006, mat="bone_dark", dir=tuple(cd), minor=5, name="claw_ring")
        tips.append(cb + cd * clen * 0.8)

    # webbing between fingers (thin lofts)
    # (built after fingers: use knuckle positions recomputed)
    for fi in range(3):
        y0 = math.radians(yaws[fi]); y1 = math.radians(yaws[fi + 1])
        a0 = Vector((bx[fi], -2.99, 0.86)); a1 = Vector((bx[fi + 1], -2.99, 0.86))
        b0 = a0 + Vector((math.sin(y0), -math.cos(y0), 0)) * 0.1
        b1 = a1 + Vector((math.sin(y1), -math.cos(y1), 0)) * 0.1
        ctx.prism(tuple((a0 + a1 + b0 + b1) / 4), [(-0.04, -0.05), (0.04, -0.05), (0.03, 0.05), (-0.03, 0.05)],
                  0.018, mat="belly", name="web")

    # ---------------- 3. scales on the back of the palm, collar, dew claw
    for i in range(6):
        t = 0.1 + 0.85 * i / 5
        c, w, h = palm_at(t)
        nn = 7 if i % 2 == 0 else 6
        for k in range(nn):
            a = math.radians(12 + 156 * (k + (0.5 if i % 2 else 0.0)) / (nn - 1 if i % 2 == 0 else nn))
            p = c + Vector((w * math.cos(a), 0, h * math.sin(a)))
            n = Vector((math.cos(a) / w, 0, math.sin(a) / h)).normalized()
            sz = 0.115 - 0.02 * t
            scale(ctx, tuple(p), tuple(n), (0, -1, -0.1), sz, mat=mats[rng.randrange(3)], lift=0.3, name="palm_scale")
    # side scales
    for side_ in (-1, 1):
        for i in range(3):
            c, w, h = palm_at(0.3 + 0.28 * i)
            a = math.radians(0 if side_ > 0 else 180)
            p = c + Vector((w * side_ * 0.98, 0, -h * 0.15))
            scale(ctx, tuple(p), (side_, 0, 0), (0, -1, 0), 0.08, mat="scale2", lift=0.3, name="side_scale")
    # wrist collar of plates, around the forearm axis
    ax = Vector((0.07, -1, -0.22)).normalized()
    s_, u_ = frame_of(ax)
    cc = WR - ax * 0.07
    for k in range(10):
        a = math.radians(-20 + 220 * k / 9)
        n = (s_ * math.cos(a) + u_ * math.sin(a)).normalized()
        scale(ctx, tuple(cc + n * 0.18), tuple(n), tuple(ax), 0.13 if 2 <= k <= 7 else 0.115,
              mat=mats[k % 3], lift=0.35, name="collar_plate")
    for k in range(6):                       # second, smaller collar row nearer the palm
        a = math.radians(-10 + 200 * k / 5)
        n = (s_ * math.cos(a) + u_ * math.sin(a)).normalized()
        scale(ctx, tuple(cc - ax * 0.1 + n * 0.17), tuple(n), tuple(ax), 0.09, mat=mats[(k + 1) % 3], lift=0.35,
              name="collar_small")
    ctx.torus(tuple(cc - ax * 0.02), 0.2, 0.035, mat="bone_dark", dir=tuple(ax), minor=6, name="wrist_band")
    # dew claw at the back of the wrist
    dp = WR + Vector((-0.02, 0.15, -0.06))
    ctx.sphere(tuple(dp), 0.065, mat="scale2", name="dew_boss")
    claw(ctx, tuple(dp + Vector((0, 0.03, -0.01))), (0.1, 1.0, -0.25), 0.15, 0.03, name="dew_claw")
    ctx.torus(tuple(dp + Vector((0, 0.07, -0.02))), 0.04, 0.008, mat="bone_dark", dir=(0.1, 1, -0.25), minor=5,
              name="dew_ring")

    # ---------------- rock chips where the talons dig in
    for ti, tp in enumerate(tips):
        for k in range(3):
            ang = rng.uniform(0, 6.28)
            rad = rng.uniform(0.05, 0.11)
            x, y = tp.x + math.cos(ang) * rad, tp.y + math.sin(ang) * rad * 0.8
            z = top(x, y, None)
            if z is None or y < -3.38:
                x, y = tp.x + math.cos(ang) * rad, min(tp.y, -3.3) + abs(math.sin(ang)) * 0.06
                z = top(x, y, None)
            if z is None or z < 0.68:
                continue
            s = rng.uniform(0.025, 0.05)
            _c = ctx.box((x, y, z + s * 0.42), (s, s * 1.2, s * 0.8), mat="stone" if k % 2 else "stone_dark",
                    rot=(rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 180)), name="rock_chip")
            ctx.place_on([_c], at=(x, y), sink=0.004)
