"""Zone: hull - boxy ore-hauler fuselage: ribbed side panels, cargo door with hinges and hazard
stripes, hull number, pipe runs, vents, hatches, ladder, belly cargo pod."""
from hmlib import detail as D

XS = 2.1          # side skin x
Y0, Y1 = -2.55, 2.95
ZB, ZT = 1.2, 3.5


def pnl(ctx, f, mat=None, inset=None, bolts=True):
    """kit.dress without the (very part-hungry) edge bolt ring; four corner fasteners instead."""
    r = ctx.kit.dress(f, mat=mat, inset=inset, edge="none", fasteners=False)
    if bolts:
        for a in (-0.44, 0.44):
            for b in (-0.4, 0.4):
                ctx.kit.fastener(f.at(a, b, 0.03), f.n, size=0.03)
    return r


def side_frame(ctx, s, y, z, w, h, off=0.0):
    """Frame on the side skin (s=+1 left/+X, -1 right/-X)."""
    return ctx.frame((s * (XS + off), y, z), dir=(s, 0, 0), w=w, h=h)


def build(ctx):
    # ---------- 1. primary masses ----------
    core = ctx.box((0, 0.2, (ZB + ZT) / 2), (4.2, Y1 - Y0, ZT - ZB), mat="hull", bevel=0.04, name="hull_core")
    ctx.box((0, 0.2, 1.38), (4.26, 5.3, 0.36), mat="hull2", bevel=0.03, name="hull_skirt")        # dirty lower band
    ctx.box((0, 0.2, ZT - 0.04), (4.3, 5.42, 0.1), mat="hull2", bevel=0.02, name="roof_deck")
    # landing-leg seats under the hull corners
    for sx in (1, -1):
        for yy in (-1.9, 2.3):
            ctx.box((sx * 1.9, yy, 1.115), (0.8, 0.8, 0.17), mat="dark", name="leg_seat")
    # belly cargo pod (clear of the cradle at z<0.63)
    pod = ctx.box((0, 0.2, 1.12), (1.5, 2.3, 0.2), mat="hull2", bevel=0.03, taper=(0.92, 0.92), name="belly_pod")
    ctx.box((0, 0.2, 1.02), (1.2, 2.0, 0.04), mat="dark", name="belly_pod_floor")
    # orange hull stripes along both sides
    for s in (1, -1):
        ctx.box((s * (XS + 0.02), 0.2, 3.08), (0.04, 5.38, 0.2), mat="stripe", bevel=0.004, name="side_stripe")
        ctx.box((s * (XS + 0.02), 0.2, 1.66), (0.04, 5.38, 0.07), mat="stripe", bevel=0.004, name="side_stripe_low")

    for s in (1, -1):                                    # chunky upper side beams and lower fairings
        ctx.box((s * 2.18, 0.2, 3.36), (0.16, 5.4, 0.26), mat="hull2", bevel=0.02, name="upper_beam")
        ctx.box((s * 2.18, 0.2, 1.33), (0.16, 5.0, 0.2), mat="hull2", bevel=0.02, name="lower_fairing")
        for y in (-2.0, -0.3, 1.4, 2.6):
            ctx.box((s * 2.19, y, 3.36), (0.2, 0.1, 0.3), mat="dark", bevel=0.01, name="beam_clamp")

    # ---------- 2a. LEFT (+X) side: big cargo door ----------
    dy, dz, dw, dh = 0.25, 2.35, 2.5, 1.4
    fr = side_frame(ctx, 1, dy, dz, dw + 0.2, dh + 0.2)
    D.trim(ctx, fr.offset(0.02), width=0.13, height=0.1, mat="hull2")
    door = side_frame(ctx, 1, dy, dz, dw, dh, 0.03)
    pnl(ctx, door, mat="primary", inset="none")
    D.hazard_stripes(ctx, side_frame(ctx, 1, dy, dz - dh / 2 + 0.12, dw - 0.1, 0.16, 0.14), n=9, mats=("hazard", "dark"))
    D.hazard_stripes(ctx, side_frame(ctx, 1, dy, dz + dh / 2 - 0.12, dw - 0.1, 0.16, 0.14), n=9, mats=("hazard", "dark"))
    # hinges on the rear edge, latches on the front edge
    for z in (dz - 0.5, dz, dz + 0.5):
        ctx.box((XS + 0.07, dy + dw / 2 + 0.07, z), (0.1, 0.1, 0.24), mat="metal", name="hinge_leaf")
        ctx.kit.joint((XS + 0.12, dy + dw / 2 + 0.07, z), axis=(0, 0, 1), r=0.05, length=0.2)
        ctx.box((XS + 0.07, dy - dw / 2 - 0.07, z), (0.1, 0.1, 0.16), mat="dark", name="latch_hasp")
    ctx.box((XS + 0.1, dy - dw / 2 + 0.25, dz), (0.08, 0.1, 0.6), mat="secondary", name="door_handle_bar")
    ctx.box((XS + 0.07, dy, dz + 0.1), (0.05, 0.05, 1.2), mat="dark", name="door_split")
    # door window slit + status lights
    ctx.box((XS + 0.08, dy - 0.55, dz + 0.4), (0.04, 0.36, 0.22), mat="glass", name="door_window")
    for k in range(3):
        ctx.kit.light((XS + 0.06, dy + 0.45 + 0.2 * k, dz + 0.5), normal=(1, 0, 0), r=0.04)
    # panels fore and aft of the door
    pnl(ctx, side_frame(ctx, 1, -1.9, 2.35, 0.55, 1.5, 0.0), mat="primary")
    pnl(ctx, side_frame(ctx, 1, 2.05, 2.35, 1.2, 1.5, 0.0), mat="secondary", inset="vent")
    # lower sill panels
    pnl(ctx, side_frame(ctx, 1, 0.2, 1.43, 4.8, 0.32, 0.05), mat="hull2", inset="grime")
    # hull number
    ctx.kit.emblem(side_frame(ctx, 1, 1.9, 3.08, 0.9, 0.17, 0.05))
    ctx.kit.emblem(side_frame(ctx, 1, -1.0, 3.08, 0.7, 0.17, 0.05))
    # pipe runs and cables in front of the sill
    ctx.kit.pipe([(XS + 0.12, -2.4, 1.78), (XS + 0.12, -1.0, 1.78), (XS + 0.12, -0.8, 1.9), (XS + 0.12, 2.6, 1.9)], r=0.035)
    ctx.kit.pipe([(XS + 0.08, 2.7, 3.0), (XS + 0.08, 2.2, 3.0)], r=0.022)
    for y in (-2.0, -0.5, 1.0, 2.5):
        ctx.box((XS + 0.06, y, 1.84), (0.1, 0.07, 0.2), mat="dark", name="pipe_clamp")

    # ---------- 2b. RIGHT (-X) side: ribbed panels, hatches, vents, ladder ----------
    big = side_frame(ctx, -1, 0.9, 2.35, 3.4, 1.55, 0.0)
    D.panelize(ctx, big, 6, 2, mat="primary", height=0.04)
    for k in range(6):                                   # ribs between the panels
        y = 0.9 - 1.7 + 3.4 * (k + 0.5) / 6
        ctx.box((-XS - 0.07, y, 2.35), (0.05, 0.08, 1.5), mat="hull2", bevel=0.005, name="rib")
    pnl(ctx, side_frame(ctx, -1, 2.35, 2.35, 0.9, 1.5, 0.0), mat="secondary", inset="vent")
    pnl(ctx, side_frame(ctx, -1, 0.2, 1.43, 4.8, 0.32, 0.05), mat="hull2", inset="grime")
    D.hatch(ctx, side_frame(ctx, -1, -1.7, 2.35, 0.7, 0.9, 0.04), 0, 0, 0.6, 0.8)
    ctx.kit.vent(side_frame(ctx, -1, 1.5, 3.0, 0.9, 0.35, 0.07))
    ctx.kit.vent(side_frame(ctx, -1, -0.2, 3.0, 0.7, 0.35, 0.07))
    ctx.kit.emblem(side_frame(ctx, -1, 0.0, 3.22, 1.0, 0.17, 0.05))
    ctx.kit.emblem(side_frame(ctx, -1, 2.2, 3.08, 0.7, 0.17, 0.05))
    for y in (-0.2, 1.6):
        lk = ctx.box((-XS - 0.07, y, 2.25), (0.14, 1.0, 0.9), mat="secondary", bevel=0.03, name="locker")
        D.kitbash(ctx, ctx.face(lk, "-X"), n=2, seed=int(y * 7) + 3)
    # ladder
    D.ladder(ctx, (-XS - 0.12, -2.1, 1.3), (-XS - 0.12, -2.1, 3.4), width=0.34, rungs=8)
    ctx.kit.pipe([(-XS - 0.12, 2.8, 1.78), (-XS - 0.12, 0.2, 1.78), (-XS - 0.12, 0.0, 1.95), (-XS - 0.12, -1.2, 1.95)], r=0.04)
    for y in (-1.0, 0.8, 2.4):
        ctx.box((-XS - 0.06, y, 1.84), (0.1, 0.07, 0.2), mat="dark", name="pipe_clamp")

    # ---------- 2c. front / rear flanks, roof rim ----------
    for s in (1, -1):
        pnl(ctx, ctx.frame((s * 1.95, Y0 - 0.0, 2.4), dir=(0, -1, 0), w=0.5, h=1.9), mat="hull2", inset="grime")
        ctx.box((s * 2.0, Y0 - 0.02, 3.25), (0.4, 0.06, 0.18), mat="stripe", bevel=0.004, name="nose_stripe")
        ctx.kit.light((s * 2.0, Y0 - 0.04, 1.6), normal=(0, -1, 0), r=0.06)
        pnl(ctx, ctx.frame((s * 1.55, Y1, 2.2), dir=(0, 1, 0), w=0.9, h=1.7), mat="hull2", inset="grime")
    # belly pod details
    pf = ctx.frame((0, 0.2, 1.01), dir=(0, 0, -1), w=1.4, h=2.1)
    pnl(ctx, pf, mat="hull2", inset="hatch")
    for y in (-0.7, 1.1):
        ctx.box((0, y, 1.03), (1.3, 0.06, 0.04), mat="dark", name="pod_strap")
    ctx.kit.light((0, -0.88, 1.12), normal=(0, -1, 0), r=0.05)

    # ---------- 3. tertiary: greebles ----------
    for s in (1, -1):
        ctx.kit.greeble(side_frame(ctx, s, 2.05, 3.0, 1.1, 0.35, 0.02), n=3)
