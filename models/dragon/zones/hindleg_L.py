"""Zone: hindleg_L - thigh, shin, hock, long foot, four clawed toes, spur, scales and spikes."""
import math
from mathutils import Vector
from shared import scale, spike, claw

PROF = [(math.cos(2 * math.pi * k / 10), math.sin(2 * math.pi * k / 10)) for k in range(10)]
MATS = ("primary", "scale2", "scale3")


def V(*a):
    return Vector(a)


def limb(ctx, pts, radii, mat, name, samples=3):
    return ctx.loft([tuple(p) for p in pts], PROF, [(r, r) for r in radii], mat=mat, up=(0, 0, 1),
                    cap=True, samples=samples, name=name)


def at(pts, f):
    P = [Vector(p) for p in pts]
    n = len(P) - 1
    x = min(max(f, 0), 1) * n
    i = min(int(x), n - 1)
    a, b = P[i], P[i + 1]
    return a.lerp(b, x - i), (b - a).normalized()


def frame_out(tg):
    side = V(1, 0, 0) - tg * tg.x
    side.normalize()
    up = tg.cross(side).normalized()
    if up.z < 0:
        up = -up
    return side, up


def leg_scales(ctx, pts, radii, stations, per, size, lo, hi, arc, shrink=0.3, k0=0):
    k = k0
    for i in range(stations):
        f = lo + (hi - lo) * i / max(stations - 1, 1)
        p, tg = at(pts, f)
        r = radii[0] + (radii[-1] - radii[0]) * f
        side, up = frame_out(tg)
        for j in range(per):
            a = math.radians(arc[0] + (arc[1] - arc[0]) * (j + 0.5 * (i % 2)) / per)
            n = side * math.cos(a) + up * math.sin(a)
            scale(ctx, tuple(p + n * r * 0.93), tuple(n), tuple(tg), size * (1 - shrink * f),
                  mat=MATS[k % 3], lift=0.45, name="leg_scale")
            k += 1


