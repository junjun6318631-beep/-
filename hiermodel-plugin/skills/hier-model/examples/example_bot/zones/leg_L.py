from hmlib import detail as D


def build(ctx):
    hip = ctx.anchor("hip_L")
    x = hip[0]
    ctx.sphere(hip, 0.05, mat="dark")
    thigh = ctx.box((x, 0, 0.68), (0.13, 0.15, 0.3), mat="dark")
    tp = ctx.box((x + 0.005, -0.08, 0.7), (0.14, 0.04, 0.24), mat="primary", taper=(0.9, 0.9))
    D.panelize(ctx, ctx.face(tp, "-Y"), 2, 2)
    D.bolt_border(ctx, ctx.face(tp, "-Y"), 3, 3)
    D.greebles(ctx, ctx.face(thigh, "+X"), n=8)
    D.hinge(ctx, (x, 0, 0.5), (1, 0, 0), 0.05, 0.14)
    knee = ctx.box((x, -0.09, 0.5), (0.12, 0.06, 0.12), mat="secondary", taper=(0.8, 0.8), rot=(-20, 0, 0))
    D.bolts(ctx, ctx.face(knee, "-Y"), 2, 2, margin=0.2)
    shin = ctx.box((x, 0, 0.27), (0.14, 0.16, 0.36), mat="secondary", taper=(1.1, 1.1))
    for side in ("-Y", "+X", "-X"):
        f = ctx.face(shin, side)
        D.panelize(ctx, f, 1 if side != "-Y" else 2, 3, mat="secondary")
    D.vent(ctx, ctx.face(shin, "+Y").sub(-0.35, -0.2, 0.35, 0.3), slats=5)
    for s in (-1, 1):
        D.piston(ctx, (x + 0.08 * s, 0.05, 0.47), (x + 0.08 * s, 0.05, 0.12), 0.014)
    ctx.sphere((x, 0, 0.1), 0.05, mat="dark")
    foot = ctx.box((x, -0.05, 0.04), (0.17, 0.32, 0.08), mat="primary", taper=(0.9, 0.85))
    toe = ctx.wedge((x, -0.22, 0.04), (0.16, 0.06, 0.07), mat="dark", rot=(0, 0, 180))
    D.ribs(ctx, (x, -0.17, 0.005), (x, 0.08, 0.005), 6, (0.16, 0.02, 0.01), mat="rubber")
    D.panelize(ctx, ctx.face(foot, "+Z"), 2, 3)
    D.bolt_border(ctx, ctx.face(foot, "+Z"), 3, 4)
