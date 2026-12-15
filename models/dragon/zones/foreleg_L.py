"""Zone: foreleg_L - dragon left foreleg: shoulder -> elbow -> wrist -> 4-toed clawed foot."""
import math
from mathutils import Vector
from shared import scale, spike, claw

CIRC = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
OUT = Vector((1, 0, 0))
MATS = ["primary", "scale2", "scale3"]


def V(*p):
    return Vector(p)


def lerp_path(a, b, n):
    return [a.lerp(b, i / n) for i in range(n + 1)]


def limb_basis(a, b):
    d = (b - a).normalized()
    o = (OUT - d * OUT.dot(d)).normalized()
    f = d.cross(o).normalized()
    return d, o, f


def tube(ctx, pts, radii, mat="primary", name="limb", squash=1.0):
    return ctx.loft([tuple(p) for p in pts], CIRC, [(r, r * squash) for r in radii], mat=mat,
                    up=(1, 0, 0), samples=4, name=name)


def scale_rows(ctx, a, b, ra, rb, rows, per, size, t0=0.08, t1=0.95, arc=125, tag="scale"):
    """Overlapping scales around the limb a->b; bigger on the outside (+x)."""
    d, o, f = limb_basis(a, b)
    rng = ctx.rng
    for i in range(rows):
        t = t0 + (t1 - t0) * (i + 0.5) / rows
        c = a.lerp(b, t)
        r = ra + (rb - ra) * t
        off = 0.5 if i % 2 else 0.0
        for j in range(per):
            th = math.radians(-arc + 2 * arc * (j + off + 0.5) / per + rng.uniform(-5, 5))
            n = o * math.cos(th) + f * math.sin(th)
            k = 0.72 + 0.4 * max(math.cos(th), 0)
            ctx.count  # noqa
            scale(ctx, tuple(c + n * r * 0.97), tuple(n), tuple(d), size * k * rng.uniform(0.9, 1.1),
                  mat=MATS[(i + j) % 3], lift=0.4, name=tag)


