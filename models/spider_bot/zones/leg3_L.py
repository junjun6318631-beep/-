from hmlib import detail as D
import math


def _sub(a, b): return tuple(x - y for x, y in zip(a, b))
def _add(a, b): return tuple(x + y for x, y in zip(a, b))
def _mul(a, s): return tuple(x * s for x in a)
def _len(a): return math.sqrt(sum(x * x for x in a))
def _norm(a):
    l = _len(a)
    return tuple(x / l for x in a)
def _lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def build(ctx):
    H = ctx.anchor("hip3_L")
    K = ctx.anchor("knee3_L")
    F = ctx.anchor("foot3_L")
    rng = ctx.rng

    fd = _norm(_sub(K, H))      # femur direction
    sd = _norm(_sub(F, K))      # shin direction
    flen = _len(_sub(K, H))
    slen = _len(_sub(K, F))
    # side vectors for the femur: lateral (hinge axis) and "up-out" normal
    ax = _norm(_cross(fd, sd))          # hinge axis (perpendicular to leg plane)
    fn = _norm(_cross(ax, fd))          # in-plane normal of femur

    # ---------- 1. primary ----------
    # hip ball + collar
    ctx.sphere(H, 0.075, mat="metal", name="hip_ball")
    ctx.tube(_lerp(H, K, 0.06), 0.065, 0.04, 0.09, mat="dark", dir=fd, name="hip_collar")
    D.bolt_ring(ctx, _lerp(H, K, 0.1), fd, 0.062, 6)
    # femur bone frame (bone coloured) with twin rails
    ctx.between(_lerp(H, K, 0.08), K, 0.034, mat="secondary", name="femur_bone")
    for s in (1, -1):
        off = _mul(ax, 0.045 * s)
        ctx.between(_add(_lerp(H, K, 0.12), off), _add(_lerp(H, K, 0.97), off), 0.012,
                    mat="dark", name="femur_rail")
    # shin
    ctx.between(_lerp(K, F, 0.04), _lerp(K, F, 0.9), 0.022, r2=0.014, mat="secondary", name="shin_bone")
    ctx.between(_lerp(K, F, 0.04), _lerp(K, F, 0.9), 0.012, mat="dark", name="shin_core")

    # ---------- 2. femur armour ----------
    n_pl = 4
    for i in range(n_pl):
        t0 = 0.14 + i * 0.205
        t1 = t0 + 0.185
        c = _lerp(H, K, (t0 + t1) / 2)
        L = flen * (t1 - t0)
        fr = ctx.frame(c, dir=fd)
        wid = 0.115 - 0.012 * i
        for s in (1, -1):
            pc = _add(c, _add(_mul(ax, 0.05 * s), _mul(fn, 0.02)))
            pl = ctx.box(pc, (0.03, wid, L), mat="primary", taper=(0.7, 0.9), orient=fr,
                         spin=0, name="femur_plate")
            # chamfer wedge tip at end of each plate
            tip = _add(_lerp(H, K, t1), _add(_mul(ax, 0.05 * s), _mul(fn, 0.02)))
            ctx.cyl(tip, wid * 0.42, 0.04, r2=0.004, mat="primary", dir=fd, verts=4,
                    name="plate_tip")
        # cap plate on outer face (up-out), rust accent stripe
        cp = _add(c, _mul(fn, 0.052))
        ctx.box(cp, (0.07, 0.012, L * 0.8), mat="accent", orient=fr, taper=(0.6, 1.0),
                name="femur_cap")
        # joint rings between plates
        ctx.tube(_lerp(H, K, t1 + 0.01), 0.048, 0.034, 0.012, mat="metal", dir=fd, name="femur_ring")
    # bolts on plates
    for i in range(n_pl):
        t = 0.14 + i * 0.205 + 0.09
        for s in (1, -1):
            for dt in (-0.05, 0.05):
                p = _add(_lerp(H, K, t + dt), _add(_mul(ax, 0.067 * s), _mul(fn, 0.02)))
                ctx.cyl(p, 0.008, 0.01, mat="metal", dir=ax, verts=6)

    # pistons (femur): two, offset on the in-plane normal side
    for j, (a_t, b_t, off, r) in enumerate(((0.12, 0.82, -0.075, 0.017), (0.2, 0.9, 0.0, 0.012))):
        o = _add(_mul(fn, off), _mul(ax, 0.075 if j == 0 else -0.075))
        D.piston(ctx, _add(_lerp(H, K, a_t), o), _add(_lerp(H, K, b_t), o), r)
    # tendon cable bundles
    for s in (1, -1):
        o = _add(_mul(ax, 0.058 * s), _mul(fn, -0.045))
        pts = [_add(_lerp(H, K, t), _add(o, _mul(fn, -0.012 * math.sin(t * 9)))) for t in (0.1, 0.35, 0.6, 0.85, 0.97)]
        D.cable_bundle(ctx, pts, n=3, r=0.006)
    # rust/bone ribs on underside
    D.ribs(ctx, _add(_lerp(H, K, 0.2), _mul(fn, -0.05)), _add(_lerp(H, K, 0.9), _mul(fn, -0.05)),
           6, (0.07, 0.02, 0.015), "secondary")

    # ---------- knee ----------
    ctx.sphere(K, 0.085, mat="dark", name="knee_ball")
    ctx.cyl(K, 0.075, 0.16, mat="metal", dir=ax, verts=10, name="knee_hinge")
    for s in (1, -1):
        ctx.cyl(_add(K, _mul(ax, 0.09 * s)), 0.05, 0.02, mat="primary", dir=ax, verts=8, name="knee_cap")
        ctx.cyl(_add(K, _mul(ax, 0.102 * s)), 0.02, 0.012, mat="metal", dir=ax, verts=6)
        D.bolt_ring(ctx, _add(K, _mul(ax, 0.1 * s)), ax, 0.04, 5)
    up_out = _norm(_add(_norm(_sub(fn, sd)), (0, 0, 0.6)))
    ctx.cyl(_add(K, _mul(up_out, 0.08)), 0.045, 0.2, r2=0.003, mat="primary", dir=up_out, verts=5,
            name="knee_spike")
    ctx.cyl(_add(K, _mul(up_out, 0.075)), 0.05, 0.03, mat="metal", dir=up_out, verts=6)
    for dv in (_mul(ax, 1), _mul(ax, -1)):
        sp = _norm(_add(up_out, _mul(dv, 1.2)))
        ctx.cyl(_add(K, _mul(sp, 0.06)), 0.018, 0.1 + rng.random() * 0.03, r2=0.002,
                mat="secondary", dir=sp, verts=4, name="knee_thorn")
    # red light
    lp = _add(K, _mul(fn, 0.075))
    ctx.sphere(lp, 0.018, mat="glow", name="knee_light")
    ctx.tube(lp, 0.026, 0.017, 0.012, mat="dark", dir=fn)
    # knee armour wedge over femur end and shin start
    fr = ctx.frame(_add(K, _mul(fn, 0.045)), dir=fn)
    ctx.box(_add(_lerp(H, K, 0.95), _mul(fn, 0.055)), (0.06, 0.07, 0.07), mat="primary",
            taper=(0.5, 0.6), orient=ctx.frame(_lerp(H, K, 0.95), dir=fd), name="knee_guard")

    # ---------- 3. shin ----------
    sfr = None
    segs = 6
    for i in range(segs):
        t = 0.08 + i * 0.14
        c = _lerp(K, F, t)
        R = 0.034 - 0.003 * i
        ctx.tube(c, R, 0.015, 0.03, mat="metal", dir=sd, name="shin_ring")
        ctx.cyl(_lerp(K, F, t + 0.06), R * 0.9, flen * 0.0 + slen * 0.08, r2=R * 0.55,
                mat="primary", dir=sd, verts=4 if i % 2 else 6, name="shin_sheath")
        fr = ctx.frame(_lerp(K, F, t + 0.07), dir=sd)
        ctx.box(_add(_lerp(K, F, t + 0.07), _mul(fn, R * 0.95)), (0.022, 0.006, slen * 0.07),
                mat="accent", orient=fr, taper=(0.7, 0.9))
        if i < 4:
            ctx.cyl(_add(c, _mul(ax, R + 0.004)), 0.007, 0.008, mat="metal", dir=ax, verts=6)
            ctx.cyl(_add(c, _mul(ax, -R - 0.004)), 0.007, 0.008, mat="metal", dir=ax, verts=6)
    # shin piston (small)
    po = _add(_mul(ax, 0.05), _mul(fn, 0.0))
    D.piston(ctx, _add(_lerp(K, F, 0.1), po), _add(_lerp(K, F, 0.55), po), 0.009)
    D.cable_bundle(ctx, [_add(_lerp(K, F, t), _mul(ax, -0.045)) for t in (0.08, 0.3, 0.5, 0.65)], n=2, r=0.005)
    # shin tendon
    ctx.between(_add(_lerp(K, F, 0.1), _mul(fn, -0.03)), _add(_lerp(K, F, 0.75), _mul(fn, -0.03)), 0.004, mat="dark")

    # foot: ankle, blade spike, toe hooks
    A = _lerp(K, F, 0.88)
    ctx.sphere(A, 0.03, mat="dark", name="ankle")
    ctx.tube(A, 0.034, 0.02, 0.025, mat="metal", dir=sd)
    ctx.cyl(_lerp(A, F, 0.5), 0.022, _len(_sub(F, A)) * 1.0, r2=0.002, mat="primary", dir=sd,
            verts=4, name="foot_blade")
    ctx.cyl(_lerp(A, F, 0.3), 0.012, _len(_sub(F, A)) * 0.9, r2=0.002, mat="secondary", dir=sd,
            verts=4, name="foot_bone")
    for k, ang in enumerate((0, 120, 240)):
        a = math.radians(ang + 30)
        d = _norm(_add(_mul(sd, 0.5), _add(_mul(ax, math.cos(a)), _mul(fn, math.sin(a)))))
        base = _lerp(A, F, 0.55)
        ctx.cyl(_add(base, _mul(d, 0.04)), 0.01, 0.1, r2=0.002, mat="primary", dir=d, verts=4,
                name="toe_hook")
    ctx.sphere(F, 0.006, mat="metal", name="foot_tip")

    # ---------- fill remaining with bolts / rivets / vents ----------
    D.rivet_line(ctx, _add(_lerp(H, K, 0.15), _mul(fn, 0.06)), _add(_lerp(H, K, 0.9), _mul(fn, 0.06)), 8,
                 normal=fn)

    # extra: femur hex nuts at hinge-side, shin clamp lugs
    for t in (0.3, 0.55, 0.8):
        D.bolt_ring(ctx, _lerp(H, K, t), fd, 0.05, 4)
    for t in (0.2, 0.45, 0.7):
        c = _lerp(K, F, t)
        ctx.box(_add(c, _mul(fn, 0.03)), (0.016, 0.016, 0.03), mat="dark",
                orient=ctx.frame(c, dir=sd))
