from hmlib import detail as D


def build(ctx):
    # core frame
    core = ctx.box((0, 0, 1.28), (0.44, 0.34, 0.5), mat="dark")
    # chest armour: two tapered plates angled outward + centre keel
    for s in ctx.sides():
        p = ctx.box((0.13 * s, -0.19, 1.38), (0.25, 0.34, 0.06), mat="primary", taper=(0.9, 0.85), rot=(90, 0, -12 * s))
        f = ctx.face(p, "+Z")
        D.panelize(ctx, f, 2, 2)
        D.bolt_border(ctx, f, 3, 3)
        # shoulder sockets
        ctx.tube((0.3 * s, 0, 1.48), 0.07, 0.04, 0.05, dir=(1, 0, 0), mat="metal")
        ctx.sphere((0.31 * s, 0, 1.48), 0.045, mat="dark")
    keel = ctx.box((0, -0.215, 1.3), (0.08, 0.05, 0.42), mat="secondary")
    D.lens(ctx, (0, -0.24, 1.38), (0, -1, 0), 0.03, mat="glow")
    # abdomen ribs
    D.ribs(ctx, (0, -0.15, 1.04), (0, -0.15, 1.18), 4, (0.3, 0.06, 0.025), mat="metal")
    # side vents
    for side in ("+X", "-X"):
        D.vent(ctx, ctx.face(core, side).sub(-0.35, -0.3, 0.35, 0.3), slats=6)
    # backpack
    pack = ctx.box((0, 0.2, 1.35), (0.36, 0.1, 0.36), mat="secondary")
    bf = ctx.face(pack, "+Y")
    D.panelize(ctx, bf, 3, 2, skip={(1, 0)})
    D.greebles(ctx, bf.sub(-0.15, -0.5, 0.15, 0), n=4)
    for s in ctx.sides():
        D.pipe(ctx, [(0.12 * s, 0.24, 1.2), (0.12 * s, 0.24, 1.53), (0.16 * s, 0.2, 1.58)], 0.015)
        ctx.cyl((0.12 * s, 0.25, 1.15), 0.035, 0.08, r2=0.045, mat="dark")
    # neck collar
    ctx.tube((0, 0, 1.585), 0.09, 0.05, 0.03, mat="metal")
    D.bolt_ring(ctx, (0, 0, 1.6), (0, 0, 1), 0.07, 8)
    # waist ring
    ctx.cyl((0, 0, 1.02), 0.16, 0.05, mat="metal")
    D.greebles(ctx, ctx.face(core, "-Z").sub(-0.4, -0.4, 0.4, 0.4), n=8)
