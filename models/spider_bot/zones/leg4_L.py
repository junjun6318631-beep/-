"""Zone: leg4_L - left rear spider leg (femur up, knee spike, long thin shin, needle foot)."""
import math
from hmlib import detail as D


def _sub(a, b): return tuple(x - y for x, y in zip(a, b))
def _add(a, b): return tuple(x + y for x, y in zip(a, b))
def _mul(a, s): return tuple(x * s for x in a)
def _len(a): return math.sqrt(sum(x * x for x in a))
def _norm(a):
    l = _len(a)
    return tuple(x / l for x in a)
def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


def build(ctx):
    hip = ctx.anchor("hip4_L")
    knee = ctx.anchor("knee4_L")
    foot = ctx.anchor("foot4_L")
    rng = ctx.rng

    fa = _norm(_sub(knee, hip))             # femur axis
    sa = _norm(_sub(foot, knee))            # shin axis
    # side axis (hinge axis): perpendicular to both segments, roughly world X
    hinge = _norm(_cross(fa, sa))
    if hinge[0] < 0:
        hinge = _mul(hinge, -1)
    up_f = _norm(_cross(hinge, fa))         # femur "outer" direction
    if up_f[2] < 0:
        up_f = _mul(up_f, -1)
    out_s = _norm(_cross(hinge, sa))
    if out_s[1] < 0:
        out_s = _mul(out_s, -1)

    # ---------------- pass 1: primary forms ----------------
    # hip joint ball, collar
    ctx.sphere(hip, 0.078, mat="metal", name="hip_ball")
    ctx.tube(_add(hip, _mul(fa, 0.07)), 0.07, 0.045, 0.06, mat="dark", dir=fa, name="hip_collar")
    D.bolt_ring(ctx, _add(hip, _mul(fa, 0.1)), fa, 0.062, 6)
    # femur bone frame (bone coloured) + two rails
    ctx.between(_add(hip, _mul(fa, 0.08)), _add(knee, _mul(fa, -0.05)), 0.026, mat="secondary", name="femur_bone")
    for sgn in (1, -1):
        off = _mul(hinge, 0.04 * sgn)
        ctx.between(_add(_add(hip, _mul(fa, 0.15)), off), _add(_add(knee, _mul(fa, -0.1)), off),
                    0.012, mat="dark", name="femur_rail")
    # shin: bone core, tapering
    ctx.between(knee, _lerp(knee, foot, 0.93), 0.02, mat="secondary", r2=0.011, name="shin_bone")

    # ---------------- pass 2: armour, joints ----------------
    # femur armour: tapered chamfered segments on outer side
    L = _len(_sub(knee, hip))
    nseg = 5
    for i in range(nseg):
        t0 = 0.14 + i * 0.145
        t1 = t0 + 0.125
        c = _lerp(hip, knee, (t0 + t1) / 2)
        w = 0.105 - 0.008 * i
        c = _add(c, _mul(up_f, 0.03))
        ctx.box(c, (w, 0.05, L * (t1 - t0)), mat="primary", dir=fa, taper=(0.82, 0.8),
                name="femur_plate")
        # rust-scar inset on alternate plates
        if i % 2 == 0:
            ctx.box(_add(c, _mul(up_f, 0.027)), (w * 0.6, 0.02, L * 0.07), mat="accent",
                    dir=fa, taper=(0.7, 0.8), name="femur_scar")
        # side skirt plates
        for sgn in (1, -1):
            sc = _add(_add(_lerp(hip, knee, (t0 + t1) / 2), _mul(hinge, 0.05 * sgn)), _mul(up_f, 0.005))
            ctx.box(sc, (0.012, 0.05, L * (t1 - t0) * 0.85), mat="primary", dir=fa,
                    taper=(0.8, 0.9), name="femur_skirt")
    # underside long blade plate
    ctx.box(_add(_lerp(hip, knee, 0.55), _mul(up_f, -0.04)), (0.04, 0.012, L * 0.5), mat="dark",
            dir=fa, taper=(0.6, 1.0), name="femur_keel")
    # femur ribs on bone between plates
    D.ribs(ctx, _lerp(hip, knee, 0.2), _lerp(hip, knee, 0.88), 4, (0.05, 0.012, 0.012), mat="secondary") \
        if False else None

    # pistons (two, one long one short)
    off1 = _mul(hinge, 0.075)
    D.piston(ctx, _add(_lerp(hip, knee, 0.1), _add(off1, _mul(up_f, -0.03))),
             _add(_lerp(hip, knee, 0.8), _add(off1, _mul(up_f, 0.03))), 0.018)
    off2 = _mul(hinge, -0.075)
    D.piston(ctx, _add(_lerp(hip, knee, 0.2), _add(off2, _mul(up_f, -0.02))),
             _add(_lerp(hip, knee, 0.65), _add(off2, _mul(up_f, 0.04))), 0.014)
    # tendon cable bundles
    pts = [_add(_lerp(hip, knee, t), _add(_mul(up_f, -0.05 - 0.02 * math.sin(t * 6)), _mul(hinge, 0.02)))
           for t in (0.1, 0.3, 0.5, 0.7, 0.9)]
    D.cable_bundle(ctx, pts, n=3, r=0.006)
    pts2 = [_add(_lerp(knee, foot, t), _add(_mul(out_s, -0.04), _mul(hinge, -0.03)))
            for t in (0.0, 0.15, 0.3, 0.45, 0.6)]
    D.cable_bundle(ctx, pts2, n=2, r=0.005)

    # knee: hinge barrel, caps, spike, red light
    ctx.cyl(knee, 0.062, 0.2, mat="metal", dir=hinge, name="knee_barrel")
    for sgn in (1, -1):
        cp = _add(knee, _mul(hinge, 0.105 * sgn))
        ctx.cyl(cp, 0.05, 0.02, mat="dark", dir=hinge, name="knee_cap")
        D.bolt_ring(ctx, _add(cp, _mul(hinge, 0.01 * sgn)), _mul(hinge, sgn), 0.038, 5)
    ctx.tube(knee, 0.075, 0.06, 0.08, mat="primary", dir=hinge, name="knee_ring")
    # knee guard plate (chamfered wedge-like)
    ctx.box(_add(knee, _mul(up_f, 0.07)), (0.14, 0.06, 0.12), mat="primary",
            dir=_norm(_add(fa, _mul(up_f, 0.4))), taper=(0.5, 0.7), name="knee_guard")
    spike_dir = _norm(_add(_mul(up_f, 1.0), (0.35, 0.1, 0.55)))
    ctx.cyl(_add(knee, _mul(spike_dir, 0.15)), 0.04, 0.3, mat="primary", r2=0.002, dir=spike_dir,
            name="knee_spike")
    ctx.cyl(_add(knee, _mul(spike_dir, 0.02)), 0.05, 0.05, mat="dark", dir=spike_dir, name="spike_base")
    # small spurs
    for k in (-1, 1):
        sd = _norm(_add(spike_dir, _mul(hinge, 0.5 * k)))
        ctx.cyl(_add(knee, _mul(sd, 0.08)), 0.014, 0.12, mat="secondary", r2=0.002, dir=sd,
                name="knee_spur")
    # red light
    ctx.sphere(_add(_add(knee, _mul(hinge, 0.118)), _mul(up_f, 0.0)), 0.02, mat="glow", name="knee_light")
    ctx.sphere(_add(_add(knee, _mul(hinge, -0.118)), _mul(up_f, 0.0)), 0.014, mat="glow", name="knee_light2")
    # hip side of knee: femur end cuff
    ctx.tube(_lerp(hip, knee, 0.93), 0.05, 0.03, 0.05, mat="dark", dir=fa, name="femur_cuff")

    # ---------------- shin ----------------
    S = _len(_sub(foot, knee))
    nsh = 6
    for i in range(nsh):
        t0 = 0.08 + i * 0.145
        t1 = t0 + 0.115
        c = _lerp(knee, foot, (t0 + t1) / 2)
        w = 0.06 - 0.006 * i
        ctx.box(_add(c, _mul(out_s, 0.012)), (w, 0.03, S * (t1 - t0)), mat="primary", dir=sa,
                taper=(0.7, 0.75), name="shin_plate")
        # joint ring between segments
        rc = _lerp(knee, foot, t1 + 0.015)
        ctx.tube(rc, 0.026 - 0.002 * i, 0.011, 0.02, mat="dark", dir=sa, name="shin_ring")
        if i % 2 == 1:
            ctx.box(_add(c, _mul(out_s, 0.03)), (w * 0.5, 0.012, S * 0.04), mat="accent", dir=sa,
                    taper=(0.8, 0.8), name="shin_scar")
    # small piston along upper shin
    po = _mul(hinge, 0.035)
    D.piston(ctx, _add(_lerp(knee, foot, 0.06), _add(po, _mul(out_s, -0.03))),
             _add(_lerp(knee, foot, 0.5), _add(po, _mul(out_s, -0.012))), 0.01)
    # shin fins / blade edge on back side
    for i in range(4):
        t = 0.2 + i * 0.17
        ctx.prism(_add(_lerp(knee, foot, t), _mul(out_s, -0.028)),
                  [(0, 0), (0.03, 0.0), (0.0, 0.07)], 0.008, mat="secondary",
                  orient=ctx.frame(_add(_lerp(knee, foot, t), _mul(out_s, -0.028)), dir=hinge),
                  name="shin_fin")

    # ---------------- foot ----------------
    ank = _lerp(knee, foot, 0.935)
    ctx.sphere(ank, 0.03, mat="metal", name="ankle_ball")
    ctx.tube(_lerp(knee, foot, 0.9), 0.032, 0.014, 0.03, mat="dark", dir=sa, name="ankle_collar")
    D.bolt_ring(ctx, _lerp(knee, foot, 0.88), sa, 0.03, 5)
    ctx.cyl(_lerp(ank, foot, 0.55), 0.028, S * 0.065 * 0.9, mat="primary", r2=0.004, dir=sa, name="foot_spike")
    # toe hooks
    for k in range(3):
        ang = math.radians(-50 + 50 * k)
        base = _add(ank, _mul(sa, 0.02))
        d = _norm(_add(_mul(sa, 1.0), _add(_mul(hinge, math.sin(ang) * 0.9),
                                            _mul(out_s, -0.6 + 0.2 * math.cos(ang)))))
        ctx.cyl(_add(base, _mul(d, 0.04)), 0.012, 0.09, mat="metal", r2=0.002, dir=d, name="toe_hook")

    # ---------------- pass 3: fasteners / fillers ----------------
    ctx_rem = ctx.remaining
    # rivet lines along femur plates
    for sgn in (1, -1):
        a = _add(_lerp(hip, knee, 0.15), _add(_mul(hinge, 0.055 * sgn), _mul(up_f, 0.012)))
        b = _add(_lerp(hip, knee, 0.85), _add(_mul(hinge, 0.055 * sgn), _mul(up_f, 0.012)))
        D.rivet_line(ctx, a, b, 9, r=0.006, normal=hinge)
    # top rivets
    D.rivet_line(ctx, _add(_lerp(hip, knee, 0.18), _mul(up_f, 0.062)),
                 _add(_lerp(hip, knee, 0.85), _mul(up_f, 0.056)), 9, r=0.007, normal=up_f)
    # small red light dots along femur (in recesses)
    for t in (0.3, 0.6):
        ctx.sphere(_add(_lerp(hip, knee, t), _add(_mul(hinge, 0.057), _mul(up_f, -0.01))), 0.008,
                   mat="glow", name="femur_light")
    # shin rivets
    D.rivet_line(ctx, _add(_lerp(knee, foot, 0.1), _mul(out_s, 0.03)),
                 _add(_lerp(knee, foot, 0.8), _mul(out_s, 0.02)), 8, r=0.005, normal=out_s)
