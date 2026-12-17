"""Zone: backpack - boxy thruster pack, bell thrusters, verniers, sabre hilts, stowed rifle, tanks."""
from mathutils import Vector
from hmlib import detail as D


def hilt(ctx, x, tilt):
    base = Vector((x, 1.0, 5.0))
    d = Vector((tilt, 0.12, 1.0)).normalized()
    ctx.tube(tuple(base + d * 0.04), 0.095, 0.06, 0.1, mat="frame", dir=tuple(d), name="hilt_socket")
    ctx.cyl(tuple(base + d * 0.4), 0.062, 0.62, mat="metal", dir=tuple(d), name="hilt_grip")
    for k in (0.3,):
        ctx.tube(tuple(base + d * k), 0.075, 0.06, 0.035, mat="dark", dir=tuple(d), name="hilt_ring")
    ctx.cyl(tuple(base + d * 0.73), 0.07, 0.1, mat="red", dir=tuple(d), name="hilt_guard")
    ctx.cyl(tuple(base + d * 0.8), 0.04, 0.06, mat="glow", dir=tuple(d), name="hilt_emitter")


def bell(ctx, x):
    c = Vector((x, 1.12, 3.22))
    d = Vector((0, 0.18, -1)).normalized()
    ctx.lathe(tuple(c), [(0, -0.3), (0.17, -0.3), (0.13, -0.14), (0.15, 0.04), (0.21, 0.2), (0.27, 0.32), (0.0, 0.32)],
              mat="white", dir=tuple(d), name="bell")
    ctx.cyl(tuple(c + d * 0.3), 0.22, 0.04, mat="dark", dir=tuple(d), name="bell_core")
    ctx.tube(tuple(c + d * 0.31), 0.285, 0.245, 0.05, mat="yellow", dir=tuple(d), name="bell_lip")
    ctx.kit.joint(tuple(c - d * 0.3), axis=(1, 0, 0), r=0.13, length=0.3)
    a = Vector((x + (0.2 if x > 0 else -0.2), 0.85, 3.45))
    b = Vector((x + (0.17 if x > 0 else -0.17), 1.18, 3.14))
    D.piston(ctx, tuple(a), tuple(b), 0.028)


def vernier(ctx, p, d):
    p, d = Vector(p), Vector(d).normalized()
    ctx.box(tuple(p - d * 0.06), (0.16, 0.16, 0.12), mat="frame", dir=tuple(d), name="vern_mount")
    ctx.lathe(tuple(p + d * 0.14), [(0.05, -0.04), (0.08, 0.05), (0.1, 0.1), (0, 0.1)], mat="metal", dir=tuple(d),
              name="vern_bell")


def rifle(ctx):
    X, Y = 1.02, 1.0
    z = lambda v: (X, Y, v)
    ctx.box(z(3.0), (0.12, 0.16, 0.4), mat="dark", name="rifle_stock")
    ctx.box((X, Y, 3.6), (0.17, 0.23, 0.8), mat="white", name="rifle_receiver")
    ctx.box((X, Y, 3.6), (0.175, 0.06, 0.55), mat="red", name="rifle_stripe")
    ctx.box((X, Y + 0.18, 3.45), (0.1, 0.12, 0.3), mat="dark", taper=(0.9, 0.8), name="rifle_mag")
    ctx.box((X, Y + 0.1, 3.2), (0.09, 0.1, 0.22), mat="frame", name="rifle_grip")
    ctx.box((X, Y, 4.35), (0.18, 0.2, 0.7), mat="blue", name="rifle_handguard")
    ctx.cyl(z(5.4), 0.045, 1.4, mat="metal", name="rifle_barrel")
    ctx.tube(z(4.95), 0.07, 0.04, 0.5, mat="white", name="rifle_shroud")
    ctx.cyl(z(6.25), 0.07, 0.22, mat="frame", name="rifle_brake")
    # scope on the outer side
    ctx.box((X + 0.1, Y, 3.75), (0.05, 0.06, 0.3), mat="frame", name="scope_post")
    ctx.cyl((X + 0.16, Y, 3.75), 0.04, 0.55, mat="dark", name="scope")
    ctx.cyl((X + 0.16, Y, 4.04), 0.045, 0.03, mat="glass", name="scope_lens")


def build(ctx):
    # ---- primary forms
    main = ctx.box((0, 1.0, 4.15), (1.4, 0.9, 1.3), mat="white", name="pack_main")
    cap = ctx.box((0, 1.0, 4.9), (1.4, 0.9, 0.2), mat="blue", taper=(0.92, 0.92), name="pack_cap")
    ctx.box((0, 1.15, 3.35), (1.3, 0.6, 0.3), mat="frame", name="thruster_frame")
    ctx.box((0, 0.62, 4.1), (0.9, 0.16, 0.9), mat="frame", name="mount_plate")
    ctx.kit.joint((0.0, 0.55, 4.1), axis=(0, 1, 0), r=0.2, length=0.2)

    # ---- thrusters and verniers
    for x in (0.45, -0.45):
        bell(ctx, x)
    for s in ctx.sides():
        vernier(ctx, (0.66 * s, 1.35, 3.5), (0.2 * s, 0.4, -1))

    # ---- sabre hilts
    hilt(ctx, 0.3, 0.07)
    hilt(ctx, -0.3, -0.07)

    # ---- back face: panels, tanks, vent
    fb = ctx.face(main, "+Y")
    ctx.kit.dress(fb.sub(-0.47, -0.48, 0.47, 0.2), inset="none", fasteners=False)
    ctx.kit.vent(fb.sub(-0.38, 0.28, 0.38, 0.46).offset(0.06))
    for x in (0.34, -0.34):
        D.tank(ctx, (x, 1.62, 4.0), (0, 0, 1), 0.14, 0.7, straps=1, mat="secondary")
        ctx.kit.pipe([(x, 1.62, 3.68), (x * 0.9, 1.7, 3.5), (x * 1.0, 1.4, 3.42)], r=0.02)
    ctx.kit.emblem(fb.sub(-0.12, -0.45, 0.12, -0.3).offset(0.05))

    # ---- sides
    fr_ = ctx.face(main, "-X")
    ctx.kit.dress(fr_.sub(-0.4, -0.45, 0.4, 0.45), fasteners=False)
    ft = ctx.face(cap, "+Z")
    ctx.kit.dress(ft.sub(-0.46, -0.46, 0.46, 0.46), inset="none", fasteners=False, split=(2, 1))
    for s in ctx.sides():
        ctx.box((0.7 * s, 1.0, 4.76), (0.06, 0.85, 0.08), mat="red", name="pack_trim")
        ctx.kit.light((0.45 * s, 0.7, 4.98), normal=(0, -1, 0), r=0.025)

    # ---- left rack and stowed rifle
    ctx.box((0.74, 1.0, 4.45), (0.08, 0.14, 2.5), mat="frame", name="rack_rail")
    for z in (3.4, 4.6, 5.7):
        ctx.box((0.88, 1.0, z), (0.3, 0.1, 0.1), mat="frame", name="rack_arm")
        ctx.tube((1.02, 1.0, z), 0.14, 0.095, 0.12, mat="dark", name="rack_clamp")
        ctx.box((1.02, 0.86, z), (0.08, 0.05, 0.1), mat="red", name="rack_latch")
    rifle(ctx)
    ctx.kit.dress(ctx.face(main, "+X").sub(-0.3, 0.25, 0.3, 0.46), inset="vent", fasteners=False, split=(1, 1))