def build(ctx):
    rng = ctx.rng
    hip = Vector(ctx.anchor("hip_L"))
    knee, hock = V(0.95, 0.35, 0.95), V(0.95, 1.25, 0.45)
    ankle = V(0.95, 0.78, 0.15)

    # ---- 1. primary masses
    thigh = [hip + V(-0.02, 0.0, 0.0), hip.lerp(knee, 0.5) + V(0.1, 0.12, 0.0), knee]
    th_r = [0.36, 0.34, 0.22]
    limb(ctx, thigh, th_r, "primary", "thigh")
    mid = hip.lerp(knee, 0.4)
    ctx.sphere(tuple(mid + V(0.14, 0.1, 0.05)), 0.33, mat="scale2", name="thigh_muscle")
    ctx.sphere(tuple(mid + V(0.08, 0.32, -0.12)), 0.26, mat="primary", name="thigh_rear_muscle")
    ctx.sphere(tuple(mid + V(0.06, -0.12, -0.1)), 0.2, mat="primary", name="thigh_front_muscle")
    ctx.sphere(tuple(hip + V(0.22, 0.0, -0.02)), 0.3, mat="scale3", name="hip_ball")
    ctx.sphere(tuple(knee + V(0, 0.1, 0)), 0.2, mat="scale3", name="knee")
    ctx.sphere(tuple(knee + V(0.12, -0.02, 0.02)), 0.1, mat="bone", name="kneecap")

    shin = [knee, knee.lerp(hock, 0.5) + V(0.04, -0.05, 0.1), hock]
    sh_r = [0.22, 0.2, 0.15]
    limb(ctx, shin, sh_r, "primary", "shin")
    ctx.sphere(tuple(knee.lerp(hock, 0.3) + V(0.08, 0.02, 0.04)), 0.2, mat="scale2", name="calf")
    ctx.sphere(tuple(hock), 0.19, mat="scale3", name="hock")

    foot = [hock, hock.lerp(ankle, 0.5) + V(0, -0.02, 0.02), ankle]
    ft_r = [0.14, 0.12, 0.115]
    limb(ctx, foot, ft_r, "primary", "foot")
    ctx.sphere(tuple(ankle + V(0, -0.02, -0.02)), 0.14, mat="scale3", name="ankle")
    ctx.sphere(tuple(ankle + V(0, 0.0, -0.04)), 0.13, mat="secondary", name="foot_pad")

    # ---- 2. toes (4), claws, pads, knuckles
    xs = (-0.27, -0.09, 0.09, 0.27)
    for i, dx in enumerate(xs):
        outer = abs(dx) > 0.2
        base = ankle + V(dx * 0.45, -0.05, -0.04)
        kn = V(0.95 + dx * 0.85, 0.57 + (0.04 if outer else 0), 0.1)
        tip = V(0.95 + dx * 1.15, 0.43 + (0.05 if outer else 0), 0.085)
        limb(ctx, [base, kn, tip], [0.1, 0.09, 0.07], "primary", "toe", samples=2)
        ctx.sphere(tuple(kn + V(0, 0, 0.01)), 0.09, mat="scale3", name="knuckle")
        ctx.sphere(tuple(tip + V(0, 0.0, -0.01)), 0.065, mat="secondary", name="toe_pad")
        d = (tip - kn).normalized()
        claw(ctx, tuple(tip + d * 0.03), tuple(d + V(0, 0, -0.05)), 0.2, 0.052, name="toe_claw")
        # toe scales
        for k in range(2):
            p = kn.lerp(tip, 0.25 + 0.4 * k) + V(0, 0, 0.055)
            scale(ctx, tuple(p), (0, 0, 1), tuple(d), 0.1, mat=MATS[(i + k) % 3], lift=0.45, name="toe_scale")
        p = base.lerp(kn, 0.5) + V(0, 0, 0.07)
        scale(ctx, tuple(p), (0, 0, 1), tuple(d), 0.11, mat=MATS[(i + 2) % 3], lift=0.45, name="toe_scale")

    # spur claw at the hock (+Y, curling down) and spike crest
    claw(ctx, tuple(hock + V(0, 0.1, 0.0)), (0, 0.9, -0.35), 0.4, 0.07, name="spur_claw")
    ctx.sphere(tuple(hock + V(0, 0.12, 0.0)), 0.09, mat="bone", name="spur_base")
    for k, (d, ln) in enumerate((((0.9, 0.3, 0.3), 0.3), ((0.6, 0.7, 0.45), 0.26), ((0.8, -0.2, 0.5), 0.24))):
        spike(ctx, tuple(hock + V(*d).normalized() * 0.15), d, ln, 0.06, back=(0, 1, 0.3), name="hock_spike")
    for k, (d, ln) in enumerate((((0.8, -0.3, 0.25), 0.3), ((0.7, -0.2, 0.7), 0.26), ((0.9, 0.2, 0.2), 0.2),
                                ((0.3, -0.8, 0.4), 0.2))):
        spike(ctx, tuple(knee + V(0, 0.1, 0) + V(*d).normalized() * 0.17), d, ln, 0.065, back=(0, 0.3, 1), name="knee_spike")

    # ridge spikes on thigh and shin (outer-top edge), small
    for i in range(4):
        f = 0.2 + 0.2 * i
        p, tg = at(thigh, f)
        r = th_r[0] + (th_r[-1] - th_r[0]) * f
        n = V(0.3, 0.0, 1.0).normalized()
        spike(ctx, tuple(p + n * r * 0.95), tuple(n), 0.2 - 0.02 * i, 0.05, back=tuple(tg), name="thigh_spike")
    for i in range(4):
        f = 0.2 + 0.2 * i
        p, tg = at(shin, f)
        n = V(0.2, 1.0, 0.1).normalized()
        spike(ctx, tuple(p + n * 0.16 * (1 - 0.3 * f)), tuple(n), 0.17 - 0.02 * i, 0.04, back=tuple(-tg),
              name="shin_spike")

    # ---- 3. scales
    # thigh: large 0.2 m on the outer/top/back
    leg_scales(ctx, thigh, th_r, 8, 9, 0.2, 0.1, 0.92, (-70, 170), shrink=0.3)
    # thigh inner-front plates and haunch cap (strip along the front)
    leg_scales(ctx, shin, sh_r, 8, 8, 0.15, 0.12, 0.92, (-70, 170), shrink=0.25, k0=1)
    leg_scales(ctx, foot, ft_r, 5, 7, 0.1, 0.12, 0.9, (-40, 160), shrink=0.15, k0=2)
    # cream belly plates on the rear of the shin / foot (calf side)
    for i in range(5):
        f = 0.15 + 0.16 * i
        p, tg = at(shin, f)
        n = V(0, 1, 0.1).normalized()
        r = sh_r[0] + (sh_r[-1] - sh_r[0]) * f
        scale(ctx, tuple(p + n * r * 0.9 + V(0.04, 0, 0)), tuple(n), tuple(tg), 0.12, mat="secondary",
              lift=0.35, name="shin_plate")
    for i in range(3):
        p, tg = at(foot, 0.25 + 0.3 * i)
        scale(ctx, tuple(p + V(0, 0, -0.08)), (0, 0, -1), tuple(tg), 0.1, mat="secondary", lift=0.3,
              name="foot_plate")
    # overlay scales on the muscle masses (second, smaller layer)
    for cen, r, n_, sz, k0 in ((mid + V(0.14, 0.1, 0.05), 0.33, 26, 0.16, 0), (knee.lerp(hock, 0.3) + V(0.08, 0.02, 0.04), 0.2, 14, 0.12, 1),
                               (mid + V(0.08, 0.32, -0.12), 0.26, 18, 0.14, 2)):
        for k in range(n_):
            az = 2 * math.pi * k * 0.618
            el = math.asin(-0.3 + 1.1 * ((k * 5) % n_) / n_)
            d = V(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))
            if d.x < 0.1:
                d.x = -d.x * 0.5 + 0.2
                d.normalize()
            scale(ctx, tuple(cen + d * r * 0.96), tuple(d), (0, 0.4, -1), sz * rng.uniform(0.9, 1.1),
                  mat=MATS[(k + k0) % 3], lift=0.45, name="muscle_scale")
    # claw collars and heel pads
    for i, dx in enumerate(xs):
        tip = V(0.95 + dx * 1.15, 0.43 + (0.05 if abs(dx) > 0.2 else 0), 0.085)
        ctx.sphere(tuple(tip + V(0, -0.05, 0.03)), 0.06, mat="bone", name="claw_root")
        for sx in (-1, 1):
            p = tip + V(sx * 0.06, 0.15, 0.035)
            scale(ctx, tuple(p), (sx * 0.7, 0, 0.7), (0, -1, 0), 0.08, mat=MATS[(i + sx) % 3], lift=0.4,
                  name="toe_side_scale")
    # cream plates along the inner/rear thigh, ankle spikes
    for i in range(7):
        f = 0.12 + 0.12 * i
        p, tg = at(thigh, f)
        r = th_r[0] + (th_r[-1] - th_r[0]) * f
        n = V(-0.2, 0.55, -0.7).normalized()
        scale(ctx, tuple(p + n * r * 0.9 + V(0.05, 0, 0)), tuple(n), tuple(tg), 0.2 - 0.04 * f, mat="secondary",
              lift=0.3, name="thigh_plate")
    for i in range(3):
        d = (V(0.9, 0.4, 0.5), V(0.7, 0.8, 0.3), V(0.9, 0.0, 0.7))[i]
        spike(ctx, tuple(ankle + d.normalized() * 0.12 + V(0, 0.05, 0.03)), tuple(d), 0.16, 0.035, back=(0, 1, 0.3),
              name="ankle_spike")
    for i in range(6):
        f = 0.15 + 0.14 * i
        p, tg = at(foot, f)
        r = ft_r[0] + (ft_r[-1] - ft_r[0]) * f
        n = V(-0.3, 0.2, 0.9).normalized()
        scale(ctx, tuple(p + n * r * 0.92), tuple(n), tuple(tg), 0.1, mat=MATS[i % 3], lift=0.45, name="foot_scale")
    for i in range(6):
        f = 0.1 + 0.15 * i
        p, tg = at(shin, f)
        r = sh_r[0] + (sh_r[-1] - sh_r[0]) * f
        n = V(-0.6, 0.2, 0.2).normalized()
        scale(ctx, tuple(p + n * r * 0.9), tuple(n), tuple(tg), 0.13, mat=MATS[i % 3], lift=0.45, name="shin_inner")
    print("remaining", ctx.remaining)
