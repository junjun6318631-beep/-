"""Zone: abdomen_front - ribcage + glowing tank + segmented armour."""
import math
from hmlib import detail as D

ZC = 0.94
PROFILE = [(0.28, 0.13), (0.34, 0.26), (0.42, 0.36), (0.52, 0.43), (0.64, 0.47), (0.72, 0.48), (0.8, 0.47)]


def rad(y):
    for (y0, r0), (y1, r1) in zip(PROFILE, PROFILE[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            return r0 + (r1 - r0) * t
    return PROFILE[-1][1]


def pt(y, a, k=1.0, off=0.0):
    """point on shell ellipse at angle a (deg from top), scaled k, pushed out by off."""
    r = rad(y)
    rx, rz = r * 0.92, r * 1.04
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    n = (s / rx, 0, c / rz)
    l = math.hypot(n[0], n[2])
    n = (n[0] / l, 0, n[2] / l)
    return (rx * s * k + n[0] * off, y, ZC + rz * c * k + n[2] * off), n


def build(ctx):
    rng = ctx.rng
    W = ctx.anchor("waist")
    J = ctx.anchor("abd_joint")

    # ---- primary: tank, inner glow, waist & rear collars
    ys = [y for y, _ in PROFILE]
    ctx.lathe((0, 0, ZC), [(0, 0.3), (0.12, 0.3)] and [(0, 0.3)], mat="dark", dir=(0, 1, 0), name="stub") if False else None
    prof = [(0.0, 0.31)] + [(rad(y) * 0.8, y) for y in (0.34, 0.42, 0.52, 0.64, 0.72)] + [(rad(0.78) * 0.7, 0.78), (0.0, 0.79)]
    # lathe profile is (r, z) along local z = +Y; origin at y=0
    ctx.lathe((0, 0, ZC), [(r, y) for r, y in prof], mat="glass", dir=(0, 1, 0), name="tank_glass")
    ctx.lathe((0, 0, ZC), [(0, 0.34)] + [(rad(y) * 0.62, y) for y in (0.42, 0.52, 0.64, 0.72)] + [(0, 0.77)],
              mat="glow", dir=(0, 1, 0), name="tank_glow")
    for i in range(7):  # bubbles / floating organs
        y = 0.4 + rng.random() * 0.34
        a = rng.random() * 360
        rr = rad(y) * 0.3
        ctx.sphere((rr * math.sin(math.radians(a)), y, ZC + rr * math.cos(math.radians(a))),
                   0.02 + rng.random() * 0.025, mat="glow" if i % 2 else "accent")

    # waist collar
    ctx.sphere(W, 0.1, mat="metal", name="waist_ball")
    ctx.tube((0, 0.31, ZC), 0.17, 0.115, 0.05, mat="dark", dir=(0, 1, 0), name="waist_collar")
    ctx.torus((0, 0.33, ZC), 0.17, 0.016, mat="metal", dir=(0, 1, 0))
    D.bolt_ring(ctx, (0, 0.285, ZC), (0, -1, 0), 0.15, 8)
    for s in ctx.sides():
        ctx.between((s * 0.15, 0.3, ZC + 0.02), (s * 0.2, 0.42, ZC + 0.2), 0.012, mat="dark")
        ctx.between((s * 0.15, 0.3, ZC - 0.02), (s * 0.2, 0.42, ZC - 0.2), 0.012, mat="dark")
    # abd joint collar
    ctx.tube((0, 0.775, ZC + 0.01), 0.40, 0.33, 0.05, mat="dark", dir=(0, 1, 0), name="abd_collar")
    ctx.torus((0, 0.8, ZC + 0.01), 0.40, 0.02, mat="metal", dir=(0, 1, 0), name="abd_ring")
    ctx.sphere(J, 0.05, mat="metal", name="abd_joint_ball")
    D.bolt_ring(ctx, (0, 0.8, ZC + 0.01), (0, 1, 0), 0.37, 12)

    # ---- secondary: bone ribcage
    stations = [0.36, 0.44, 0.52, 0.6, 0.68, 0.75]
    for y in stations:
        ctx.torus((0, y, ZC), rad(y) * 0.98, 0.012 + 0.004 * (y > 0.6), mat="secondary", minor=6,
                  dir=(0, 1, 0), name="rib_ring")
        # ring joints
        for s in ctx.sides():
            p, n = pt(y, 90 * s, off=0.0)
            ctx.sphere(p, 0.022, mat="metal")
    angs = [-120, -90, -60, 60, 90, 120]
    for a in angs:
        for y0, y1 in zip(stations, stations[1:]):
            p0, _ = pt(y0, a, off=0.012)
            p1, _ = pt(y1, a, off=0.012)
            ctx.between(p0, p1, 0.009, mat="secondary")
    # exposed spine strut under belly
    for a in (180,):
        p0, _ = pt(0.34, a, off=0.02)
        p1, _ = pt(0.76, a, off=0.02)
        ctx.between(p0, p1, 0.014, mat="dark")

    # armour segments on top and sides
    segs = [(0.37, 0.07), (0.455, 0.08), (0.545, 0.085), (0.64, 0.095), (0.74, 0.095)]
    for si, (y, d) in enumerate(segs):
        for a in (-70, -35, 0, 35, 70):
            p, n = pt(y, a, off=0.03)
            r = rad(y)
            wdt = max(0.07, r * 0.55 * math.pi / 5.0 * 0.95)
            f = ctx.frame(p, dir=n, w=wdt, h=d)
            plate = ctx.box(p, (wdt, d, 0.035), orient=f, mat="primary", taper=(0.88, 0.85), name="armour")
            pf = ctx.face(plate, "+Z")
            if abs(a) <= 35 and si % 2 == 0:
                D.bolts(ctx, pf, 2, 1, margin=0.2, r=0.007)
        # side ribs of armour: spike on top and side spikes
        p, n = pt(y, 0, off=0.05)
        L = 0.07 + rng.random() * 0.05 + 0.02 * si
        ctx.cyl((p[0], p[1], p[2] + L / 2 - 0.02), 0.022, L, r2=0.002, mat="metal", dir=(0, 0.15, 1), verts=6, name="spike")
        for s in ctx.sides():
            p, n = pt(y, 105 * s, off=0.02)
            L = 0.08 + rng.random() * 0.05
            tip = (p[0] + s * L * 0.8, p[1] + rng.uniform(-0.02, 0.04), p[2] - L * 0.3)
            ctx.between(p, tip, 0.016, r2=0.002, mat="metal")
    # side vents glowing
    for s in ctx.sides():
        for y in (0.5, 0.65):
            p, n = pt(y, 90 * s, off=0.015)
            f = ctx.frame(p, dir=n, w=0.1, h=0.07)
            D.vent(ctx, f, slats=3, angle=25)
        # cables along flank into tank
        p0, _ = pt(0.33, 60 * s, off=0.03)
        p1, _ = pt(0.75, 80 * s, off=0.035)
        D.cable_bundle(ctx, [p0, ((p0[0] + p1[0]) / 2, 0.55, p0[2] - 0.05), p1], n=2, r=0.008)

    # belly plates
    for y in (0.42, 0.56, 0.7):
        p, n = pt(y, 180, off=0.025)
        f = ctx.frame(p, dir=n, w=rad(y) * 0.9, h=0.09)
        ctx.box(p, (rad(y) * 0.9, 0.09, 0.03), orient=f, mat="dark", taper=(0.85, 0.85))
    # underside glow slit & tank taps
    p, n = pt(0.6, 180, off=0.05)
    ctx.cyl((p[0], p[1], p[2]), 0.035, 0.05, mat="metal", dir=(0, 0, -1))
    ctx.sphere((p[0], p[1], p[2] - 0.05), 0.03, mat="glow")
