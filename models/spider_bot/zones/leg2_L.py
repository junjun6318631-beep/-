"""Zone: leg2_L - horror spider mech, left second leg."""
from hmlib import detail as D


def _norm(v):
    l = sum(c * c for c in v) ** 0.5
    return tuple(c / l for c in v)


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _add(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def build(ctx):
    hip = ctx.anchor("hip2_L")
    knee = ctx.anchor("knee2_L")
    foot = ctx.anchor("foot2_L")
    rng = ctx.rng

    fd = _norm(_sub(knee, hip))      # femur direction
    sd = _norm(_sub(foot, knee))     # shin direction
    # side axis: perpendicular to the leg plane (hinge axis)
    ax = _norm(_cross(fd, sd))
    # in-plane perpendicular to the femur (outward/upward bulge)
    pf = _norm(_cross(ax, fd))
    ps = _norm(_cross(ax, sd))

    # ---------- hip joint ----------
    ctx.sphere(hip, 0.066, mat="metal", name="hip_ball")
    ctx.tube(_lerp(hip, knee, 0.06), 0.075, 0.05, 0.07, mat="dark", dir=fd, name="hip_collar")
    D.bolt_ring(ctx, _lerp(hip, knee, 0.095), fd, 0.07, 6)
    ctx.cyl(_lerp(hip, knee, 0.12), 0.06, 0.05, mat="secondary", r2=0.045, dir=fd, name="hip_sleeve")

    # ---------- femur: bone frame ----------
    for s in (1, -1):
        a = _add(_lerp(hip, knee, 0.12), ax, 0.028 * s)
        b = _add(_lerp(hip, knee, 0.94), ax, 0.028 * s)
        ctx.between(a, b, 0.012, mat="secondary", r2=0.011)
    ctx.between(_lerp(hip, knee, 0.1), _lerp(hip, knee, 0.95), 0.026, mat="dark", name="femur_core")
    for t in (0.3, 0.55, 0.8):
        D.bolt_ring(ctx, _lerp(hip, knee, t), fd, 0.036, 4)

    # ---------- femur: armour plates ----------
    plates = [(0.12, 0.34, 0.082), (0.36, 0.62, 0.075), (0.64, 0.9, 0.066)]
    for i, (t0, t1, w) in enumerate(plates):
        c = _lerp(hip, knee, (t0 + t1) / 2)
        L = (t1 - t0) * 0.9 * ((sum(x * x for x in _sub(knee, hip))) ** 0.5)
        f = ctx.frame(_add(c, pf, 0.03), dir=fd, w=w, h=w * 0.8)
        top = ctx.box(f.center, (w, w * 0.8, L), orient=f, mat="primary", taper=(0.55, 0.7),
                      name="femur_plate")
        # chamfered cap blade on the ridge
        ctx.prism(_add(c, pf, 0.075 + 0.0), [(-0.03, -L * 0.5), (0.03, -L * 0.5), (0.012, L * 0.5), (-0.012, L * 0.5)],
                  0.012, mat="secondary", orient=f, name="ridge") if False else None
        # underside plate
        f2 = ctx.frame(_add(c, pf, -0.035), dir=fd, w=w * 0.8, h=w * 0.5)
        ctx.box(f2.center, (w * 0.8, w * 0.5, L * 0.85), orient=f2, mat="primary", taper=(0.6, 0.6), name="femur_under")
        # rust scar strip
        f3 = ctx.frame(_add(c, ax, 0.05), dir=fd, w=0.03, h=0.03)
        ctx.box(f3.center, (0.012, 0.05, L * 0.6), orient=f3, mat="accent", name="rust")
        f4 = ctx.frame(_add(c, ax, -0.05), dir=fd, w=0.03, h=0.03)
        ctx.box(f4.center, (0.012, 0.05, L * 0.6), orient=f4, mat="accent", name="rust")
        # side rivets
        D.rivet_line(ctx, _add(_lerp(hip, knee, t0 + 0.02), pf, 0.062), _add(_lerp(hip, knee, t1 - 0.02), pf, 0.062), 4, normal=pf)
        # separator ring between plates
        ctx.tube(_lerp(hip, knee, t1 + 0.012), 0.05, 0.03, 0.02, mat="dark", dir=fd, name="femur_ring")

    # ---------- femur: pistons + cables ----------
    D.piston(ctx, _add(_lerp(hip, knee, 0.14), ax, 0.075), _add(_lerp(hip, knee, 0.72), ax, 0.06), 0.017)
    D.piston(ctx, _add(_lerp(hip, knee, 0.2), ax, -0.07), _add(_lerp(hip, knee, 0.8), ax, -0.055), 0.013)
    D.cable_bundle(ctx, [_add(_lerp(hip, knee, 0.12), pf, -0.06),
                         _add(_lerp(hip, knee, 0.5), pf, -0.09),
                         _add(_lerp(hip, knee, 0.93), pf, -0.06)], n=3, r=0.007)

    # ---------- knee ----------
    ctx.cyl(knee, 0.085, 0.16, mat="dark", dir=ax, name="knee_barrel")
    for s in (1, -1):
        p = _add(knee, ax, 0.085 * s)
        ctx.cyl(p, 0.07, 0.025, mat="metal", r2=0.06, dir=_add((0, 0, 0), ax, s), name="knee_cap")
        D.bolt_ring(ctx, _add(knee, ax, 0.1 * s), ax, 0.052, 6)
        ctx.cyl(_add(knee, ax, 0.105 * s), 0.02, 0.012, mat="metal", dir=ax, name="knee_nut")
    ctx.torus(knee, 0.092, 0.012, mat="secondary", dir=ax, name="knee_ring")
    # knee armour guard
    kf = ctx.frame(_add(knee, pf, 0.085), dir=pf, w=0.12, h=0.12)
    ctx.box(kf.center, (0.1, 0.13, 0.04), orient=kf, mat="primary", taper=(0.6, 0.8), name="knee_guard")
    # spike pointing up/out
    sp = _norm(_add(_add((0, 0, 1), (1, 0, 0), 0.5), ax, 0.0))
    ctx.cyl(_add(knee, sp, 0.14), 0.04, 0.24, mat="primary", r2=0.002, dir=sp, name="knee_spike")
    ctx.cyl(_add(knee, sp, 0.03), 0.055, 0.05, mat="metal", r2=0.04, dir=sp, name="spike_base")
    ctx.tube(_add(knee, sp, 0.08), 0.045, 0.036, 0.015, mat="dark", dir=sp, name="spike_ring")
    # small red light
    ctx.sphere(_add(knee, ax, 0.112), 0.016, mat="glow", name="knee_light")
    ctx.sphere(_add(knee, ax, -0.112), 0.012, mat="glow", name="knee_light")
    ctx.cyl(_add(knee, ax, 0.105), 0.025, 0.01, mat="dark", dir=ax, name="light_housing")
    # secondary small spikes
    for k in range(2):
        d = _norm(_add(_add(pf, sd, -0.3), ax, 0.5 * (1 if k else -1)))
        ctx.cyl(_add(knee, d, 0.1), 0.014, 0.07 + rng.uniform(0, 0.02), mat="secondary", r2=0.002, dir=d, name="knee_thorn")

    # ---------- shin ----------
    shin_len = sum(x * x for x in _sub(foot, knee)) ** 0.5
    ctx.between(_lerp(knee, foot, 0.05), _lerp(knee, foot, 0.94), 0.017, mat="dark", r2=0.009, name="shin_core")
    for s in (1, -1):
        a = _add(_lerp(knee, foot, 0.08), ax, 0.02 * s)
        b = _add(_lerp(knee, foot, 0.8), ax, 0.011 * s)
        ctx.between(a, b, 0.006, mat="secondary", r2=0.005)
    # segments: tapered armour sleeves
    segs = [(0.07, 0.27, 0.036), (0.3, 0.5, 0.03), (0.53, 0.7, 0.025), (0.73, 0.86, 0.02)]
    for t0, t1, w in segs:
        c = _lerp(knee, foot, (t0 + t1) / 2)
        L = (t1 - t0) * shin_len
        f = ctx.frame(c, dir=sd, w=w * 2, h=w * 2)
        ctx.box(f.center, (w * 2, w * 1.5, L), orient=f, mat="primary", taper=(0.7, 0.8), name="shin_plate")
        f2 = ctx.frame(_add(c, ps, 0.5 * w), dir=sd, w=w, h=w)
        ctx.box(f2.center, (w * 0.5, w * 0.8, L * 0.7), orient=f2, mat="secondary", taper=(0.5, 0.6), name="shin_rib")
        ctx.tube(_lerp(knee, foot, t1 + 0.012), w * 0.9, w * 0.45, 0.014, mat="metal", dir=sd, name="shin_ring")
        D.bolt_ring(ctx, _lerp(knee, foot, t0 + 0.01), sd, w * 0.9, 4)
    # shin piston + cables
    D.piston(ctx, _add(_lerp(knee, foot, 0.1), ax, 0.045), _add(_lerp(knee, foot, 0.5), ax, 0.035), 0.009)
    D.cable_bundle(ctx, [_add(_lerp(knee, foot, 0.1), ax, -0.04),
                         _add(_lerp(knee, foot, 0.5), ax, -0.03),
                         _add(_lerp(knee, foot, 0.78), ax, -0.018)], n=2, r=0.005)

    # ---------- foot ----------
    ankle = _lerp(knee, foot, 0.89)
    ctx.sphere(ankle, 0.022, mat="metal", name="ankle")
    ctx.lathe(_lerp(knee, foot, 0.945), [(0, 0.075), (0.016, 0.06), (0.012, 0.0), (0.0, -0.075)],
              dir=sd, mat="metal", name="foot_spike")
    ctx.cyl(_lerp(ankle, foot, 0.4), 0.02, 0.04, mat="primary", r2=0.012, dir=sd, name="foot_sheath")
    for k in range(3):
        ang = k * 2.094 + 0.4
        out = _add(_add((0, 0, 0), ax, 0.0), (1, 0, 0), 0.0)
        # toe hooks splay around the foot
        import math
        o = _add(_add((0, 0, 0), ax, math.cos(ang)), pf, math.sin(ang))
        o = _norm(o)
        base = _add(_lerp(ankle, foot, 0.5), o, 0.014)
        tip = _add(_add(base, o, 0.07), sd, 0.045)
        ctx.between(base, tip, 0.008, mat="secondary", r2=0.002, name="toe_hook")

    # ---------- fill detail up to budget ----------
    while ctx.remaining > 14:
        t = rng.uniform(0.15, 0.9)
        s = rng.choice((1, -1))
        p = _add(_lerp(hip, knee, t), ax, 0.05 * s)
        ctx.cyl(p, 0.006, 0.01, mat="metal", dir=ax, name="femur_bolt")