def build(ctx):
    sh = V(*ctx.anchor("shoulder_L"))
    el = V(0.85, -0.75, 0.95)
    wr = V(0.82, -1.15, 0.35)
    rng = ctx.rng

    # ---- 1. primary forms
    ctx.sphere(tuple(sh), 0.30, mat="primary", name="shoulder_ball")
    ctx.sphere(tuple(sh + V(0.12, -0.05, -0.1)), 0.27, mat="scale2", name="deltoid")
    # upper arm, muscular: thick at the top, bulged mid
    ua_mid = sh.lerp(el, 0.5) + V(0.05, -0.04, 0)
    tube(ctx, [sh, ua_mid, el], [0.29, 0.27, 0.2], name="upper_arm")
    # biceps / triceps masses
    ctx.sphere(tuple(sh.lerp(el, 0.42) + V(0.1, -0.12, 0)), 0.2, mat="scale2", name="biceps")
    ctx.sphere(tuple(sh.lerp(el, 0.45) + V(0.0, 0.14, 0)), 0.18, mat="primary", name="triceps")
    # elbow
    ctx.sphere(tuple(el), 0.2, mat="primary", name="elbow")
    # forearm: swells below the elbow, narrows to the wrist
    fa_mid = el.lerp(wr, 0.35) + V(0.03, 0.0, 0)
    tube(ctx, [el, fa_mid, wr], [0.2, 0.19, 0.125], name="forearm")
    ctx.sphere(tuple(el.lerp(wr, 0.3) + V(0.1, -0.05, 0)), 0.15, mat="scale2", name="forearm_muscle")
    ctx.sphere(tuple(wr), 0.14, mat="primary", name="wrist")

    # ---- foot
    heel = V(0.82, -1.08, 0.13)
    knuckle_y = -1.47
    ctx.sphere(tuple(heel), 0.15, mat="primary", name="heel")
    ctx.loft([tuple(wr), (0.82, -1.28, 0.2), (0.82, -1.45, 0.12)], CIRC,
             [(0.14, 0.12), (0.22, 0.12), (0.34, 0.1)], mat="primary", up=(1, 0, 0), samples=3, name="palm")
    # cream sole under the palm
    ctx.sphere((0.82, -1.3, 0.05), 0.2, mat="secondary", name="palm_pad")
    xs = [0.52, 0.72, 0.92, 1.12]
    tips = []
    for i, x in enumerate(xs):
        spread = (x - 0.82) * 0.5
        k = V(x, knuckle_y, 0.1)
        mid = V(x + spread * 0.5, -1.62, 0.1)
        tip = V(x + spread, -1.76, 0.075)
        tips.append(tip)
        ctx.loft([tuple(k), tuple(mid), tuple(tip)], CIRC, [(0.085, 0.075), (0.078, 0.07), (0.07, 0.065)],
                 mat="primary" if i % 2 else "scale2", up=(1, 0, 0), samples=3, name="toe")
        ctx.sphere(tuple(k), 0.092, mat="scale3", name="knuckle")
        # toe pad
        ctx.sphere(tuple(mid + V(0, -0.0, -0.045)), 0.058, mat="secondary", name="toe_pad")
        ctx.sphere(tuple(tip + V(0, 0, -0.025)), 0.045, mat="secondary", name="toe_tip_pad")
        # claw
        d = (tip - mid).normalized()
        claw(ctx, tuple(tip), tuple(d + V(0, 0, 0.05)), 0.19, 0.055, down=(0, 0, -1), name="claw")
        ctx.torus(tuple(tip), 0.066, 0.016, mat="bone", dir=tuple(d), minor=6, name="claw_sheath")
        # scales on the toe and knuckle
        for t in (0.3, 0.7):
            p = k.lerp(tip, t) + V(0, 0, 0.065)
            scale(ctx, tuple(p), (0, 0, 1), (d.x, d.y, 0), 0.1, mat=MATS[(i + int(t * 3)) % 3], lift=0.4,
                  name="toe_scale")
    # dew claw at the back of the wrist
    dp = V(0.7, -1.0, 0.3)
    ctx.sphere(tuple(dp), 0.07, mat="secondary", name="dew_base")
    claw(ctx, tuple(dp), (-0.2, 0.7, -0.35), 0.17, 0.045, down=(0, 0, -1), name="dew_claw")

    # ---- 2. secondary: scales along leg, bands, spikes
    scale_rows(ctx, sh + V(0, 0, -0.1), el, 0.28, 0.2, 5, 7, 0.26, tag="arm_scale")
    scale_rows(ctx, el, wr, 0.19, 0.125, 5, 6, 0.22, tag="forearm_scale", t0=0.12)
    # scale shield on the top of the shoulder
    for i in range(7):
        a = math.radians(-60 + i * 25)
        n = V(math.sin(a) * 0.5 + 0.5, 0, 0.8).normalized()
        scale(ctx, tuple(sh + n * 0.3), tuple(n), (0.2, 0.5, -0.8), 0.22, mat=MATS[i % 3], name="shoulder_scale")
    # wrist armour band (bone) and plates
    ctx.torus(tuple(wr + V(0, 0, 0.02)), 0.14, 0.03, mat="bone", dir=tuple((wr - el).normalized()), minor=6,
              name="wrist_band")
    ctx.torus(tuple(wr.lerp(el, 0.5)), 0.185, 0.025, mat="dark", dir=tuple((wr - el).normalized()), minor=6,
              name="forearm_band")
    # foot top scales (broad plates)
    for r in range(3):
        for c in range(4):
            x = 0.58 + c * 0.2 + (0.1 if r % 2 else 0)
            y = -1.2 - r * 0.1
            scale(ctx, (x if x < 1.2 else 1.15, y, 0.2 - r * 0.03), (0, 0.2, 1), (0, -1, -0.2), 0.16,
                  mat=MATS[(r + c) % 3], name="foot_scale")
    # elbow spikes: one big back-pointing, a few smaller around it
    spike(ctx, tuple(el + V(0.05, 0.14, 0.02)), (0.3, 1, 0.1), 0.4, 0.075, mat="bone", bend=0.3,
          back=(0, 0, -1), name="elbow_spike")
    spike(ctx, tuple(el + V(0.17, 0.08, 0.1)), (0.9, 0.5, 0.3), 0.25, 0.05, mat="bone", bend=0.3,
          back=(0, 1, 0), name="elbow_spike")
    spike(ctx, tuple(el + V(0.14, 0.12, -0.1)), (0.8, 0.7, -0.2), 0.22, 0.045, mat="bone", bend=0.3,
          back=(0, 1, 0), name="elbow_spike")
    spike(ctx, tuple(el + V(0.08, 0.13, 0.15)), (0.2, 0.7, 0.8), 0.2, 0.04, mat="bone", bend=0.3,
          back=(0, 1, 0), name="elbow_spike")
    # forearm spurs along the outer edge
    for i in range(3):
        p = el.lerp(wr, 0.25 + i * 0.22) + V(0.19 - i * 0.03, 0.02, 0)
        spike(ctx, tuple(p), (1, 0.3, -0.2), 0.14 - i * 0.02, 0.035, mat="bone", bend=0.3, back=(0, 1, 0),
              name="forearm_spur")

    # ---- 3. fill remaining with extra scales on the back/outer side of the leg
    n_left = ctx.remaining
    extra = max(0, n_left - 4)
    cnt = 0
    while cnt < extra:
        seg = cnt % 3
        if seg == 0:
            a, b, ra, rb = sh, el, 0.27, 0.2
        elif seg == 1:
            a, b, ra, rb = el, wr, 0.19, 0.125
        else:
            a, b, ra, rb = wr, V(0.82, -1.3, 0.12), 0.13, 0.1
        d, o, f = limb_basis(a, b)
        t = rng.uniform(0.1, 0.95)
        th = math.radians(rng.uniform(-110, 110))
        n = o * math.cos(th) + f * math.sin(th)
        p = a.lerp(b, t) + n * (ra + (rb - ra) * t)
        scale(ctx, tuple(p), tuple(n), tuple(d), rng.uniform(0.1, 0.16), mat=MATS[cnt % 3], name="extra_scale")
        cnt += 1
